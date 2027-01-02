#!/usr/bin/env python3
"""Read fresh same-HEAD host gate evidence without executing its command.

The three operations only read files and print JSON. ``snapshot`` precedes the
ordinary host ``gate-run``; ``bind`` seals its result; ``read`` requires the
descriptor in the actual protected dispatch envelope and native admission.
Nothing here grants the protected model another executor or a verdict.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import stat
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import (  # noqa: E402
    context_packet,
    protected_runtime_record,
    round_evidence,
    worker_terminal_record,
)

SCHEMA = "same-head-gate-evidence-v2"
LEGACY_SCHEMA = "same-head-gate-evidence-v1"
SNAPSHOT_SCHEMA = "same-head-gate-snapshot-v1"
ENVELOPE_KEY = "same_head_gate_evidence"
JSON_LIMIT = 8 * 1024 * 1024
LOG_LIMIT = 64 * 1024 * 1024


class GateEvidenceError(ValueError):
    """The existing evidence does not prove this fresh, unchanged checkout."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise GateEvidenceError(message)


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _now(instant: datetime | None = None) -> str:
    # gate-run's native bounds have second precision; use the same precision.
    return (instant or datetime.now(UTC)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _instant(value: Any) -> datetime:
    instant = protected_runtime_record._instant(value)
    _require(instant is not None, "invalid evidence timestamp")
    assert instant is not None
    return instant


def _json(data: bytes) -> dict[str, Any]:
    value = json.loads(
        data,
        object_pairs_hook=round_evidence._unique_json_object,
        parse_constant=round_evidence._refuse_constant,
    )
    _require(isinstance(value, dict), "evidence must be a JSON object")
    return dict(value)


def _is_macos_root_alias(path: Path, resolved: Path) -> bool:
    """True iff *path* differs from *resolved* solely by macOS's `/var` or `/tmp` root alias."""
    return (
        sys.platform == "darwin"
        and path.is_absolute()
        and len(path.parts) >= 2
        and path.parts[1] in {"var", "tmp"}
        and not path.is_symlink()
        and resolved == Path("/private") / path.relative_to("/")
    )


def _canonical_path(path: Path, message: str) -> Path:
    if not path.is_absolute():
        raise GateEvidenceError(message)
    resolved = path.resolve(strict=True)
    if resolved == path or _is_macos_root_alias(path, resolved):
        return resolved
    raise GateEvidenceError(message)


def _read(path: Path, limit: int = JSON_LIMIT) -> bytes:
    path = _canonical_path(path, "evidence path must be canonical")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "rb") as stream:
        before = os.fstat(stream.fileno())
        _require(
            stat.S_ISREG(before.st_mode) and before.st_size <= limit,
            "evidence must be a bounded regular file",
        )
        data = stream.read(limit + 1)
        after = os.fstat(stream.fileno())

    def identity(info: os.stat_result) -> tuple[int, int, int, int, int]:
        return (
            info.st_dev,
            info.st_ino,
            info.st_size,
            info.st_mtime_ns,
            info.st_ctime_ns,
        )

    _require(
        len(data) <= limit
        and identity(before) == identity(after) == identity(path.stat()),
        "evidence changed while read",
    )
    return data


def _external(root: Path, path: Path, limit: int = LOG_LIMIT) -> bytes:
    path = _canonical_path(path, "evidence path must be canonical")
    common = Path(
        round_evidence.git(
            root, "rev-parse", "--path-format=absolute", "--git-common-dir"
        )
        .decode()
        .strip()
    )
    _require(
        not any(path.is_relative_to(p) for p in (root, common)),
        "evidence must be outside source and shared Git",
    )
    return _read(path, limit)


