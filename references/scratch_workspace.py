#!/usr/bin/env python3
"""Git-native, disposable worktrees for mutation probes.

This module deliberately has one authority for a probe checkout: Git's linked-worktree
registry plus a compact typed ``worktree --lock --reason`` lease.  It never creates a
second registry, marker, ref, daemon, or destructive temp-directory sweeper.  A caller
owns at most one lazily-created detached worktree and reuses it for serial operations.

The public entry points are :class:`ScratchWorkspace`, :func:`recover_stale_workspaces`,
and :func:`audit_workspace`.  ``audit`` is also available as a small read-only CLI:

    python3 references/scratch_workspace.py audit --repo . --assert-clean --json

The worktree lifecycle uses only standard-library modules and Git.  Its optional generic child
runner requires the host's native filesystem-write boundary and refuses before allocation when that
boundary is unavailable or already active; it never silently falls back to unconfined child
execution or a broader inherited writable root.
"""

from __future__ import annotations

import argparse
import contextlib
import ctypes
import dataclasses
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePath
import re
import secrets
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
from collections.abc import Iterator, Mapping, Sequence
from typing import Any


LEASE_KIND = "codex-managed-probe-worktree"
LEASE_SCHEMA_VERSION = 1
AUDIT_SCHEMA_VERSION = 1
MANAGED_ROOT_NAME = "codex-managed-probe-worktrees-v1"
_SHA = re.compile(r"^[0-9a-f]{40}$")
_OWNER = re.compile(r"^(?:worker|integrator|verifier):[A-Za-z0-9][A-Za-z0-9_.:@/-]*$")
_READ_ONLY_GIT_COMMANDS = frozenset(
    {
        "blame",
        "cat-file",
        "check-attr",
        "check-ignore",
        "count-objects",
        "describe",
        "diff",
        "diff-files",
        "diff-index",
        "diff-tree",
        "for-each-ref",
        "fsck",
        "grep",
        "log",
        "ls-files",
        "ls-remote",
        "ls-tree",
        "name-rev",
        "rev-list",
        "rev-parse",
        "show",
        "show-ref",
        "status",
        "symbolic-ref",
        "verify-commit",
        "verify-tag",
        "version",
        "whatchanged",
    }
)
_SHELLS = frozenset({"bash", "cmd", "dash", "fish", "ksh", "pwsh", "sh", "zsh"})
_GIT_ADMINISTRATION_WORDS = frozenset(
    {
        "add",
        "am",
        "apply",
        "bisect",
        "branch",
        "bundle",
        "checkout",
        "cherry-pick",
        "clean",
        "clone",
        "commit",
        "config",
        "fetch",
        "gc",
        "hook",
        "init",
        "maintenance",
        "merge",
        "notes",
        "pack-objects",
        "prune",
        "rebase",
        "reflog",
        "remote",
        "repack",
        "reset",
        "restore",
        "rm",
        "stash",
        "switch",
        "tag",
        "update-index",
        "update-ref",
        "worktree",
        "write-tree",
    }
)
_GIT_ADMINISTRATION_INTENT = re.compile(
    r"(?ix)\bgit(?:\.exe)?\b(?:[^A-Za-z0-9_.-]+(?:-C\s+\S+\s+)?)?"
    + r"(?:"
    + "|".join(re.escape(word) for word in sorted(_GIT_ADMINISTRATION_WORDS))
    + r")\b"
)
_REGISTRY_THREAD_GUARD = threading.Lock()
_REGISTRY_THREAD_LOCKS: dict[str, Any] = {}
_CHILD_SANDBOX_EXECUTABLE = Path("/usr/bin/sandbox-exec")
_XCODE_SELECT_EXECUTABLE = Path("/usr/bin/xcode-select")
_CHILD_SANDBOX_PROFILE = "\n".join(
    (
        "(version 1)",
        "(allow default)",
        "(deny file-link)",
        "(deny file-clone)",
        "(deny file-write*)",
        '(allow file-write* (literal "/dev/null"))',
        '(allow file-write* (subpath (param "WRITABLE_ROOT")))',
        '(deny file-write* (literal (param "WORKTREE_GIT")))',
    )
)


class ScratchWorkspaceError(RuntimeError):
    """The requested probe operation cannot safely use a managed worktree."""


class ScratchWorkspaceSafetyError(ScratchWorkspaceError):
    """An ownership, containment, or Git-administration boundary was violated."""


@dataclasses.dataclass(frozen=True)
class RepositoryIdentity:
    """Canonical Git locations and a stable identity for one repository."""

    source_root: Path
    common_dir: Path
    digest: str

    @property
    def value(self) -> str:
        return f"sha256:{self.digest}"


@dataclasses.dataclass(frozen=True)
class Lease:
    """The single-line typed data recorded in Git's linked-worktree lock reason."""

    repository: str
    owner: str
    pid: int
    process_start: str
    nonce: str
    base_sha: str

    def to_reason(self) -> str:
        """Return compact, newline-free JSON suitable for ``--reason``."""
        payload = {
            "base": self.base_sha,
            "kind": LEASE_KIND,
            "nonce": self.nonce,
            "owner": self.owner,
            "pid": self.pid,
            "process_start": self.process_start,
            "repo": self.repository,
            "v": LEASE_SCHEMA_VERSION,
        }
        return json.dumps(payload, separators=(",", ":"), sort_keys=True)

    @classmethod
    def from_reason(cls, reason: str) -> Lease | None:
        """Parse only this schema; malformed or future data remains foreign."""
        if "\n" in reason or "\r" in reason:
            return None
        try:
            value = json.loads(reason)
        except (TypeError, json.JSONDecodeError):
            return None
        if not isinstance(value, dict) or set(value) != {
            "base",
            "kind",
            "nonce",
            "owner",
            "pid",
            "process_start",
            "repo",
            "v",
        }:
            return None
        if value.get("kind") != LEASE_KIND or value.get("v") != LEASE_SCHEMA_VERSION:
            return None
        base = value.get("base")
        owner = value.get("owner")
        nonce = value.get("nonce")
        repository = value.get("repo")
        process_start = value.get("process_start")
        pid = value.get("pid")
        if (
            not isinstance(base, str)
            or not _SHA.fullmatch(base)
            or not isinstance(owner, str)
            or not _OWNER.fullmatch(owner)
            or len(owner) > 128
            or not isinstance(nonce, str)
            or not re.fullmatch(r"[0-9a-f]{16,64}", nonce)
            or not isinstance(repository, str)
            or not re.fullmatch(r"sha256:[0-9a-f]{64}", repository)
            or not isinstance(process_start, str)
            or not process_start
            or not isinstance(pid, int)
            or pid <= 0
        ):
            return None
        return cls(
            repository=repository,
            owner=owner,
            pid=pid,
            process_start=process_start,
            nonce=nonce,
            base_sha=base,
        )


@dataclasses.dataclass(frozen=True)
class WorktreeRecord:
    """One record from ``git worktree list --porcelain -z``."""

    path: Path
    head: str | None
    locked_reason: str | None
    fields: Mapping[str, str]


@dataclasses.dataclass(frozen=True)
class RecoveryReport:
    """The exact records recovery reclaimed or deliberately left alone."""

    reclaimed: tuple[Path, ...]
    preserved: tuple[Path, ...]


