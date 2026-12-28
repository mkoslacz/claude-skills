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
from contextlib import closing, redirect_stderr, redirect_stdout
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch

from tests.test_codex_wave import (
    SOCKET_NAME as WAVE_SOCKET,
    WaveFixture,
    WaveServer,
    blob,
    git,
    legacy_collapse_contract,
    luna_without_high_catalogue,
    refused,
    shipped_reference,
    toolkit_fixture,
)
from tests.test_launch_preconditions import (
    launch_fixture,
    probe_launch_fixture,
    verifier_launch_fixture,
)
from tools import codex_thread as subject
from tools import (
    context_packet,
    launch_preconditions,
    protected_codex,
    tier_honouring,
    wave_driver,
)
from tools.protected_workspace import ProtectedWorkspace
from tests.test_codex_runtime import codex_runtime_fixture
from tools.protected_runtime_record import (
    ADAPTERS,
    LaunchCalibrationRequest,
    verify_launch_calibration,
)

ROOT = Path(__file__).resolve().parents[1]
# The kernel copies the bytes handed to bind()/connect() into `sun_path` (104 bytes on
# macOS) and never the path they resolve to, so a one-byte relative name from a process
# that has changed into its own temporary root fits under every temporary root —
# including the managed probe's contained one, where the resolved CODEX_HOME derivation
# cannot. `setUp` chdirs; `subject.SOCKET_ENVIRONMENT` points the client at this name.
SOCKET_NAME = "s"


