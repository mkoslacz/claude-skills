#!/usr/bin/env python3
"""Run and carry only the two deterministic local Node gate commands.

This is deliberately not a generic command runner.  It owns exactly two
actions in ``design-prototype/tools``:

* ``npm run format:check``
* ``npm run lint``

The candidate route has one evidence-only producer run those actions once in
an external, private batch directory.  Two named serial gate consumers can
then re-read the sealed evidence only while every binding still matches their
current checkout and their same canonical request.  A missing or changed fact executes neither a shortcut nor
a partial carry: the caller receives a ``rerun`` decision for the ordinary
fixed pair.  Semantic verdicts, Node setup/audit/test commands, Python,
report readers, and probes are intentionally outside this tool.

The batch is transient and never lives in the repository.  A 0700 directory
contains one O_EXCL 0600 sentinel before any action begins and one atomically
written 0600 envelope after both actions succeed.  The sentinel is finalized
only after that envelope is durable, so another producer cannot race a second
copy of the pair into the batch.
"""

from __future__ import annotations

import argparse
import base64
from collections.abc import Callable, Mapping, Sequence
import contextlib
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform as platform_module
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from typing import Any, Final


SCHEMA: Final = "node-gate-evidence-v3"
REQUEST_SCHEMA: Final = "node-gate-evidence-request-v3"
STAGED_SEED_SCHEMA: Final = "node-gate-staged-seed-v1"
ACTION_PLAN_SCHEMA: Final = "node-gate-action-plan-v1"
BATCH_PROTOCOL_SCHEMA: Final = "node-gate-external-batch-v1"
CONTROL_ROUTE: Final = "full-node-execution-v2"
CANDIDATE_ROUTE: Final = "candidate-node-reuse-v3"
TOOL_PATH: Final = "tools/node_gate_evidence.py"
SENTINEL_NAME: Final = "sentinel.json"
ENVELOPE_NAME: Final = "envelope.json"
CLAIM_PREFIX: Final = "consumer-"
CLAIM_SUFFIX: Final = ".json"
TEMP_PREFIX: Final = "node-gate-evidence-"
FIXED_ACTIONS: Final[tuple[tuple[str, tuple[str, ...]], ...]] = (
    ("format-check", ("npm", "run", "format:check")),
    ("lint", ("npm", "run", "lint")),
)
ACTION_IDS: Final[tuple[str, ...]] = tuple(
    identifier for identifier, _ in FIXED_ACTIONS
)
_HEAD = re.compile(r"^[0-9a-f]{40}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,127}$")
_ISO_UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

BINDING_KEYS: Final[tuple[str, ...]] = (
    "cycle_id",
    "batch_id",
    "producer_id",
    "run_id",
    "task_class",
    "producer_authority",
    "producer_route",
    "execution_owner",
    "verdict_owner",
    "writer_terminal_evidence",
    "canonical_cwd",
    "worktree_git_dir",
    "head",
    "head_tree",
    "index_tree",
    "staged_seed",
    "staged_paths",
    "tracked_worktree_diff",
    "untracked_paths",
    "report_stage",
    "verified_base",
    "subject_paths",
    "subject_digests",
    "committed_subject_diff",
    "tracked_subject_diff",
    "staged_subject_paths",
    "untracked_subject_paths",
    "subject_comparison_statuses",
    "node_version",
    "npm_version",
    "platform",
    "runtime_identity",
    "tool_versions",
    "environment_selectors",
    "tool_path",
    "tool_sha256",
)


class NodeGateRefused(ValueError):
    """The evidence is incomplete, unsafe, or no longer current."""


class NodeGateBindingChanged(NodeGateRefused):
    """A formerly checked checkout changed before an evidence boundary."""


def canonical_json_bytes(value: object) -> bytes:
    """Return the sole JSON encoding used for envelopes and all digests."""

    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as error:
        raise NodeGateRefused(f"value is not canonical JSON: {error}") from error


def sha256_json(value: object) -> str:
    return hashlib.sha256(canonical_json_bytes(value)).hexdigest()


def _object(
    value: object, label: str, keys: Sequence[str] | None = None
) -> dict[str, object]:
    if not isinstance(value, Mapping):
        raise NodeGateRefused(f"{label} must be a JSON object")
    result: dict[str, object] = {}
    for key, item in value.items():
        if type(key) is not str:
            raise NodeGateRefused(f"{label} has a non-string key")
        result[key] = item
    if keys is not None and set(result) != set(keys):
        missing = sorted(set(keys) - set(result))
        unknown = sorted(set(result) - set(keys))
        parts: list[str] = []
        if missing:
            parts.append(f"missing {', '.join(missing)}")
        if unknown:
            parts.append(f"unknown {', '.join(unknown)}")
        raise NodeGateRefused(f"{label} has an invalid field set ({'; '.join(parts)})")
    return result


def _string(value: object, label: str) -> str:
    if type(value) is not str or not value:
        raise NodeGateRefused(f"{label} must be a non-empty string")
    return value


def _identifier(value: object, label: str) -> str:
    identifier = _string(value, label)
    if not _SAFE_ID.fullmatch(identifier):
        raise NodeGateRefused(f"{label} is not a safe identifier")
    return identifier


def _sha(value: object, label: str, *, git: bool = False) -> str:
    digest = _string(value, label)
    if not (_HEAD if git else _SHA256).fullmatch(digest):
        kind = "Git SHA" if git else "SHA-256"
        raise NodeGateRefused(f"{label} must be a lowercase {kind}")
    return digest


def _boolean(value: object, label: str) -> bool:
    if type(value) is not bool:
        raise NodeGateRefused(f"{label} must be a boolean")
    return value


def _integer(value: object, label: str) -> int:
    if type(value) is not int or value < 0:
        raise NodeGateRefused(f"{label} must be a non-negative integer")
    return value


def _utc(value: object, label: str) -> str:
    rendered = _string(value, label)
    if not _ISO_UTC.fullmatch(rendered):
        raise NodeGateRefused(f"{label} must be a UTC second timestamp")
    try:
        datetime.fromisoformat(rendered.removesuffix("Z") + "+00:00")
    except ValueError as error:
        raise NodeGateRefused(f"{label} is not a UTC timestamp") from error
    return rendered


def _safe_repo_path(value: object, label: str) -> str:
    raw = _string(value, label)
    if (
        "\\" in raw
        or ":" in raw
        or any(ord(character) < 32 or ord(character) == 127 for character in raw)
    ):
        raise NodeGateRefused(f"{label} is not a safe repository path")
    path = PurePosixPath(raw)
    if (
        path.is_absolute()
        or not path.parts
        or any(part in {"", ".", ".."} for part in path.parts)
    ):
        raise NodeGateRefused(f"{label} is not a safe repository path")
    normalized = "/".join(path.parts)
    if raw != normalized or path.parts[0] == ".git":
        raise NodeGateRefused(f"{label} is not a safe repository path")
    return normalized


def _base64(value: object, label: str) -> bytes:
    if type(value) is not str:
        raise NodeGateRefused(f"{label} must be a base64 string")
    encoded = value
    try:
        decoded = base64.b64decode(encoded, validate=True)
    except (ValueError, TypeError) as error:
        raise NodeGateRefused(f"{label} is not strict base64") from error
    if base64.b64encode(decoded).decode("ascii") != encoded:
        raise NodeGateRefused(f"{label} is not canonical base64")
    return decoded