@dataclasses.dataclass(frozen=True)
class AuditRow:
    """A registered or on-disk item observed under this repository's exact prefix."""

    path: str
    owner: str | None
    base_sha: str | None
    lease_state: str
    registered: bool
    valid_lease: bool
    exists: bool
    logical_bytes: int | None
    allocated_bytes: int | None
    issues: tuple[str, ...]

    def as_dict(self) -> dict[str, Any]:
        return dataclasses.asdict(self)


@dataclasses.dataclass(frozen=True)
class AuditReport:
    """Derived, read-only evidence about managed worktree topology and residue."""

    repository: str
    source_common_dir: str
    managed_root: str
    timestamp: str
    rows: tuple[AuditRow, ...]
    managed_registered_count: int
    managed_path_count: int
    logical_bytes: int
    allocated_bytes: int | None
    allocated_byte_method: str
    filesystem_caveat: str
    unique_common_directory_count: int
    common_directories: tuple[str, ...]
    private_object_stores: tuple[str, ...]
    duplicate_owners: tuple[str, ...]
    registry_path_divergence: tuple[str, ...]
    violations: tuple[str, ...]

    def is_ok(self, *, assert_clean: bool = False) -> bool:
        if self.violations:
            return False
        if not assert_clean:
            return True
        return (
            self.managed_registered_count == 0
            and self.managed_path_count == 0
            and self.logical_bytes == 0
            and (self.allocated_bytes in (0, None))
            and not self.private_object_stores
            and not self.registry_path_divergence
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "schema_version": AUDIT_SCHEMA_VERSION,
            "repository": self.repository,
            "source_common_dir": self.source_common_dir,
            "managed_root": self.managed_root,
            "timestamp": self.timestamp,
            "rows": [row.as_dict() for row in self.rows],
            "managed_registered_count": self.managed_registered_count,
            "managed_path_count": self.managed_path_count,
            "logical_bytes": self.logical_bytes,
            "allocated_bytes": self.allocated_bytes,
            "allocated_byte_method": self.allocated_byte_method,
            "filesystem_caveat": self.filesystem_caveat,
            "unique_common_directory_count": self.unique_common_directory_count,
            "common_directories": list(self.common_directories),
            "private_object_stores": list(self.private_object_stores),
            "duplicate_owners": list(self.duplicate_owners),
            "registry_path_divergence": list(self.registry_path_divergence),
            "violations": list(self.violations),
        }


def _run_git(
    source_root: Path, args: Sequence[str], *, text: bool = True, check: bool = True
) -> subprocess.CompletedProcess[str] | subprocess.CompletedProcess[bytes]:
    """Run Git with argv only, retaining stderr for a useful safety error."""
    command = ["git", "-C", os.fspath(source_root), *args]
    completed = subprocess.run(
        command,
        check=False,
        capture_output=True,
        text=text,
        encoding="utf-8" if text else None,
        errors="replace" if text else None,
    )
    if check and completed.returncode:
        stderr = (
            completed.stderr.decode("utf-8", "replace")
            if not text
            else completed.stderr
        )
        raise ScratchWorkspaceError(
            f"Git command failed ({completed.returncode}): {' '.join(command[:1] + list(args))}\n"
            f"{stderr.strip()}"
        )
    return completed


def resolve_repository(repository: str | os.PathLike[str]) -> RepositoryIdentity:
    """Resolve one canonical source checkout and its shared Git common directory."""
    candidate = Path(repository).expanduser()
    source_text = _run_git(candidate, ["rev-parse", "--show-toplevel"]).stdout
    common_text = _run_git(
        candidate, ["rev-parse", "--path-format=absolute", "--git-common-dir"]
    ).stdout
    assert isinstance(source_text, str)
    assert isinstance(common_text, str)
    source_root = Path(source_text.strip()).resolve(strict=True)
    common_dir = Path(common_text.strip()).resolve(strict=True)
    digest = hashlib.sha256(os.fsencode(common_dir)).hexdigest()
    return RepositoryIdentity(
        source_root=source_root, common_dir=common_dir, digest=digest
    )


def resolve_full_sha(identity: RepositoryIdentity, ref: str) -> str:
    """Verify an already-resolved full commit SHA before allocation can begin."""
    if not isinstance(ref, str) or not _SHA.fullmatch(ref.lower()):
        raise ScratchWorkspaceSafetyError(
            "ref must already be an exact 40-character commit SHA, not a branch or abbreviation"
        )
    value = _run_git(
        identity.source_root, ["rev-parse", "--verify", f"{ref}^{{commit}}"]
    ).stdout
    assert isinstance(value, str)
    sha = value.strip().lower()
    if not _SHA.fullmatch(sha):
        raise ScratchWorkspaceSafetyError(
            f"Git did not resolve {ref!r} to a full 40-character commit SHA: {sha!r}"
        )
    if sha != ref.lower():
        raise ScratchWorkspaceSafetyError(
            "ref must name the commit object itself; annotated tags and peeled objects are not "
            "already-resolved commit SHAs"
        )
    return sha


def managed_root_for(
    identity: RepositoryIdentity, temporary_root: str | os.PathLike[str] | None = None
) -> Path:
    """Return, without creating it, this repository's exact versioned temp prefix."""
    base = (
        Path(temporary_root)
        if temporary_root is not None
        else Path(tempfile.gettempdir())
    )
    base = base.expanduser().resolve(strict=False)
    return base / MANAGED_ROOT_NAME / identity.digest


def _safe_owner(owner: str) -> str:
    if (
        not _OWNER.fullmatch(owner)
        or len(owner) > 128
        or any(part in {"", ".", ".."} for part in owner.split("/"))
    ):
        raise ScratchWorkspaceSafetyError(
            "owner must be worker:<identity>, integrator:<identity>, or verifier:<identity>"
        )
    return owner


def _owner_path_name(owner: str) -> str:
    """Return a deterministic, collision-resistant path name for one live owner."""
    role, _separator, _identity = owner.partition(":")
    digest = hashlib.sha256(os.fsencode(owner)).hexdigest()
    return f"{role}-{digest[:32]}"


@contextlib.contextmanager
def _registry_transaction(identity: RepositoryIdentity) -> Iterator[None]:
    """Serialize this helper's registry mutations without creating lifecycle state.

    The kernel-held advisory lock is attached to the existing Git common directory, not a
    marker or lockfile.  It disappears with the file descriptor (including after a crash),
    while Git's worktree registry and typed lock reason remain the only durable authority.
    The process-local RLock also closes the gap between independent descriptors in threads.
    """
    with _REGISTRY_THREAD_GUARD:
        thread_lock = _REGISTRY_THREAD_LOCKS.setdefault(
            identity.value, threading.RLock()
        )
    with thread_lock:
        try:
            import fcntl
        except ImportError as error:
            raise ScratchWorkspaceSafetyError(
                "this platform cannot provide the required Git-registry transaction lock"
            ) from error
        flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
        try:
            descriptor = os.open(identity.common_dir, flags)
        except OSError as error:
            raise ScratchWorkspaceSafetyError(
                f"cannot open Git common directory for a registry transaction: {error}"
            ) from error
        try:
            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX)
            except OSError as error:
                raise ScratchWorkspaceSafetyError(
                    f"cannot lock Git common directory for a registry transaction: {error}"
                ) from error
            try:
                yield
            finally:
                with contextlib.suppress(OSError):
                    fcntl.flock(descriptor, fcntl.LOCK_UN)
        finally:
            os.close(descriptor)