class FakeServer:
    def __init__(
        self,
        directory,
        *,
        failure=None,
        status="completed",
        fragmented=False,
        pages=None,
        accept_timeout=30,
    ):
        self.path = Path(SOCKET_NAME)
        self.rollout = directory / "rollout.jsonl"
        self.failure, self.status, self.fragmented = failure, status, fragmented
        # One `thread/list` reply per entry, in order; the client asks again only
        # while a page hands it a `nextCursor`.
        self.pages = list(pages or [])
        self.messages = []
        self.errors = []
        self.listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self.listener.bind(str(self.path))
            self.listener.listen(1)
        except OSError:
            self.listener.close()
            raise
        # Bounds sized for the concurrent runner, where 56 sibling modules share
        # the host: each is still a bound, none a sleep.
        self.listener.settimeout(accept_timeout)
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
                connection.settimeout(30)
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
                            result = self.pages.pop(0)
                        elif method == "thread/read":
                            result = {
                                "thread": {
                                    "id": message["params"]["threadId"],
                                    "path": str(self.rollout),
                                    "status": {"type": "idle"},
                                }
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
        # One root under the DEFAULT temporary root: no hard-coded system temporary
        # directory, no fallback into the operator's home, no length-dependent skip.
        # The bytes the kernel is handed are `SOCKET_NAME`'s, not this root's, so the
        # fixture fits wherever `tempfile` may write. What the resolved CODEX_HOME
        # derivation would have measured is recorded rather than relied on: 111 B under
        # the default temporary root on this host and about 268 B under the managed
        # probe's contained one, both over the 104-byte limit.
        directory = tempfile.TemporaryDirectory(prefix="ct-")
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name).resolve()
        # Restored before the root is removed: `addCleanup` runs last-in-first-out, so a
        # failing test cannot leave the process inside a deleted directory.
        previous = Path.cwd()
        os.chdir(self.directory)
        self.addCleanup(os.chdir, previous)
        self.assertLess(len(os.fsencode(SOCKET_NAME)), 104)
        self.environment = patch.dict(
            os.environ,
            {
                "CODEX_HOME": str(self.directory),
                "PLUMBRULE_CODEX_BINARY": str(
                    self.directory / "packages/standalone/current/bin/codex"
                ),
                subject.SOCKET_ENVIRONMENT: SOCKET_NAME,
            },
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def server(self, **kwargs):
        server = FakeServer(self.directory, **kwargs)
        self.addCleanup(server.close)
        return server

    def run_turn(
        self, server, *, timeout=3, prompt="fixture prompt", multi_agent=False
    ):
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
                multi_agent=multi_agent,
            )
        return result, code, log

    def test_oversized_input_is_refused_before_thread_start(self):
        class Client:
            def __init__(self):
                self.methods = []

            def request(self, method, params):
                self.methods.append(method)
                raise AssertionError("oversized input reached the app-server")

        client = Client()
        with self.assertRaisesRegex(ValueError, "CODEX_INPUT_TOO_LARGE"):
            subject.run_thread(
                client,
                cwd=self.directory,
                model="model-a",
                sandbox="read-only",
                effort="high",
                prompt="x" * 1_048_577,
            )
        self.assertEqual([], client.methods)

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
                "thread/read",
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
                "sandbox": "workspace-write",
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

    def test_run_thread_sends_service_tier_in_thread_start_config(self):
        server = self.server()
        log = io.StringIO()
        with closing(subject.AppServer(server.path, 5, log)) as client:
            client.initialize()
            _, code = subject.run_thread(
                client,
                cwd=self.directory,
                model="gpt-6-luna",
                sandbox="workspace-write",
                effort="max",
                prompt="fixture prompt",
                service_tier="fast",
            )
        self.assertEqual(code, 0)
        self.assertEqual(
            server.messages[2]["params"].get("config"),
            {"service_tier": "fast"},
        )

    def test_missing_completion_times_out_with_named_non_success(self):
        server = self.server(failure="incomplete")
        with self.assertRaisesRegex(
            subject.DaemonError, "CODEX_DAEMON_INCOMPLETE.*turn/completed absent"
        ):
            self.run_turn(server, timeout=2)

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

    # The CLI path runs record_launch -> declare, which resolves the fixture guide's `high` tier
    # through the advisory table; the executed pair must be the resolved one (IMPL-1 of round 5).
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
            "gpt-6.3-astra",
            "--sandbox",
            "read-only",
            "--effort",
            "high",
            "--prompt",
            (self.directory / "writer-brief.txt").read_text(),
            "--log",
            str(self.directory / "events.jsonl"),
            "--launch-context",
            str(context),
            "--timeout",
            "5",
        ]
        result = subprocess.run(command, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.splitlines()[-1])["path"], str(server.rollout)
        )
        declaration = json.loads((self.directory / "tier-resolution.json").read_text())
        # The socket this dispatch actually used came from the environment, so the
        # recorded argv names it exactly as a typed `--socket` would have.
        self.assertEqual(
            declaration["agents"][0]["launcher"]["argv"],
            command + ["--socket", SOCKET_NAME],
        )
        self.assertEqual(server.messages[2]["params"]["sandbox"], "read-only")

    def test_same_host_verifier_binds_its_native_rollout_without_a_worker(self):
        from tools import round_evidence

        binary = codex_runtime_fixture(self.directory / "fresh")
        _, context = verifier_launch_fixture(self.directory)
        log = self.directory / "verifier-events.jsonl"
        command = [
            sys.executable,
            str(ROOT / "tools/codex_thread.py"),
            "--cd",
            str(self.directory / "protected-target"),
            "--task-class",
            "verification",
            "--orchestrator-runtime",
            "codex",
            "--model",
            "gpt-6.3-astra",
            "--sandbox",
            "read-only",
            "--effort",
            "high",
            "--prompt-file",
            str(self.directory / "verifier-prompt.txt"),
            "--payload-binding",
            str(self.directory / "verifier-payload-binding.json"),
            "--log",
            str(log),
            "--launch-context",
            str(context),
            "--timeout",
            "5",
        ]
        with (
            patch.dict(os.environ, {"PLUMBRULE_CODEX_BINARY": str(binary)}),
            patch.object(
                ProtectedWorkspace, "readiness", return_value={"fixture": True}
            ),
            redirect_stdout(io.StringIO()),
            redirect_stderr(io.StringIO()) as stderr,
        ):
            result = subject.main(command[2:])
        self.assertEqual(result, 0, stderr.getvalue())
        native = self.directory / "verifier-native.jsonl"
        binding = json.loads(native.read_text())
        self.assertEqual(binding["path"], str(binary.parent / "rollout.jsonl"))
        self.assertEqual(binding["threadId"], "thread-fixture")
        self.assertEqual(binding["children"], [])
        launch = ADAPTERS["codex"].read_verifier(native)
        self.assertEqual(launch["accepted_model"], "gpt-6.3-astra")
        self.assertEqual(launch["accepted_effort"], "high")
        self.assertEqual(launch["no_history_run_id"], "thread-fixture")
        call = round_evidence.read_calls(self.directory / "verifier-calls.json")[0]
        self.assertEqual(call["argv"], command)
        self.assertEqual(call["provenance"], "verification")
        dispatch = call["dispatch_payload_binding"]
        live_context = json.loads(context.read_text())
        prompt = (Path(live_context["catalogue"]).parent / "prompt.txt").read_bytes()
        self.assertEqual(dispatch["payload_sha256"], hashlib.sha256(prompt).hexdigest())
        self.assertEqual(dispatch["payload_bytes"], len(prompt))
        self.assertEqual(
            [row["path"] for row in dispatch["source_tuple"]],
            ["docs/impl-guides/guide.md", "implementation-report.md"],
        )
        self.assertEqual(dispatch["native_message"], "opaque")
        self.assertEqual(set(call).intersection({"agent"}), set())
        self.assertFalse((self.directory / "tier-resolution.json").exists())

    def test_retained_verification_call_uses_its_foreign_toolkit(self):
        from tools import round_evidence

        toolkit = self.directory / "retained-toolkit"
        (toolkit / "tools").mkdir(parents=True)
        client = toolkit / "tools/codex_thread.py"
        client.write_text("")
        calls_path = self.directory / "retained-calls.json"
        log = self.directory / "retained-events.jsonl"
        argv = [
            str(self.directory / "codex"),
            str(client),
            "--model",
            "gpt-6.3-astra",
            "--effort",
            "high",
        ]
        calls_path.write_text(
            json.dumps(
                [
                    {
                        "runtime": "codex",
                        "transport": "app-server",
                        "provenance": "verification",
                        "argv": argv,
                        "launcher": {
                            "argv": argv,
                            "binary": str(self.directory / "codex"),
                            "version": "codex-cli fixture",
                            "route": "app-server",
                        },
                        "record": str(self.directory / "native.jsonl"),
                        "dispatch_payload_binding": {
                            "toolkit_root": str(toolkit.resolve())
                        },
                    }
                ]
            )
        )
        metadata = {
            "calls": str(calls_path),
            "protected_dispatch": {"toolkit_root": str(toolkit.resolve())},
        }
        read_calls = round_evidence.read_calls

        class RouteChecked(Exception):
            pass

        def read_and_stop(path, *, retained_toolkit=None):
            self.assertEqual(retained_toolkit, toolkit.resolve())
            self.assertEqual(
                len(read_calls(path, retained_toolkit=retained_toolkit)), 1
            )
            raise RouteChecked

        with (
            patch.object(round_evidence, "read_calls", side_effect=read_and_stop),
            self.assertRaises(RouteChecked),
        ):
            subject._retained_verification_call(
                metadata, self.directory / "context.json", log
            )

        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError,
            "recorded argv differs from the resolved launch route",
        ):
            read_calls(calls_path)

    def protected_main_case(
        self,
        name: str,
        *,
        mutate_context=None,
        mutate_prompt=None,
        mutate_target=None,
        include_binding: bool = True,
        dispatch_schema=None,
    ):
        case = self.directory / name
        case.mkdir()
        _, context = verifier_launch_fixture(case)
        prompt = case / "verifier-prompt.txt"
        binding = case / "verifier-payload-binding.json"
        if dispatch_schema is not None:
            metadata = json.loads(context.read_text(encoding="utf-8"))
            metadata["protected_dispatch"]["schema"] = dispatch_schema
            context.write_text(json.dumps(metadata), encoding="utf-8")
            payload, bound = context_packet.protected_payload(
                metadata["protected_dispatch"]
            )
            prompt.write_bytes(payload)
            binding.write_text(json.dumps(bound), encoding="utf-8")
        if mutate_context is not None:
            metadata = json.loads(context.read_text(encoding="utf-8"))
            mutate_context(metadata)
            context.write_text(json.dumps(metadata), encoding="utf-8")
        if mutate_prompt is not None:
            mutate_prompt(prompt)
        if mutate_target is not None:
            metadata = json.loads(context.read_text(encoding="utf-8"))
            mutate_target(Path(metadata["protected_dispatch"]["root"]))
        argv = [
            "--cd",
            str(case / "protected-target"),
            "--task-class",
            "verification",
            "--orchestrator-runtime",
            "codex",
            "--model",
            "gpt-6.3-astra",
            "--sandbox",
            "read-only",
            "--effort",
            "high",
            "--prompt-file",
            str(prompt),
            "--log",
            str(case / "events.jsonl"),
            "--launch-context",
            str(context),
        ]
        if include_binding:
            argv += ["--payload-binding", str(binding)]
        server = Mock()
        runtime = {
            "schema": "plumbrule-codex-process-v1",
            "transport": "fresh-app-server-stdio",
            "pid": 123,
            "process_nonce": "fixture",
            "binary": "/fixture/codex",
            "version": "codex-cli 0.157.1",
            "server_version": "codex-cli 0.157.1",
        }
        server.runtime_identity.return_value = runtime
        server.collect_catalogue.return_value = {
            "data": [
                {
                    "model": "gpt-6.3-astra",
                    "supportedReasoningEfforts": [{"reasoningEffort": "high"}],
                }
            ],
            "nextCursor": None,
            "runtime": runtime,
        }
        transport = Mock(
            return_value=(
                {
                    "threadId": "recorded-thread",
                    "path": str(case / "rollout.jsonl"),
                    "status": "completed",
                },
                0,
            )
        )
        with (
            patch.object(protected_codex, "FreshThreadServer", return_value=server),
            patch.object(protected_codex, "run_thread", transport),
            patch.object(protected_codex, "record_launch") as record_launch,
            patch.object(protected_codex, "bind_verifier_native"),
            patch.object(
                ProtectedWorkspace, "readiness", return_value={"fixture": True}
            ),
            redirect_stdout(io.StringIO()),
        ):
            status = subject.main(argv)
        return status, transport, record_launch

    def test_protected_main_validates_the_actual_payload_before_transport(self):
        status, transport, record_launch = self.protected_main_case("valid-binding")
        self.assertEqual(status, 0)
        self.assertEqual(transport.call_count, 1)
        self.assertEqual(record_launch.call_count, 1)
        sent = transport.call_args.kwargs["prompt"].encode("utf-8")
        retained = record_launch.call_args.kwargs["dispatch_payload_binding"]
        self.assertEqual(retained["payload_sha256"], hashlib.sha256(sent).hexdigest())
        self.assertEqual(retained["payload_bytes"], len(sent))

    def test_verifier_with_an_old_role_key_still_uses_ordinary_collection(self):
        status, transport, record = self.protected_main_case(
            "old-role-key-with-readiness",
            mutate_context=lambda metadata: metadata.update(
                terminal_owner={"schema": "invented"}
            ),
        )
        self.assertEqual((0, 1, 1), (status, transport.call_count, record.call_count))

    def test_missing_card_evidence_refuses_before_any_verifier_transport(self):
        def omit_card_receipt(metadata):
            path = Path(metadata["before_verifier"])
            ready = json.loads(path.read_text())
            collection = ready["collection"]
            for entry in collection["manifest"]["workers"]:
                entry["cards"] = []
                entry["role"] = "integration"
            for receipt in collection["receipts"]:
                receipt["cards"] = []
            for writer in collection["writers"]:
                writer["terminal_receipt"]["cards"] = []
            path.write_text(json.dumps(ready))

        for name, mutation, diagnostic in (
            ("missing-card", omit_card_receipt, "missing card receipts: IMPL-1"),
            (
                "missing-readiness",
                lambda metadata: metadata.pop("before_verifier"),
                "needs before_verifier readiness path",
            ),
            (
                "old-role-key-without-readiness",
                lambda metadata: (
                    metadata.pop("before_verifier"),
                    metadata.update(terminal_owner={"schema": "invented"}),
                ),
                "needs before_verifier readiness path",
            ),
        ):
            with self.subTest(name=name), redirect_stderr(io.StringIO()) as stderr:
                status, transport, record = self.protected_main_case(
                    name, mutate_context=mutation
                )
            self.assertEqual(status, 1)
            self.assertIn(diagnostic, stderr.getvalue())
            transport.assert_not_called()
            record.assert_not_called()

    def test_omitted_report_guide_refuses_before_verifier_transport(self):
        def omit_guide_and_bind_payload(metadata):
            request = metadata["protected_dispatch"]
            request["source_paths"] = ["implementation-report.md"]
            payload, binding = context_packet.protected_payload(request)
            directory = Path(metadata["before_verifier"]).parent
            (directory / "verifier-prompt.txt").write_bytes(payload)
            (directory / "verifier-payload-binding.json").write_text(
                json.dumps(binding)
            )

        with redirect_stderr(io.StringIO()) as stderr:
            status, transport, record = self.protected_main_case(
                "omitted-guide", mutate_context=omit_guide_and_bind_payload
            )
        self.assertEqual(status, 1)
        self.assertEqual(
            "delegated thread blocked: BEFORE_VERIFIER: implementation Source guide "
            "is absent from protected source tuple\n",
            stderr.getvalue(),
        )
        transport.assert_not_called()
        record.assert_not_called()

    def test_protected_main_binds_on_demand_original_route_before_transport(self):
        status, transport, record_launch = self.protected_main_case(
            "on-demand-binding",
            dispatch_schema=context_packet.PROTECTED_ON_DEMAND_REQUEST_SCHEMA,
        )
        self.assertEqual(status, 0)
        self.assertEqual(transport.call_count, 1)
        sent = transport.call_args.kwargs["prompt"].encode("utf-8")
        retained = record_launch.call_args.kwargs["dispatch_payload_binding"]
        self.assertTrue(sent.startswith(context_packet.full_worker_prefix()))
        self.assertIn(b"independently choose", sent)
        self.assertEqual(retained["payload_sha256"], hashlib.sha256(sent).hexdigest())
        self.assertEqual(
            [row["path"] for row in retained["source_tuple"]],
            ["docs/impl-guides/guide.md", "implementation-report.md"],
        )

    def test_protected_main_refuses_each_invalid_binding_before_transport(self):
        def reorder(metadata):
            metadata["protected_dispatch"]["source_paths"].reverse()

        cases = (
            (
                "truncated-prefix",
                {},
                lambda path: path.write_bytes(path.read_bytes()[12:]),
                "PROTECTED_PREFIX_INCOMPLETE",
            ),
            (
                "wrong-tuple",
                {"mutate_context": reorder},
                None,
                "PROTECTED_SOURCE_TUPLE_MISMATCH",
            ),
            (
                "changed-payload",
                {},
                lambda path: path.write_bytes(path.read_bytes() + b"changed"),
                "PROTECTED_PAYLOAD_CHANGED_AFTER_PREPARATION",
            ),
            (
                "changed-source",
                {
                    "mutate_target": lambda root: (
                        root / "docs/impl-guides/guide.md"
                    ).write_text("changed", encoding="utf-8")
                },
                None,
                "PROTECTED_TARGET_CHANGED_AFTER_PREPARATION",
            ),
            (
                "missing-binding",
                {"include_binding": False},
                None,
                "PROTECTED_PAYLOAD_BINDING_REQUIRED",
            ),
        )
        for name, kwargs, prompt_mutation, diagnostic in cases:
            if prompt_mutation is not None:
                kwargs["mutate_prompt"] = prompt_mutation
            with self.subTest(case=name), redirect_stderr(io.StringIO()) as stderr:
                status, transport, record_launch = self.protected_main_case(
                    name, **kwargs
                )
            self.assertEqual(status, 1)
            self.assertEqual(transport.call_count, 0)
            self.assertEqual(record_launch.call_count, 0)
            self.assertIn(diagnostic, stderr.getvalue())

    def test_cross_host_verifier_refuses_before_log_or_daemon_launch(self):
        _, context = verifier_launch_fixture(
            self.directory, orchestrator_runtime="claude-code"
        )
        log = self.directory / "verifier-events.jsonl"
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools/codex_thread.py"),
                "--cd",
                str(self.directory),
                "--task-class",
                "verification",
                "--orchestrator-runtime",
                "claude-code",
                "--model",
                "gpt-6.3-astra",
                "--sandbox",
                "read-only",
                "--effort",
                "high",
                "--prompt",
                "must not launch",
                "--log",
                str(log),
                "--launch-context",
                str(context),
                "--timeout",
                "5",
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("CAPABILITY_NOT_DELEGABLE", result.stderr)
        self.assertFalse(log.exists())
        self.assertFalse((self.directory / "verifier-calls.json").exists())
        self.assertFalse((self.directory / "verifier-native.jsonl").exists())

    def test_cli_probe_form_resolves_the_economy_pair_and_pins_read_only(self):
        # IMPL-1 (…-0421) / OP-01. Measured across this cycle: smoke turns and the
        # first child probe ran `gpt-5.4-mini`/`low` because the pair was typed. With
        # `--task-class probe` no model is typed at all — the client resolves the
        # `economy` row from this dispatch's own catalogue, pins `read-only`, and
        # writes those coordinates into the argv the launch context records.
        server = self.server()
        _, context = launch_fixture(self.directory, reasoning="economy")
        command = [
            sys.executable,
            str(ROOT / "tools/codex_thread.py"),
            "--cd",
            str(self.directory),
            "--task-class",
            "probe",
            "--prompt",
            (self.directory / "writer-brief.txt").read_text(),
            "--log",
            str(self.directory / "events.jsonl"),
            "--launch-context",
            str(context),
            "--timeout",
            "5",
        ]
        result = subprocess.run(command, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.splitlines()[-1])["path"], str(server.rollout)
        )
        self.assertEqual(server.messages[2]["params"]["model"], "gpt-6.1-terra")
        self.assertEqual(server.messages[2]["params"]["sandbox"], "read-only")
        self.assertEqual(server.messages[3]["params"]["effort"], "low")
        declaration = json.loads((self.directory / "tier-resolution.json").read_text())
        agent = declaration["agents"][0]
        self.assertEqual(
            agent["launcher"]["argv"],
            command
            + ["--socket", SOCKET_NAME]
            + ["--model", "gpt-6.1-terra", "--effort", "low", "--sandbox", "read-only"],
        )
        self.assertEqual(agent["declared_model"], "gpt-6.1-terra")
        self.assertEqual(agent["declared_effort"], "low")
        self.assertEqual(
            agent["resolution_reason"],
            "resolved: gpt-6.1-terra/low from economy/default",
        )

    def test_cli_probe_form_refuses_a_typed_model_that_disagrees(self):
        # No daemon is started: the disagreement is refused before the client opens
        # the control socket, so a launch that names a model of its own never runs.
        _, context = launch_fixture(self.directory, reasoning="economy")
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools/codex_thread.py"),
                "--cd",
                str(self.directory),
                "--task-class",
                "probe",
                "--model",
                "gpt-5.4-mini",
                "--prompt",
                (self.directory / "writer-brief.txt").read_text(),
                "--log",
                str(self.directory / "events.jsonl"),
                "--launch-context",
                str(context),
                "--timeout",
                "5",
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stderr.strip(),
            "delegated thread blocked: DELEGATED_PAIR_DISAGREES: probe pins "
            "gpt-5.4-mini/low against resolved gpt-6.1-terra/low",
        )
        self.assertFalse((self.directory / "tier-resolution.json").exists())

    # IMPL-12 (…-0421) / OP-12. Round 4's `IMPL-4` owed one live read-only check
    # against the daemon and stayed `partial` on it, because reading a thread list
    # meant hand-writing JSON-RPC frames every time. `--list-threads` is that
    # reading as one command: it starts no turn, reads no thread, and prints each
    # row's own `status` — `notLoaded` for a thread the daemon has not loaded,
    # which is what proves the listing loaded nothing.
    def list_threads_cli(self, context, kinds="exec", extra=()):
        return subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools/codex_thread.py"),
                "--list-threads",
                kinds,
                "--launch-context",
                str(context),
                "--timeout",
                "5",
                *extra,
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )

    @staticmethod
    def rows(count, status="notLoaded"):
        return [
            {
                "id": f"thread-{index}",
                "sourceKind": "exec",
                "status": {"type": status},
                "path": f"/rollouts/thread-{index}.jsonl",
            }
            for index in range(count)
        ]

    def test_list_threads_prints_every_row_read_only_and_starts_no_turn(self):
        server = self.server(
            pages=[{"data": self.rows(3), "nextCursor": None}],
        )
        _, context = probe_launch_fixture(self.directory)
        result = self.list_threads_cli(context)
        self.assertEqual(result.returncode, 0, result.stderr)
        printed = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(
            printed,
            [
                {
                    "id": f"thread-{index}",
                    "sourceKind": "exec",
                    "status": "notLoaded",
                    "path": f"/rollouts/thread-{index}.jsonl",
                }
                for index in range(3)
            ],
        )
        server.worker.join(2)
        self.assertEqual(
            [message["method"] for message in server.messages],
            ["initialize", "initialized", "thread/list"],
        )
        self.assertEqual(server.messages[2]["params"]["sourceKinds"], ["exec"])
        # The recorded launch pins the probe pair and `read-only`, exactly as a
        # turn-taking probe does — a read that reaches the daemon is a dispatch.
        inventories = list(self.directory.glob("launch-calls-*.json"))
        self.assertEqual(len(inventories), 1)
        probe = json.loads(inventories[0].read_text())[0]
        self.assertEqual(probe["model"], "gpt-6.1-terra")
        self.assertEqual(probe["provenance"], "probe")
        self.assertEqual(set(probe) & {"agent"}, set())
        self.assertEqual(
            probe["launcher"]["argv"][-6:],
            ["--model", "gpt-6.1-terra", "--effort", "low", "--sandbox", "read-only"],
        )

    def test_list_threads_follows_pagination_and_reports_an_empty_list(self):
        server = self.server(
            pages=[
                {"data": self.rows(2), "nextCursor": "page-2"},
                {"data": [], "nextCursor": None},
            ],
        )
        _, context = probe_launch_fixture(self.directory)
        result = self.list_threads_cli(context, kinds="exec,subAgent")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 2)
        server.worker.join(2)
        listings = [
            message["params"]
            for message in server.messages
            if message["method"] == "thread/list"
        ]
        self.assertEqual(
            [params.get("cursor") for params in listings], [None, "page-2"]
        )
        self.assertEqual(listings[0]["sourceKinds"], ["exec", "subAgent"])

    def test_list_threads_refuses_a_daemon_that_will_not_initialize(self):
        server = self.server(failure="initialize")
        _, context = probe_launch_fixture(self.directory)
        result = self.list_threads_cli(context)
        self.assertEqual(result.returncode, 1)
        self.assertIn("CODEX_DAEMON_RPC: initialize", result.stderr)
        self.assertEqual(result.stdout, "")
        server.worker.join(2)
        self.assertNotIn("thread/list", [m["method"] for m in server.messages])

    def test_list_threads_takes_no_prompt_and_refuses_a_second_sandbox(self):
        _, context = probe_launch_fixture(self.directory)
        refused = self.list_threads_cli(context, extra=("--prompt", "anything"))
        self.assertEqual(refused.returncode, 2)
        self.assertIn("starts no turn", refused.stderr)
        widened = self.list_threads_cli(context, extra=("--sandbox", "workspace-write"))
        self.assertEqual(widened.returncode, 1)
        self.assertIn("DELEGATED_SANDBOX_DISAGREES", widened.stderr)
        self.assertFalse((self.directory / "tier-resolution.json").exists())

    def test_list_threads_names_a_daemon_that_is_not_running(self):
        # No `self.server(...)`: nothing is listening on the control socket. The
        # dispatch is still recorded — an attempt that reached for the daemon is
        # a dispatch — and then the client refuses under the name it already uses.
        _, context = probe_launch_fixture(self.directory)
        result = self.list_threads_cli(context)
        self.assertEqual(result.returncode, 1)
        self.assertIn("CODEX_DAEMON_UNAVAILABLE", result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(len(list(self.directory.glob("launch-calls-*.json"))), 1)
        self.assertFalse((self.directory / "tier-resolution.json").exists())

    def test_list_threads_runs_with_a_guide_less_probe_context(self):
        # IMPL-3 (…-0836) / OP-03. Round 7's live listing could only be taken
        # in-process: this same command demanded a guide and a wave to declare
        # against, and a listing has neither. With a probe context that names none it
        # reaches the daemon, prints the rows, and records the dispatch as a probe.
        from tools import round_evidence

        server = self.server(pages=[{"data": self.rows(2), "nextCursor": None}])
        _, context = probe_launch_fixture(self.directory)
        result = self.list_threads_cli(context)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 2)
        server.worker.join(2)
        self.assertEqual(
            [message["method"] for message in server.messages],
            ["initialize", "initialized", "thread/list"],
        )
        inventories = sorted(self.directory.glob("launch-calls-*.json"))
        self.assertEqual(len(inventories), 1)
        call = round_evidence.read_calls(inventories[0])[0]
        self.assertEqual(call["provenance"], subject.PROBE_TASK_CLASS)
        self.assertEqual((call["model"], call["effort"]), ("gpt-6.1-terra", "low"))
        self.assertEqual(
            call["argv"][-6:],
            ["--model", "gpt-6.1-terra", "--effort", "low", "--sandbox", "read-only"],
        )
        self.assertFalse((self.directory / "tier-resolution.json").exists())

    def test_list_threads_refuses_the_protected_verification_role(self):
        _, context = probe_launch_fixture(self.directory)
        result = self.list_threads_cli(
            context,
            extra=(
                "--task-class",
                "verification",
                "--orchestrator-runtime",
                "codex",
            ),
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("--list-threads is a probe", result.stderr)
        self.assertFalse((self.directory / "events.jsonl").exists())

    def test_cli_probe_turn_runs_with_a_guide_less_probe_context(self):
        # The turn-taking half of the same form: a smoke turn is a probe too, and it
        # has no more wave to declare against than the listing above has.
        from tools import round_evidence

        server = self.server()
        _, context = probe_launch_fixture(self.directory)
        command = [
            sys.executable,
            str(ROOT / "tools/codex_thread.py"),
            "--cd",
            str(self.directory),
            "--task-class",
            "probe",
            "--prompt",
            "fixture",
            "--log",
            str(self.directory / "events.jsonl"),
            "--launch-context",
            str(context),
            "--timeout",
            "5",
        ]
        result = subprocess.run(command, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.splitlines()[-1])["path"], str(server.rollout)
        )
        self.assertEqual(server.messages[2]["params"]["model"], "gpt-6.1-terra")
        self.assertEqual(server.messages[2]["params"]["sandbox"], "read-only")
        self.assertEqual(server.messages[3]["params"]["effort"], "low")
        inventories = sorted(self.directory.glob("launch-calls-*.json"))
        self.assertEqual(len(inventories), 1)
        call = round_evidence.read_calls(inventories[0])[0]
        self.assertEqual(call["provenance"], subject.PROBE_TASK_CLASS)
        self.assertEqual(
            call["argv"],
            command
            + ["--socket", SOCKET_NAME]
            + ["--model", "gpt-6.1-terra", "--effort", "low", "--sandbox", "read-only"],
        )
        self.assertFalse((self.directory / "tier-resolution.json").exists())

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
                "gpt-6.3-astra",
                "--sandbox",
                "read-only",
                "--effort",
                "high",
                "--prompt",
                (self.directory / "writer-brief.txt").read_text(),
                "--log",
                str(self.directory / "events.jsonl"),
                "--launch-context",
                str(context),
                "--timeout",
                "2",
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(
            result.stderr.strip().split(": ", 3)[:3],
            [
                "delegated thread blocked",
                "CODEX_DAEMON_INCOMPLETE",
                "turn/completed absent",
            ],
        )

    def test_nonfinite_or_nonpositive_bounds_are_refused(self):
        for value in (0, -1, float("inf"), float("nan")):
            with self.assertRaisesRegex(subject.DaemonError, "CODEX_DAEMON_BOUND"):
                subject.AppServer(subject.control_socket(), value)

    def test_the_override_connects_to_the_relative_path_the_fixture_bound(self):
        # The fixture's own arrangement, asserted rather than assumed: the client
        # resolves the relative name, and the connection it opens is the one the
        # fake server is listening on.
        server = self.server()
        self.assertEqual(subject.control_socket(), Path(SOCKET_NAME))
        self.assertFalse(subject.control_socket().is_absolute())
        with (
            closing(subject.AppServer(subject.control_socket(), 3)) as client,
            redirect_stdout(io.StringIO()),
        ):
            client.initialize()
        server.worker.join(2)
        self.assertEqual(
            [message["method"] for message in server.messages],
            ["initialize", "initialized"],
        )


