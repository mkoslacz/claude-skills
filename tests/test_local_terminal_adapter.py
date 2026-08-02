"""Focused contracts for the local terminal continuation renderer."""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests.test_terminal_continuation_router import ROUTER, facts


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
ADAPTER_PATH = REPOSITORY_ROOT / "start-impl" / "tools" / "local_terminal_adapter.py"
CONTRACT_PATH = REPOSITORY_ROOT / "start-impl" / "tools" / "execution_contract.py"


def load_adapter() -> Any:
    """Load the hyphenated local adapter with sibling imports enabled."""

    tool_directory = str(ADAPTER_PATH.parent)
    sys.path.insert(0, tool_directory)
    try:
        spec = importlib.util.spec_from_file_location(
            "local_terminal_adapter_test", ADAPTER_PATH
        )
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(tool_directory)


ADAPTER = load_adapter()


def load_contract() -> Any:
    """Load ready-layer fixture helpers without package installation."""

    spec = importlib.util.spec_from_file_location(
        "local_terminal_adapter_contract_test", CONTRACT_PATH
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


CONTRACT = load_contract()


def digest(letter: str) -> str:
    return f"sha256:{letter * 64}"


def one_ready_manifest() -> dict[str, object]:
    """Build a legal one-process ready layer for adapter passthrough tests."""

    return CONTRACT.compile_round_manifest(
        {
            "legacy_v1": True,
            "guide_digest": digest("b"),
            "base_ref_set": [
                {
                    "repo_id": "repo_fixture",
                    "component": "fixture",
                    "head": digest("a"),
                    "tree": f"tree:{digest('a')}",
                    "content_digest": digest("a"),
                }
            ],
            "workstreams": [
                {
                    "id": "A",
                    "cards": ["IMPL-1"],
                    "ownership": ["adapter.py"],
                    "depends_on": [],
                }
            ],
            "planned_ready_layer": ["A"],
            "expected_launch_count": 1,
        }
    )


class CapturingBinaryStdout(BytesIO):
    """A byte sink that exposes the same TTY fact as a binary stdout stream."""

    def __init__(self, *, isatty: bool = False) -> None:
        super().__init__()
        self._isatty = isatty

    def isatty(self) -> bool:
        return self._isatty


class WriteFailure:
    def write(self, value: bytes) -> int:
        raise OSError("injected stdout failure")

    def flush(self) -> None:
        raise AssertionError("flush must not run after a failed write")

    def isatty(self) -> bool:
        return False


class FlushFailure(CapturingBinaryStdout):
    def flush(self) -> None:
        raise OSError("injected stdout flush failure")


class PartialWrite:
    def write(self, value: bytes) -> int:
        return max(0, len(value) - 1)

    def flush(self) -> None:
        raise AssertionError("flush must not run after a partial write")

    def isatty(self) -> bool:
        return False


class LocalTerminalAdapterTests(unittest.TestCase):
    """The renderer proves one local byte write without any delivery upgrade."""

    def write_prepared(self, path: Path, prepared: object) -> None:
        path.write_text(json.dumps(prepared, ensure_ascii=False), encoding="utf-8")

    def render(
        self,
        *,
        root: Path,
        prepared: Path,
        receipt: Path,
        stdout: Any,
        session_id: str = "local-session-1",
        stderr: StringIO | None = None,
    ) -> tuple[int, StringIO]:
        errors = stderr if stderr is not None else StringIO()
        status = ADAPTER.main(
            [
                "render",
                "--root",
                str(root),
                "--prepared",
                str(prepared),
                "--session-id",
                session_id,
                "--receipt",
                str(receipt),
            ],
            stdout=stdout,
            stderr=errors,
        )
        return status, errors

    def test_render_writes_exact_handoff_and_local_only_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "repo"
            root.mkdir()
            ledger = root / ".review-lineage" / "v4" / "events" / "sentinel.json"
            ledger.parent.mkdir(parents=True)
            ledger.write_text('{"untouched":true}\n', encoding="utf-8")
            before = ledger.read_bytes()
            prepared_value = ROUTER.prepare_terminal_continuation(facts())
            prepared = base / "prepared.json"
            receipt = base / "local-receipt.json"
            self.write_prepared(prepared, prepared_value)
            stdout = CapturingBinaryStdout(isatty=True)

            status, errors = self.render(
                root=root,
                prepared=prepared,
                receipt=receipt,
                stdout=stdout,
                session_id="session.local-1",
            )

            self.assertEqual(0, status, errors.getvalue())
            self.assertEqual("", errors.getvalue())
            self.assertEqual(
                prepared_value["handoff"].encode("utf-8"), stdout.getvalue()
            )
            self.assertEqual(before, ledger.read_bytes())
            body = json.loads(receipt.read_text(encoding="utf-8"))
            self.assertEqual(
                {
                    "schema",
                    "adapter",
                    "local_terminal_written",
                    "continuation",
                    "session_id",
                    "stream",
                    "stdout_isatty",
                },
                set(body),
            )
            self.assertEqual(
                ADAPTER.LOCAL_TERMINAL_RENDER_RECEIPT_SCHEMA, body["schema"]
            )
            self.assertEqual(
                {"identity": ADAPTER.ADAPTER_ID, "version": ADAPTER.ADAPTER_VERSION},
                body["adapter"],
            )
            self.assertTrue(body["local_terminal_written"])
            self.assertEqual(
                {
                    "continuation_id": prepared_value["continuation_id"],
                    "terminal_key": prepared_value["terminal_key"],
                    "handoff_digest": prepared_value["handoff_digest"],
                    "handoff_bytes": len(prepared_value["handoff"].encode("utf-8")),
                },
                body["continuation"],
            )
            self.assertEqual("session.local-1", body["session_id"])
            self.assertEqual("stdout", body["stream"])
            self.assertTrue(body["stdout_isatty"])
            rendered = json.dumps(body, ensure_ascii=False).casefold()
            for forbidden in ("shown", "delivery", "graph", "verification", "network"):
                with self.subTest(forbidden=forbidden):
                    self.assertNotIn(forbidden, rendered)

    def test_altered_or_structured_prepared_payload_refuses_before_stdout(self) -> None:
        prepared_value = ROUTER.prepare_terminal_continuation(facts())
        mutations: list[tuple[str, object]] = [
            ("handoff", {**prepared_value, "handoff": "changed\x1b[2J"}),
            ("digest", {**prepared_value, "handoff_digest": "sha256:" + "0" * 64}),
            (
                "identity",
                {**prepared_value, "continuation_id": "tc_" + "0" * 20},
            ),
            (
                "terminal key",
                {**prepared_value, "terminal_key": "sha256:" + "0" * 64},
            ),
            ("extra", {**prepared_value, "unexpected": True}),
            (
                "missing record",
                {
                    key: value
                    for key, value in prepared_value.items()
                    if key != "record"
                },
            ),
            ("null record", {**prepared_value, "record": None}),
            ("structured handoff", {**prepared_value, "handoff": {"not": "text"}}),
            (
                "control in facts",
                {
                    **prepared_value,
                    "facts": {
                        **prepared_value["facts"],
                        "context": {
                            **prepared_value["facts"]["context"],
                            "project": "unsafe\x85",
                        },
                    },
                },
            ),
        ]
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "repo"
            root.mkdir()
            for index, (label, changed) in enumerate(mutations):
                with self.subTest(label=label):
                    prepared = base / f"prepared-{index}.json"
                    receipt = base / f"receipt-{index}.json"
                    self.write_prepared(prepared, changed)
                    stdout = CapturingBinaryStdout()
                    status, errors = self.render(
                        root=root,
                        prepared=prepared,
                        receipt=receipt,
                        stdout=stdout,
                    )
                    self.assertEqual(2, status)
                    self.assertEqual(b"", stdout.getvalue())
                    self.assertFalse(receipt.exists())
                    self.assertIn("refused:", errors.getvalue())

    def test_invalid_session_or_receipt_path_refuses_before_stdout(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "repo"
            root.mkdir()
            prepared = base / "prepared.json"
            self.write_prepared(prepared, ROUTER.prepare_terminal_continuation(facts()))
            cases = (
                ("invalid session", "has a space", base / "receipt-session.json"),
                ("inside repo", "safe-session", root / "receipt.json"),
            )
            for label, session_id, receipt in cases:
                with self.subTest(label=label):
                    stdout = CapturingBinaryStdout()
                    status, _ = self.render(
                        root=root,
                        prepared=prepared,
                        receipt=receipt,
                        stdout=stdout,
                        session_id=session_id,
                    )
                    self.assertEqual(2, status)
                    self.assertEqual(b"", stdout.getvalue())
                    self.assertFalse(receipt.exists())

            receipt = base / "existing-receipt.json"
            receipt.write_text('{"prior":true}\n', encoding="utf-8")
            stdout = CapturingBinaryStdout()
            status, _ = self.render(
                root=root,
                prepared=prepared,
                receipt=receipt,
                stdout=stdout,
            )
            self.assertEqual(2, status)
            self.assertEqual(b"", stdout.getvalue())
            self.assertEqual('{"prior":true}\n', receipt.read_text(encoding="utf-8"))

    def test_stdout_or_receipt_failure_never_creates_a_success_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "repo"
            root.mkdir()
            prepared_value = ROUTER.prepare_terminal_continuation(facts())
            prepared = base / "prepared.json"
            self.write_prepared(prepared, prepared_value)
            failures: tuple[tuple[str, Any], ...] = (
                ("write", WriteFailure()),
                ("flush", FlushFailure()),
                ("partial", PartialWrite()),
            )
            for label, stdout in failures:
                with self.subTest(label=label):
                    receipt = base / f"receipt-{label}.json"
                    status, _ = self.render(
                        root=root,
                        prepared=prepared,
                        receipt=receipt,
                        stdout=stdout,
                    )
                    self.assertEqual(2, status)
                    self.assertFalse(receipt.exists())

            receipt = base / "receipt-publish.json"
            stdout = CapturingBinaryStdout()
            with patch.object(
                ADAPTER,
                "write_prepared_json",
                side_effect=ADAPTER.ContractError("injected receipt failure"),
            ):
                status, _ = self.render(
                    root=root,
                    prepared=prepared,
                    receipt=receipt,
                    stdout=stdout,
                )
            self.assertEqual(2, status)
            self.assertEqual(
                prepared_value["handoff"].encode("utf-8"), stdout.getvalue()
            )
            self.assertFalse(receipt.exists())

    def test_prepared_input_must_be_a_canonical_regular_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "repo"
            root.mkdir()
            prepared = base / "prepared.json"
            self.write_prepared(prepared, ROUTER.prepare_terminal_continuation(facts()))
            linked = base / "linked.json"
            os.symlink(prepared, linked)
            receipt = base / "receipt.json"
            stdout = CapturingBinaryStdout()
            status, _ = self.render(
                root=root,
                prepared=linked,
                receipt=receipt,
                stdout=stdout,
            )
            self.assertEqual(2, status)
            self.assertEqual(b"", stdout.getvalue())
            self.assertFalse(receipt.exists())


class LocalTerminalAdapterReadyLayerTests(unittest.TestCase):
    """`run-ready` remains a transparent boundary around the existing runner."""

    def test_run_ready_forwards_exact_argv_and_exit_code(self) -> None:
        argv = [
            "run-ready",
            "--root",
            "/private/tmp/adapter-root",
            "--manifest",
            "/private/tmp/adapter-manifest.json",
            "--request",
            "/private/tmp/adapter-request.json",
            "--output",
            "/private/tmp/adapter-output.json",
        ]
        rendered = StringIO()
        with (
            patch.object(ADAPTER.local_ready_runner, "main", return_value=17) as runner,
            redirect_stdout(rendered),
        ):
            status = ADAPTER.main(argv)

        self.assertEqual(17, status)
        self.assertEqual("", rendered.getvalue())
        runner.assert_called_once_with(argv[1:])

    def test_parser_accepts_only_the_two_declared_flag_sets_once(self) -> None:
        ready = ADAPTER.parse_args(
            [
                "run-ready",
                "--root",
                ".",
                "--manifest",
                "/private/tmp/manifest.json",
                "--request",
                "/private/tmp/request.json",
                "--output",
                "/private/tmp/output.json",
            ]
        )
        self.assertEqual("run-ready", ready.mode)
        self.assertEqual("/private/tmp/manifest.json", ready.manifest)
        self.assertEqual("/private/tmp/request.json", ready.request)
        self.assertEqual("/private/tmp/output.json", ready.output)

        invalid_invocations = (
            ["unknown"],
            ["run-ready", "--prepared", "/private/tmp/prepared.json"],
            [
                "run-ready",
                "--manifest",
                "/private/tmp/one.json",
                "--manifest",
                "/private/tmp/two.json",
                "--request",
                "/private/tmp/request.json",
                "--output",
                "/private/tmp/output.json",
            ],
            [
                "render",
                "--prepared",
                "/private/tmp/prepared.json",
                "--session-id",
                "session-1",
                "--receipt",
                "/private/tmp/one.json",
                "--receipt=/private/tmp/two.json",
            ],
        )
        for invocation in invalid_invocations:
            with (
                self.subTest(invocation=invocation),
                redirect_stderr(StringIO()),
                self.assertRaises(SystemExit),
            ):
                ADAPTER.parse_args(invocation)

    def test_run_ready_keeps_the_process_receipt_separate_from_render_receipts(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "repo"
            root.mkdir()
            worktree = base / "worktree"
            worktree.mkdir()
            worktree.joinpath(".git").mkdir()
            manifest = one_ready_manifest()
            manifest_path = base / "manifest.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            request_path = base / "request.json"
            request_path.write_text(
                json.dumps(
                    {
                        "schema": CONTRACT.LOCAL_READY_LAUNCH_REQUEST_SCHEMA,
                        "manifest_digest": CONTRACT.sha256_digest(manifest),
                        "launches": [
                            {
                                "workstream_id": "A",
                                "argv": [sys.executable, "-c", "pass"],
                                "worktree": str(worktree),
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            receipt_path = base / "ready-receipt.json"
            runner_stdout = StringIO()

            with redirect_stdout(runner_stdout):
                status = ADAPTER.main(
                    [
                        "run-ready",
                        "--root",
                        str(root),
                        "--manifest",
                        str(manifest_path),
                        "--request",
                        str(request_path),
                        "--output",
                        str(receipt_path),
                    ]
                )

            self.assertEqual(0, status, runner_stdout.getvalue())
            self.assertTrue(receipt_path.is_file())
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            self.assertEqual(
                CONTRACT.LOCAL_READY_PROCESS_RECEIPT_SCHEMA, receipt["schema"]
            )
            self.assertEqual("succeeded", receipt["outcome"])
            self.assertEqual(["exited"], [row["state"] for row in receipt["processes"]])
            self.assertNotIn("local_terminal_written", receipt)
            self.assertNotIn(
                ADAPTER.LOCAL_TERMINAL_RENDER_RECEIPT_SCHEMA,
                receipt_path.read_text(encoding="utf-8"),
            )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