def _state(root: Path) -> dict[str, Any]:
    root = _canonical_path(root, "source must be its physical canonical root")
    head = round_evidence._clean_head(root)
    tree = round_evidence.tree(root, head)
    inputs: dict[str, dict[str, str]] = {}
    index = round_evidence.git(root, "ls-files", "--stage", "-z")
    expected_index: list[bytes] = []
    for name, entry in sorted(tree.items()):
        mode, kind, blob = entry.split()
        _require(
            kind == "blob" and mode in {"100644", "100755", "120000"},
            "unsupported tracked input kind",
        )
        path = root / name
        _require(
            path.parent.resolve(strict=True).is_relative_to(root),
            "tracked input parent escapes source",
        )
        info = path.lstat()
        if mode == "120000":
            _require(stat.S_ISLNK(info.st_mode), "tracked symlink changed type")
            data = os.fsencode(os.readlink(path))
        else:
            _require(stat.S_ISREG(info.st_mode), "tracked file changed type")
            _require(
                bool(info.st_mode & 0o111) == (mode == "100755"),
                "tracked executable mode changed",
            )
            data = path.read_bytes()
        actual_blob = hashlib.sha1(
            b"blob " + str(len(data)).encode() + b"\0" + data
        ).hexdigest()
        _require(actual_blob == blob, f"tracked bytes differ from HEAD: {name}")
        inputs[name] = {"mode": mode, "sha256": _digest(data), "git_blob": blob}
        expected_index.append(f"{mode} {blob} 0\t{name}".encode() + b"\0")
    _require(
        index == b"".join(expected_index), "index does not exactly equal HEAD tree"
    )
    tree_id = round_evidence.git(root, "rev-parse", "HEAD^{tree}").decode().strip()
    return {
        "canonical_cwd": str(root),
        "worktree_git_dir": str(
            Path(
                round_evidence.git(root, "rev-parse", "--absolute-git-dir")
                .decode()
                .strip()
            ).resolve()
        ),
        "head": head,
        "head_tree": tree_id,
        # Proven by exact stage-0 index entry equality, without write-tree.
        "index_tree": tree_id,
        "staged_paths": [],
        "tracked_worktree_diff": [],
        "untracked_paths": [],
        "tracked_inputs": inputs,
    }


def _writers(rows: Any) -> list[dict[str, Any]]:
    _require(isinstance(rows, list) and bool(rows), "complete writer union is required")
    result = []
    for row in rows:
        _require(isinstance(row, dict), "malformed writer")
        terminal = row.get("terminal_receipt", {})
        state = row.get("terminal_state", terminal.get("terminal_state"))
        _require(
            state == "complete" and row.get("workspace_closeout") == "clean",
            "writer is not complete and clean",
        )
        result.append({**row, "terminal_state": state})
    owners = [row.get("owner") for row in result]
    _require(
        all(isinstance(owner, str) and owner for owner in owners),
        "writer owner missing",
    )
    _require(len(set(owners)) == len(owners), "duplicate writer owner")
    return sorted(result, key=lambda row: row["owner"])


def _empty_directory(path: Path) -> dict[str, Any]:
    path = _canonical_path(path, "identity directory must be canonical")
    info = path.stat()
    _require(
        stat.S_ISDIR(info.st_mode) and not any(path.iterdir()),
        "identity directory must already exist and be empty",
    )
    return {"path": str(path), "device": info.st_dev, "inode": info.st_ino}


def _compact_state(state: Mapping[str, Any]) -> dict[str, Any]:
    inputs = state["tracked_inputs"]
    if not isinstance(inputs, Mapping):
        raise GateEvidenceError("tracked input inventory is unreadable")
    return {
        "head": state["head"],
        "physical_checkout_sha256": _digest(
            worker_terminal_record.canonical_json(
                {"cwd": state["canonical_cwd"], "git_dir": state["worktree_git_dir"]}
            ).encode("utf-8")
        ),
        "tracked_input_count": len(inputs),
        "tracked_inputs_sha256": _digest(
            worker_terminal_record.canonical_json(inputs).encode("utf-8")
        ),
    }


def recorded_environ(values: Mapping[str, str | None]) -> dict[str, str]:
    """Use recorded selectors and retain unrelated values from this process."""
    return {
        **{name: value for name, value in os.environ.items() if name not in values},
        **{name: value for name, value in values.items() if value is not None},
    }