class SocketOverrideTests(unittest.TestCase):
    """IMPL-4 — the override is read before the derivation and never replaces it.

    `CodexThreadTests` runs with the override set for every one of its tests, so the
    absent-override branch has no subject there. It is the branch the card protects
    byte-for-byte, which is why it is measured here on its own.
    """

    SUFFIX = "app-server-control/app-server-control.sock"

    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="so-")
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name).resolve()
        environment = patch.dict(
            os.environ, {"CODEX_HOME": str(self.home)}, clear=False
        )
        environment.start()
        self.addCleanup(environment.stop)
        os.environ.pop(subject.SOCKET_ENVIRONMENT, None)

    def test_with_no_override_the_codex_home_derivation_is_unchanged(self):
        self.assertIsNone(subject.socket_override())
        self.assertEqual(subject.control_socket(), self.home / self.SUFFIX)
        # An empty environment value is an absent override, not a socket named "".
        with patch.dict(os.environ, {subject.SOCKET_ENVIRONMENT: ""}):
            self.assertIsNone(subject.socket_override())
            self.assertEqual(subject.control_socket(), self.home / self.SUFFIX)

    def test_an_override_is_taken_as_given_and_a_relative_one_stays_relative(self):
        with patch.dict(os.environ, {subject.SOCKET_ENVIRONMENT: SOCKET_NAME}):
            self.assertEqual(subject.socket_override(), SOCKET_NAME)
            self.assertEqual(subject.control_socket(), Path(SOCKET_NAME))
            self.assertFalse(subject.control_socket().is_absolute())
            # A typed value wins over the environment, and an absolute one is kept.
            typed = self.home / "typed.sock"
            self.assertEqual(subject.control_socket(str(typed)), typed)

    def test_the_recorded_argv_names_an_environment_supplied_socket_once(self):
        base = ["--prompt", "fixture"]
        self.assertEqual(
            subject.socket_argv(base, SOCKET_NAME),
            [*base, "--socket", SOCKET_NAME],
        )
        typed = [*base, "--socket", "already"]
        self.assertEqual(subject.socket_argv(typed, "already"), typed)
        self.assertEqual(
            subject.socket_argv([*base, "--socket=already"], "already"),
            [*base, "--socket=already"],
        )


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
            {
                "id": 4,
                "result": {
                    "thread": {"id": "thread-fixture", "path": "/fixture/rollout.jsonl"}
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
                "thread/read",
            ],
        )
        self.assertEqual(
            messages[2]["params"],
            {
                "model": "model-a",
                "sandbox": "read-only",
                "approvalPolicy": "never",
                "cwd": str(ROOT),
            },
        )
        self.assertEqual(messages[3]["params"]["effort"], "high")
        self.assertEqual(messages[3]["params"]["model"], "model-a")
        self.assertEqual(len(messages[3]["params"]["input"][0]["text"]), 66000)

    def test_multi_agent_rpc_binds_child_rows_and_readable_rollouts(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        child_paths = {
            child_id: root / f"{child_id}.jsonl" for child_id in ("child-a", "child-b")
        }
        root_path = root / "root.jsonl"
        root_path.write_text(
            json.dumps(
                {
                    "type": "event_msg",
                    "payload": {
                        "type": "item_completed",
                        "item": {
                            "type": "CollabAgentToolCall",
                            "tool": "spawn_agent",
                            "receiver_thread_ids": list(child_paths),
                        },
                    },
                }
            )
            + "\n"
        )
        for path in child_paths.values():
            path.write_text("{}\n")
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
            {
                "id": 4,
                "result": {
                    "thread": {
                        "id": "thread-fixture",
                        "path": str(root_path),
                    }
                },
            },
            {
                "id": 5,
                "result": {
                    # The list may lag; the root event supplies the second id,
                    # which the client then resolves with thread/read.
                    "data": [{"id": "child-a"}],
                    "nextCursor": None,
                },
            },
            *[
                {
                    "id": serial,
                    "result": {
                        "thread": {
                            "id": child_id,
                            "parentThreadId": "thread-fixture",
                            "sourceKind": "subAgent",
                            "path": str(child_paths[child_id]),
                        }
                    },
                }
                for serial, child_id in enumerate(child_paths, start=6)
            ],
        ]
        client, transport = self.connection(replies)
        client.initialize()
        with redirect_stdout(io.StringIO()):
            result, code = subject.run_thread(
                client,
                cwd=ROOT,
                model="model-a",
                sandbox="read-only",
                effort="high",
                prompt="spawn two children",
                multi_agent=True,
            )
        self.assertEqual(code, 0)
        self.assertEqual(
            [child["threadId"] for child in result["children"]],
            ["child-a", "child-b"],
        )
        messages = self.sent_messages(transport)
        self.assertEqual(
            messages[2]["params"]["config"], {"features": {"multi_agent": True}}
        )
        self.assertEqual(
            messages[5]["params"],
            {
                "parentThreadId": "thread-fixture",
                "sourceKinds": list(subject.DELEGATED_SOURCE_KINDS),
                "limit": 100,
            },
        )

    def test_protected_turn_collects_children_without_multi_agent_opt_in(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "root.jsonl"
            path.write_text("{}\n")
            client = Mock()
            client.request.side_effect = [
                {"thread": {"id": "root"}},
                {"turn": {"id": "turn"}},
            ]
            client.wait_turn.return_value = "completed"
            client.rollout_path.return_value = str(path)
            client.child_rollouts.return_value = [{"threadId": "child"}]
            with redirect_stdout(io.StringIO()):
                result, code = subject.run_thread(
                    client,
                    cwd=ROOT,
                    model="model",
                    sandbox="read-only",
                    effort="high",
                    prompt="protected",
                    dynamic_tools=[],
                )
            self.assertEqual(code, 0)
            self.assertEqual(result["children"], [{"threadId": "child"}])
            client.child_rollouts.assert_called_once_with("root", ())

    def test_public_native_collection_uses_retained_notification_and_preserves_old_wrapper(
        self,
    ):
        from tests.test_protected_runtime_record import ProtectedRuntimeRecordTests

        fixture = ProtectedRuntimeRecordTests()
        with tempfile.TemporaryDirectory() as directory:
            area = Path(directory)
            source = area / "source"
            source.mkdir()
            subprocess.run(["git", "init", "-q", str(source)], check=True)
            native_records = fixture.codex_native_records()
            native_context = next(
                row["payload"]
                for row in native_records
                if row.get("type") == "turn_context"
            )
            native_context.update(cwd=str(source), sandbox_policy={"type": "read-only"})
            native = fixture.write(area, "rollout", native_records)
            owner = fixture.CODEX_SESSION_ID
            record, context, log = (
                area / name for name in ("bound.json", "context.json", "rpc.jsonl")
            )
            (source / "source.md").write_text("# Source\n")
            subprocess.run(["git", "-C", str(source), "add", "source.md"], check=True)
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(source),
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.invalid",
                    "commit",
                    "-qm",
                    "fixture",
                    "--no-gpg-sign",
                ],
                check=True,
            )
            head = subprocess.check_output(
                ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
            ).strip()
            retained = area / "retained"
            retained.mkdir()
            request = {
                "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                "root": str(source),
                "toolkit_root": str(ROOT),
                "expected_base": head,
                "source_paths": ["source.md"],
                "instruction": "Verify only",
                "envelope": {
                    "model": "accepted-model",
                    "effort": "high",
                    "protected_execution": {
                        "route": "fresh-app-server-stdio",
                        "evidence_directory": str(retained),
                    },
                },
            }
            payload, binding = context_packet.protected_payload(request)
            (retained / "prompt.txt").write_bytes(payload)
            (retained / "binding.json").write_text(json.dumps(binding))
            metadata = {
                "task_class": "verification",
                "orchestrator_runtime": "codex",
                "execution_runtime": "codex",
                "calls": str(area / "calls.json"),
                "record": str(record),
                "protected_dispatch": request,
            }
            context.write_text(json.dumps(metadata))
            argv = [
                sys.executable,
                str(ROOT / "tools/codex_thread.py"),
                "--launch-context",
                str(context),
                "--log",
                str(log),
                "--cd",
                str(source),
                "--task-class",
                "verification",
                "--orchestrator-runtime",
                "codex",
                "--sandbox",
                "read-only",
                "--model",
                "accepted-model",
                "--effort",
                "high",
            ]
            call = {
                "runtime": "codex",
                "record": str(record),
                "argv": argv,
                "provenance": "verification",
                "dispatch_payload_binding": binding,
                "launcher": {
                    "binary": "/fixture/codex",
                    "version": "0.157.1",
                    "route": "app-server",
                    "argv": argv,
                    "execution_runtime": {"binary": "/fixture/codex", "pid": 42},
                },
            }
            Path(metadata["calls"]).write_text(json.dumps([call]))
            thread = {"id": owner, "path": str(native)}
            # Fresh transport records received messages, not outgoing requests.
            log.write_text(
                json.dumps({"method": "thread/started", "params": {"thread": thread}})
                + "\n"
            )
            old = json.dumps(
                {
                    "threadId": owner,
                    "path": str(native),
                    "children": [],
                    "status": "completed",
                }
            ).encode()
            record.write_bytes(old)
            client = Mock()
            client.read_thread.return_value = thread
            client.child_rollouts.return_value = []
            with (
                patch.object(protected_codex, "FreshThreadServer", return_value=client),
                redirect_stdout(io.StringIO()) as output,
            ):
                code = subject.main(
                    [
                        "--collect-native",
                        "--launch-context",
                        str(context),
                        "--log",
                        str(log),
                    ]
                )
            self.assertEqual(code, 0)
            collected = json.loads(output.getvalue())
            self.assertEqual(collected["model_turns_started"], 0)
            self.assertEqual(collected["accepted"]["no_history_run_id"], owner)
            self.assertEqual(
                record.with_name(
                    record.name + ".previous-" + hashlib.sha256(old).hexdigest()
                ).read_bytes(),
                old,
            )
            client.child_rollouts.assert_called_once_with(owner, ())
            before = record.read_bytes()
            aborted_records = [
                {**row, "payload": dict(row.get("payload", {}))}
                for row in native_records
            ]
            aborted_event = next(
                row
                for row in aborted_records
                if row.get("payload", {}).get("type") == "task_complete"
            )
            aborted_event["payload"] = {
                "type": "turn_aborted",
                "turn_id": fixture.CODEX_TURN_ID,
                "reason": "operator stopped",
            }
            fixture.write(area, "rollout", aborted_records)
            error_output = io.StringIO()
            with (
                patch.object(protected_codex, "FreshThreadServer") as fresh_server,
                redirect_stderr(error_output),
            ):
                code = subject.main(
                    [
                        "--collect-native",
                        "--launch-context",
                        str(context),
                        "--log",
                        str(log),
                    ]
                )
            self.assertEqual(1, code)
            self.assertIn(
                "PROTECTED_VERIFIER_ABORTED: "
                f"{owner} {fixture.CODEX_TURN_ID} aborted {aborted_event['timestamp']} "
                "(operator stopped); no report was saved; start a fresh protected "
                "verification with a new launch context",
                error_output.getvalue(),
            )
            fresh_server.assert_not_called()
            self.assertEqual(before, record.read_bytes())
            running = [row for row in aborted_records if row is not aborted_event]
            missing_start = [
                row
                for row in aborted_records
                if row.get("payload", {}).get("type") != "task_started"
            ]
            started = datetime.fromisoformat(fixture.WRITER_JOIN).astimezone()
            real_run = subprocess.run
            for name, binary, content, diagnostic in (
                ("live", "/fixture/codex", running, "PROTECTED_VERIFIER_PENDING"),
                ("foreign", "/unrelated/codex", running, "PROTECTED_VERIFIER_UNKNOWN"),
                (
                    "missing start",
                    "/fixture/codex",
                    missing_start,
                    "PROTECTED_VERIFIER_UNKNOWN",
                ),
                ("malformed", "/fixture/codex", None, "PROTECTED_VERIFIER_UNKNOWN"),
            ):
                if content is None:
                    native.write_text("{bad native JSON\n")
                else:
                    fixture.write(area, "rollout", content)

                def process(argv, *, binary=binary, **kwargs):
                    if argv[0] == "ps":
                        self.assertEqual("42", argv[2])
                        born = started.strftime("%a %b %d %H:%M:%S %Y")
                        return subprocess.CompletedProcess(
                            argv, 0, f"{born} {binary} app-server\n", ""
                        )
                    return real_run(argv, **kwargs)

                with (
                    self.subTest(status_evidence=name),
                    patch.object(subject.subprocess, "run", side_effect=process),
                    patch.object(protected_codex, "FreshThreadServer") as fresh_server,
                    self.assertRaisesRegex(ValueError, diagnostic),
                ):
                    subject.collect_verifier_native(context, log)
                fresh_server.assert_not_called()
                self.assertEqual(before, record.read_bytes())
            fixture.write(area, "rollout", native_records)
            client.read_thread.return_value = {"id": "wrong", "path": str(native)}
            with (
                patch.object(protected_codex, "FreshThreadServer", return_value=client),
                self.assertRaisesRegex(ValueError, "differs from retained"),
            ):
                subject.collect_verifier_native(context, log)
            self.assertEqual(record.read_bytes(), before)
            client.read_thread.return_value = thread
            with native.open("a") as stream:
                stream.write(
                    json.dumps(
                        {
                            "type": "event_msg",
                            "payload": {
                                "type": "task_started",
                                "turn_id": "continued-turn",
                            },
                        }
                    )
                    + "\n"
                )
            with (
                patch.object(protected_codex, "FreshThreadServer", return_value=client),
                self.assertRaisesRegex(ValueError, "PROTECTED_VERIFIER_UNKNOWN"),
            ):
                subject.collect_verifier_native(context, log)
            self.assertEqual(record.read_bytes(), before)
            with native.open("a") as stream:
                stream.write(
                    json.dumps(
                        {
                            "type": "turn_context",
                            "payload": {
                                "turn_id": "continued-turn",
                                "model": "different-model",
                                "effort": "low",
                            },
                        }
                    )
                    + "\n"
                )
                stream.write(
                    json.dumps(
                        {
                            "type": "event_msg",
                            "payload": {
                                "type": "task_complete",
                                "turn_id": "continued-turn",
                            },
                        }
                    )
                    + "\n"
                )
            with (
                patch.object(protected_codex, "FreshThreadServer", return_value=client),
                self.assertRaisesRegex(ValueError, "PROTECTED_VERIFIER_UNKNOWN"),
            ):
                subject.collect_verifier_native(context, log)
            self.assertEqual(record.read_bytes(), before)
            fixture.write(area, "rollout", native_records)
            for field, value in (
                ("cwd", str(area / "other-source")),
                ("sandbox_policy", {"type": "workspace-write"}),
                ("approval_policy", "on-request"),
                ("sandbox_policy", None),
            ):
                original_value = native_context[field]
                native_context[field] = value
                fixture.write(area, "rollout", native_records)
                with (
                    self.subTest(field=field, value=value),
                    patch.object(
                        protected_codex, "FreshThreadServer", return_value=client
                    ),
                    self.assertRaisesRegex(ValueError, "accepted cwd/sandbox/approval"),
                ):
                    subject.collect_verifier_native(context, log)
                self.assertEqual(record.read_bytes(), before)
                native_context[field] = original_value
            fixture.write(area, "rollout", native_records)
            request["envelope"]["model"] = "wrong-required-model"
            context.write_text(json.dumps(metadata))
            with self.assertRaisesRegex(ValueError, "request/pair differs"):
                subject.collect_verifier_native(context, log)
            self.assertEqual(record.read_bytes(), before)
            request["envelope"]["model"] = "accepted-model"
            context.write_text(json.dumps(metadata))
            Path(metadata["calls"]).unlink()
            with self.assertRaises(FileNotFoundError):
                subject.collect_verifier_native(context, log)
            self.assertEqual(record.read_bytes(), before)

    def test_child_binding_refuses_missing_parent_path_or_readable_file(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        readable = Path(directory.name) / "child.jsonl"
        readable.write_text("{}\n")
        cases = (
            (
                "parent",
                {"id": "child", "sourceKind": "subAgent", "path": str(readable)},
                "parentThreadId",
            ),
            (
                "path",
                {
                    "id": "child",
                    "parentThreadId": "root",
                    "sourceKind": "subAgent",
                },
                "rollout path",
            ),
            (
                "unreadable",
                {
                    "id": "child",
                    "parentThreadId": "root",
                    "sourceKind": "subAgent",
                    "path": str(readable.with_name("absent.jsonl")),
                },
                "rollout is unreadable",
            ),
        )
        for name, child, expected in cases:
            with self.subTest(case=name):
                client = object.__new__(subject.AppServer)
                client.request = Mock(
                    side_effect=[
                        {"data": [{"id": "child"}], "nextCursor": None},
                        {"thread": child},
                    ]
                )
                with self.assertRaisesRegex(
                    subject.DaemonError,
                    f"DELEGATED_CHILDREN_UNREADABLE.*{expected}",
                ):
                    client.child_rollouts("root")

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


class DirectWriterLaunchTests(unittest.TestCase):
    """A writer launched through this client retains the record it declares.

    `tools/codex_wave.py` retains each agent's result manifest itself; a writer
    launched directly through `codex_thread.py` retained nothing at the record its
    declaration names. Against a catalogue whose Luna offers no `high`, the plan's
    `standard` and `economy` agents both resolve to `gpt-6-luna/max`, the collapse `tier_honouring` exempts only for a row whose
    launch evidence the calibration reader re-derives. Each direct launch declares
    only its own agent (`record_launch` declares the one call it records), so the
    reader is exercised per launch, exactly as `tier_honouring.compare` calls it.
    """

    LUNA = ("gpt-6-luna", "max")

    def setUp(self):
        self.fixture = WaveFixture(self)
        legacy_collapse_contract(self, self.fixture.directory)
        guide = self.fixture.guide.read_text(encoding="utf-8")
        planned = "complexity: L — reasoning: high"
        self.assertEqual(guide.count(planned), 1)
        self.fixture.guide.write_text(
            guide.replace(planned, "complexity: L — reasoning: standard"),
            encoding="utf-8",
        )
        git(self.fixture.root, "commit", "--quiet", "--all", "-m", "mixed tiers")
        self.fixture.base = git(self.fixture.root, "rev-parse", "HEAD")
        self.fixture.refresh_prompts()
        self.agents = wave_driver.read_wave_agents(
            self.fixture.guide.read_text(encoding="utf-8"), 1
        )
        self.worktrees: list[Path] = []
        self.records = self.launch()

    def launch_argv(self, index: int, agent) -> tuple[list[str], Path]:
        number = index + 1
        records = self.fixture.directory / f"direct-{number}"
        records.mkdir()
        worktree = self.fixture.directory / f"direct-worktree-{number}"
        git(
            self.fixture.root,
            "worktree",
            "add",
            "--quiet",
            "--detach",
            str(worktree),
            self.fixture.base,
        )
        self.worktrees.append(worktree)
        catalogue = records / "model-list.json"
        catalogue.write_text(
            json.dumps(luna_without_high_catalogue()), encoding="utf-8"
        )
        brief = self.fixture.prompts[index]
        context = records / f"agent-{number}-launch-context.json"
        context.write_text(
            json.dumps(
                {
                    "agent": agent.plan.name,
                    "cards": list(agent.plan.cards),
                    "writer_dispatch": wave_driver.writer_dispatch(
                        agent, brief, self.fixture.base
                    ),
                    "guide": str(self.fixture.guide),
                    "wave": 1,
                    "record": str(records / f"agent-{number}-native.jsonl"),
                    "catalogue": str(catalogue),
                    "calls": str(records / "calls.json"),
                    "output": str(records / tier_honouring.RESOLUTION_FILENAME),
                }
            ),
            encoding="utf-8",
        )
        model, effort = launch_preconditions.resolve_codex_pair(
            agent.plan.assigned_tier,
            agent.plan.start_profile,
            luna_without_high_catalogue(),
        )
        self.assertEqual((model, effort), self.LUNA)
        return [
            "--cd",
            str(worktree),
            "--model",
            model,
            "--sandbox",
            "workspace-write",
            "--effort",
            effort,
            "--prompt",
            brief.read_text(encoding="utf-8"),
            "--log",
            str(records / f"agent-{number}-events.jsonl"),
            "--launch-context",
            str(context),
            "--socket",
            WAVE_SOCKET,
            "--timeout",
            "10",
        ], records

    def launch(self) -> list[Path]:
        """Both writers through the public client, concurrently, on one fake daemon."""

        server = WaveServer(agents=2, faithful=True, catalogue=False)
        self.addCleanup(server.close)
        launches = [
            self.launch_argv(index, agent) for index, agent in enumerate(self.agents)
        ]
        codes: list[int | None] = [None] * len(launches)

        def run(index: int, argv: list[str]) -> None:
            codes[index] = subject.main(argv)

        workers = [
            threading.Thread(target=run, args=(index, argv))
            for index, (argv, _records) in enumerate(launches)
        ]
        errors = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(errors):
            for worker in workers:
                worker.start()
            for worker in workers:
                worker.join(60)
        server.close()
        self.assertEqual(codes, [0, 0], errors.getvalue())
        return [records for _argv, records in launches]

    def declaration(self, records: Path) -> dict:
        return json.loads(
            (records / tier_honouring.RESOLUTION_FILENAME).read_text(encoding="utf-8")
        )

    def request(self, index: int) -> LaunchCalibrationRequest:
        """The request `tier_honouring.compare` builds for this row."""

        records, agent = self.records[index], self.agents[index]
        declaration = tier_honouring.read_declaration(
            records / tier_honouring.RESOLUTION_FILENAME
        )
        (declared,) = declaration.agents
        assert declaration.path is not None and agent.plan.assigned_tier is not None
        return LaunchCalibrationRequest(
            record=records / declared.record,
            entry=declared.entry,
            declaration=declaration.path,
            declared_at=declaration.declared_at,
            declared_guide=declaration.guide,
            guide=self.fixture.guide,
            tier=agent.plan.assigned_tier,
            profile=agent.plan.start_profile,
            cards=tuple(agent.plan.cards),
        )

    def test_the_launch_declares_itself_and_retains_the_record_it_names(self):
        catalogue = json.dumps(luna_without_high_catalogue()).encode("utf-8")
        contract = shipped_reference(launch_preconditions.RUNTIME_CONTRACT_PATH)
        for index, (records, agent) in enumerate(
            zip(self.records, self.agents, strict=True)
        ):
            with self.subTest(agent.plan.name):
                (entry,) = self.declaration(records)["agents"]
                self.assertEqual(
                    (entry["agent"], entry["record"], entry["calibration"]),
                    (
                        agent.plan.name,
                        f"agent-{index + 1}-native.jsonl",
                        {
                            "schema": launch_preconditions.CODEX_LAUNCH_CALIBRATION_SCHEMA,
                            "tier": agent.plan.assigned_tier,
                            "profile": "default",
                            "model": "gpt-6-luna",
                            "effort": "max",
                            "contract_blob": blob(contract),
                            "catalogue_sha256": hashlib.sha256(catalogue).hexdigest(),
                        },
                    ),
                )
                (manifest,) = [
                    json.loads(line)
                    for line in (records / entry["record"])
                    .read_text(encoding="utf-8")
                    .splitlines()
                ]
                self.assertEqual(
                    (sorted(manifest), manifest["status"], manifest["children"]),
                    (["children", "path", "status", "threadId"], "completed", []),
                )
                self.assertEqual(
                    ADAPTERS["codex"].launch_coordinates(records / entry["record"])[
                        "accepted_model"
                    ],
                    "gpt-6-luna",
                )
                out = io.StringIO()
                with redirect_stdout(out), redirect_stderr(io.StringIO()):
                    code = tier_honouring.main(
                        [
                            "report",
                            "--guide",
                            str(self.fixture.guide),
                            "--records",
                            str(records),
                            "--wave",
                            "1",
                            "--json",
                        ]
                    )
                self.assertEqual(
                    (
                        code,
                        [
                            (row["agent"], row["verdict"])
                            for row in json.loads(out.getvalue())["rows"]
                        ],
                    ),
                    (tier_honouring.EXIT_OK, [(agent.plan.name, "agree")]),
                )

    def test_the_tier_reader_verifies_each_retained_record_and_refuses_a_swap(self):
        toolkit_root = self.fixture.directory / "toolkit-root"
        toolkit_root.mkdir()
        toolkit = toolkit_fixture(toolkit_root)
        # A direct launch's prompt is the brief alone: nothing binds the typed
        # calibration at runtime, so it is read as legacy, by unanimity.
        self.assertEqual(
            [
                verify_launch_calibration("codex", self.request(index), toolkit)
                for index in range(len(self.agents))
            ],
            [
                (
                    (tier, "default"),
                    "calibrated (typed calibration not bound in the launched prompt, "
                    "read as legacy: catalogue not digest-bound; contract by "
                    "protocol-digest unanimity over 1 commits/1 contracts up to the "
                    f"launch): {tier}/default -> gpt-6-luna/max",
                )
                for tier in ("standard", "economy")
            ],
        )

        first = self.records[0] / "agent-1-native.jsonl"
        second = self.records[1] / "agent-2-native.jsonl"
        one, two = first.read_bytes(), second.read_bytes()
        first.write_bytes(two)
        second.write_bytes(one)
        self.assertEqual(
            [
                verify_launch_calibration("codex", self.request(index), toolkit)
                for index in range(len(self.agents))
            ],
            [
                (
                    None,
                    refused(
                        f"the rollout ran in {str(self.worktrees[1 - index])!r}, "
                        f"not the declared --cd {str(self.worktrees[index])!r}"
                    ),
                )
                for index in range(len(self.agents))
            ],
        )

    def test_an_existing_record_refuses_before_any_declaration_or_dispatch(self):
        records = self.fixture.directory / "direct-occupied"
        records.mkdir()
        context = json.loads(
            (self.records[0] / "agent-1-launch-context.json").read_text(
                encoding="utf-8"
            )
        )
        record = records / "agent-1-native.jsonl"
        record.write_text("occupied\n", encoding="utf-8")
        context.update(
            record=str(record),
            calls=str(records / "calls.json"),
            output=str(records / tier_honouring.RESOLUTION_FILENAME),
        )
        path = records / "agent-1-launch-context.json"
        path.write_text(json.dumps(context), encoding="utf-8")
        errors = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(errors):
            code = subject.main(
                [
                    "--cd",
                    str(self.worktrees[0]),
                    "--model",
                    "gpt-6-luna",
                    "--sandbox",
                    "workspace-write",
                    "--effort",
                    "max",
                    "--prompt",
                    "unused",
                    "--log",
                    str(records / "agent-1-events.jsonl"),
                    "--launch-context",
                    str(path),
                    "--socket",
                    WAVE_SOCKET,
                ]
            )
        self.assertEqual(
            (code, errors.getvalue(), sorted(item.name for item in records.iterdir())),
            (
                1,
                f"delegated thread blocked: writer record already exists at {record}\n",
                ["agent-1-launch-context.json", "agent-1-native.jsonl"],
            ),
        )

    def test_a_record_in_a_directory_not_yet_made_is_retained_after_the_turn(self):
        """INT-01: the record's directory exists before the paid turn, not after.

        The launch context names its record in a directory nothing has created. The
        client creates it before dispatch, as `codex_wave` does, so the completed
        thread is retained and printed rather than reported blocked.
        """

        records = self.fixture.directory / "direct-unmade"
        records.mkdir()
        context = json.loads(
            (self.records[0] / "agent-1-launch-context.json").read_text(
                encoding="utf-8"
            )
        )
        record = records / "not" / "yet" / "made" / "agent-1-native.jsonl"
        context.update(
            record=str(record),
            calls=str(records / "calls.json"),
            output=str(records / tier_honouring.RESOLUTION_FILENAME),
        )
        path = records / "agent-1-launch-context.json"
        path.write_text(json.dumps(context), encoding="utf-8")
        worktree = self.fixture.directory / "direct-worktree-unmade"
        git(
            self.fixture.root,
            "worktree",
            "add",
            "--quiet",
            "--detach",
            str(worktree),
            self.fixture.base,
        )
        # setUp's daemon is closed; its socket file is not, so bind a fresh one.
        Path(WAVE_SOCKET).unlink()
        server = WaveServer(agents=1, faithful=True, catalogue=False)
        self.addCleanup(server.close)
        out, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(errors):
            code = subject.main(
                [
                    "--cd",
                    str(worktree),
                    "--model",
                    "gpt-6-luna",
                    "--sandbox",
                    "workspace-write",
                    "--effort",
                    "max",
                    "--prompt",
                    self.fixture.prompts[0].read_text(encoding="utf-8"),
                    "--log",
                    str(records / "agent-1-events.jsonl"),
                    "--launch-context",
                    str(path),
                    "--socket",
                    WAVE_SOCKET,
                    "--timeout",
                    "10",
                ]
            )
        server.close()
        self.assertEqual((code, errors.getvalue(), record.is_file()), (0, "", True))
        (retained,) = [
            json.loads(line) for line in record.read_text(encoding="utf-8").splitlines()
        ]
        printed = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual(
            (code, errors.getvalue(), printed[-1], retained["status"]),
            (
                0,
                "",
                {key: retained[key] for key in ("threadId", "path", "status")},
                "completed",
            ),
        )


if __name__ == "__main__":
    unittest.main()
