#!/usr/bin/env python3
"""Render one verified terminal handoff as local stdout bytes.

This is a local process boundary.  It neither writes the lineage graph nor
upgrades a successful local write into host, delivery, UI, or verification
evidence.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, BinaryIO, TextIO

from execution_contract import (
    ContractError,
    PreparedExternalOutput,
    prepare_external_output,
    write_prepared_json,
)


TOOLS_DIRECTORY = Path(__file__).resolve().parent
BRAIN_MEMORY_TOOLS = TOOLS_DIRECTORY.parents[1] / "brain-memory" / "tools"
if str(BRAIN_MEMORY_TOOLS) not in sys.path:
    sys.path.insert(0, str(BRAIN_MEMORY_TOOLS))
import terminal_continuation as router  # noqa: E402


LOCAL_TERMINAL_RENDER_RECEIPT_SCHEMA = "start-impl/local-terminal-render-receipt/v1"
ADAPTER_ID = "start-impl/local_terminal_adapter.py"
ADAPTER_VERSION = 1
MAX_PREPARED_BYTES = router.MAX_PREPARED_PAYLOAD_BYTES
_SESSION_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$")


@dataclass(frozen=True)
class LocalTerminalAdapterError(ValueError):
    """A stable failure that never creates a local-success receipt."""

    code: str
    message: str

    def __str__(self) -> str:
        return f"{self.code}: {self.message}"


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse the frozen render interface without accepting shorthand inputs."""

    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    render = modes.add_parser("render", help="write one validated handoff locally")
    render.add_argument("--root", default=".", help="repository root")
    render.add_argument("--prepared", type=Path, required=True)
    render.add_argument("--session-id", required=True)
    render.add_argument("--receipt", type=Path, required=True)
    return parser.parse_args(argv)


def _no_follow_flags() -> int:
    return getattr(os, "O_NOFOLLOW", 0)


def _read_limited(fd: int, maximum: int) -> bytes:
    chunks: list[bytes] = []
    remaining = maximum + 1
    while remaining:
        chunk = os.read(fd, min(64 * 1024, remaining))
        if not chunk:
            break
        chunks.append(chunk)
        remaining -= len(chunk)
    result = b"".join(chunks)
    if len(result) > maximum:
        raise LocalTerminalAdapterError(
            "PREPARED_TOO_LARGE", f"prepared payload exceeds {maximum} UTF-8 bytes"
        )
    return result


def _read_prepared_json(path: Path) -> object:
    """Read a bounded canonical absolute regular file without following its leaf."""

    rendered = str(path)
    if not path.is_absolute() or not rendered or os.path.normpath(rendered) != rendered:
        raise LocalTerminalAdapterError(
            "PREPARED_PATH_INVALID",
            "prepared payload must be a canonical absolute regular-file path",
        )
    try:
        before = os.lstat(path)
    except OSError as error:
        raise LocalTerminalAdapterError(
            "PREPARED_PATH_INVALID",
            "prepared payload is not an accessible regular file",
        ) from error
    if stat.S_ISLNK(before.st_mode) or not stat.S_ISREG(before.st_mode):
        raise LocalTerminalAdapterError(
            "PREPARED_PATH_INVALID",
            "prepared payload must not be a symlink or directory",
        )
    try:
        descriptor = os.open(path, os.O_RDONLY | _no_follow_flags())
    except OSError as error:
        raise LocalTerminalAdapterError(
            "PREPARED_PATH_INVALID", "prepared payload could not be opened safely"
        ) from error
    try:
        after = os.fstat(descriptor)
        if not stat.S_ISREG(after.st_mode) or (before.st_dev, before.st_ino) != (
            after.st_dev,
            after.st_ino,
        ):
            raise LocalTerminalAdapterError(
                "PREPARED_PATH_INVALID", "prepared payload changed while opening"
            )
        raw = _read_limited(descriptor, MAX_PREPARED_BYTES)
    finally:
        os.close(descriptor)
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise LocalTerminalAdapterError(
            "PREPARED_INVALID", "prepared payload must be valid UTF-8 JSON"
        ) from error