def _darwin_process_start_identity(pid: int) -> str | None:
    """Read the Darwin process start time without the setuid ``ps`` binary.

    ``sandbox-exec`` correctly refuses the setuid system ``ps`` executable inside a generic child.
    The system ``libproc`` PID record exposes the same start-time discriminator through a
    standard-library ``ctypes`` call and remains readable under the child filesystem boundary.
    Its private API status makes the exact result and field checks below part of the fail-closed
    boundary.
    """

    class ProcessBSDInfo(ctypes.Structure):
        _fields_ = [
            ("pbi_flags", ctypes.c_uint32),
            ("pbi_status", ctypes.c_uint32),
            ("pbi_xstatus", ctypes.c_uint32),
            ("pbi_pid", ctypes.c_uint32),
            ("pbi_ppid", ctypes.c_uint32),
            ("pbi_uid", ctypes.c_uint32),
            ("pbi_gid", ctypes.c_uint32),
            ("pbi_ruid", ctypes.c_uint32),
            ("pbi_rgid", ctypes.c_uint32),
            ("pbi_svuid", ctypes.c_uint32),
            ("pbi_svgid", ctypes.c_uint32),
            ("rfu_1", ctypes.c_uint32),
            ("pbi_comm", ctypes.c_char * 16),
            ("pbi_name", ctypes.c_char * 32),
            ("pbi_nfiles", ctypes.c_uint32),
            ("pbi_pgid", ctypes.c_uint32),
            ("pbi_pjobc", ctypes.c_uint32),
            ("e_tdev", ctypes.c_uint32),
            ("e_tpgid", ctypes.c_uint32),
            ("pbi_nice", ctypes.c_int32),
            ("pbi_start_tvsec", ctypes.c_uint64),
            ("pbi_start_tvusec", ctypes.c_uint64),
        ]

    try:
        libproc = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
        proc_pidinfo = libproc.proc_pidinfo
        proc_pidinfo.argtypes = [
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_uint64,
            ctypes.c_void_p,
            ctypes.c_int,
        ]
        proc_pidinfo.restype = ctypes.c_int
        info = ProcessBSDInfo()
        size = ctypes.sizeof(info)
        result = proc_pidinfo(pid, 3, 0, ctypes.byref(info), size)
    except (AttributeError, OSError):
        return None
    if (
        result != size
        or info.pbi_pid != pid
        or not info.pbi_start_tvsec
        or info.pbi_start_tvusec >= 1_000_000
    ):
        return None
    return f"darwin-proc:{info.pbi_start_tvsec}:{info.pbi_start_tvusec}"