def _utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _load_json_strict(stream: Any) -> object:
    def pairs_hook(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise NodeGateRefused(f"duplicate JSON key {key!r}")
            result[key] = value
        return result

    try:
        return json.load(stream, object_pairs_hook=pairs_hook)
    except NodeGateRefused:
        raise
    except (json.JSONDecodeError, OSError, UnicodeError) as error:
        raise NodeGateRefused(f"stdin is not valid JSON: {error}") from error


def _canonical_json_file(path: Path, label: str) -> tuple[dict[str, object], bytes]:
    try:
        raw = path.read_bytes()
    except OSError as error:
        raise NodeGateRefused(f"{label} is unreadable: {error}") from error
    try:
        parsed = json.loads(raw, object_pairs_hook=_no_duplicate_pairs)
    except (json.JSONDecodeError, UnicodeError, NodeGateRefused) as error:
        raise NodeGateRefused(f"{label} is not valid JSON: {error}") from error
    data = _object(parsed, label)
    if raw != canonical_json_bytes(data) + b"\n":
        raise NodeGateRefused(f"{label} is not canonical JSON")
    return data, raw


def _no_duplicate_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise NodeGateRefused(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _run(argv: Sequence[str], cwd: Path) -> subprocess.CompletedProcess[bytes]:
    """Run one code-owned argv without a shell or caller-controlled action list."""

    return subprocess.run(
        list(argv),
        cwd=cwd,
        capture_output=True,
        check=False,
    )


def _git(root: Path, *arguments: str) -> subprocess.CompletedProcess[bytes]:
    return _run(("git", "-C", str(root), *arguments), root)


def _git_text(root: Path, *arguments: str) -> str:
    completed = _git(root, *arguments)
    if completed.returncode != 0:
        raise NodeGateRefused(
            f"git {' '.join(arguments)} exited {completed.returncode}: "
            f"{completed.stderr.decode('utf-8', 'replace').strip()}"
        )
    return completed.stdout.decode("utf-8", "strict").strip()


def _git_bytes(root: Path, *arguments: str) -> bytes:
    completed = _git(root, *arguments)
    if completed.returncode != 0:
        raise NodeGateRefused(
            f"git {' '.join(arguments)} exited {completed.returncode}: "
            f"{completed.stderr.decode('utf-8', 'replace').strip()}"
        )
    return completed.stdout


def _git_lines(root: Path, *arguments: str) -> tuple[list[str], int]:
    completed = _git(root, *arguments)
    try:
        text = completed.stdout.decode("utf-8", "strict")
    except UnicodeDecodeError as error:
        raise NodeGateRefused(
            f"git {' '.join(arguments)} emitted non-UTF-8 paths"
        ) from error
    return [line for line in text.splitlines() if line], completed.returncode


def _root(value: Path) -> Path:
    try:
        original = value.lstat()
        resolved = value.resolve(strict=True)
    except OSError as error:
        raise NodeGateRefused(f"repository is unavailable: {error}") from error
    if stat.S_ISLNK(original.st_mode) or not resolved.is_dir():
        raise NodeGateRefused("repository must be a real directory")
    top = _git_text(resolved, "rev-parse", "--show-toplevel")
    try:
        top_path = Path(top).resolve(strict=True)
    except OSError as error:
        raise NodeGateRefused(f"Git top-level is unavailable: {error}") from error
    if top_path != resolved:
        raise NodeGateRefused("repository argument must be the Git worktree root")
    return resolved


def _real_directory(path: Path, label: str) -> Path:
    try:
        metadata = path.lstat()
        resolved = path.resolve(strict=True)
    except OSError as error:
        raise NodeGateRefused(f"{label} is unavailable: {error}") from error
    if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
        raise NodeGateRefused(f"{label} must be a real directory")
    return resolved


def _inside(child: Path, parent: Path) -> bool:
    try:
        child.relative_to(parent)
    except ValueError:
        return False
    return True


def _batch_directory(value: Path, root: Path, *, allow_contents: bool) -> Path:
    batch = _real_directory(value, "batch directory")
    if not batch.name.startswith(TEMP_PREFIX):
        raise NodeGateRefused(
            "batch directory does not have the closed temporary prefix"
        )
    if _inside(batch, root):
        raise NodeGateRefused("batch directory must be outside the repository")
    mode = stat.S_IMODE(batch.stat().st_mode)
    if mode != 0o700:
        raise NodeGateRefused("batch directory must have mode 0700")
    if not allow_contents:
        try:
            entries = list(batch.iterdir())
        except OSError as error:
            raise NodeGateRefused(f"batch directory cannot be read: {error}") from error
        if entries:
            raise NodeGateRefused("new batch directory must be empty")
    return batch


def _regular_mode(path: Path, label: str) -> None:
    try:
        metadata = path.lstat()
    except OSError as error:
        raise NodeGateRefused(f"{label} is unavailable: {error}") from error
    if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISREG(metadata.st_mode):
        raise NodeGateRefused(f"{label} must be a regular non-symlink file")
    if stat.S_IMODE(metadata.st_mode) != 0o600:
        raise NodeGateRefused(f"{label} must have mode 0600")


def _atomic_write_new(path: Path, payload: bytes) -> None:
    """Create a private regular file exactly once and fsync it."""

    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, "wb", closefd=False) as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
    finally:
        os.close(descriptor)


def _atomic_replace(path: Path, payload: bytes) -> None:
    temporary = path.with_name(f".{path.name}.{os.getpid()}.{os.urandom(8).hex()}.tmp")
    try:
        _atomic_write_new(temporary, payload)
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        with contextlib.suppress(FileNotFoundError):
            temporary.unlink()


def _command_record(
    identifier: str,
    argv: tuple[str, ...],
    completed: subprocess.CompletedProcess[bytes],
    started: int,
    ended: int,
) -> dict[str, object]:
    stdout = completed.stdout
    stderr = completed.stderr
    return {
        "id": identifier,
        "argv": list(argv),
        "argv_sha256": sha256_json(list(argv)),
        "stdout_b64": base64.b64encode(stdout).decode("ascii"),
        "stdout_sha256": hashlib.sha256(stdout).hexdigest(),
        "stderr_b64": base64.b64encode(stderr).decode("ascii"),
        "stderr_sha256": hashlib.sha256(stderr).hexdigest(),
        "exit_code": completed.returncode,
        "started_monotonic_ns": started,
        "ended_monotonic_ns": ended,
    }


def run_fixed_actions(
    root: Path, *, before_action: Callable[[], None] | None = None
) -> list[dict[str, object]]:
    """Execute the closed pair once, in its only allowed cwd and order."""

    working_directory = root / "design-prototype" / "tools"
    try:
        metadata = working_directory.lstat()
        resolved = working_directory.resolve(strict=True)
    except OSError as error:
        raise NodeGateRefused(
            f"Node working directory is unavailable: {error}"
        ) from error
    if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
        raise NodeGateRefused("Node working directory must be a real directory")
    expected = root / "design-prototype" / "tools"
    if resolved != expected:
        raise NodeGateRefused("Node working directory is not canonical")
    records: list[dict[str, object]] = []
    for identifier, argv in FIXED_ACTIONS:
        if before_action is not None:
            before_action()
        started = time_monotonic_ns()
        completed = _run(argv, resolved)
        ended = time_monotonic_ns()
        record = _command_record(identifier, argv, completed, started, ended)
        records.append(record)
        if completed.returncode != 0:
            raise NodeGateRefused(
                f"fixed action {identifier} exited {completed.returncode}"
            )
    return records


def time_monotonic_ns() -> int:
    """Small seam used by tests without making actions caller-configurable."""

    return time.monotonic_ns()


def _command_record_defects(records: object, label: str) -> list[dict[str, object]]:
    if type(records) is not list or len(records) != len(FIXED_ACTIONS):
        raise NodeGateRefused(f"{label} must contain exactly the fixed action pair")
    validated: list[dict[str, object]] = []
    for index, ((expected_id, expected_argv), raw) in enumerate(
        zip(FIXED_ACTIONS, records, strict=True)
    ):
        record = _object(
            raw,
            f"{label}[{index}]",
            (
                "id",
                "argv",
                "argv_sha256",
                "stdout_b64",
                "stdout_sha256",
                "stderr_b64",
                "stderr_sha256",
                "exit_code",
                "started_monotonic_ns",
                "ended_monotonic_ns",
            ),
        )
        if record["id"] != expected_id or record["argv"] != list(expected_argv):
            raise NodeGateRefused(f"{label}[{index}] does not bind the fixed Node argv")
        if _sha(record["argv_sha256"], f"{label}[{index}].argv_sha256") != sha256_json(
            list(expected_argv)
        ):
            raise NodeGateRefused(
                f"{label}[{index}].argv_sha256 does not match fixed argv"
            )
        stdout = _base64(record["stdout_b64"], f"{label}[{index}].stdout_b64")
        stderr = _base64(record["stderr_b64"], f"{label}[{index}].stderr_b64")
        if (
            _sha(record["stdout_sha256"], f"{label}[{index}].stdout_sha256")
            != hashlib.sha256(stdout).hexdigest()
        ):
            raise NodeGateRefused(
                f"{label}[{index}].stdout_sha256 does not bind stdout"
            )
        if (
            _sha(record["stderr_sha256"], f"{label}[{index}].stderr_sha256")
            != hashlib.sha256(stderr).hexdigest()
        ):
            raise NodeGateRefused(
                f"{label}[{index}].stderr_sha256 does not bind stderr"
            )
        if record["exit_code"] != 0:
            raise NodeGateRefused(f"{label}[{index}].exit_code must be zero")
        started = _integer(
            record["started_monotonic_ns"], f"{label}[{index}].started_monotonic_ns"
        )
        ended = _integer(
            record["ended_monotonic_ns"], f"{label}[{index}].ended_monotonic_ns"
        )
        if ended < started:
            raise NodeGateRefused(f"{label}[{index}] ends before it starts")
        validated.append(record)
    return validated


def _string_map(value: object, label: str) -> dict[str, str]:
    data = _object(value, label)
    if not data:
        raise NodeGateRefused(f"{label} must not be empty")
    result: dict[str, str] = {}
    for key, item in data.items():
        result[_string(key, f"{label} key")] = _string(item, f"{label}[{key!r}]")
    return result


def _safe_paths(value: object, label: str) -> list[str]:
    if type(value) is not list:
        raise NodeGateRefused(f"{label} must be a JSON array")
    paths = [
        _safe_repo_path(item, f"{label}[{index}]") for index, item in enumerate(value)
    ]
    if paths != sorted(set(paths)):
        raise NodeGateRefused(f"{label} must be unique and sorted")
    return paths


def _staged_seed_descriptor(
    value: object,
    label: str,
    *,
    expected_head_tree: str | None = None,
    expected_index_tree: str | None = None,
) -> dict[str, object]:
    """Validate the closed seeded-index descriptor carried by a D2 request.

    The B0 declaration owns the source seed bytes.  This tool instead binds the
    exact already-applied checkout shape before it runs Node: every allowed path,
    its report-HEAD digest, its staged blob digest, its worktree digest, and the
    resulting index tree.  That keeps this runner free of a second seed grammar
    while making an arbitrary dirty index ineligible.
    """

    descriptor = _object(
        value,
        label,
        ("schema", "seed_sha256", "head_tree", "index_tree", "entries"),
    )
    if descriptor["schema"] != STAGED_SEED_SCHEMA:
        raise NodeGateRefused(f"{label}.schema must be {STAGED_SEED_SCHEMA!r}")
    seed_sha = _sha(descriptor["seed_sha256"], f"{label}.seed_sha256")
    head_tree = _sha(descriptor["head_tree"], f"{label}.head_tree", git=True)
    index_tree = _sha(descriptor["index_tree"], f"{label}.index_tree", git=True)
    if index_tree == head_tree:
        raise NodeGateRefused(f"{label}.index_tree must differ from head_tree")
    if expected_head_tree is not None and head_tree != expected_head_tree:
        raise NodeGateRefused(f"{label}.head_tree does not bind the current head tree")
    if expected_index_tree is not None and index_tree != expected_index_tree:
        raise NodeGateRefused(f"{label}.index_tree does not bind the current index")
    entries_value = descriptor["entries"]
    if type(entries_value) is not list or not entries_value:
        raise NodeGateRefused(f"{label}.entries must be a non-empty JSON array")
    entries: list[dict[str, str]] = []
    previous_path: str | None = None
    for index, raw in enumerate(entries_value):
        entry = _object(
            raw,
            f"{label}.entries[{index}]",
            ("path", "expected_base_sha256", "staged_sha256", "worktree_sha256"),
        )
        path = _safe_repo_path(entry["path"], f"{label}.entries[{index}].path")
        if previous_path is not None and path <= previous_path:
            raise NodeGateRefused(f"{label}.entries must be strictly ordered by path")
        previous_path = path
        expected_base = _sha(
            entry["expected_base_sha256"],
            f"{label}.entries[{index}].expected_base_sha256",
        )
        staged = _sha(entry["staged_sha256"], f"{label}.entries[{index}].staged_sha256")
        worktree = _sha(
            entry["worktree_sha256"], f"{label}.entries[{index}].worktree_sha256"
        )
        if expected_base == staged:
            raise NodeGateRefused(
                f"{label}.entries[{index}] does not describe a staged change"
            )
        if worktree != staged:
            raise NodeGateRefused(
                f"{label}.entries[{index}].worktree_sha256 must equal staged_sha256"
            )
        entries.append(
            {
                "path": path,
                "expected_base_sha256": expected_base,
                "staged_sha256": staged,
                "worktree_sha256": worktree,
            }
        )
    return {
        "schema": STAGED_SEED_SCHEMA,
        "seed_sha256": seed_sha,
        "head_tree": head_tree,
        "index_tree": index_tree,
        "entries": entries,
    }


def _verify_staged_seed_checkout(
    root: Path,
    descriptor: Mapping[str, object],
    *,
    expected_head: str | None = None,
) -> None:
    """Require the request's one deterministic seed to be the actual Node input."""

    head = _sha(_git_text(root, "rev-parse", "HEAD"), "HEAD", git=True)
    if expected_head is not None and head != expected_head:
        raise NodeGateRefused(
            "staged seed checkout head changed during request validation"
        )
    head_tree = _sha(_git_text(root, "rev-parse", "HEAD^{tree}"), "HEAD tree", git=True)
    index_tree = _sha(_git_text(root, "write-tree"), "index tree", git=True)
    seed = _staged_seed_descriptor(
        descriptor,
        "staged_seed",
        expected_head_tree=head_tree,
        expected_index_tree=index_tree,
    )
    entries_value = seed["entries"]
    if type(entries_value) is not list:
        raise NodeGateRefused("staged_seed entries are malformed after validation")
    entries = [entry for entry in entries_value if isinstance(entry, Mapping)]
    if len(entries) != len(entries_value):
        raise NodeGateRefused("staged_seed entries are malformed after validation")
    expected_paths = [entry["path"] for entry in entries]
    if any(type(path) is not str for path in expected_paths):
        raise NodeGateRefused("staged_seed paths are malformed after validation")
    staged_lines, staged_status = _git_lines(root, "diff", "--cached", "--name-only")
    tracked_lines, tracked_status = _git_lines(root, "diff", "--name-only")
    untracked_lines, untracked_status = _git_lines(
        root, "ls-files", "--others", "--exclude-standard"
    )
    if staged_status != 0 or tracked_status != 0 or untracked_status != 0:
        raise NodeGateRefused("cannot inspect the staged seed checkout")
    staged_paths = sorted(_safe_repo_path(path, "staged path") for path in staged_lines)
    tracked_paths = sorted(
        _safe_repo_path(path, "tracked worktree path") for path in tracked_lines
    )
    untracked_paths = sorted(
        _safe_repo_path(path, "untracked worktree path") for path in untracked_lines
    )
    if staged_paths != expected_paths:
        raise NodeGateRefused("staged seed paths do not exactly match the request")
    if tracked_paths or untracked_paths:
        raise NodeGateRefused("staged seed checkout has unrelated worktree changes")
    for entry in entries:
        path = entry["path"]
        expected_base = entry["expected_base_sha256"]
        staged_sha = entry["staged_sha256"]
        worktree_sha = entry["worktree_sha256"]
        if not all(
            type(value) is str
            for value in (path, expected_base, staged_sha, worktree_sha)
        ):
            raise NodeGateRefused("staged_seed entry is malformed after validation")
        head_bytes = _git_bytes(root, "show", f"HEAD:{path}")
        index_bytes = _git_bytes(root, "show", f":{path}")
        target = root / path
        try:
            metadata = target.lstat()
            worktree_bytes = target.read_bytes()
        except OSError as error:
            raise NodeGateRefused(
                f"staged seed worktree path {path!r} is unavailable: {error}"
            ) from error
        if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISREG(metadata.st_mode):
            raise NodeGateRefused(
                f"staged seed worktree path {path!r} is not a regular file"
            )
        if hashlib.sha256(head_bytes).hexdigest() != expected_base:
            raise NodeGateRefused(f"staged seed report-HEAD bytes differ for {path!r}")
        if hashlib.sha256(index_bytes).hexdigest() != staged_sha:
            raise NodeGateRefused(f"staged seed index bytes differ for {path!r}")
        if hashlib.sha256(worktree_bytes).hexdigest() != worktree_sha:
            raise NodeGateRefused(f"staged seed worktree bytes differ for {path!r}")


def _writer_evidence(
    value: object, head: str, *, started_at: str | None = None
) -> list[dict[str, object]]:
    if type(value) is not list or not value:
        raise NodeGateRefused("writer_terminal_evidence must be a non-empty JSON array")
    result: list[dict[str, object]] = []
    owners: list[str] = []
    for index, raw in enumerate(value):
        writer = _object(
            raw,
            f"writer_terminal_evidence[{index}]",
            (
                "owner",
                "terminal_state",
                "final_head",
                "joined_at",
                "workspace_closeout",
            ),
        )
        owner = _identifier(writer["owner"], f"writer_terminal_evidence[{index}].owner")
        joined = _utc(
            writer["joined_at"], f"writer_terminal_evidence[{index}].joined_at"
        )
        if (
            writer["terminal_state"] != "complete"
            or writer["final_head"] != head
            or writer["workspace_closeout"] != "clean"
        ):
            raise NodeGateRefused(
                f"writer_terminal_evidence[{index}] is not a clean terminal writer"
            )
        if started_at is not None and joined >= started_at:
            raise NodeGateRefused(
                f"writer_terminal_evidence[{index}] joined after producer start"
            )
        owners.append(owner)
        result.append(
            {
                "owner": owner,
                "terminal_state": "complete",
                "final_head": head,
                "joined_at": joined,
                "workspace_closeout": "clean",
            }
        )
    if owners != sorted(set(owners)):
        raise NodeGateRefused(
            "writer_terminal_evidence owners must be unique and sorted"
        )
    return result


def _consumer_ids(value: object) -> list[str]:
    if type(value) is not list or len(value) != 2:
        raise NodeGateRefused("eligible_consumers must contain exactly two consumers")
    consumers = [
        _identifier(item, f"eligible_consumers[{index}]")
        for index, item in enumerate(value)
    ]
    if consumers != sorted(set(consumers)):
        raise NodeGateRefused("eligible_consumers must be unique and sorted")
    return consumers


def _validate_request(
    value: object, root: Path, head: str, started_at: str
) -> dict[str, object]:
    request = _object(
        value,
        "request",
        (
            "schema",
            "cycle_id",
            "batch_id",
            "producer_id",
            "run_id",
            "task_class",
            "producer_authority",
            "producer_route",
            "execution_owner",
            "verdict_owner",
            "writer_terminal_evidence",
            "verified_base",
            "eligible_consumers",
            "staged_seed",
        ),
    )
    if request["schema"] != REQUEST_SCHEMA:
        raise NodeGateRefused(f"request.schema must be {REQUEST_SCHEMA!r}")
    cycle_id = _identifier(request["cycle_id"], "request.cycle_id")
    batch_id = _identifier(request["batch_id"], "request.batch_id")
    producer_id = _identifier(request["producer_id"], "request.producer_id")
    run_id = _identifier(request["run_id"], "request.run_id")
    execution_owner = _identifier(request["execution_owner"], "request.execution_owner")
    verdict_owner = _identifier(request["verdict_owner"], "request.verdict_owner")
    if (
        request["task_class"] != "gates"
        or request["producer_authority"] != "evidence-only"
        or request["producer_route"] != CANDIDATE_ROUTE
    ):
        raise NodeGateRefused("request does not name the closed candidate gate route")
    if execution_owner != producer_id or verdict_owner == producer_id:
        raise NodeGateRefused("request does not preserve producer/verdict ownership")
    staged_seed = _staged_seed_descriptor(request["staged_seed"], "request.staged_seed")
    _verify_staged_seed_checkout(root, staged_seed, expected_head=head)
    return {
        "cycle_id": cycle_id,
        "batch_id": batch_id,
        "producer_id": producer_id,
        "run_id": run_id,
        "task_class": "gates",
        "producer_authority": "evidence-only",
        "producer_route": CANDIDATE_ROUTE,
        "execution_owner": producer_id,
        "verdict_owner": verdict_owner,
        "writer_terminal_evidence": _writer_evidence(
            request["writer_terminal_evidence"], head, started_at=started_at
        ),
        "verified_base": _sha(
            request["verified_base"], "request.verified_base", git=True
        ),
        "eligible_consumers": _consumer_ids(request["eligible_consumers"]),
        "staged_seed": staged_seed,
    }


def _resolved_executable(name: str) -> str:
    executable = shutil.which(name)
    if executable is None:
        raise NodeGateRefused(f"required executable {name!r} is unavailable")
    try:
        return str(Path(executable).resolve(strict=True))
    except OSError as error:
        raise NodeGateRefused(
            f"required executable {name!r} is unavailable: {error}"
        ) from error


def _version(root: Path, argv: tuple[str, ...], label: str) -> str:
    completed = _run(argv, root)
    if completed.returncode != 0:
        raise NodeGateRefused(f"{label} version probe exited {completed.returncode}")
    value = completed.stdout.decode("utf-8", "strict").strip()
    if not value:
        raise NodeGateRefused(f"{label} version probe emitted no version")
    return value


def _subject_paths(root: Path) -> list[str]:
    completed = _git(
        root,
        "ls-files",
        "-z",
        "--",
        "design-prototype",
        "references/design-prototype-*.md",
    )
    if completed.returncode != 0:
        raise NodeGateRefused("cannot enumerate Node subject paths")
    try:
        raw_paths = [
            item.decode("utf-8", "strict")
            for item in completed.stdout.split(b"\0")
            if item
        ]
    except UnicodeDecodeError as error:
        raise NodeGateRefused("Node subject paths are not UTF-8") from error
    paths = [_safe_repo_path(item, "subject path") for item in raw_paths]
    if not paths or paths != sorted(set(paths)):
        raise NodeGateRefused(
            "Node subject paths must be non-empty, unique, and sorted"
        )
    return paths


def _subject_digests(root: Path, paths: Sequence[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for path in paths:
        target = root / path
        try:
            metadata = target.lstat()
            bytes_value = target.read_bytes()
        except OSError as error:
            raise NodeGateRefused(
                f"Node subject {path!r} is unavailable: {error}"
            ) from error
        if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISREG(metadata.st_mode):
            raise NodeGateRefused(f"Node subject {path!r} is not a regular file")
        result[path] = hashlib.sha256(bytes_value).hexdigest()
    return result


def collect_binding(root: Path, request: Mapping[str, object]) -> dict[str, object]:
    """Recompute every checkout/runtime fact a consumer later compares."""

    verified_base = _sha(request["verified_base"], "request.verified_base", git=True)
    staged_seed = _staged_seed_descriptor(request["staged_seed"], "request.staged_seed")
    _verify_staged_seed_checkout(root, staged_seed)
    _git_text(root, "cat-file", "-e", f"{verified_base}^{{commit}}")
    head = _git_text(root, "rev-parse", "HEAD")
    head_tree = _git_text(root, "rev-parse", "HEAD^{tree}")
    index_tree = _git_text(root, "write-tree")
    git_dir_text = _git_text(root, "rev-parse", "--path-format=absolute", "--git-dir")
    try:
        git_dir = Path(git_dir_text).resolve(strict=True)
    except OSError as error:
        raise NodeGateRefused(f"Git directory is unavailable: {error}") from error
    staged, _ = _git_lines(root, "diff", "--cached", "--name-only")
    tracked, _ = _git_lines(root, "diff", "--name-only")
    untracked, _ = _git_lines(root, "ls-files", "--others", "--exclude-standard")
    paths = _subject_paths(root)
    subject_digests = _subject_digests(root, paths)
    subjects = ("design-prototype", "references/design-prototype-*.md")
    committed_subject_diff, committed_status = _git_lines(
        root, "diff", "--name-only", verified_base, "HEAD", "--", *subjects
    )
    tracked_subject_diff, tracked_status = _git_lines(
        root, "diff", "--name-only", "--", *subjects
    )
    staged_subject_paths, staged_status = _git_lines(
        root, "diff", "--cached", "--name-only", "--", *subjects
    )
    untracked_subject_paths, untracked_status = _git_lines(
        root, "ls-files", "--others", "--exclude-standard", "--", *subjects
    )
    node_version = _version(root, ("node", "--version"), "node")
    npm_version = _version(root, ("npm", "--version"), "npm")
    tool_bytes = Path(__file__).read_bytes()
    return {
        "cycle_id": request["cycle_id"],
        "batch_id": request["batch_id"],
        "producer_id": request["producer_id"],
        "run_id": request["run_id"],
        "task_class": request["task_class"],
        "producer_authority": request["producer_authority"],
        "producer_route": request["producer_route"],
        "execution_owner": request["execution_owner"],
        "verdict_owner": request["verdict_owner"],
        "writer_terminal_evidence": request["writer_terminal_evidence"],
        "canonical_cwd": str(root),
        "worktree_git_dir": str(git_dir),
        "head": _sha(head, "HEAD", git=True),
        "head_tree": _sha(head_tree, "HEAD tree", git=True),
        "index_tree": _sha(index_tree, "index tree", git=True),
        "staged_seed": staged_seed,
        "staged_paths": sorted(_safe_repo_path(path, "staged path") for path in staged),
        "tracked_worktree_diff": sorted(
            _safe_repo_path(path, "tracked path") for path in tracked
        ),
        "untracked_paths": sorted(
            _safe_repo_path(path, "untracked path") for path in untracked
        ),
        "report_stage": "before-report-staging",
        "verified_base": verified_base,
        "subject_paths": paths,
        "subject_digests": subject_digests,
        "committed_subject_diff": sorted(
            _safe_repo_path(path, "committed subject path")
            for path in committed_subject_diff
        ),
        "tracked_subject_diff": sorted(
            _safe_repo_path(path, "tracked subject path")
            for path in tracked_subject_diff
        ),
        "staged_subject_paths": sorted(
            _safe_repo_path(path, "staged subject path")
            for path in staged_subject_paths
        ),
        "untracked_subject_paths": sorted(
            _safe_repo_path(path, "untracked subject path")
            for path in untracked_subject_paths
        ),
        "subject_comparison_statuses": [
            committed_status,
            tracked_status,
            staged_status,
            untracked_status,
        ],
        "node_version": node_version,
        "npm_version": npm_version,
        "platform": platform_module.platform(),
        "runtime_identity": {
            "implementation": platform_module.python_implementation(),
            "version": platform_module.python_version(),
        },
        "tool_versions": {
            "git": _git_text(root, "--version"),
            "node": node_version,
            "npm": npm_version,
        },
        "environment_selectors": {
            "platform": platform_module.platform(),
            "node_executable": _resolved_executable("node"),
            "npm_executable": _resolved_executable("npm"),
            "python_executable": str(Path(sys.executable).resolve()),
        },
        "tool_path": TOOL_PATH,
        "tool_sha256": hashlib.sha256(tool_bytes).hexdigest(),
    }


def _validate_binding_shape(
    value: object,
    *,
    expected_head: str | None = None,
    expected_head_tree: str | None = None,
    expected_index_tree: str | None = None,
) -> dict[str, object]:
    binding = _object(value, "binding", BINDING_KEYS)
    for key in (
        "cycle_id",
        "batch_id",
        "producer_id",
        "run_id",
        "execution_owner",
        "verdict_owner",
    ):
        binding[key] = _identifier(binding[key], f"binding.{key}")
    if (
        binding["task_class"] != "gates"
        or binding["producer_authority"] != "evidence-only"
        or binding["producer_route"] != CANDIDATE_ROUTE
    ):
        raise NodeGateRefused("binding does not name the closed candidate gate route")
    if (
        binding["execution_owner"] != binding["producer_id"]
        or binding["verdict_owner"] == binding["producer_id"]
    ):
        raise NodeGateRefused("binding does not preserve producer/verdict ownership")
    head = _sha(binding["head"], "binding.head", git=True)
    head_tree = _sha(binding["head_tree"], "binding.head_tree", git=True)
    index_tree = _sha(binding["index_tree"], "binding.index_tree", git=True)
    verified_base = _sha(binding["verified_base"], "binding.verified_base", git=True)
    binding["head"] = head
    binding["head_tree"] = head_tree
    binding["index_tree"] = index_tree
    binding["verified_base"] = verified_base
    if expected_head is not None and head != expected_head:
        raise NodeGateRefused("binding.head does not match the expected head")
    if expected_head_tree is not None and head_tree != expected_head_tree:
        raise NodeGateRefused("binding.head_tree does not match the expected head tree")
    if expected_index_tree is not None and index_tree != expected_index_tree:
        raise NodeGateRefused(
            "binding.index_tree does not match the expected index tree"
        )
    binding["staged_seed"] = _staged_seed_descriptor(
        binding["staged_seed"],
        "binding.staged_seed",
        expected_head_tree=head_tree,
        expected_index_tree=index_tree,
    )
    for key in (
        "canonical_cwd",
        "worktree_git_dir",
        "node_version",
        "npm_version",
        "platform",
        "tool_path",
    ):
        binding[key] = _string(binding[key], f"binding.{key}")
    if binding["tool_path"] != TOOL_PATH:
        raise NodeGateRefused("binding.tool_path is not the closed Node evidence tool")
    binding["tool_sha256"] = _sha(binding["tool_sha256"], "binding.tool_sha256")
    binding["writer_terminal_evidence"] = _writer_evidence(
        binding["writer_terminal_evidence"], head
    )
    for key in (
        "staged_paths",
        "tracked_worktree_diff",
        "untracked_paths",
        "committed_subject_diff",
        "tracked_subject_diff",
        "staged_subject_paths",
        "untracked_subject_paths",
    ):
        binding[key] = _safe_paths(binding[key], f"binding.{key}")
    subject_paths = _safe_paths(binding["subject_paths"], "binding.subject_paths")
    binding["subject_paths"] = subject_paths
    if not subject_paths:
        raise NodeGateRefused("binding.subject_paths must not be empty")
    digests = _object(binding["subject_digests"], "binding.subject_digests")
    if set(digests) != set(subject_paths):
        raise NodeGateRefused("binding.subject_digests does not match subject_paths")
    binding["subject_digests"] = {
        path: _sha(digests[path], f"binding.subject_digests[{path!r}]")
        for path in subject_paths
    }
    statuses = binding["subject_comparison_statuses"]
    if type(statuses) is not list or statuses != [0, 0, 0, 0]:
        raise NodeGateRefused(
            "binding.subject_comparison_statuses must be four zero statuses"
        )
    for key in ("runtime_identity", "tool_versions", "environment_selectors"):
        binding[key] = _string_map(binding[key], f"binding.{key}")
    if binding["report_stage"] != "before-report-staging":
        raise NodeGateRefused("binding.report_stage must be before-report-staging")
    staged_seed = binding["staged_seed"]
    if not isinstance(staged_seed, Mapping):
        raise NodeGateRefused("binding.staged_seed is malformed after validation")
    entries = staged_seed.get("entries")
    if type(entries) is not list:
        raise NodeGateRefused("binding.staged_seed.entries are malformed")
    seed_paths: list[str] = []
    for entry in entries:
        if not isinstance(entry, Mapping) or type(entry.get("path")) is not str:
            raise NodeGateRefused("binding.staged_seed.entries are malformed")
        seed_paths.append(entry["path"])
    if binding["index_tree"] == binding["head_tree"]:
        raise NodeGateRefused("binding.index_tree must bind the staged seed")
    if binding["staged_paths"] != seed_paths:
        raise NodeGateRefused("binding.staged_paths must exactly match the staged seed")
    expected_staged_subjects = [path for path in seed_paths if path in subject_paths]
    if binding["staged_subject_paths"] != expected_staged_subjects:
        raise NodeGateRefused(
            "binding.staged_subject_paths must exactly match the staged seed subject set"
        )
    for key in (
        "tracked_worktree_diff",
        "untracked_paths",
        "committed_subject_diff",
        "tracked_subject_diff",
        "untracked_subject_paths",
    ):
        if binding[key]:
            raise NodeGateRefused(f"binding.{key} must be empty")
    return binding


def _envelope_shape(value: object) -> dict[str, object]:
    envelope = _object(
        value,
        "envelope",
        (
            "schema",
            "kind",
            "route",
            "binding",
            "binding_sha256",
            "eligible_consumers",
            "actions",
            "started_at",
            "ended_at",
            "started_monotonic_ns",
            "ended_monotonic_ns",
            "log_path",
        ),
    )
    if (
        envelope["schema"] != SCHEMA
        or envelope["kind"] != "producer-envelope"
        or envelope["route"] != CANDIDATE_ROUTE
    ):
        raise NodeGateRefused("envelope does not name the closed candidate schema")
    binding = _validate_binding_shape(envelope["binding"])
    binding_sha = _sha(envelope["binding_sha256"], "envelope.binding_sha256")
    if binding_sha != sha256_json(binding):
        raise NodeGateRefused("envelope.binding_sha256 does not bind its binding")
    consumers = _consumer_ids(envelope["eligible_consumers"])
    actions = _command_record_defects(envelope["actions"], "envelope.actions")
    started_at = _utc(envelope["started_at"], "envelope.started_at")
    ended_at = _utc(envelope["ended_at"], "envelope.ended_at")
    if ended_at < started_at:
        raise NodeGateRefused("envelope ends before it starts")
    started = _integer(
        envelope["started_monotonic_ns"], "envelope.started_monotonic_ns"
    )
    ended = _integer(envelope["ended_monotonic_ns"], "envelope.ended_monotonic_ns")
    if ended < started:
        raise NodeGateRefused("envelope monotonic interval is invalid")
    log_path = _string(envelope["log_path"], "envelope.log_path")
    return {
        **envelope,
        "binding": binding,
        "binding_sha256": binding_sha,
        "eligible_consumers": consumers,
        "actions": actions,
        "started_at": started_at,
        "ended_at": ended_at,
        "started_monotonic_ns": started,
        "ended_monotonic_ns": ended,
        "log_path": log_path,
    }


def _sentinel_shape(
    value: object, *, complete: bool | None = None
) -> dict[str, object]:
    sentinel = _object(value, "sentinel")
    state = sentinel.get("state")
    expected: tuple[str, ...]
    if state == "running":
        expected = ("schema", "state", "request_sha256", "batch_id", "producer_id")
        sentinel = _object(sentinel, "sentinel", expected)
        _sha(sentinel["request_sha256"], "sentinel.request_sha256")
    elif state == "complete":
        expected = (
            "schema",
            "state",
            "request_sha256",
            "batch_id",
            "producer_id",
            "envelope_sha256",
            "binding_sha256",
        )
        sentinel = _object(sentinel, "sentinel", expected)
        _sha(sentinel["request_sha256"], "sentinel.request_sha256")
        _sha(sentinel["envelope_sha256"], "sentinel.envelope_sha256")
        _sha(sentinel["binding_sha256"], "sentinel.binding_sha256")
    else:
        raise NodeGateRefused("sentinel state is invalid")
    if sentinel["schema"] != SCHEMA:
        raise NodeGateRefused("sentinel schema is invalid")
    _identifier(sentinel["batch_id"], "sentinel.batch_id")
    _identifier(sentinel["producer_id"], "sentinel.producer_id")
    if complete is not None and (state == "complete") is not complete:
        raise NodeGateRefused("sentinel is not in the required state")
    return sentinel


def _claim_path(batch: Path, consumer_id: str) -> Path:
    return batch / f"{CLAIM_PREFIX}{consumer_id}{CLAIM_SUFFIX}"


def _claim_payload(
    *,
    consumer_id: str,
    consumer_index: int,
    binding: Mapping[str, object],
    envelope_sha256: str,
    sentinel_sha256: str,
) -> dict[str, object]:
    return {
        "schema": SCHEMA,
        "kind": "consumer-claim",
        "consumer_id": consumer_id,
        "consumer_index": consumer_index,
        "batch_id": binding["batch_id"],
        "producer_id": binding["producer_id"],
        "envelope_sha256": envelope_sha256,
        "sentinel_sha256": sentinel_sha256,
        "binding_sha256": sha256_json(binding),
    }


def _claim_shape(
    value: object,
    *,
    consumer_id: str,
    consumer_index: int,
    binding: Mapping[str, object],
    envelope_sha256: str,
    sentinel_sha256: str,
) -> dict[str, object]:
    claim = _object(
        value,
        f"consumer claim {consumer_id}",
        (
            "schema",
            "kind",
            "consumer_id",
            "consumer_index",
            "batch_id",
            "producer_id",
            "envelope_sha256",
            "sentinel_sha256",
            "binding_sha256",
        ),
    )
    expected = _claim_payload(
        consumer_id=consumer_id,
        consumer_index=consumer_index,
        binding=binding,
        envelope_sha256=envelope_sha256,
        sentinel_sha256=sentinel_sha256,
    )
    if claim != expected:
        raise NodeGateRefused("consumer claim does not bind the sealed batch")
    return claim


def create_batch(batch_id: str) -> dict[str, object]:
    """Create the one private external batch root; it has no repository relation."""

    _identifier(batch_id, "batch_id")
    path = Path(tempfile.mkdtemp(prefix=TEMP_PREFIX)).resolve(strict=True)
    os.chmod(path, 0o700)
    return {
        "schema": SCHEMA,
        "operation": "batch-create",
        "decision": "created",
        "batch_id": batch_id,
        "batch_dir": str(path),
    }


def _current_binding(root: Path, request: Mapping[str, object]) -> dict[str, object]:
    return _validate_binding_shape(collect_binding(root, request))


def _recheck_binding(
    root: Path, request: Mapping[str, object], expected: Mapping[str, object]
) -> None:
    """Make a just-in-time binding check load-bearing at an evidence boundary."""

    try:
        current = _current_binding(root, request)
    except NodeGateRefused as error:
        raise NodeGateBindingChanged(str(error)) from error
    if current != expected:
        raise NodeGateBindingChanged(
            "current binding differs from the previously checked evidence boundary"
        )


def _discard_owned_pending_batch(
    batch: Path,
    *,
    running_raw: bytes,
    envelope_raw: bytes | None = None,
) -> None:
    """Remove only this producer's exact unsealed files; leave foreign bytes alone."""

    sentinel_path = batch / SENTINEL_NAME
    envelope_path = batch / ENVELOPE_NAME
    expected = {SENTINEL_NAME}
    if envelope_raw is not None:
        expected.add(ENVELOPE_NAME)
    try:
        entries = {entry.name for entry in batch.iterdir()}
        if entries != expected:
            return
        _regular_mode(sentinel_path, "pending sentinel")
        if sentinel_path.read_bytes() != running_raw:
            return
        if envelope_raw is not None:
            _regular_mode(envelope_path, "pending envelope")
            if envelope_path.read_bytes() != envelope_raw:
                return
            envelope_path.unlink()
        sentinel_path.unlink()
        directory = os.open(batch, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    except OSError:
        return


def _discard_owned_claim(path: Path, expected_raw: bytes) -> None:
    """Release a just-created claim only if it remains exactly ours."""

    try:
        _regular_mode(path, "consumer claim")
        if path.read_bytes() != expected_raw:
            return
        path.unlink()
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    except OSError:
        return


def _producer_rerun(
    root: Path,
    batch: Path,
    *,
    running_raw: bytes,
    reason: str,
    envelope_raw: bytes | None = None,
) -> dict[str, object]:
    """Discard unsealed candidate evidence and take the ordinary full pair."""

    _discard_owned_pending_batch(
        batch, running_raw=running_raw, envelope_raw=envelope_raw
    )
    return {
        "schema": SCHEMA,
        "operation": "produce",
        "decision": "rerun",
        "reason": reason,
        "rerun_actions": run_fixed_actions(root),
    }


def produce(
    root_value: Path, batch_value: Path, request_value: object
) -> dict[str, object]:
    root = _root(root_value)
    batch = _batch_directory(batch_value, root, allow_contents=False)
    started_at = _utc_now()
    head = _git_text(root, "rev-parse", "HEAD")
    request = _validate_request(
        request_value, root, _sha(head, "HEAD", git=True), started_at
    )
    binding = _current_binding(root, request)
    writers = binding["writer_terminal_evidence"]
    if type(writers) is not list or not writers or not isinstance(writers[0], Mapping):
        raise NodeGateRefused("writer terminal evidence is malformed after validation")
    final_head = writers[0].get("final_head")
    if binding["head"] != final_head:
        raise NodeGateRefused("writer terminal evidence does not bind the current head")
    request_digest = sha256_json(request_value)
    sentinel_path = batch / SENTINEL_NAME
    running = {
        "schema": SCHEMA,
        "state": "running",
        "request_sha256": request_digest,
        "batch_id": request["batch_id"],
        "producer_id": request["producer_id"],
    }
    running_raw = canonical_json_bytes(running) + b"\n"
    try:
        _atomic_write_new(sentinel_path, running_raw)
    except FileExistsError as error:
        raise NodeGateRefused("batch already has a producer sentinel") from error
    _regular_mode(sentinel_path, "sentinel")
    started = time_monotonic_ns()
    try:
        actions = run_fixed_actions(
            root,
            before_action=lambda: _recheck_binding(root, request, binding),
        )
        _recheck_binding(root, request, binding)
    except NodeGateBindingChanged as error:
        return _producer_rerun(
            root,
            batch,
            running_raw=running_raw,
            reason=str(error),
        )
    except NodeGateRefused:
        raise
    ended = time_monotonic_ns()
    ended_at = _utc_now()
    envelope_path = batch / ENVELOPE_NAME
    envelope = {
        "schema": SCHEMA,
        "kind": "producer-envelope",
        "route": CANDIDATE_ROUTE,
        "binding": binding,
        "binding_sha256": sha256_json(binding),
        "eligible_consumers": request["eligible_consumers"],
        "actions": actions,
        "started_at": started_at,
        "ended_at": ended_at,
        "started_monotonic_ns": started,
        "ended_monotonic_ns": ended,
        "log_path": str(envelope_path),
    }
    _envelope_shape(envelope)
    raw_envelope = canonical_json_bytes(envelope) + b"\n"
    _atomic_write_new(envelope_path, raw_envelope)
    _regular_mode(envelope_path, "envelope")
    envelope_sha = hashlib.sha256(raw_envelope).hexdigest()
    complete = {
        "schema": SCHEMA,
        "state": "complete",
        "request_sha256": request_digest,
        "batch_id": request["batch_id"],
        "producer_id": request["producer_id"],
        "envelope_sha256": envelope_sha,
        "binding_sha256": envelope["binding_sha256"],
    }
    try:
        _recheck_binding(root, request, binding)
    except NodeGateBindingChanged as error:
        return _producer_rerun(
            root,
            batch,
            running_raw=running_raw,
            envelope_raw=raw_envelope,
            reason=str(error),
        )
    _atomic_replace(sentinel_path, canonical_json_bytes(complete) + b"\n")
    _regular_mode(sentinel_path, "sentinel")
    sentinel_raw = sentinel_path.read_bytes()
    return {
        "schema": SCHEMA,
        "operation": "produce",
        "decision": "produced",
        "route": CANDIDATE_ROUTE,
        "batch_dir": str(batch),
        "log_path": str(envelope_path),
        "log_sha256": envelope_sha,
        "sentinel_path": str(sentinel_path),
        "sentinel_sha256": hashlib.sha256(sentinel_raw).hexdigest(),
        "binding_sha256": envelope["binding_sha256"],
        "actions": actions,
    }


def _load_complete_batch(
    root: Path, batch_value: Path
) -> tuple[Path, dict[str, object], bytes, dict[str, object], bytes, tuple[str, ...]]:
    batch = _batch_directory(batch_value, root, allow_contents=True)
    try:
        entries = {entry.name for entry in batch.iterdir()}
    except OSError as error:
        raise NodeGateRefused(f"batch directory cannot be read: {error}") from error
    if not {SENTINEL_NAME, ENVELOPE_NAME}.issubset(entries):
        raise NodeGateRefused("batch directory has a partial file set")
    sentinel_path = batch / SENTINEL_NAME
    envelope_path = batch / ENVELOPE_NAME
    _regular_mode(sentinel_path, "sentinel")
    _regular_mode(envelope_path, "envelope")
    sentinel, sentinel_raw = _canonical_json_file(sentinel_path, "sentinel")
    sentinel = _sentinel_shape(sentinel, complete=True)
    envelope, envelope_raw = _canonical_json_file(envelope_path, "envelope")
    envelope = _envelope_shape(envelope)
    if envelope["log_path"] != str(envelope_path):
        raise NodeGateRefused("envelope log_path does not bind the external envelope")
    if (
        sentinel["envelope_sha256"] != hashlib.sha256(envelope_raw).hexdigest()
        or sentinel["binding_sha256"] != envelope["binding_sha256"]
    ):
        raise NodeGateRefused("sentinel does not bind the complete envelope")
    binding = envelope["binding"]
    if not isinstance(binding, Mapping):
        raise NodeGateRefused("envelope binding is malformed")
    if (
        sentinel["batch_id"] != binding["batch_id"]
        or sentinel["producer_id"] != binding["producer_id"]
    ):
        raise NodeGateRefused("sentinel ownership does not bind the envelope")
    consumers = envelope["eligible_consumers"]
    if not isinstance(consumers, list):
        raise NodeGateRefused("envelope consumers are malformed")
    expected_names = {SENTINEL_NAME, ENVELOPE_NAME} | {
        _claim_path(batch, consumer).name for consumer in consumers
    }
    if not entries.issubset(expected_names):
        raise NodeGateRefused("batch directory has an unexpected file")
    envelope_sha256 = hashlib.sha256(envelope_raw).hexdigest()
    sentinel_sha256 = hashlib.sha256(sentinel_raw).hexdigest()
    claimed: list[str] = []
    for index, consumer in enumerate(consumers):
        marker = _claim_path(batch, consumer)
        if not marker.exists():
            later = [
                _claim_path(batch, following).exists()
                for following in consumers[index + 1 :]
            ]
            if any(later):
                raise NodeGateRefused("consumer claims are not in sealed order")
            break
        _regular_mode(marker, f"consumer claim {consumer}")
        claim, _ = _canonical_json_file(marker, f"consumer claim {consumer}")
        _claim_shape(
            claim,
            consumer_id=consumer,
            consumer_index=index,
            binding=binding,
            envelope_sha256=envelope_sha256,
            sentinel_sha256=sentinel_sha256,
        )
        claimed.append(consumer)
    return batch, envelope, envelope_raw, sentinel, sentinel_raw, tuple(claimed)


def _current_request_from_binding(
    binding: Mapping[str, object], consumers: Sequence[str]
) -> dict[str, object]:
    return {
        "cycle_id": binding["cycle_id"],
        "batch_id": binding["batch_id"],
        "producer_id": binding["producer_id"],
        "run_id": binding["run_id"],
        "task_class": binding["task_class"],
        "producer_authority": binding["producer_authority"],
        "producer_route": binding["producer_route"],
        "execution_owner": binding["execution_owner"],
        "verdict_owner": binding["verdict_owner"],
        "writer_terminal_evidence": binding["writer_terminal_evidence"],
        "verified_base": binding["verified_base"],
        "eligible_consumers": list(consumers),
        "staged_seed": binding["staged_seed"],
    }


def _rerun_result(root: Path, consumer_id: str, reason: str) -> dict[str, object]:
    actions = run_fixed_actions(root)
    return {
        "schema": SCHEMA,
        "operation": "consume",
        "decision": "rerun",
        "consumer_id": consumer_id,
        "reason": reason,
        "rerun_actions": actions,
    }


def consume(
    root_value: Path,
    batch_value: Path,
    consumer_id_value: str,
    request_value: object,
) -> dict[str, object]:
    root = _root(root_value)
    consumer_id = _identifier(consumer_id_value, "consumer_id")
    own_claim_path: Path | None = None
    own_claim_raw: bytes | None = None
    try:
        started_at = _utc_now()
        head = _sha(_git_text(root, "rev-parse", "HEAD"), "HEAD", git=True)
        request = _validate_request(request_value, root, head, started_at)
        batch, envelope, envelope_raw, sentinel, sentinel_raw, claimed = (
            _load_complete_batch(root, batch_value)
        )
        binding = envelope["binding"]
        consumers = envelope["eligible_consumers"]
        if not isinstance(binding, Mapping) or not isinstance(consumers, list):
            raise NodeGateRefused("complete envelope is malformed")
        if sentinel["request_sha256"] != sha256_json(request_value):
            raise NodeGateRefused(
                "consumer request does not bind the producer sentinel"
            )
        if request != _current_request_from_binding(binding, consumers):
            raise NodeGateRefused(
                "consumer request differs from the sealed producer request"
            )
        if consumer_id not in consumers:
            raise NodeGateRefused("consumer is not declared by the sealed batch")
        consumer_index = consumers.index(consumer_id)
        if tuple(consumers[:consumer_index]) != claimed:
            raise NodeGateRefused("consumer is not next in the sealed serial order")
        if consumer_id in claimed:
            raise NodeGateRefused("consumer has already used the sealed batch")
        current = _current_binding(root, request)
        if current != binding:
            raise NodeGateRefused(
                "current binding differs from the sealed producer envelope"
            )
        envelope_sha256 = hashlib.sha256(envelope_raw).hexdigest()
        sentinel_sha256 = hashlib.sha256(sentinel_raw).hexdigest()
        claim = _claim_payload(
            consumer_id=consumer_id,
            consumer_index=consumer_index,
            binding=binding,
            envelope_sha256=envelope_sha256,
            sentinel_sha256=sentinel_sha256,
        )
        claim_path = _claim_path(batch, consumer_id)
        claim_raw = canonical_json_bytes(claim) + b"\n"
        _recheck_binding(root, request, binding)
        try:
            _atomic_write_new(claim_path, claim_raw)
        except FileExistsError as error:
            raise NodeGateRefused("consumer claim already exists") from error
        _regular_mode(claim_path, f"consumer claim {consumer_id}")
        if claim_path.read_bytes() != claim_raw:
            raise NodeGateRefused("consumer claim changed after creation")
        own_claim_path = claim_path
        own_claim_raw = claim_raw
        _recheck_binding(root, request, binding)
    except (NodeGateRefused, OSError) as error:
        if own_claim_path is not None and own_claim_raw is not None:
            _discard_owned_claim(own_claim_path, own_claim_raw)
        return _rerun_result(root, consumer_id, str(error))
    return {
        "schema": SCHEMA,
        "operation": "consume",
        "decision": "reuse",
        "consumer_id": consumer_id,
        "route": CANDIDATE_ROUTE,
        "directly_read": True,
        "log_path": str(batch / ENVELOPE_NAME),
        "log_sha256": envelope_sha256,
        "sentinel_sha256": sentinel_sha256,
        "binding_sha256": envelope["binding_sha256"],
        "claim_path": str(claim_path),
        "claim_sha256": hashlib.sha256(claim_raw).hexdigest(),
        "claim_index": consumer_index,
        "reused_actions": list(ACTION_IDS),
    }


def cleanup(root_value: Path, batch_value: Path) -> dict[str, object]:
    root = _root(root_value)
    batch = _batch_directory(batch_value, root, allow_contents=True)
    try:
        entries = {entry.name for entry in batch.iterdir()}
    except OSError as error:
        raise NodeGateRefused(f"batch directory cannot be read: {error}") from error
    if entries == {SENTINEL_NAME}:
        sentinel_path = batch / SENTINEL_NAME
        _regular_mode(sentinel_path, "cleanup sentinel")
        sentinel, _ = _canonical_json_file(sentinel_path, "cleanup sentinel")
        _sentinel_shape(sentinel, complete=False)
        sentinel_path.unlink()
        batch.rmdir()
        return {
            "schema": SCHEMA,
            "operation": "cleanup",
            "decision": "deleted",
            "batch_dir": str(batch),
        }
    (
        complete_batch,
        envelope,
        _envelope_raw,
        _sentinel,
        _sentinel_raw,
        claimed,
    ) = _load_complete_batch(root, batch)
    consumers = envelope["eligible_consumers"]
    if not isinstance(consumers, list):
        raise NodeGateRefused("cleanup envelope consumers are malformed")
    if claimed not in ((), tuple(consumers)):
        raise NodeGateRefused("cleanup refuses a partially consumed sealed batch")
    expected = [SENTINEL_NAME, ENVELOPE_NAME] + [
        _claim_path(complete_batch, consumer).name for consumer in claimed
    ]
    if entries != set(expected):
        raise NodeGateRefused("cleanup refuses an unexpected batch file set")
    for name in sorted(expected):
        target = complete_batch / name
        _regular_mode(target, f"cleanup {name}")
        target.unlink()
    complete_batch.rmdir()
    return {
        "schema": SCHEMA,
        "operation": "cleanup",
        "decision": "deleted",
        "batch_dir": str(complete_batch),
    }


def _action_projection(
    records: Sequence[Mapping[str, object]],
) -> list[dict[str, object]]:
    return [
        {
            "id": record["id"],
            "argv": record["argv"],
            "argv_sha256": record["argv_sha256"],
            "stdout_b64": record["stdout_b64"],
            "stdout_sha256": record["stdout_sha256"],
            "stderr_b64": record["stderr_b64"],
            "stderr_sha256": record["stderr_sha256"],
            "exit_code": record["exit_code"],
        }
        for record in records
    ]


def action_plan_sha256(route: str, consumers_value: object) -> str:
    """Hash the sole prospective Node action plan, never an observed checkout.

    B0 freezes this value in its implementation report before that report's
    commit exists.  Therefore it intentionally contains only the closed route,
    fixed argv, the two predeclared ordered consumers, and fixed batch protocol.
    Runtime, HEAD, index, writer evidence, output, and all other observed facts
    belong exclusively to the separately checked binding fingerprint.
    """

    consumers = _consumer_ids(consumers_value)
    fixed = [
        {
            "id": identifier,
            "argv": list(argv),
            "argv_sha256": sha256_json(list(argv)),
        }
        for identifier, argv in FIXED_ACTIONS
    ]
    if route == CONTROL_ROUTE:
        batch_protocol: object = {"kind": "none"}
    elif route == CANDIDATE_ROUTE:
        batch_protocol = {
            "schema": BATCH_PROTOCOL_SCHEMA,
            "kind": "external",
            "directory_mode": "0700",
            "sentinel": {
                "mode": "0600",
                "creation": "O_EXCL",
                "complete_after_envelope": True,
            },
            "envelope_mode": "0600",
            "claim_mode": "0600",
            "consumer_claims": "ordered-once",
        }
    else:
        raise NodeGateRefused("Node route is not closed")
    return sha256_json(
        {
            "schema": ACTION_PLAN_SCHEMA,
            "route": route,
            "fixed_actions": fixed,
            "eligible_consumers": consumers,
            "batch_protocol": batch_protocol,
        }
    )


def _declared_staged_seed(
    seed_sha256: object,
    seed_entries: object,
    *,
    head_tree: str,
    index_tree: str,
) -> dict[str, object]:
    """Project the B0-owned seed manifest to the Node receipt descriptor."""

    seed_sha = _sha(seed_sha256, "declared seed_sha256")
    if type(seed_entries) is not list or not seed_entries:
        raise NodeGateRefused("declared staged seed entries are malformed")
    entries: list[dict[str, str]] = []
    previous_path: str | None = None
    for index, raw in enumerate(seed_entries):
        if not isinstance(raw, Mapping):
            raise NodeGateRefused("declared staged seed entry is malformed")
        path = _safe_repo_path(raw.get("path"), f"declared seed entry {index}.path")
        if previous_path is not None and path <= previous_path:
            raise NodeGateRefused("declared staged seed entries are not ordered")
        previous_path = path
        expected_base = _sha(
            raw.get("expected_base_sha256"),
            f"declared seed entry {index}.expected_base_sha256",
        )
        staged = _sha(
            raw.get("staged_sha256"), f"declared seed entry {index}.staged_sha256"
        )
        entries.append(
            {
                "path": path,
                "expected_base_sha256": expected_base,
                "staged_sha256": staged,
                "worktree_sha256": staged,
            }
        )
    return {
        "schema": STAGED_SEED_SCHEMA,
        "seed_sha256": seed_sha,
        "head_tree": head_tree,
        "index_tree": index_tree,
        "entries": entries,
    }


def extract_shadow_evidence(
    value: object,
    *,
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: object,
    seed_entries: object,
) -> dict[str, object]:
    """Validate the D2 raw Node receipt and derive its unforgeable action count.

    This is imported by ``optimization_shadow.py``.  It deliberately validates
    no live filesystem here; the fresh protected verifier does that.  It does
    make a caller-supplied ``node_actions`` value impossible by deriving 4
    control actions or 2 candidate actions from exact records.
    """

    payload = _object(
        value,
        "node raw",
        ("schema", "route", "binding", "consumers", "actions", "external_batch"),
    )
    if payload["schema"] != SCHEMA or payload["route"] != route:
        raise NodeGateRefused("node raw schema or route is invalid")
    binding = _validate_binding_shape(
        payload["binding"],
        expected_head=head,
        expected_head_tree=head_tree,
        expected_index_tree=index_tree,
    )
    expected_seed = _declared_staged_seed(
        seed_sha256,
        seed_entries,
        head_tree=head_tree,
        index_tree=index_tree,
    )
    if binding["staged_seed"] != expected_seed:
        raise NodeGateRefused(
            "node raw staged seed does not bind the declared B0 seed and index"
        )
    consumers = _consumer_ids(payload["consumers"])
    actions = _object(payload["actions"], "node raw.actions", ("producer", "consumers"))
    raw_consumers = actions["consumers"]
    if type(raw_consumers) is not list or len(raw_consumers) != 2:
        raise NodeGateRefused(
            "node raw.actions.consumers must contain exactly two records"
        )
    binding_sha = sha256_json(binding)
    if route == CONTROL_ROUTE:
        producer = _object(actions["producer"], "node raw.actions.producer", ("kind",))
        if producer["kind"] != "none":
            raise NodeGateRefused("control must not use a shared producer")
        external = _object(
            payload["external_batch"], "node raw.external_batch", ("kind",)
        )
        if external["kind"] != "none":
            raise NodeGateRefused("control must not use an external reuse batch")
        projections: list[list[dict[str, object]]] = []
        for index, (expected_id, raw) in enumerate(
            zip(consumers, raw_consumers, strict=True)
        ):
            consumer = _object(
                raw, f"node raw.actions.consumers[{index}]", ("id", "kind", "records")
            )
            if consumer["id"] != expected_id or consumer["kind"] != "executed":
                raise NodeGateRefused(
                    "control consumer does not bind its ordered execution"
                )
            records = _command_record_defects(
                consumer["records"], f"node raw.actions.consumers[{index}].records"
            )
            projections.append(_action_projection(records))
        if projections[0] != projections[1]:
            raise NodeGateRefused("control consumer outputs are not identical")
        return {
            "node_actions": 4,
            "binding_sha256": binding_sha,
            "output_sha256": sha256_json(projections[0]),
            "argv_sha256": action_plan_sha256(route, consumers),
        }
    if route != CANDIDATE_ROUTE:
        raise NodeGateRefused("node raw route is not closed")
    producer = _object(
        actions["producer"], "node raw.actions.producer", ("kind", "records")
    )
    if producer["kind"] != "executed":
        raise NodeGateRefused(
            "candidate must execute the fixed pair once in its producer"
        )
    producer_records = _command_record_defects(
        producer["records"], "node raw.actions.producer.records"
    )
    external = _object(
        payload["external_batch"],
        "node raw.external_batch",
        (
            "kind",
            "envelope_sha256",
            "sentinel_sha256",
            "directory_mode",
            "file_mode",
            "claim_before_actions",
            "outside_repository",
            "complete",
        ),
    )
    if (
        external["kind"] != "external"
        or external["directory_mode"] != "0700"
        or external["file_mode"] != "0600"
    ):
        raise NodeGateRefused("candidate external batch modes are invalid")
    for field in ("claim_before_actions", "outside_repository", "complete"):
        if _boolean(external[field], f"node raw.external_batch.{field}") is not True:
            raise NodeGateRefused(f"candidate external batch {field} must be true")
    envelope_sha = _sha(
        external["envelope_sha256"], "node raw.external_batch.envelope_sha256"
    )
    sentinel_sha = _sha(
        external["sentinel_sha256"], "node raw.external_batch.sentinel_sha256"
    )
    claims: list[str] = []
    for index, (expected_id, raw) in enumerate(
        zip(consumers, raw_consumers, strict=True)
    ):
        consumer = _object(
            raw,
            f"node raw.actions.consumers[{index}]",
            (
                "id",
                "kind",
                "directly_read",
                "envelope_sha256",
                "sentinel_sha256",
                "binding_sha256",
                "claim_sha256",
                "claim_index",
            ),
        )
        if (
            consumer["id"] != expected_id
            or consumer["kind"] != "reused"
            or _boolean(
                consumer["directly_read"],
                f"node raw.actions.consumers[{index}].directly_read",
            )
            is not True
        ):
            raise NodeGateRefused(
                "candidate consumer does not bind a direct reuse read"
            )
        if (
            _sha(
                consumer["envelope_sha256"],
                f"node raw.actions.consumers[{index}].envelope_sha256",
            )
            != envelope_sha
            or _sha(
                consumer["sentinel_sha256"],
                f"node raw.actions.consumers[{index}].sentinel_sha256",
            )
            != sentinel_sha
            or _sha(
                consumer["binding_sha256"],
                f"node raw.actions.consumers[{index}].binding_sha256",
            )
            != binding_sha
        ):
            raise NodeGateRefused("candidate consumer does not bind the sealed batch")
        if consumer["claim_index"] != index:
            raise NodeGateRefused("candidate consumer claim is not in sealed order")
        claims.append(
            _sha(
                consumer["claim_sha256"],
                f"node raw.actions.consumers[{index}].claim_sha256",
            )
        )
    if len(set(claims)) != len(claims):
        raise NodeGateRefused("candidate consumers do not bind distinct claims")
    return {
        "node_actions": 2,
        "binding_sha256": binding_sha,
        "output_sha256": sha256_json(_action_projection(producer_records)),
        "argv_sha256": action_plan_sha256(route, consumers),
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="operation", required=True)
    created = commands.add_parser("batch-create")
    created.add_argument("--batch-id", required=True)
    produced = commands.add_parser("produce")
    produced.add_argument("--root", type=Path, required=True)
    produced.add_argument("--batch-dir", type=Path, required=True)
    consumed = commands.add_parser("consume")
    consumed.add_argument("--root", type=Path, required=True)
    consumed.add_argument("--batch-dir", type=Path, required=True)
    consumed.add_argument("--consumer-id", required=True)
    cleaned = commands.add_parser("cleanup")
    cleaned.add_argument("--root", type=Path, required=True)
    cleaned.add_argument("--batch-dir", type=Path, required=True)
    return parser


def _emit(value: Mapping[str, object]) -> None:
    sys.stdout.buffer.write(canonical_json_bytes(value))
    sys.stdout.buffer.write(b"\n")


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    try:
        if arguments.operation == "batch-create":
            result = create_batch(arguments.batch_id)
        elif arguments.operation == "produce":
            result = produce(
                arguments.root, arguments.batch_dir, _load_json_strict(sys.stdin)
            )
        elif arguments.operation == "consume":
            result = consume(
                arguments.root,
                arguments.batch_dir,
                arguments.consumer_id,
                _load_json_strict(sys.stdin),
            )
        elif arguments.operation == "cleanup":
            result = cleanup(arguments.root, arguments.batch_dir)
        else:  # pragma: no cover - argparse owns the finite operation set.
            raise NodeGateRefused("unknown operation")
    except NodeGateRefused as error:
        _emit(
            {
                "schema": SCHEMA,
                "operation": arguments.operation,
                "decision": "refused",
                "reason": str(error),
            }
        )
        return 2
    _emit(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