def _validate_session_id(value: object) -> str:
    if not isinstance(value, str) or not _SESSION_ID.fullmatch(value):
        raise LocalTerminalAdapterError(
            "SESSION_ID_INVALID",
            "session ID must contain only letters, digits, dots, underscores, or hyphens",
        )
    return value


def _stdout_isatty(stdout: BinaryIO) -> bool:
    try:
        return bool(stdout.isatty())
    except (AttributeError, OSError, ValueError):
        return False


def _write_exact_stdout(stdout: BinaryIO, handoff: bytes) -> None:
    try:
        written = stdout.write(handoff)
        if written is not None and written != len(handoff):
            raise OSError("stdout accepted only a partial handoff")
        stdout.flush()
    except (AttributeError, OSError, ValueError) as error:
        raise LocalTerminalAdapterError(
            "STDOUT_WRITE_FAILED", "could not write and flush the exact local handoff"
        ) from error


def _render_receipt(
    prepared: dict[str, Any],
    *,
    session_id: str,
    stdout_isatty: bool,
) -> dict[str, object]:
    handoff = prepared["handoff"]
    assert isinstance(handoff, str)
    return {
        "schema": LOCAL_TERMINAL_RENDER_RECEIPT_SCHEMA,
        "adapter": {"identity": ADAPTER_ID, "version": ADAPTER_VERSION},
        "local_terminal_written": True,
        "continuation": {
            "continuation_id": prepared["continuation_id"],
            "terminal_key": prepared["terminal_key"],
            "handoff_digest": prepared["handoff_digest"],
            "handoff_bytes": len(handoff.encode("utf-8")),
        },
        "session_id": session_id,
        "stream": "stdout",
        "stdout_isatty": stdout_isatty,
    }


def render_prepared_continuation(
    *,
    root: Path,
    prepared_path: Path,
    session_id: str,
    receipt_path: Path,
    stdout: BinaryIO,
) -> dict[str, object]:
    """Validate, render, then publish one local-only receipt.

    Input and receipt-path validation finish before the first stdout byte.  The
    receipt is created only after the exact binary write and flush succeed.
    """

    supplied = _read_prepared_json(prepared_path)
    prepared = router.validate_prepared_terminal_continuation(supplied)
    normalized_session_id = _validate_session_id(session_id)
    receipt_target: PreparedExternalOutput = prepare_external_output(root, receipt_path)
    if receipt_target.path.exists():
        raise ContractError(
            f"output file already exists and will not be overwritten: {receipt_target.path}"
        )
    handoff = prepared["handoff"]
    assert isinstance(handoff, str)
    handoff_bytes = handoff.encode("utf-8")
    isatty = _stdout_isatty(stdout)
    _write_exact_stdout(stdout, handoff_bytes)
    receipt = _render_receipt(
        prepared,
        session_id=normalized_session_id,
        stdout_isatty=isatty,
    )
    write_prepared_json(receipt_target, receipt)
    return receipt


def _binary_stdout() -> BinaryIO:
    stream = getattr(sys.stdout, "buffer", None)
    if stream is None:
        raise LocalTerminalAdapterError(
            "STDOUT_BINARY_UNAVAILABLE", "local stdout does not expose a binary stream"
        )
    return stream


def main(
    argv: list[str] | None = None,
    *,
    stdout: BinaryIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    """Run the local renderer while reserving stdout exclusively for handoff bytes."""

    args = parse_args(argv if argv is not None else sys.argv[1:])
    error_stream = stderr if stderr is not None else sys.stderr
    try:
        if args.mode != "render":  # pragma: no cover - argparse enforces this today.
            raise LocalTerminalAdapterError(
                "MODE_INVALID", "unsupported local adapter mode"
            )
        render_prepared_continuation(
            root=Path(args.root),
            prepared_path=args.prepared,
            session_id=args.session_id,
            receipt_path=args.receipt,
            stdout=stdout if stdout is not None else _binary_stdout(),
        )
        return 0
    except (
        ContractError,
        LocalTerminalAdapterError,
        router.TerminalContinuationError,
    ) as error:
        error_stream.write(f"refused: {error}\n")
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