def _process_start_identity(pid: int) -> str | None:
    """Return a PID-reuse discriminator, or ``None`` when the OS cannot prove one."""
    if sys.platform == "darwin":
        return _darwin_process_start_identity(pid)
    proc_stat = Path(f"/proc/{pid}/stat")
    try:
        raw = proc_stat.read_text(encoding="utf-8")
    except OSError:
        raw = ""
    if raw:
        # The second field is parenthesized and can contain spaces; field 22 follows it.
        close = raw.rfind(")")
        fields = raw[close + 2 :].split() if close >= 0 else []
        # After pid+comm, the state is index 0; starttime is overall field 22 => index 19.
        if len(fields) > 19:
            return f"proc-start:{fields[19]}"
    completed = subprocess.run(
        ["ps", "-o", "lstart=", "-p", str(pid)],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    value = completed.stdout.strip()
    return f"ps-lstart:{value}" if completed.returncode == 0 and value else None


def _lease_state(lease: Lease) -> str:
    """Classify conservatively: a reused/unknown live PID is never reclaimable."""
    try:
        os.kill(lease.pid, 0)
    except ProcessLookupError:
        return "stale"
    except PermissionError:
        return "unprovable"
    current = _process_start_identity(lease.pid)
    if current is None or current != lease.process_start:
        return "unprovable"
    return "live"


def _parse_worktree_records(raw: bytes) -> tuple[WorktreeRecord, ...]:
    """Parse Git's NUL-delimited porcelain without interpreting foreign fields."""
    records: list[WorktreeRecord] = []
    for chunk in raw.split(b"\0\0"):
        if not chunk:
            continue
        fields: dict[str, str] = {}
        for item in chunk.split(b"\0"):
            if not item:
                continue
            text = item.decode("utf-8", "surrogateescape")
            key, separator, value = text.partition(" ")
            fields[key] = value if separator else ""
        path = fields.get("worktree")
        if path is None:
            continue
        records.append(
            WorktreeRecord(
                path=Path(path),
                head=fields.get("HEAD"),
                locked_reason=fields.get("locked"),
                fields=fields,
            )
        )
    return tuple(records)


def list_worktree_records(identity: RepositoryIdentity) -> tuple[WorktreeRecord, ...]:
    """Take one Git-registry snapshot.  Callers must not treat it as a live registry."""
    completed = _run_git(
        identity.source_root,
        ["worktree", "list", "--porcelain", "-z"],
        text=False,
    )
    assert isinstance(completed.stdout, bytes)
    return _parse_worktree_records(completed.stdout)


def _lexically_below(path: Path, root: Path) -> bool:
    """Use lexical containment first so a symlink cannot make an outside path look owned."""
    try:
        path.absolute().relative_to(root.absolute())
    except ValueError:
        return False
    return path.absolute() != root.absolute()


def _path_has_symlink_component(path: Path, root: Path) -> bool:
    """True for missing, escaping, or symlinked components from exact root to path."""
    if not _lexically_below(path, root):
        return True
    try:
        relative = path.absolute().relative_to(root.absolute())
    except ValueError:
        return True
    current = root.absolute()
    try:
        root_mode = os.lstat(current).st_mode
    except OSError:
        return True
    if stat.S_ISLNK(root_mode) or not stat.S_ISDIR(root_mode):
        return True
    for component in relative.parts:
        current /= component
        try:
            mode = os.lstat(current).st_mode
        except OSError:
            return True
        if stat.S_ISLNK(mode):
            return True
    return False


def _same_repository_lease(
    record: WorktreeRecord, identity: RepositoryIdentity
) -> Lease | None:
    """Return a typed lease for this repository before path/head validation.

    Recovery must see an ambiguous duplicate owner even when one of its rows is otherwise
    malformed.  Parsing it separately avoids accidentally treating a bad path as permission to
    reclaim the other row for the same owner.
    """
    lease = Lease.from_reason(record.locked_reason or "")
    if lease is None or lease.repository != identity.value:
        return None
    return lease


def _record_matches_repository(
    record: WorktreeRecord, identity: RepositoryIdentity, root: Path
) -> tuple[Lease | None, tuple[str, ...]]:
    """Return a matching lease and every reason this registry row fails closed."""
    issues: list[str] = []
    if not _lexically_below(record.path, root):
        return None, ("outside-managed-prefix",)
    lease = Lease.from_reason(record.locked_reason or "")
    if lease is None:
        issues.append("invalid-or-unlocked-lease")
    elif lease.repository != identity.value:
        issues.append("foreign-repository-lease")
    elif record.path.absolute() != (root / _owner_path_name(lease.owner)).absolute():
        issues.append("owner-path-mismatch")
    if record.head is None or not _SHA.fullmatch(record.head.lower()):
        issues.append("invalid-head")
    elif lease is not None and record.head.lower() != lease.base_sha:
        issues.append("base-sha-mismatch")
    if _path_has_symlink_component(record.path, root):
        issues.append("missing-or-symlinked-path")
    return (lease if not issues else None), tuple(issues)


def _registered_row(
    identity: RepositoryIdentity, root: Path, path: Path, reason: str
) -> WorktreeRecord | None:
    for record in list_worktree_records(identity):
        if record.path.absolute() != path.absolute():
            continue
        if record.locked_reason != reason:
            continue
        lease, issues = _record_matches_repository(record, identity, root)
        if lease is not None and not issues:
            return record
    return None


def _empty_parent_if_safe(root: Path) -> None:
    """Remove only an exact empty managed directory; never recurse or touch temp siblings."""
    try:
        root.rmdir()
    except OSError:
        return
    with contextlib.suppress(OSError):
        root.parent.rmdir()


def _remove_registered_path(
    identity: RepositoryIdentity, root: Path, path: Path, reason: str
) -> None:
    """Clean, revalidate, unlock, and remove one exact registered lease path."""
    if _registered_row(identity, root, path, reason) is None:
        raise ScratchWorkspaceSafetyError(
            f"refusing to remove {path}: it is not the exact valid registered lease"
        )
    _run_git(path, ["clean", "-ffdx"])
    if _registered_row(identity, root, path, reason) is None:
        raise ScratchWorkspaceSafetyError(
            f"refusing to remove {path}: the exact registered lease changed after clean"
        )
    _run_git(identity.source_root, ["worktree", "unlock", os.fspath(path)])
    try:
        _run_git(
            identity.source_root,
            ["worktree", "remove", "--force", os.fspath(path)],
        )
    except ScratchWorkspaceError as error:
        registered = any(
            record.path.absolute() == path.absolute()
            for record in list_worktree_records(identity)
        )
        physical_path_remains = _lstat(path) is not None
        if not registered and physical_path_remains:
            raise ScratchWorkspaceSafetyError(
                f"Git unregistered {path} but the exact physical path remains"
            ) from error
        if registered and not physical_path_remains:
            raise ScratchWorkspaceSafetyError(
                f"Git left the exact registry row for {path} after removing its physical path"
            ) from error
        raise
    registered = any(
        record.path.absolute() == path.absolute()
        for record in list_worktree_records(identity)
    )
    physical_path_remains = _lstat(path) is not None
    if registered:
        raise ScratchWorkspaceSafetyError(
            f"Git left the exact registry row for {path} after worktree removal"
        )
    if physical_path_remains:
        raise ScratchWorkspaceSafetyError(
            f"Git removed the registration for {path} but the exact physical path remains"
        )
    _empty_parent_if_safe(root)


def recover_stale_workspaces(
    repository: str | os.PathLike[str],
    *,
    temporary_root: str | os.PathLike[str] | None = None,
) -> RecoveryReport:
    """Reclaim only dead, exact, registered worktrees for this repository.

    Every ambiguous, live, malformed, unlocked, missing, foreign, path-escaped, or
    PID-reused row is returned as preserved.  This intentionally does not call Git's
    broad ``worktree prune`` and does not scan anything outside the exact managed root.
    """
    identity = resolve_repository(repository)
    root = managed_root_for(identity, temporary_root)
    root_issue = _managed_root_issue(root)
    if root_issue is not None or not root.exists():
        return RecoveryReport((), ())
    with _registry_transaction(identity):
        return _recover_stale_workspaces_locked(identity, root)


def _recover_stale_workspaces_locked(
    identity: RepositoryIdentity, root: Path
) -> RecoveryReport:
    """Recover one stable registry snapshot while the helper's transaction is held."""
    reclaimed: list[Path] = []
    preserved: list[Path] = []
    records = tuple(
        record
        for record in list_worktree_records(identity)
        if _lexically_below(record.path, root)
    )
    owner_counts: dict[str, int] = {}
    for record in records:
        lease = _same_repository_lease(record, identity)
        if lease is not None:
            owner_counts[lease.owner] = owner_counts.get(lease.owner, 0) + 1
    for record in records:
        lease, issues = _record_matches_repository(record, identity, root)
        if (
            lease is None
            or issues
            or owner_counts.get(lease.owner, 0) != 1
            or _lease_state(lease) != "stale"
        ):
            preserved.append(record.path)
            continue
        try:
            current_owner_count = sum(
                1
                for current in list_worktree_records(identity)
                if _lexically_below(current.path, root)
                and (current_lease := _same_repository_lease(current, identity))
                is not None
                and current_lease.owner == lease.owner
            )
            if current_owner_count != 1:
                preserved.append(record.path)
                continue
            _remove_registered_path(identity, root, record.path, lease.to_reason())
        except ScratchWorkspaceError:
            # A race after the snapshot is intentionally preservation, not a broader retry.
            preserved.append(record.path)
        else:
            reclaimed.append(record.path)
    return RecoveryReport(tuple(reclaimed), tuple(preserved))


def _path_metadata(path: Path) -> tuple[int, int | None, bool]:
    """Measure below one exact path without following symlinks or leaving its subtree."""
    logical = 0
    allocated: int | None = 0
    failed = False
    stack = [path]
    while stack:
        current = stack.pop()
        try:
            info = os.lstat(current)
        except OSError:
            failed = True
            continue
        logical += info.st_size
        blocks = getattr(info, "st_blocks", None)
        if blocks is None:
            allocated = None
        elif allocated is not None:
            allocated += blocks * 512
        if stat.S_ISDIR(info.st_mode):
            try:
                with os.scandir(current) as children:
                    for child in children:
                        if not child.is_symlink():
                            stack.append(Path(child.path))
                        else:
                            stack.append(Path(child.path))
            except OSError:
                failed = True
    return logical, allocated, failed


def _direct_paths(root: Path) -> tuple[Path, ...]:
    """Read just the exact per-repo prefix; it intentionally does not discover temp peers."""
    try:
        if not root.exists():
            return ()
        if stat.S_ISLNK(os.lstat(root).st_mode) or not root.is_dir():
            return ()
        return tuple(
            sorted((Path(item.path) for item in os.scandir(root)), key=os.fspath)
        )
    except OSError:
        return ()


def _managed_root_issue(root: Path) -> str | None:
    """Classify a hostile exact prefix without following it or scanning its target."""
    try:
        info = os.lstat(root)
    except FileNotFoundError:
        return None
    except OSError:
        return "managed-root-unreadable"
    if stat.S_ISLNK(info.st_mode):
        return "managed-root-symlink"
    if not stat.S_ISDIR(info.st_mode):
        return "managed-root-not-directory"
    return None


def audit_workspace(
    repository: str | os.PathLike[str],
    *,
    temporary_root: str | os.PathLike[str] | None = None,
) -> AuditReport:
    """Read Git's registry and the exact managed prefix without repairing anything."""
    identity = resolve_repository(repository)
    root = managed_root_for(identity, temporary_root)
    records = list_worktree_records(identity)
    direct_paths = _direct_paths(root)
    paths_by_key = {os.fspath(path.absolute()): path for path in direct_paths}
    rows: list[AuditRow] = []
    violations: list[str] = []
    divergence: list[str] = []
    private_objects: list[str] = []
    common_dirs: set[str] = set()
    valid_owner_counts: dict[str, int] = {}
    registered_paths: set[str] = set()
    root_issue = _managed_root_issue(root)
    if root_issue is not None:
        violations.append(f"{root}: {root_issue}")
        divergence.append(os.fspath(root))

    for record in records:
        if not _lexically_below(record.path, root):
            continue
        key = os.fspath(record.path.absolute())
        registered_paths.add(key)
        typed_lease = _same_repository_lease(record, identity)
        lease, record_issues = _record_matches_repository(record, identity, root)
        exists = record.path.exists() and not _path_has_symlink_component(
            record.path, root
        )
        issues = list(record_issues)
        if not exists and "missing-or-symlinked-path" not in issues:
            issues.append("missing-or-symlinked-path")
        logical: int | None = None
        allocated: int | None = None
        lease_state = "invalid"
        if typed_lease is not None:
            lease_state = _lease_state(typed_lease)
            valid_owner_counts[typed_lease.owner] = (
                valid_owner_counts.get(typed_lease.owner, 0) + 1
            )
            if lease_state != "live":
                issues.append(f"lease-{lease_state}")
        if exists:
            logical, allocated, measurement_failed = _path_metadata(record.path)
            if measurement_failed:
                issues.append("measurement-failed")
            git_file = record.path / ".git"
            try:
                git_file_mode = os.lstat(git_file).st_mode
            except OSError:
                git_file_mode = 0
                issues.append("missing-git-admin")
            if not stat.S_ISREG(git_file_mode):
                issues.append("malformed-git-admin")
            if stat.S_ISDIR(git_file_mode):
                objects = git_file / "objects"
                try:
                    if stat.S_ISDIR(os.lstat(objects).st_mode):
                        private_objects.append(os.fspath(objects))
                        issues.append("private-object-store")
                except OSError:
                    pass
            # Lease liveness is an exit-status concern, not a reason to hide its
            # object-store topology.  A crash audit must still say which common
            # directory the stale linked worktree resolves to.
            if (
                lease is not None
                and not record_issues
                and "malformed-git-admin" not in issues
            ):
                try:
                    worktree_common = _run_git(
                        record.path,
                        ["rev-parse", "--path-format=absolute", "--git-common-dir"],
                    ).stdout
                    assert isinstance(worktree_common, str)
                    resolved_common = os.fspath(
                        Path(worktree_common.strip()).resolve(strict=True)
                    )
                    common_dirs.add(resolved_common)
                    if resolved_common != os.fspath(identity.common_dir):
                        issues.append("unexpected-common-directory")
                except (OSError, ScratchWorkspaceError):
                    issues.append("common-directory-unreadable")
        if issues:
            violations.extend(f"{record.path}: {issue}" for issue in issues)
            if any(
                issue in {"missing-or-symlinked-path", "invalid-or-unlocked-lease"}
                for issue in issues
            ):
                divergence.append(os.fspath(record.path))
        rows.append(
            AuditRow(
                path=os.fspath(record.path),
                owner=typed_lease.owner if typed_lease is not None else None,
                base_sha=typed_lease.base_sha if typed_lease is not None else None,
                lease_state=lease_state,
                registered=True,
                valid_lease=lease is not None and not record_issues,
                exists=exists,
                logical_bytes=logical,
                allocated_bytes=allocated,
                issues=tuple(issues),
            )
        )

    for key, path in paths_by_key.items():
        if key in registered_paths:
            continue
        logical, allocated, measurement_failed = _path_metadata(path)
        issues = ["unregistered-path"]
        if measurement_failed:
            issues.append("measurement-failed")
        violations.extend(f"{path}: {issue}" for issue in issues)
        divergence.append(os.fspath(path))
        rows.append(
            AuditRow(
                path=os.fspath(path),
                owner=None,
                base_sha=None,
                lease_state="invalid",
                registered=False,
                valid_lease=False,
                exists=True,
                logical_bytes=logical,
                allocated_bytes=allocated,
                issues=tuple(issues),
            )
        )

    duplicate_owners = tuple(
        sorted(owner for owner, count in valid_owner_counts.items() if count > 1)
    )
    if duplicate_owners:
        violations.append("duplicate-owner:" + ",".join(duplicate_owners))
    if len(common_dirs) > 1:
        violations.append("multiple-common-directories")
    if private_objects:
        violations.append("private-object-store")
    rows.sort(key=lambda row: row.path)
    logical_total = sum(row.logical_bytes or 0 for row in rows)
    allocated_values = [row.allocated_bytes for row in rows]
    allocated_total = (
        None
        if any(value is None for value in allocated_values)
        else sum(value for value in allocated_values if value is not None)
    )
    return AuditReport(
        repository=identity.value,
        source_common_dir=os.fspath(identity.common_dir),
        managed_root=os.fspath(root),
        timestamp=dt.datetime.now(dt.UTC).isoformat(),
        rows=tuple(rows),
        managed_registered_count=len(registered_paths),
        managed_path_count=len(direct_paths),
        logical_bytes=logical_total,
        allocated_bytes=allocated_total,
        allocated_byte_method="st_blocks*512 when the filesystem exposes st_blocks",
        filesystem_caveat=(
            "allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and "
            "hardlinks can make them differ from physical reclaim"
        ),
        unique_common_directory_count=len(common_dirs),
        common_directories=tuple(sorted(common_dirs)),
        private_object_stores=tuple(sorted(private_objects)),
        duplicate_owners=duplicate_owners,
        registry_path_divergence=tuple(sorted(set(divergence))),
        violations=tuple(sorted(set(violations))),
    )


def _safe_relative_path(value: str | os.PathLike[str]) -> Path:
    raw = os.fspath(value)
    pure = PurePath(raw)
    if (
        not raw
        or pure.is_absolute()
        or any(part in {"", ".", "..", ".git"} for part in pure.parts)
    ):
        raise ScratchWorkspaceSafetyError(f"unsafe overlay path: {raw!r}")
    return Path(*pure.parts)


def _lstat(path: Path) -> os.stat_result | None:
    try:
        return os.lstat(path)
    except FileNotFoundError:
        return None


def _ensure_non_symlink_parents(root: Path, relative: Path) -> Path:
    """Return target while refusing symlink traversal from a known checkout root."""
    current = root
    for component in relative.parts[:-1]:
        current /= component
        info = _lstat(current)
        if info is None:
            current.mkdir(mode=0o700)
            continue
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
            raise ScratchWorkspaceSafetyError(
                f"overlay would traverse a symlink or non-directory parent: {current}"
            )
    return root / relative


def _source_has_symlink_parent(root: Path, relative: Path) -> bool:
    current = root
    for component in relative.parts[:-1]:
        current /= component
        info = _lstat(current)
        if info is None:
            return False
        if stat.S_ISLNK(info.st_mode):
            return True
    return False


def _remove_overlay_leaf(target: Path) -> None:
    info = _lstat(target)
    if info is None:
        return
    if stat.S_ISDIR(info.st_mode) and not stat.S_ISLNK(info.st_mode):
        raise ScratchWorkspaceSafetyError(
            f"refusing to recursively replace an overlay directory: {target}"
        )
    target.unlink()


def _copy_overlay_leaf(source: Path, target: Path) -> None:
    info = _lstat(source)
    if info is None:
        _remove_overlay_leaf(target)
        return
    if stat.S_ISLNK(info.st_mode):
        _remove_overlay_leaf(target)
        os.symlink(os.readlink(source), target)
        return
    if not stat.S_ISREG(info.st_mode):
        raise ScratchWorkspaceSafetyError(
            f"overlay accepts explicit regular files or symlinks, not {source}"
        )
    _remove_overlay_leaf(target)
    shutil.copy2(source, target, follow_symlinks=False)


def _child_sandbox_executable() -> str:
    """Require a non-reentrant native filesystem-write boundary before allocation.

    An argv filter cannot stop an interpreter from spawning Git with constructed strings.
    ``sandbox-exec`` is the available native boundary on this host; unsupported hosts and nested
    invocations refuse before a worktree is allocated instead of silently weakening the boundary.
    """
    try:
        info = os.lstat(_CHILD_SANDBOX_EXECUTABLE)
    except OSError as error:
        raise ScratchWorkspaceSafetyError(
            "generic child probes require the native sandbox-exec write boundary"
        ) from error
    if not stat.S_ISREG(info.st_mode) or not os.access(
        _CHILD_SANDBOX_EXECUTABLE, os.X_OK
    ):
        raise ScratchWorkspaceSafetyError(
            "generic child probes require an executable native sandbox-exec write boundary"
        )
    probe = subprocess.run(
        [
            os.fspath(_CHILD_SANDBOX_EXECUTABLE),
            "-D",
            "WRITABLE_ROOT=/tmp",
            "-D",
            "WORKTREE_GIT=/tmp/.git",
            "-p",
            _CHILD_SANDBOX_PROFILE,
            "/usr/bin/true",
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        close_fds=True,
    )
    if probe.returncode:
        if "sandbox_apply: Operation not permitted" in probe.stderr:
            raise ScratchWorkspaceSafetyError(
                "generic child probes cannot nest the native filesystem-write boundary"
            )
        raise ScratchWorkspaceSafetyError(
            "native sandbox-exec rejected the managed child profile: "
            f"{probe.stderr.strip()}"
        )
    return os.fspath(_CHILD_SANDBOX_EXECUTABLE)


def _child_git_executable() -> str:
    """Resolve the active developer Git without invoking the cache-writing xcrun shim.

    Apple ``/usr/bin/git`` is an xcrun shim.  Its runtime cache lies outside the managed
    writable root, so executing it inside the child boundary is both denied and unnecessarily
    broadens the boundary if worked around.  ``xcode-select`` is read-only for this query; run it
    with no ambient developer override, then accept only its regular executable Git result.
    """
    try:
        selector_info = os.lstat(_XCODE_SELECT_EXECUTABLE)
    except OSError as error:
        raise ScratchWorkspaceSafetyError(
            "generic child probes require the system xcode-select toolchain resolver"
        ) from error
    if not stat.S_ISREG(selector_info.st_mode) or not os.access(
        _XCODE_SELECT_EXECUTABLE, os.X_OK
    ):
        raise ScratchWorkspaceSafetyError(
            "generic child probes require an executable system xcode-select toolchain resolver"
        )
    try:
        selected = subprocess.run(
            [os.fspath(_XCODE_SELECT_EXECUTABLE), "--print-path"],
            env={"PATH": os.defpath},
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            close_fds=True,
        )
    except OSError as error:
        raise ScratchWorkspaceSafetyError(
            "generic child probes could not resolve the system Git toolchain"
        ) from error
    developer_root = selected.stdout.strip()
    if selected.returncode or not developer_root:
        raise ScratchWorkspaceSafetyError(
            "generic child probes require an active system Git developer toolchain"
        )
    candidate = Path(developer_root)
    if not candidate.is_absolute():
        raise ScratchWorkspaceSafetyError(
            "system Git developer toolchain path must be absolute"
        )
    try:
        candidate = candidate.resolve(strict=True) / "usr" / "bin" / "git"
        git_info = os.lstat(candidate)
    except OSError as error:
        raise ScratchWorkspaceSafetyError(
            "generic child probes require a resolved system Git executable"
        ) from error
    if not stat.S_ISREG(git_info.st_mode) or not os.access(candidate, os.X_OK):
        raise ScratchWorkspaceSafetyError(
            "generic child probes require a regular executable system Git"
        )
    return os.fspath(candidate)


def _sandboxed_child_command(
    sandbox_executable: str, worktree: Path, command: Sequence[str]
) -> tuple[str, ...]:
    """Wrap a child so it can write only working files, never shared Git administration."""
    canonical_worktree = worktree.resolve(strict=True)
    git_file = canonical_worktree / ".git"
    return (
        sandbox_executable,
        "-D",
        f"WRITABLE_ROOT={canonical_worktree}",
        "-D",
        f"WORKTREE_GIT={git_file}",
        "-p",
        _CHILD_SANDBOX_PROFILE,
        *command,
    )


class ScratchWorkspace:
    """One lazy, detached, Git-registry-owned worktree for one explicit probe owner.

    Constructing or entering this owner does not allocate a checkout.  Call
    :meth:`prepare`, :meth:`operation`, or :meth:`run` only when a mutation probe actually
    needs one.  ``close`` is exact and conservative: a changed or foreign registry row is
    left for audit rather than guessed away.
    """

    def __init__(
        self,
        repository: str | os.PathLike[str],
        owner: str,
        *,
        ref: str,
        temporary_root: str | os.PathLike[str] | None = None,
        owned_paths: Sequence[str | os.PathLike[str]] = (),
    ) -> None:
        self.identity = resolve_repository(repository)
        self.owner = _safe_owner(owner)
        self.base_sha = resolve_full_sha(self.identity, ref)
        self.managed_root = managed_root_for(self.identity, temporary_root)
        start = _process_start_identity(os.getpid())
        if start is None:
            raise ScratchWorkspaceSafetyError(
                "cannot record a process-start identity; refusing unrecoverable allocation"
            )
        self.lease = Lease(
            repository=self.identity.value,
            owner=self.owner,
            pid=os.getpid(),
            process_start=start,
            nonce=secrets.token_hex(16),
            base_sha=self.base_sha,
        )
        self._allowed_paths = frozenset(
            _safe_relative_path(path) for path in owned_paths
        )
        self._path: Path | None = None
        self._closed = False
        self._entered = False
        self._previous_handlers: dict[int, Any] = {}

    @property
    def path(self) -> Path | None:
        """The lazily allocated path, or ``None`` when no probe was needed."""
        return self._path

    @property
    def checkout_path(self) -> Path:
        """The allocated checkout, raising rather than allocating unexpectedly."""
        if self._path is None:
            raise ScratchWorkspaceSafetyError("no scratch worktree has been allocated")
        return self._path

    def __enter__(self) -> ScratchWorkspace:
        if self._closed:
            raise ScratchWorkspaceSafetyError("cannot enter a closed scratch workspace")
        if self._entered:
            raise ScratchWorkspaceSafetyError("scratch workspace is already entered")
        self._entered = True
        self._install_signal_cleanup()
        return self

    def __exit__(self, _type: object, _value: object, _traceback: object) -> None:
        try:
            self.close()
        finally:
            try:
                self._restore_signal_cleanup()
            finally:
                self._entered = False

    def _install_signal_cleanup(self) -> None:
        if threading.current_thread() is not threading.main_thread():
            return
        for signum in (signal.SIGINT, signal.SIGTERM):
            previous = signal.getsignal(signum)
            self._previous_handlers[signum] = previous

            def cleanup_handler(
                received: int, _frame: object, *, old: Any = previous
            ) -> None:
                with contextlib.suppress(Exception):
                    self.close()
                self._restore_signal_cleanup()
                if received == signal.SIGINT:
                    raise KeyboardInterrupt
                if callable(old):
                    old(received, _frame)
                    return
                raise SystemExit(128 + received)

            signal.signal(signum, cleanup_handler)

    def _restore_signal_cleanup(self) -> None:
        if threading.current_thread() is not threading.main_thread():
            return
        for signum, previous in tuple(self._previous_handlers.items()):
            signal.signal(signum, previous)
        self._previous_handlers.clear()

    def _allocate(self) -> Path:
        if self._closed:
            raise ScratchWorkspaceSafetyError(
                "cannot allocate a closed scratch workspace"
            )
        if self._path is not None:
            return self._path
        with _registry_transaction(self.identity):
            if self.managed_root.exists():
                _recover_stale_workspaces_locked(self.identity, self.managed_root)
            for record in list_worktree_records(self.identity):
                if not _lexically_below(record.path, self.managed_root):
                    continue
                lease = _same_repository_lease(record, self.identity)
                if lease is not None and lease.owner == self.owner:
                    raise ScratchWorkspaceSafetyError(
                        f"owner {self.owner!r} already has a registered managed worktree: "
                        f"{record.path}"
                    )
            try:
                self.managed_root.mkdir(mode=0o700, parents=True, exist_ok=True)
                root_info = os.lstat(self.managed_root)
                if stat.S_ISLNK(root_info.st_mode) or not stat.S_ISDIR(
                    root_info.st_mode
                ):
                    raise ScratchWorkspaceSafetyError(
                        "managed root must be a non-symlink directory"
                    )
                path = self.managed_root / _owner_path_name(self.owner)
                _run_git(
                    self.identity.source_root,
                    [
                        "-c",
                        "core.symlinks=true",
                        "worktree",
                        "add",
                        "--detach",
                        "--lock",
                        "--reason",
                        self.lease.to_reason(),
                        os.fspath(path),
                        self.base_sha,
                    ],
                )
                if (
                    _registered_row(
                        self.identity, self.managed_root, path, self.lease.to_reason()
                    )
                    is None
                ):
                    raise ScratchWorkspaceSafetyError(
                        "Git did not register the exact new managed lease"
                    )
            except Exception:
                if "path" in locals():
                    with contextlib.suppress(Exception):
                        _remove_registered_path(
                            self.identity,
                            self.managed_root,
                            path,
                            self.lease.to_reason(),
                        )
                raise
        self._path = path
        return path

    def _validate_overlay(
        self, overlay: Sequence[str | os.PathLike[str]]
    ) -> tuple[Path, ...]:
        paths = tuple(_safe_relative_path(item) for item in overlay)
        if len(set(paths)) != len(paths):
            raise ScratchWorkspaceSafetyError(
                "an overlay path may be declared only once"
            )
        if any(path not in self._allowed_paths for path in paths):
            raise ScratchWorkspaceSafetyError(
                "overlay names a path outside this owner's declaration"
            )
        for path in paths:
            if _source_has_symlink_parent(self.identity.source_root, path):
                raise ScratchWorkspaceSafetyError(
                    f"overlay source crosses a symlink component: {path}"
                )
        return paths

    def prepare(self, overlay: Sequence[str | os.PathLike[str]] = ()) -> Path:
        """Reset the one checkout to its pinned SHA, then copy only explicit files."""
        if not self._entered:
            raise ScratchWorkspaceSafetyError(
                "enter ScratchWorkspace before preparing a managed checkout"
            )
        paths = self._validate_overlay(overlay)
        path = self._allocate()
        try:
            _run_git(
                path,
                ["-c", "core.symlinks=true", "reset", "--hard", self.base_sha],
            )
            _run_git(path, ["clean", "-ffdx"])
            for relative in paths:
                target = _ensure_non_symlink_parents(path, relative)
                _copy_overlay_leaf(self.identity.source_root / relative, target)
        except BaseException:
            with contextlib.suppress(Exception):
                self.close()
            raise
        return path

    @contextlib.contextmanager
    def operation(
        self, overlay: Sequence[str | os.PathLike[str]] = ()
    ) -> Iterator[Path]:
        """Prepare one serial operation and clean up on every catchable outcome."""
        if not self._entered:
            with self:
                yield self.prepare(overlay)
            return
        try:
            yield self.prepare(overlay)
        except BaseException:
            with contextlib.suppress(Exception):
                self.close()
            raise

    def _child_environment(
        self,
        worktree: Path,
        extra: Mapping[str, str] | None,
        git_executable: str,
    ) -> dict[str, str]:
        env = dict(os.environ)
        for key in tuple(env):
            if key.startswith("GIT_"):
                env.pop(key, None)
        env.pop("DEVELOPER_DIR", None)
        child_home = worktree / ".scratch-child-home"
        child_temp = worktree / ".scratch-child-tmp"
        child_cache = worktree / ".scratch-child-cache"
        for directory in (child_home, child_temp, child_cache):
            directory.mkdir(mode=0o700, exist_ok=True)
        # Avoid ambient hooks/config and direct every routine child write into the isolated tree.
        env["GIT_CONFIG_NOSYSTEM"] = "1"
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        env["GIT_TERMINAL_PROMPT"] = "0"
        env["HOME"] = os.fspath(child_home)
        env["TMPDIR"] = os.fspath(child_temp)
        env["TMP"] = os.fspath(child_temp)
        env["TEMP"] = os.fspath(child_temp)
        env["XDG_CACHE_HOME"] = os.fspath(child_cache)
        env["XDG_CONFIG_HOME"] = os.fspath(child_home / ".config")
        env["XDG_DATA_HOME"] = os.fspath(child_home / ".local" / "share")
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONPYCACHEPREFIX"] = os.fspath(child_cache / "pycache")
        if extra:
            for key, value in extra.items():
                if key.startswith("GIT_") or key in {
                    "HOME",
                    "TMPDIR",
                    "TMP",
                    "TEMP",
                    "XDG_CACHE_HOME",
                    "XDG_CONFIG_HOME",
                    "XDG_DATA_HOME",
                    "PYTHONDONTWRITEBYTECODE",
                    "PYTHONPYCACHEPREFIX",
                    "DEVELOPER_DIR",
                }:
                    raise ScratchWorkspaceSafetyError(
                        f"child environment may not restore Git routing or write paths: {key}"
                    )
                env[key] = value
        # This must run after caller extras: a bare Git spawned by an interpreter has to use the
        # regular developer binary, not an ambient `/usr/bin/git` xcrun shim.
        env["PATH"] = os.pathsep.join(
            (os.fspath(Path(git_executable).parent), env.get("PATH", os.defpath))
        )
        return env

    @staticmethod
    def _validate_child_command(
        command: Sequence[str | os.PathLike[str]],
    ) -> tuple[str, ...]:
        if not command:
            raise ScratchWorkspaceSafetyError(
                "probe command must be a non-empty argv sequence"
            )
        argv = tuple(os.fspath(part) for part in command)
        if any("\x00" in part for part in argv):
            raise ScratchWorkspaceSafetyError("probe argv may not contain NUL")
        executable = Path(argv[0]).name.casefold()
        if executable in _SHELLS:
            raise ScratchWorkspaceSafetyError(
                "shell child execution is not permitted for probes"
            )
        for index, part in enumerate(argv):
            if Path(part).name.casefold() in {"git", "git.exe"}:
                ScratchWorkspace._validate_read_only_git_command(argv[index:])
        if _GIT_ADMINISTRATION_INTENT.search("\n".join(argv)):
            raise ScratchWorkspaceSafetyError(
                "child argv contains a Git-administration invocation"
            )
        return argv

    @staticmethod
    def _validate_read_only_git_command(argv: Sequence[str]) -> None:
        """Permit only a direct, non-routed Git read command in child argv."""
        if any(
            part in {"-c", "--config-env", "--git-dir", "--work-tree"}
            or part.startswith(("-c", "--config-env=", "--git-dir=", "--work-tree="))
            for part in argv[1:]
        ):
            raise ScratchWorkspaceSafetyError(
                "child Git routing/config options are not permitted"
            )
        subcommands = [part for part in argv[1:] if not part.startswith("-")]
        if not subcommands or subcommands[0] not in _READ_ONLY_GIT_COMMANDS:
            raise ScratchWorkspaceSafetyError(
                "child Git commands are limited to explicit read-only subcommands"
            )

    def run(
        self,
        command: Sequence[str | os.PathLike[str]],
        *,
        overlay: Sequence[str | os.PathLike[str]] = (),
        env: Mapping[str, str] | None = None,
        timeout: float | None = None,
        check: bool = True,
    ) -> subprocess.CompletedProcess[str]:
        """Run one argv-only child behind the native shared-Git write boundary."""
        if not self._entered:
            with self:
                return self.run(
                    command, overlay=overlay, env=env, timeout=timeout, check=check
                )
        argv = self._validate_child_command(command)
        sandbox_executable = _child_sandbox_executable()
        git_executable = _child_git_executable()
        if Path(argv[0]).name.casefold() in {"git", "git.exe"}:
            argv = (git_executable, *argv[1:])
        path = self.prepare(overlay)
        try:
            completed = subprocess.run(
                _sandboxed_child_command(sandbox_executable, path, argv),
                cwd=path,
                env=self._child_environment(path, env, git_executable),
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                close_fds=True,
            )
        except BaseException:
            with contextlib.suppress(Exception):
                self.close()
            raise
        if completed.returncode:
            self.close()
            if check:
                raise ScratchWorkspaceError(
                    f"probe child failed ({completed.returncode}): {' '.join(argv)}\n"
                    f"{completed.stderr.strip()}"
                )
        return completed

    def close(self) -> None:
        """Release only the exact registered lease and leave all ambiguity to audit."""
        if self._closed:
            return
        path = self._path
        self._closed = True
        if path is None:
            return
        with _registry_transaction(self.identity):
            _remove_registered_path(
                self.identity, self.managed_root, path, self.lease.to_reason()
            )


ManagedProbeWorktree = ScratchWorkspace


def _human_report(report: AuditReport, *, assert_clean: bool) -> str:
    status = (
        "clean" if report.is_ok(assert_clean=assert_clean) else "attention-required"
    )
    lines = [
        f"managed probe worktree audit: {status}",
        f"schema version: {AUDIT_SCHEMA_VERSION}",
        f"timestamp: {report.timestamp}",
        f"repository: {report.repository}",
        f"source common directory: {report.source_common_dir}",
        f"managed root: {report.managed_root}",
        (
            "counts: "
            f"registered={report.managed_registered_count} paths={report.managed_path_count} "
            f"logical_bytes={report.logical_bytes} allocated_bytes={report.allocated_bytes}"
        ),
        (
            "topology: "
            f"unique_common_directories={report.unique_common_directory_count} "
            f"private_object_stores={len(report.private_object_stores)}"
        ),
        f"common directories: {', '.join(report.common_directories) or '-'}",
        f"private object stores: {', '.join(report.private_object_stores) or '-'}",
        f"duplicate owners: {', '.join(report.duplicate_owners) or '-'}",
        (
            "registry/path divergence: "
            f"{', '.join(report.registry_path_divergence) or '-'}"
        ),
        (
            "measurement: "
            f"allocated_byte_method={report.allocated_byte_method}; "
            f"filesystem_caveat={report.filesystem_caveat}"
        ),
    ]
    for row in report.rows:
        issue = ", ".join(row.issues) if row.issues else "ok"
        lines.append(
            "row: "
            f"owner={row.owner or '-'} base_sha={row.base_sha or '-'} "
            f"state={row.lease_state} registered={row.registered} "
            f"valid_lease={row.valid_lease} exists={row.exists} "
            f"logical_bytes={row.logical_bytes} allocated_bytes={row.allocated_bytes} "
            f"path={row.path} issues={issue}"
        )
    lines.extend(
        f"private object store: {path}" for path in report.private_object_stores
    )
    lines.extend(
        f"registry/path divergence: {path}" for path in report.registry_path_divergence
    )
    lines.extend(f"violation: {violation}" for violation in report.violations)
    if assert_clean and not report.is_ok(assert_clean=True):
        lines.append(
            "violation: --assert-clean requires zero managed registrations, paths, and bytes"
        )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    audit = subcommands.add_parser(
        "audit", help="read managed worktree topology without mutation"
    )
    audit.add_argument("--repo", required=True, help="source Git checkout")
    audit.add_argument("--temporary-root", help="test-only platform-temp root override")
    audit.add_argument("--json", action="store_true", help="emit stable JSON")
    audit.add_argument(
        "--assert-clean",
        action="store_true",
        help="require zero managed registrations and paths",
    )
    args = parser.parse_args(argv)
    if args.command != "audit":  # pragma: no cover - argparse owns this invariant.
        return 2
    try:
        report = audit_workspace(args.repo, temporary_root=args.temporary_root)
    except ScratchWorkspaceError as error:
        print(f"managed probe worktree audit: error: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report.as_dict(), sort_keys=True, separators=(",", ":")))
    else:
        print(_human_report(report, assert_clean=args.assert_clean))
    return 0 if report.is_ok(assert_clean=args.assert_clean) else 1


if __name__ == "__main__":
    raise SystemExit(main())