def snapshot(
    root: Path,
    collections: Sequence[Mapping[str, Any]],
    producer: str,
    identity_directory: Path,
    cards: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Capture before a host run; validate its complete collected writer union."""
    _require(bool(producer.strip()), "producer identity is required")

    def joined_writers(head: str) -> list[dict[str, Any]]:
        admitted = round_evidence.admitted_probe(
            root, collections, head, required_cards=cards
        )
        return _writers(admitted["writers"])

    state = _state(root)
    writers = joined_writers(state["head"])
    latest_join = max(_instant(row["joined_at"]) for row in writers)
    now = datetime.now(UTC)
    if now.replace(microsecond=0) <= latest_join <= now:
        time.sleep((1_000_000 - now.microsecond) / 1_000_000)
        refreshed = _state(root)
        if refreshed["head"] != state["head"]:
            writers = joined_writers(refreshed["head"])
        state = refreshed
        now = datetime.now(UTC)
    captured = _now(now)
    _require(
        all(_instant(row["joined_at"]) < _instant(captured) for row in writers),
        "writer must join before gate snapshot",
    )
    return {
        "schema": SNAPSHOT_SCHEMA,
        "captured_at": captured,
        "producer_id": producer,
        "task_class": "gates",
        "producer_authority": "evidence-only",
        "producer_route": "host/round_evidence.py gate-run",
        "execution_owner": producer,
        "state": state,
        "writers": writers,
        "identity_directory": _empty_directory(identity_directory),
    }


def bind(
    root: Path, before: Mapping[str, Any], record_path: Path, log_path: Path
) -> dict[str, Any]:
    """Bind actual producer bytes after its run; no command is executed."""
    _require(before.get("schema") == SNAPSHOT_SCHEMA, "missing pre-run snapshot")
    _require(
        before.get("state") == _state(root), "source changed since pre-run snapshot"
    )
    record_path = _canonical_path(record_path, "evidence path must be canonical")
    log_path = _canonical_path(log_path, "evidence path must be canonical")
    record_bytes, log = _external(root, record_path), _external(root, log_path)
    record = round_evidence._full_gate_record(_json(record_bytes))
    _require(
        bool(record["pythons"]),
        "gate record has an empty pythons identity section; "
        "re-run gate-run so it records the gate's interpreter (--python)",
    )
    now = _now()
    _require(
        _instant(before.get("captured_at"))
        <= _instant(record["started_at"])
        <= _instant(record["ended_at"])
        <= _instant(now),
        "native run is outside snapshot bounds",
    )
    _require(
        record["measured"] == before["state"]["head"],
        "native gate measured another HEAD",
    )
    _require(record["exit"] == 0, f"native gate failed with exit {record['exit']}")
    _check_log(record, log)
    before_bound = dict(before)
    before_bound["state"] = _compact_state(before["state"])
    descriptor = {
        "schema": SCHEMA,
        "before": before_bound,
        "bound_at": now,
        "record": {"path": str(record_path), "sha256": _digest(record_bytes)},
        "log": {"path": str(log_path), "sha256": _digest(log)},
    }
    environment_path = log_path.with_name(log_path.name + ".environment.json")
    if environment_path.exists() or environment_path.is_symlink():
        environment = _external(root, environment_path, JSON_LIMIT)
        _values, refused = round_evidence.recorded_environment(environment_path, record)
        _require(
            not refused, "invalid recorded gate environment: " + "; ".join(refused)
        )
        _require(
            _digest(_external(root, environment_path, JSON_LIMIT))
            == _digest(environment),
            "gate environment changed while binding",
        )
        descriptor["environment"] = {
            "path": str(environment_path),
            "sha256": _digest(environment),
        }
    return descriptor


def _check_log(record: Mapping[str, Any], log: bytes) -> None:
    lines = [
        line.strip()
        for line in log.decode("utf-8", "replace").splitlines()
        if line.strip()
    ]
    last = lines[-1][: round_evidence.FULL_GATE_LAST_LINE].rstrip() if lines else ""
    _require(
        record["log_sha256"] == _digest(log)
        and record["log_bytes"] == len(log)
        and record["last_line"] == last,
        "native full log bytes do not match record",
    )


def _identity(
    root: Path,
    executables: Sequence[str],
    pythons: Sequence[str],
    environment: Sequence[str],
    directory: Mapping[str, Any],
    environ: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Re-probe existing identity without creating a temp directory in read-only shell."""
    empty = Path(directory["path"])
    _require(_empty_directory(empty) == directory, "identity directory changed")
    process_environment = os.environ if environ is None else environ
    identity = round_evidence.full_gate_identity(
        root, executables, [], environment, environ=process_environment
    )
    for name in pythons:
        interpreter = round_evidence._resolve_gate_name(
            root, name, "python", process_environment
        )
        answer = subprocess.run(
            [str(interpreter), "-B", "-c", round_evidence.FULL_GATE_PYTHON_SNIPPET],
            cwd=empty,
            env=process_environment,
            timeout=round_evidence.FULL_GATE_PYTHON_TIMEOUT,
            capture_output=True,
            check=False,
        )
        _require(
            answer.returncode == 0, "independent interpreter identity probe failed"
        )
        data = _json(answer.stdout)
        _require(
            set(data) == {"version", "distributions"}
            and isinstance(data["version"], str)
            and isinstance(data["distributions"], list)
            and all(isinstance(row, str) for row in data["distributions"]),
            "invalid independent interpreter identity",
        )
        rows = sorted({row.lower() for row in data["distributions"]})
        identity["pythons"][name] = {
            "path": round_evidence._recorded_path(root, interpreter),
            "version": data["version"],
            "distributions": len(rows),
            "distributions_sha256": _digest("\n".join(rows).encode()),
        }
    _require(
        _empty_directory(empty) == directory,
        "identity directory changed during reading",
    )
    return identity


def read(
    context: Mapping[str, Any],
    admission: Mapping[str, Any],
    *,
    gate: str,
    command: str,
    executables: Sequence[str],
    pythons: Sequence[str],
    environment: Sequence[str],
) -> dict[str, Any]:
    """Admit only a dispatch-bound, fresh same-HEAD reading; never run its argv."""
    request = context["protected_dispatch"]
    root = Path(request["root"])
    try:
        _, binding = context_packet.protected_payload(request)
    except context_packet.PacketRefused as error:
        raise GateEvidenceError(str(error)) from error
    _require(
        admission.get("schema") == protected_runtime_record.BOUND_SCHEMA,
        "native bound admission is required",
    )
    _require(
        admission.get("dispatch_payload_binding") == binding,
        "gate descriptor is not bound to this native admission",
    )
    errors = protected_runtime_record.validate_record(
        admission, root=root, admitted_head=request["expected_base"]
    )
    _require(not errors, "invalid protected admission: " + "; ".join(errors))
    descriptor = request["envelope"].get(ENVELOPE_KEY)
    _require(
        isinstance(descriptor, dict)
        and descriptor.get("schema") in {SCHEMA, LEGACY_SCHEMA},
        "same-HEAD gate descriptor is not in the dispatch envelope",
    )
    before = descriptor["before"]
    current = _state(root)
    expected_state = (
        current if descriptor["schema"] == LEGACY_SCHEMA else _compact_state(current)
    )
    _require(
        before.get("state") == expected_state
        and current["head"] == request["expected_base"],
        "same-HEAD gate source or physical checkout changed",
    )
    _require(
        before.get("schema") == SNAPSHOT_SCHEMA
        and before.get("task_class") == "gates"
        and before.get("producer_authority") == "evidence-only"
        and before.get("producer_route") == "host/round_evidence.py gate-run",
        "gate producer role is invalid",
    )
    producer = before.get("producer_id")
    _require(
        isinstance(producer, str)
        and bool(producer)
        and before.get("execution_owner") == producer,
        "gate execution owner is invalid",
    )
    receipt = admission["direct_launch_receipt"]
    _require(
        producer not in {receipt["execution_owner"], receipt["verdict_owner"]},
        "gate producer cannot own protected verdict",
    )
    writers = _writers(before.get("writers"))
    _require(
        writers == _writers(admission["admitted_writer_rows"]),
        "gate writer union differs from native admission",
    )
    record_path, log_path = (
        Path(descriptor["record"]["path"]),
        Path(descriptor["log"]["path"]),
    )
    record_path = _canonical_path(record_path, "evidence path must be canonical")
    log_path = _canonical_path(log_path, "evidence path must be canonical")
    record_bytes, log = _external(root, record_path), _external(root, log_path)
    _require(
        _digest(record_bytes) == descriptor["record"]["sha256"]
        and _digest(log) == descriptor["log"]["sha256"],
        "bound evidence bytes changed",
    )
    record = round_evidence._full_gate_record(_json(record_bytes))
    argv = shlex.split(command)
    _require(
        bool(argv) and argv == record["argv"] and gate in record["gates"],
        "independently supplied published command or gate differs",
    )
    _require(
        record["exit"] == 0 and record["measured"] == current["head"],
        "gate is red or measured another HEAD",
    )
    start, end = _instant(record["started_at"]), _instant(record["ended_at"])
    _require(
        _instant(before["captured_at"])
        <= start
        <= end
        <= _instant(descriptor["bound_at"])
        <= _instant(admission["admission_started_at"]),
        "gate native bounds do not precede this admission",
    )
    _require(
        all(_instant(row["joined_at"]) < start for row in writers),
        "writer was live when gate started",
    )
    _check_log(record, log)
    process_environment = None
    environment_digest = None
    environment_path: Path | None = None
    environment_descriptor = descriptor.get("environment")
    if environment_descriptor is not None:
        _require(
            isinstance(environment_descriptor, dict)
            and set(environment_descriptor) == {"path", "sha256"},
            "gate environment descriptor is malformed",
        )
        environment_path = Path(environment_descriptor["path"])
        environment_bytes = _external(root, environment_path, JSON_LIMIT)
        _require(
            _digest(environment_bytes) == environment_descriptor["sha256"],
            "environment evidence bytes changed",
        )
        values, refused = round_evidence.recorded_environment(environment_path, record)
        _require(
            not refused, "invalid recorded gate environment: " + "; ".join(refused)
        )
        _require(
            _digest(_external(root, environment_path, JSON_LIMIT))
            == environment_descriptor["sha256"],
            "environment evidence changed while reading",
        )
        environment_digest = environment_descriptor["sha256"]
        process_environment = recorded_environ(values)
    # The caller names these; `read_commands` offers the digest-bound record's names
    # for it to check. Only code-owned interpreter identity snippets may run, in a
    # file named like Python, not gate argv.
    identity = _identity(
        root,
        list(dict.fromkeys([argv[0], *executables])),
        list(dict.fromkeys(pythons)),
        environment,
        before["identity_directory"],
        environ=process_environment,
    )
    _require(
        all(record[key] == value for key, value in identity.items()),
        "gate executable, runtime or environment identity differs",
    )
    if environment_digest is not None:
        assert environment_path is not None
        _require(
            _digest(_external(root, environment_path, JSON_LIMIT))
            == environment_digest,
            "environment evidence changed during identity reading",
        )
    _require(_state(root) == current, "source changed during evidence reading")
    return {
        "schema": "same-head-gate-reading-v1",
        "mechanical_evidence_only": True,
        "gate": gate,
        "measured": current["head"],
        "execution_owner": producer,
        "verdict_owner": receipt["verdict_owner"],
        "command": argv,
        "native_exit": record["exit"],
        "record_sha256": _digest(record_bytes),
        "log_sha256": _digest(log),
        "log_bytes": len(log),
        "full_log": log.decode("utf-8", "replace"),
        "reusable_verdict": False,
    }


def read_commands(
    root: Path, descriptor: object, context: Path, evidence_directory: Path
) -> list[str]:
    """Provide recorded identity names for the verifier to check and supply."""
    _require(
        isinstance(descriptor, dict)
        and descriptor.get("schema") in {SCHEMA, LEGACY_SCHEMA},
        "same-HEAD gate descriptor is not in the dispatch envelope",
    )
    assert isinstance(descriptor, dict)
    record_file = descriptor["record"]
    record_bytes = _external(root, Path(record_file["path"]))
    _require(
        _digest(record_bytes) == record_file["sha256"],
        "bound evidence bytes changed",
    )
    record = round_evidence._full_gate_record(_json(record_bytes))
    prefix = [
        sys.executable,
        "-B",
        str(Path(__file__).resolve()),
        "read",
        "--context",
        str(context.resolve()),
        "--admission",
        str(evidence_directory / "admission.json"),
    ]
    identity = [
        *(part for name in record["pythons"] for part in ("--python", name)),
        *(part for name in record["executables"] for part in ("--executable", name)),
        *(
            part
            for name in record["environment"]
            if name not in round_evidence.FULL_GATE_ENVIRONMENT
            for part in ("--env", name)
        ),
    ]
    return [
        shlex.join(
            [
                *prefix,
                "--gate",
                gate,
                "--command",
                "<published gate command you read yourself>",
                *identity,
            ]
        )
        for gate in record["gates"]
    ]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="operation", required=True)
    capture = commands.add_parser("snapshot")
    capture.add_argument("--root", type=Path, required=True)
    capture.add_argument("--collection", type=Path, action="append", required=True)
    capture.add_argument("--producer", required=True)
    capture.add_argument("--identity-directory", type=Path, required=True)
    capture.add_argument("--card", action="append")
    seal = commands.add_parser("bind")
    seal.add_argument("--root", type=Path, required=True)
    seal.add_argument("--snapshot", type=Path, required=True)
    seal.add_argument("--record", type=Path, required=True)
    seal.add_argument("--log", type=Path, required=True)
    consume = commands.add_parser("read")
    consume.add_argument("--context", type=Path, required=True)
    consume.add_argument("--admission", type=Path, required=True)
    consume.add_argument(
        "--gate", choices=round_evidence.FULL_GATE_NAMES, required=True
    )
    consume.add_argument("--command", required=True)
    consume.add_argument("--executable", action="append", default=[])
    consume.add_argument("--python", action="append", required=True)
    consume.add_argument("--env", action="append", default=[])
    args = parser.parse_args(argv)
    try:
        if args.operation == "snapshot":
            value = snapshot(
                args.root,
                [_json(_read(path)) for path in args.collection],
                args.producer,
                args.identity_directory,
                args.card,
            )
        elif args.operation == "bind":
            value = bind(args.root, _json(_read(args.snapshot)), args.record, args.log)
        else:
            context, admission = (
                _json(_read(args.context)),
                _json(_read(args.admission)),
            )
            # The actual broker owns this fixed file name and exclusively saves
            # it after native admission. A caller cannot substitute a draft.
            directory = context["protected_dispatch"]["envelope"][
                "protected_execution"
            ]["evidence_directory"]
            admission_path = _canonical_path(
                args.admission, "evidence path must be canonical"
            )
            expected_dir = _canonical_path(
                Path(directory), "evidence path must be canonical"
            )
            _require(
                admission_path == expected_dir / "admission.json",
                "use the actual broker-owned admission file",
            )
            value = read(
                context,
                admission,
                gate=args.gate,
                command=args.command,
                executables=args.executable,
                pythons=args.python,
                environment=args.env,
            )
        print(json.dumps(value, sort_keys=True))
        return 0
    except (
        ValueError,
        OSError,
        KeyError,
        TypeError,
        subprocess.SubprocessError,
    ) as error:
        print(f"SAME_HEAD_GATE_REFUSED: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
