"""Hermetic protocol-boundary tests for the retrieval evaluator."""

from __future__ import annotations

import importlib.util
import queue
import sys
import threading
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EVALUATOR_PATH = REPOSITORY_ROOT / "brain-memory" / "setup" / "retrieval-eval.py"
SPEC = importlib.util.spec_from_file_location(
    "retrieval_eval_under_test", EVALUATOR_PATH
)
assert SPEC is not None and SPEC.loader is not None
EVALUATOR = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = EVALUATOR
SPEC.loader.exec_module(EVALUATOR)


class FakeInput:
    def __init__(self) -> None:
        self.closed = False

    def close(self) -> None:
        self.closed = True


class ChunkedStream:
    def __init__(self, payload: bytes) -> None:
        self._payload = payload
        self._offset = 0
        self.closed = False
        self.read_sizes: list[int] = []

    def read(self, size: int) -> bytes:
        self.read_sizes.append(size)
        chunk = self._payload[self._offset : self._offset + size]
        self._offset += len(chunk)
        return chunk

    def close(self) -> None:
        self.closed = True


class BlockingChunkedStream(ChunkedStream):
    def __init__(self, payload: bytes) -> None:
        super().__init__(payload)
        self.read_started = threading.Event()
        self.allow_read = threading.Event()

    def read(self, size: int) -> bytes:
        self.read_started.set()
        self.allow_read.wait(timeout=1)
        return super().read(size)


class ObservedQueue(queue.Queue[object]):
    def __init__(self, maxsize: int) -> None:
        super().__init__(maxsize=maxsize)
        self.get_started = threading.Event()

    def get(self, *args: object, **kwargs: object) -> object:
        self.get_started.set()
        return super().get(*args, **kwargs)


class FakeProcess:
    def __init__(self, stdout: ChunkedStream) -> None:
        self.stdin = FakeInput()
        self.stdout = stdout
        self.stderr = ChunkedStream(b"")
        self.returncode: int | None = None
        self.terminate_calls = 0
        self.kill_calls = 0
        self.wait_calls = 0

    def poll(self) -> int | None:
        return self.returncode

    def terminate(self) -> None:
        self.terminate_calls += 1
        self.returncode = -15

    def kill(self) -> None:
        self.kill_calls += 1
        self.returncode = -9

    def wait(self, timeout: float) -> int:
        self.wait_calls += 1
        if self.returncode is None:
            self.returncode = 0
        return self.returncode


def make_client(payload: bytes) -> tuple[object, FakeProcess, ChunkedStream]:
    config = EVALUATOR.McpConfig(
        config_path=Path("/tmp/codex-config.toml"),
        command="fake-mcp",
        args=(),
        env={},
        cwd=None,
    )
    client = EVALUATOR.NewlineJsonRpcClient(config, timeout_seconds=0.1)
    stream = ChunkedStream(payload)
    process = FakeProcess(stream)
    client._process = process
    return client, process, stream


class NewlineJsonRpcClientBoundsTests(unittest.TestCase):
    def assert_cleaned_up(self, client: object, process: FakeProcess) -> None:
        self.assertGreaterEqual(process.terminate_calls, 1)
        self.assertTrue(process.stdin.closed)
        self.assertTrue(process.stdout.closed)
        self.assertTrue(process.stderr.closed)
        self.assertGreaterEqual(process.wait_calls, 1)
        self.assertIsNone(client._process)

    def test_exact_line_limit_preserves_a_valid_json_rpc_response(self) -> None:
        response = b'{"jsonrpc":"2.0","id":1,"result":{}}'
        padding = EVALUATOR.MAX_PROTOCOL_LINE_BYTES - len(response) - 1
        self.assertGreater(padding, 0)
        client, process, stream = make_client(response + (b" " * padding) + b"\n")

        client._read_stdout()

        self.assertEqual(client._read_response(1), {})
        self.assertTrue(stream.read_sizes)
        self.assertLessEqual(max(stream.read_sizes), EVALUATOR.STDOUT_READ_CHUNK_BYTES)
        client.close()
        self.assertTrue(process.stdin.closed)

    def test_oversized_line_terminates_and_reports_the_named_boundary(self) -> None:
        client, process, stream = make_client(
            b"x" * (EVALUATOR.MAX_PROTOCOL_LINE_BYTES + 1)
        )

        client._read_stdout()

        with self.assertRaisesRegex(
            EVALUATOR.InconclusiveError, "MCP_STDOUT_LINE_LIMIT_EXCEEDED"
        ):
            client._read_response(1)
        self.assert_cleaned_up(client, process)
        self.assertLessEqual(max(stream.read_sizes), EVALUATOR.STDOUT_READ_CHUNK_BYTES)

    def test_bound_failure_wakes_a_request_waiting_on_an_empty_queue(self) -> None:
        stream = BlockingChunkedStream(b"x" * (EVALUATOR.MAX_PROTOCOL_LINE_BYTES + 1))
        client, process, _unused_stream = make_client(b"")
        process.stdout = stream
        client._responses = ObservedQueue(EVALUATOR.MAX_PENDING_STDOUT_RECORDS)
        reader = threading.Thread(target=client._read_stdout)
        client._stdout_thread = reader
        reader.start()
        self.assertTrue(stream.read_started.wait(timeout=0.5))

        outcomes: queue.Queue[BaseException] = queue.Queue()

        def wait_for_response() -> None:
            try:
                client._read_response(1)
            except BaseException as exc:  # assertion below handles the result
                outcomes.put(exc)

        waiting_request = threading.Thread(target=wait_for_response)
        waiting_request.start()
        self.assertTrue(client._responses.get_started.wait(timeout=0.5))
        stream.allow_read.set()

        outcome = outcomes.get(timeout=0.5)
        waiting_request.join(timeout=0.5)
        self.assertIsInstance(outcome, EVALUATOR.InconclusiveError)
        self.assertIn("MCP_STDOUT_LINE_LIMIT_EXCEEDED", str(outcome))
        self.assertFalse(waiting_request.is_alive())
        self.assert_cleaned_up(client, process)

    def test_pending_record_limit_terminates_and_reports_the_named_boundary(
        self,
    ) -> None:
        payload = b"{}\n" * (EVALUATOR.MAX_PENDING_STDOUT_RECORDS + 1)
        client, process, _stream = make_client(payload)

        client._read_stdout()

        with self.assertRaisesRegex(
            EVALUATOR.InconclusiveError, "MCP_STDOUT_QUEUE_LIMIT_EXCEEDED"
        ):
            client._read_response(1)
        self.assert_cleaned_up(client, process)

    def test_untyped_queue_value_is_a_named_protocol_failure(self) -> None:
        client, process, _stream = make_client(b"")
        client._responses.put(object())

        with self.assertRaisesRegex(
            EVALUATOR.InconclusiveError, "MCP_STDOUT_INVALID_RECORD"
        ):
            client._read_response(1)
        client.close()
        self.assertTrue(process.stdin.closed)
