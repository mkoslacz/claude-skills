#!/usr/bin/env python3
"""Bounded, reusable local clones for mutation-capable probes.

One declared owner receives one lazy checkout for its whole serial batch.  The
checkout is always a local clone at an exact Git commit, never the shared
working tree.  Its marker is a short-lived lease inside a versioned temporary
root, not a registry, daemon, Git ref, or second review-lifecycle state.
"""

from __future__ import annotations

import argparse
import contextlib
import getpass
import hashlib
import json
import os
from pathlib import Path, PurePath
import re
import select
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from types import FrameType


_MANAGED_ROOT_PREFIX = "claude-skills-scratch-workspace-v1"
_IMPORT_UID = getattr(os, "getuid", lambda: None)()
MANAGED_ROOT_NAME = (
    f"{_MANAGED_ROOT_PREFIX}-uid-{_IMPORT_UID}"
    if _IMPORT_UID is not None
    else f"{_MANAGED_ROOT_PREFIX}-user-"
    f"{hashlib.sha256(getpass.getuser().encode('utf-8')).hexdigest()[:16]}"
)
"""The versioned, per-principal toolkit directory below a platform temp root."""

WORKSPACE_PREFIX = "workspace-"
DELETING_PREFIX = ".deleting-"
LEASE_FILENAME = ".scratch-workspace-lease.json"
FORMAT = "claude-skills-scratch-workspace/v1"
CHECKOUT_NAME = "repository"
OWNER_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z")
SHA_PATTERN = re.compile(r"[0-9a-f]{40,64}\Z")
LEASE_TOKEN_PATTERN = re.compile(r"[0-9a-f]{32}\Z")
MAX_MARKER_BYTES = 16 * 1024
_DELETE_WAIT_SECONDS = 0.4
_SELF_PROCESS_NONCE = uuid.uuid4().hex

# The parent process must never reap a command leader and then guess whether its
# numeric process group can safely be signalled: the PID can have been recycled.
# On POSIX, each managed command therefore runs below this tiny, short-lived
# supervisor.  The supervisor remains the group leader while it waits for the
# command, sends TERM to ordinary background descendants, publishes the command
# result through a private descriptor, then kills the entire group (including
# itself) before the parent releases the checkout.  Command output goes to
# private temporary files, rather than a pipe that a background descendant could
# keep open forever.
_POSIX_SUPERVISOR = r"""
import json
import os
import select
import signal
import subprocess
import sys
import time

status_fd = int(sys.argv[1])
stdout_fd = int(sys.argv[2])
stderr_fd = int(sys.argv[3])
liveness_fd = int(sys.argv[4])
command = sys.argv[5:]

signal.signal(signal.SIGTERM, signal.SIG_IGN)
signal.signal(signal.SIGINT, signal.SIG_IGN)
try:
    child = subprocess.Popen(
        command,
        stdout=stdout_fd,
        stderr=stderr_fd,
        close_fds=True,
        pass_fds=(stdout_fd, stderr_fd),
        shell=False,
    )
except BaseException as error:
    os.write(
        status_fd,
        (json.dumps({"spawn_error": str(error)}, separators=(",", ":")) + "\n").encode("utf-8"),
    )
    os._exit(127)

while child.poll() is None:
    readable, _, _ = select.select([liveness_fd], [], [], 0.05)
    if readable and not os.read(liveness_fd, 1):
        # The owner process died without a catchable cleanup path.  The pipe is
        # an unforgeable capability: EOF proves its original parent has gone,
        # unlike a PID that may already have been recycled.
        with __import__("contextlib").suppress(ProcessLookupError, OSError):
            os.killpg(os.getpgrp(), signal.SIGKILL)
        os._exit(125)
returncode = child.returncode
with __import__("contextlib").suppress(ProcessLookupError, OSError):
    os.killpg(os.getpgrp(), signal.SIGTERM)
time.sleep(0.08)
os.write(
    status_fd,
    (json.dumps({"returncode": returncode}, separators=(",", ":")) + "\n").encode("utf-8"),
)
with __import__("contextlib").suppress(ProcessLookupError, OSError):
    os.killpg(os.getpgrp(), signal.SIGKILL)
os._exit(127)
"""


class ScratchWorkspaceError(RuntimeError):
    """A managed workspace could not be created, reset, or run."""


class ScratchWorkspaceSafetyError(ScratchWorkspaceError):
    """A cleanup boundary cannot be proven safe and is therefore preserved."""


@dataclass(frozen=True)
class ProcessState:
    alive: bool
    identity: str | None


@dataclass(frozen=True)
class RepositoryIdentity:
    """Canonical repository evidence recorded in a temporary lease marker."""

    root: Path
    common_dir: Path
    root_device: int
    root_inode: int
    common_device: int
    common_inode: int


@dataclass(frozen=True)
class RecoveryReport:
    """Managed candidates a recovery pass removed or deliberately preserved."""

    reaped: tuple[Path, ...] = ()
    preserved: tuple[Path, ...] = ()


def _is_reparse_point(status: os.stat_result) -> bool:
    attribute = getattr(status, "st_file_attributes", 0)
    flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    return bool(flag and attribute & flag)


def _is_secure_directory(path: Path, label: str) -> None:
    try:
        status = path.lstat()
    except FileNotFoundError as error:
        raise ScratchWorkspaceSafetyError(f"{label} is missing: {path}") from error
    if stat.S_ISLNK(status.st_mode) or _is_reparse_point(status):
        raise ScratchWorkspaceSafetyError(
            f"{label} is a symlink or reparse point: {path}"
        )
    if not stat.S_ISDIR(status.st_mode):
        raise ScratchWorkspaceSafetyError(f"{label} is not a directory: {path}")
    uid = _current_uid()
    if uid is not None and status.st_uid != uid:
        raise ScratchWorkspaceSafetyError(
            f"{label} belongs to another system user: {path}"
        )
    if os.name != "nt" and status.st_mode & 0o077:
        raise ScratchWorkspaceSafetyError(
            f"{label} is accessible outside its owner: {path}"
        )


def _require_directory(path: Path, label: str) -> None:
    try:
        status = path.lstat()
    except FileNotFoundError as error:
        raise ScratchWorkspaceSafetyError(f"{label} is missing: {path}") from error
    if stat.S_ISLNK(status.st_mode) or _is_reparse_point(status):
        raise ScratchWorkspaceSafetyError(
            f"{label} is a symlink or reparse point: {path}"
        )
    if not stat.S_ISDIR(status.st_mode):
        raise ScratchWorkspaceSafetyError(f"{label} is not a directory: {path}")


def _current_uid() -> int | None:
    getter = getattr(os, "getuid", None)
    return getter() if getter is not None else None


def _current_principal() -> str:
    """Return the strongest local principal identifier available to this process."""

    uid = _current_uid()
    if uid is not None:
        return f"uid:{uid}"
    # Windows does not expose a POSIX uid.  The username remains conservative here:
    # a marker with an unknown/mismatching creator is preserved rather than deleted.
    return f"user:{getpass.getuser()}"


def _process_state(pid: int) -> ProcessState:
    """Return liveness plus a creation identity, never PID liveness alone."""

    if pid <= 0:
        return ProcessState(False, None)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return ProcessState(False, None)
    except PermissionError:
        return ProcessState(True, None)

    proc_stat = Path(f"/proc/{pid}/stat")
    try:
        suffix = proc_stat.read_text(encoding="utf-8").rsplit(")", 1)[1].split()
        if suffix and suffix[0] == "Z":
            # A zombie cannot own a checkout.  Its unreaped PID may still answer
            # ``kill(pid, 0)``, so liveness alone would retain crash residue until
            # an unrelated parent happens to reap it.
            return ProcessState(False, None)
        start_tick = suffix[19]
        boot_id = (
            Path("/proc/sys/kernel/random/boot_id").read_text(encoding="utf-8").strip()
        )
        if start_tick and boot_id:
            return ProcessState(True, f"linux:{boot_id}:{start_tick}")
    except (FileNotFoundError, IndexError, OSError, UnicodeDecodeError):
        pass

    try:
        result = subprocess.run(
            ["ps", "-o", "stat=,lstart=", "-p", str(pid)],
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError:
        if pid == os.getpid():
            return ProcessState(True, f"self:{_SELF_PROCESS_NONCE}")
        return ProcessState(True, None)
    fields = result.stdout.split()
    if result.returncode == 0 and fields:
        if fields[0].startswith("Z"):
            return ProcessState(False, None)
        started = " ".join(fields[1:])
        if started:
            return ProcessState(True, f"ps:{started}")
    # Sandboxed macOS processes can be forbidden from querying even themselves.
    # A nonce scoped to this live wrapper is enough for its own marker; another
    # process that cannot inspect the PID gets ``None`` and preserves it.
    if pid == os.getpid():
        return ProcessState(True, f"self:{_SELF_PROCESS_NONCE}")
    return ProcessState(True, None)


def _git_output(arguments: Sequence[str], *, label: str) -> str:
    try:
        result = subprocess.run(
            ["git", "-c", f"core.hooksPath={os.devnull}", *arguments],
            check=False,
            capture_output=True,
            text=True,
            env=_isolated_git_environment(),
        )
    except OSError as error:
        raise ScratchWorkspaceError(f"cannot start git for {label}: {error}") from error
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip() or "no Git output"
        raise ScratchWorkspaceError(f"git {label} failed: {detail}")
    return result.stdout.strip()


def _isolated_git_environment() -> dict[str, str]:
    """Remove inherited Git routing that could redirect a managed operation."""

    environment = os.environ.copy()
    for key in tuple(environment):
        if key in {
            "GIT_DIR",
            "GIT_WORK_TREE",
            "GIT_COMMON_DIR",
            "GIT_INDEX_FILE",
            "GIT_OBJECT_DIRECTORY",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES",
            "GIT_PREFIX",
            "GIT_CEILING_DIRECTORIES",
            "GIT_DISCOVERY_ACROSS_FILESYSTEM",
            "GIT_IMPLICIT_WORK_TREE",
            "GIT_CONFIG",
            "GIT_CONFIG_GLOBAL",
            "GIT_CONFIG_SYSTEM",
            "GIT_CONFIG_NOSYSTEM",
            "GIT_CONFIG_PARAMETERS",
            "GIT_TEMPLATE_DIR",
        } or key.startswith(("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_")):
            environment.pop(key, None)
    # Injected configuration is indexed, so dropping only a key/value pair leaves
    # a hostile `GIT_CONFIG_COUNT` parser state behind.
    environment.pop("GIT_CONFIG_COUNT", None)
    # Managed commands must not read ambient global/system hook configuration.
    # The explicit `-c core.hooksPath=...` on each internal invocation also
    # neutralizes a repository-local hooksPath inherited during clone/checkout.
    environment["GIT_CONFIG_NOSYSTEM"] = "1"
    environment["GIT_CONFIG_GLOBAL"] = os.devnull
    return environment


def _normalise_owner(owner: str) -> str:
    if not isinstance(owner, str) or not OWNER_PATTERN.fullmatch(owner):
        raise ScratchWorkspaceSafetyError(
            "owner must be a safe label using letters, digits, '.', '_', ':' or '-'"
        )
    return owner


def owner_token(artifact_path: str) -> str:
    """Derive the short, CLI-safe portion of an owner label from exact evidence."""

    if (
        not isinstance(artifact_path, str)
        or not artifact_path
        or "\x00" in artifact_path
    ):
        raise ScratchWorkspaceSafetyError(
            "owner-token input must be one non-empty textual artifact identity"
        )
    return hashlib.sha256(artifact_path.encode("utf-8")).hexdigest()[:24]


def _resolve_repository_identity(source: Path) -> RepositoryIdentity:
    try:
        source = source.expanduser().resolve(strict=True)
    except (FileNotFoundError, OSError) as error:
        raise ScratchWorkspaceError(
            f"source repository is unavailable: {source}"
        ) from error
    _require_directory(source, "source repository")
    top_level = _git_output(
        ["-C", str(source), "rev-parse", "--show-toplevel"],
        label="resolve source repository",
    )
    try:
        root = Path(top_level).resolve(strict=True)
    except (FileNotFoundError, OSError) as error:
        raise ScratchWorkspaceError(
            "Git returned an unavailable source root"
        ) from error
    _require_directory(root, "source repository root")
    common_raw = _git_output(
        ["-C", str(root), "rev-parse", "--git-common-dir"],
        label="resolve source common dir",
    )
    common_candidate = Path(common_raw)
    if not common_candidate.is_absolute():
        common_candidate = root / common_candidate
    try:
        common_dir = common_candidate.resolve(strict=True)
    except (FileNotFoundError, OSError) as error:
        raise ScratchWorkspaceError(
            "Git returned an unavailable common directory"
        ) from error
    _require_directory(common_dir, "source common directory")
    root_status = root.stat()
    common_status = common_dir.stat()
    return RepositoryIdentity(
        root=root,
        common_dir=common_dir,
        root_device=root_status.st_dev,
        root_inode=root_status.st_ino,
        common_device=common_status.st_dev,
        common_inode=common_status.st_ino,
    )


def _workspace_name(identity: RepositoryIdentity, owner: str) -> str:
    material = "\0".join(
        (
            str(identity.root),
            str(identity.common_dir),
            str(identity.root_device),
            str(identity.root_inode),
            str(identity.common_device),
            str(identity.common_inode),
            owner,
        )
    )
    return (
        f"{WORKSPACE_PREFIX}{hashlib.sha256(material.encode('utf-8')).hexdigest()[:32]}"
    )


def _open_directory(path: Path, label: str) -> int:
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as error:
        raise ScratchWorkspaceSafetyError(f"cannot open {label}: {path}") from error
    status = os.fstat(descriptor)
    if not stat.S_ISDIR(status.st_mode) or _is_reparse_point(status):
        os.close(descriptor)
        raise ScratchWorkspaceSafetyError(f"{label} changed type: {path}")
    return descriptor


def _open_child_directory(parent_fd: int, name: str, label: str) -> int:
    if Path(name).name != name:
        raise ScratchWorkspaceSafetyError(f"unsafe {label} name: {name}")
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(name, flags, dir_fd=parent_fd)
    except OSError as error:
        raise ScratchWorkspaceSafetyError(f"cannot open {label}: {name}") from error
    status = os.fstat(descriptor)
    if not stat.S_ISDIR(status.st_mode) or _is_reparse_point(status):
        os.close(descriptor)
        raise ScratchWorkspaceSafetyError(f"{label} changed type: {name}")
    return descriptor


def _child_directory_status(parent_fd: int, name: str, label: str) -> os.stat_result:
    """Open a direct child without following links and return its pinned identity."""

    descriptor = _open_child_directory(parent_fd, name, label)
    try:
        return os.fstat(descriptor)
    finally:
        os.close(descriptor)


def _read_marker_from_workspace_fd(workspace_fd: int) -> dict[str, object]:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        descriptor = os.open(LEASE_FILENAME, flags, dir_fd=workspace_fd)
    except OSError as error:
        raise ScratchWorkspaceSafetyError(
            "workspace marker is missing or unsafe"
        ) from error
    try:
        status = os.fstat(descriptor)
        if not stat.S_ISREG(status.st_mode) or _is_reparse_point(status):
            raise ScratchWorkspaceSafetyError("workspace marker is not a regular file")
        if status.st_size > MAX_MARKER_BYTES:
            raise ScratchWorkspaceSafetyError(
                "workspace marker exceeds its bounded size"
            )
        raw = os.read(descriptor, MAX_MARKER_BYTES + 1)
    finally:
        os.close(descriptor)
    if len(raw) > MAX_MARKER_BYTES:
        raise ScratchWorkspaceSafetyError("workspace marker exceeds its bounded size")
    try:
        marker = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ScratchWorkspaceSafetyError("workspace marker is malformed") from error
    if not isinstance(marker, dict):
        raise ScratchWorkspaceSafetyError("workspace marker is not an object")
    return marker


class ScratchWorkspace:
    """A lazy local clone owned by one active worker or serialized batch.

    The deterministic directory name is derived from the repository identity and
    logical owner.  Its atomic creation is the owner lease itself: a second live
    process with the same owner cannot allocate another clone, without a daemon
    or an external registry.
    """

    def __init__(
        self,
        source: str | Path,
        *,
        owner: str,
        ref: str = "HEAD",
        temporary_root: str | Path | None = None,
    ) -> None:
        self.source = Path(source)
        self.owner = _normalise_owner(owner)
        self.ref = ref
        self.temporary_root = (
            Path(temporary_root)
            if temporary_root is not None
            else Path(tempfile.gettempdir())
        )
        self._identity: RepositoryIdentity | None = None
        self._base_ref: str | None = None
        self._process_identity: str | None = None
        self._workspace_name: str | None = None
        self._workspace_path: Path | None = None
        self._checkout_path: Path | None = None
        # Live owner descriptors pin its three mutation/cleanup boundaries.  A
        # probe may chmod its own checkout to 000; the next reset/teardown still
        # has descriptor authority without ever chmodding a pathname that an
        # attacker could have swapped for a source directory.
        self._owned_root_fd: int | None = None
        self._owned_workspace_fd: int | None = None
        self._owned_checkout_fd: int | None = None
        self._checkout_device: int | None = None
        self._checkout_inode: int | None = None
        self._allocated_path: Path | None = None
        self._recovery_report = RecoveryReport()
        self._cleanup_refused = False
        self._lease_token = uuid.uuid4().hex
        self._entered = False
        self._closed = False
        self._closing = False
        self._operation_lock = threading.RLock()
        self._children: set[subprocess.Popen[str]] = set()
        self._previous_handlers: dict[int, signal.Handlers] = {}
        self._pending_signal: tuple[int, FrameType | None] | None = None
        self._handling_signal = False

    @classmethod
    def managed_root(
        cls, temporary_root: str | Path | None = None, *, create: bool
    ) -> Path:
        raw_root = (
            Path(temporary_root)
            if temporary_root is not None
            else Path(tempfile.gettempdir())
        )
        try:
            temporary_root_path = raw_root.expanduser().resolve(strict=True)
        except (FileNotFoundError, OSError) as error:
            raise ScratchWorkspaceSafetyError(
                f"platform temporary root is unavailable: {raw_root}"
            ) from error
        # The platform temporary root is commonly ``/tmp`` (mode 01777), so it
        # cannot itself be private.  It is only a parent: the toolkit-owned child
        # below is the security boundary and must be private/no-follow.  Refusing a
        # normal shared system temp directory would make the default runner unusable
        # on Linux while buying no additional protection for that child boundary.
        _require_directory(temporary_root_path, "platform temporary root")
        root = temporary_root_path / MANAGED_ROOT_NAME
        try:
            status = root.lstat()
        except FileNotFoundError:
            if not create:
                return root
            with contextlib.suppress(FileExistsError):
                root.mkdir(mode=0o700)
        else:
            if stat.S_ISLNK(status.st_mode) or _is_reparse_point(status):
                raise ScratchWorkspaceSafetyError(
                    "managed scratch root is a symlink or reparse point"
                )
        _is_secure_directory(root, "managed scratch root")
        if root.parent != temporary_root_path:
            raise ScratchWorkspaceSafetyError(
                "managed scratch root escaped its temporary root"
            )
        return root

    @classmethod
    def recover_stale(
        cls,
        temporary_root: str | Path | None = None,
        *,
        source: str | Path | None = None,
    ) -> RecoveryReport:
        """Reap stale, validly marked workspaces for one exact source repository.

        Without source identity there is no authority to identify another repo's
        residue, so this method deliberately preserves every candidate.
        """

        if source is None:
            root = cls.managed_root(temporary_root, create=False)
            if not root.exists():
                return RecoveryReport()
            return RecoveryReport(preserved=tuple(root.iterdir()))
        identity = _resolve_repository_identity(Path(source))
        cls._ensure_temp_root_is_external(temporary_root, identity)
        root = cls.managed_root(temporary_root, create=False)
        if not root.exists():
            return RecoveryReport()
        return cls._recover_for_identity(root, identity)

    @staticmethod
    def _ensure_temp_root_is_external(
        temporary_root: str | Path | None, identity: RepositoryIdentity
    ) -> None:
        raw_root = (
            Path(temporary_root)
            if temporary_root is not None
            else Path(tempfile.gettempdir())
        )
        try:
            resolved_root = raw_root.expanduser().resolve(strict=True)
        except (FileNotFoundError, OSError) as error:
            raise ScratchWorkspaceSafetyError(
                f"platform temporary root is unavailable: {raw_root}"
            ) from error
        for candidate in (resolved_root, resolved_root / MANAGED_ROOT_NAME):
            for protected in (identity.root, identity.common_dir):
                try:
                    candidate.relative_to(protected)
                except ValueError:
                    continue
                raise ScratchWorkspaceSafetyError(
                    "managed temporary root must stay outside the source repository and Git data"
                )

    @classmethod
    def _recover_for_identity(
        cls, root: Path, identity: RepositoryIdentity
    ) -> RecoveryReport:
        root_fd = _open_directory(root, "managed scratch root")
        reaped: list[Path] = []
        preserved: list[Path] = []
        try:
            names = os.listdir(root_fd)
            for name in names:
                candidate = root / name
                if not name.startswith((WORKSPACE_PREFIX, DELETING_PREFIX)):
                    preserved.append(candidate)
                    continue
                try:
                    marker = cls._read_marker(root_fd, name, identity)
                    if not cls._marker_belongs_to_current_user(marker):
                        raise ScratchWorkspaceSafetyError(
                            "marker belongs to another user"
                        )
                    if cls._lease_is_live(marker):
                        raise ScratchWorkspaceSafetyError("marker lease is still live")
                    cls._delete_candidate(root_fd, root, name, marker, identity)
                except ScratchWorkspaceSafetyError:
                    # A marker is the deletion authority.  Even an empty,
                    # managed-looking directory without one is foreign/ambiguous
                    # data and must survive recovery unchanged.
                    preserved.append(candidate)
                else:
                    reaped.append(candidate)
        finally:
            os.close(root_fd)
        return RecoveryReport(tuple(reaped), tuple(preserved))

    @staticmethod
    def _marker_belongs_to_current_user(marker: dict[str, object]) -> bool:
        return marker.get("creator_principal") == _current_principal()

    @staticmethod
    def _lease_is_live(marker: dict[str, object]) -> bool:
        pid = marker.get("pid")
        if not isinstance(pid, int):
            raise ScratchWorkspaceSafetyError("workspace marker has an invalid pid")
        state = _process_state(pid)
        if not state.alive:
            return False
        # A live PID with an unknown creation identity remains live conservatively.
        return state.identity is None or state.identity == marker.get(
            "process_identity"
        )

    @classmethod
    def _live_owner_lease_exists(
        cls, root_fd: int, identity: RepositoryIdentity, owner: str
    ) -> bool:
        """Keep a quarantined-but-live lease from opening a second owner clone."""

        for name in os.listdir(root_fd):
            if not name.startswith((WORKSPACE_PREFIX, DELETING_PREFIX)):
                continue
            try:
                marker = cls._read_marker(root_fd, name, identity)
            except ScratchWorkspaceSafetyError:
                continue
            if marker.get("owner") == owner and cls._lease_is_live(marker):
                return True
        return False

    @staticmethod
    def _owner_quarantine_exists(root_fd: int, workspace_name: str) -> bool:
        """Treat an unprovable quarantine as an occupied owner lease.

        A cleanup can be interrupted after the deterministic owner directory was
        renamed.  If its marker is then damaged, allocating the now-free normal
        name would silently give one live owner a second clone.  The safe
        response is a bounded refusal for this exact deterministic quarantine,
        not deleting ambiguous temporary data.
        """

        prefix = f"{DELETING_PREFIX}{workspace_name}-"
        return any(name.startswith(prefix) for name in os.listdir(root_fd))

    @classmethod
    def _read_marker(
        cls, root_fd: int, name: str, expected_identity: RepositoryIdentity | None
    ) -> dict[str, object]:
        workspace_fd = _open_child_directory(root_fd, name, "workspace candidate")
        try:
            marker, _ = cls._read_marker_in_workspace(
                workspace_fd, name, expected_identity
            )
        finally:
            os.close(workspace_fd)
        return marker

    @classmethod
    def _read_marker_in_workspace(
        cls,
        workspace_fd: int,
        name: str,
        expected_identity: RepositoryIdentity | None,
    ) -> tuple[dict[str, object], os.stat_result | None]:
        """Read one marker and bind it to the already-open checkout directory."""

        names = set(os.listdir(workspace_fd))
        deleting = name.startswith(DELETING_PREFIX)
        if LEASE_FILENAME not in names or (CHECKOUT_NAME not in names and not deleting):
            raise ScratchWorkspaceSafetyError(
                "workspace candidate is missing its marker or checkout boundary"
            )
        checkout_status: os.stat_result | None = None
        if CHECKOUT_NAME in names:
            try:
                checkout_status = os.stat(
                    CHECKOUT_NAME, dir_fd=workspace_fd, follow_symlinks=False
                )
            except OSError as error:
                raise ScratchWorkspaceSafetyError(
                    "workspace checkout boundary is unavailable"
                ) from error
            if not stat.S_ISDIR(checkout_status.st_mode) or _is_reparse_point(
                checkout_status
            ):
                raise ScratchWorkspaceSafetyError(
                    "workspace checkout boundary changed type"
                )
        marker = _read_marker_from_workspace_fd(workspace_fd)
        cls._validate_marker(marker, name, expected_identity, checkout_status)

        temporary_name = f".{LEASE_FILENAME}.{marker['lease_token']}.tmp"
        allowed = {LEASE_FILENAME, temporary_name}
        if CHECKOUT_NAME in names:
            allowed.add(CHECKOUT_NAME)
        unexpected = names - allowed
        if unexpected:
            raise ScratchWorkspaceSafetyError(
                "workspace candidate has unexpected deletion-boundary entries: "
                + ", ".join(sorted(unexpected))
            )
        if temporary_name in names:
            cls._assert_marker_publish_link(workspace_fd, temporary_name)
        return marker, checkout_status

    @staticmethod
    def _assert_marker_publish_link(workspace_fd: int, temporary_name: str) -> None:
        """Accept only the crash residue of the marker's atomic link publication."""

        marker_status = os.stat(
            LEASE_FILENAME, dir_fd=workspace_fd, follow_symlinks=False
        )
        temporary_status = os.stat(
            temporary_name, dir_fd=workspace_fd, follow_symlinks=False
        )
        if (
            not stat.S_ISREG(temporary_status.st_mode)
            or _is_reparse_point(temporary_status)
            or marker_status.st_dev != temporary_status.st_dev
            or marker_status.st_ino != temporary_status.st_ino
            or marker_status.st_nlink < 2
        ):
            raise ScratchWorkspaceSafetyError(
                "workspace marker publication residue is unsafe"
            )

    @classmethod
    def _validate_marker(
        cls,
        marker: dict[str, object],
        name: str,
        expected_identity: RepositoryIdentity | None,
        checkout_status: os.stat_result | None,
    ) -> None:

        required: dict[str, type[object] | tuple[type[object], ...]] = {
            "format": str,
            "workspace_id": str,
            "lease_token": str,
            "creator_principal": str,
            "source_repository": str,
            "source_common_dir": str,
            "source_root_device": int,
            "source_root_inode": int,
            "source_common_device": int,
            "source_common_inode": int,
            "owner": str,
            "pid": int,
            "process_identity": str,
            "base_ref": str,
            "checkout_device": int,
            "checkout_inode": int,
        }
        for field, expected_type in required.items():
            if not isinstance(marker.get(field), expected_type):
                raise ScratchWorkspaceSafetyError(
                    f"workspace marker has no valid {field!r} field"
                )
        if marker["format"] != FORMAT or not OWNER_PATTERN.fullmatch(
            str(marker["owner"])
        ):
            raise ScratchWorkspaceSafetyError(
                "workspace marker belongs to another format or owner"
            )
        workspace_id = str(marker["workspace_id"])
        token = str(marker["lease_token"])
        if not LEASE_TOKEN_PATTERN.fullmatch(token) or not SHA_PATTERN.fullmatch(
            str(marker["base_ref"])
        ):
            raise ScratchWorkspaceSafetyError(
                "workspace marker has invalid lease or base ref"
            )
        deleting_name = f"{DELETING_PREFIX}{workspace_id}-{token}"
        if name not in {workspace_id, deleting_name} or not workspace_id.startswith(
            WORKSPACE_PREFIX
        ):
            raise ScratchWorkspaceSafetyError(
                "workspace marker does not match its directory name"
            )
        if expected_identity is not None and not cls._marker_matches_identity(
            marker, expected_identity
        ):
            raise ScratchWorkspaceSafetyError(
                "workspace marker belongs to another repository"
            )
        if checkout_status is not None and (
            marker["checkout_device"] != checkout_status.st_dev
            or marker["checkout_inode"] != checkout_status.st_ino
        ):
            raise ScratchWorkspaceSafetyError(
                "workspace checkout changed after marker allocation"
            )

    @staticmethod
    def _marker_matches_identity(
        marker: dict[str, object], identity: RepositoryIdentity
    ) -> bool:
        return (
            marker["source_repository"] == str(identity.root)
            and marker["source_common_dir"] == str(identity.common_dir)
            and marker["source_root_device"] == identity.root_device
            and marker["source_root_inode"] == identity.root_inode
            and marker["source_common_device"] == identity.common_device
            and marker["source_common_inode"] == identity.common_inode
        )

    @classmethod
    def _delete_candidate(
        cls,
        root_fd: int,
        root: Path,
        name: str,
        marker: dict[str, object],
        identity: RepositoryIdentity,
    ) -> None:
        """Rename then remove one proven candidate without following links.

        The rename makes the candidate unreachable by its old name before the
        second marker check and fd-relative recursive deletion.  Symlinks *inside*
        the cloned repository are unlinked as leaves and are never followed.
        """

        current = cls._read_marker(root_fd, name, identity)
        if current != marker or not cls._marker_belongs_to_current_user(current):
            raise ScratchWorkspaceSafetyError("workspace lease changed before cleanup")
        deleting_name = (
            f"{DELETING_PREFIX}{marker['workspace_id']}-{marker['lease_token']}"
        )
        if name != deleting_name:
            try:
                os.rename(name, deleting_name, src_dir_fd=root_fd, dst_dir_fd=root_fd)
            except OSError as error:
                raise ScratchWorkspaceSafetyError(
                    "cannot quarantine workspace for cleanup"
                ) from error
        quarantine_fd = _open_child_directory(
            root_fd, deleting_name, "quarantined workspace"
        )
        try:
            quarantined, _ = cls._read_marker_in_workspace(
                quarantine_fd, deleting_name, identity
            )
            if quarantined != marker:
                raise ScratchWorkspaceSafetyError(
                    "workspace lease changed during cleanup"
                )
            try:
                checkout_status = os.stat(
                    CHECKOUT_NAME,
                    dir_fd=quarantine_fd,
                    follow_symlinks=False,
                )
            except FileNotFoundError:
                checkout_status = None
            if checkout_status is not None:
                if not stat.S_ISDIR(checkout_status.st_mode) or _is_reparse_point(
                    checkout_status
                ):
                    raise ScratchWorkspaceSafetyError(
                        "quarantined checkout boundary changed type before cleanup"
                    )
                # Keep the lease marker outside this recursive operation.  If
                # removal fails halfway through (readonly tree, I/O error, crash),
                # the exact marker remains available for a source-bound recovery.
                cls._remove_directory_tree(
                    quarantine_fd, CHECKOUT_NAME, checkout_status
                )
            marker_after = _read_marker_from_workspace_fd(quarantine_fd)
            if marker_after != marker:
                raise ScratchWorkspaceSafetyError(
                    "workspace lease changed while its checkout was removed"
                )
            temporary_name = f".{LEASE_FILENAME}.{marker['lease_token']}.tmp"
            remaining = set(os.listdir(quarantine_fd))
            if remaining - {LEASE_FILENAME, temporary_name}:
                raise ScratchWorkspaceSafetyError(
                    "quarantined workspace retained unexpected boundary entries"
                )
            if temporary_name in remaining:
                cls._assert_marker_publish_link(quarantine_fd, temporary_name)
                os.unlink(temporary_name, dir_fd=quarantine_fd)
            os.unlink(LEASE_FILENAME, dir_fd=quarantine_fd)
            with contextlib.suppress(OSError):
                os.fsync(quarantine_fd)
        except OSError as error:
            # Keep the quarantined, marker-bound lease in place.  A caller can
            # report `cleanup-refused`, retry this exact owner, or let a later
            # source-bound stale recovery reap it; never pretend it was released.
            raise ScratchWorkspaceSafetyError(
                "cannot remove quarantined managed workspace"
            ) from error
        else:
            quarantine_status = os.fstat(quarantine_fd)
            try:
                current = os.stat(deleting_name, dir_fd=root_fd, follow_symlinks=False)
            except OSError as error:
                raise ScratchWorkspaceSafetyError(
                    "quarantined workspace disappeared before final cleanup"
                ) from error
            if (
                not stat.S_ISDIR(current.st_mode)
                or _is_reparse_point(current)
                or current.st_dev != quarantine_status.st_dev
                or current.st_ino != quarantine_status.st_ino
            ):
                raise ScratchWorkspaceSafetyError(
                    "quarantined workspace changed before final cleanup"
                )
            try:
                os.rmdir(deleting_name, dir_fd=root_fd)
            except OSError as error:
                raise ScratchWorkspaceSafetyError(
                    f"managed workspace remained after cleanup: {root / name}"
                ) from error
        finally:
            os.close(quarantine_fd)

    @classmethod
    def _remove_directory_tree(
        cls,
        parent_fd: int,
        name: str,
        expected_status: os.stat_result,
    ) -> None:
        """Remove one pinned directory tree without following a swapped name."""

        if not stat.S_ISDIR(expected_status.st_mode) or _is_reparse_point(
            expected_status
        ):
            raise ScratchWorkspaceSafetyError(
                "unsafe managed directory deletion target"
            )
        cls._grant_directory_access(parent_fd, name, expected_status)
        directory_fd = _open_child_directory(parent_fd, name, "managed deletion target")
        try:
            opened = os.fstat(directory_fd)
            if (
                opened.st_dev != expected_status.st_dev
                or opened.st_ino != expected_status.st_ino
            ):
                raise ScratchWorkspaceSafetyError(
                    "managed deletion target changed before recursive cleanup"
                )
            if os.name != "nt":
                os.fchmod(directory_fd, 0o700)
            for child_name in os.listdir(directory_fd):
                try:
                    child_status = os.stat(
                        child_name, dir_fd=directory_fd, follow_symlinks=False
                    )
                except FileNotFoundError:
                    continue
                if stat.S_ISDIR(child_status.st_mode) and not _is_reparse_point(
                    child_status
                ):
                    cls._remove_directory_tree(directory_fd, child_name, child_status)
                    continue
                try:
                    os.unlink(child_name, dir_fd=directory_fd)
                except IsADirectoryError as error:
                    raise ScratchWorkspaceSafetyError(
                        "managed deletion entry changed type during cleanup"
                    ) from error
            current = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
            if (
                not stat.S_ISDIR(current.st_mode)
                or _is_reparse_point(current)
                or current.st_dev != opened.st_dev
                or current.st_ino != opened.st_ino
            ):
                raise ScratchWorkspaceSafetyError(
                    "managed deletion target changed before final removal"
                )
            os.rmdir(name, dir_fd=parent_fd)
        finally:
            os.close(directory_fd)

    @staticmethod
    def _grant_directory_access(
        parent_fd: int, name: str, expected_status: os.stat_result
    ) -> None:
        """Recover owner access to a marker-bound, quarantined directory.

        This is used only after the workspace has been atomically moved below
        its managed `.deleting-*` boundary.  The current no-follow inode must
        still equal the validated marker-bound inode; a swap turns into a
        fail-closed error before recursive deletion can begin.
        """

        current = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        if (
            not stat.S_ISDIR(current.st_mode)
            or _is_reparse_point(current)
            or current.st_dev != expected_status.st_dev
            or current.st_ino != expected_status.st_ino
        ):
            raise ScratchWorkspaceSafetyError(
                "managed deletion directory changed before permission recovery"
            )
        if os.name != "nt":
            os.chmod(name, 0o700, dir_fd=parent_fd, follow_symlinks=False)

    def __enter__(self) -> ScratchWorkspace:
        if self._closed:
            raise ScratchWorkspaceError("a closed workspace owner cannot be reused")
        if self._entered:
            return self
        if threading.current_thread() is not threading.main_thread():
            raise ScratchWorkspaceSafetyError(
                "managed workspace signal cleanup requires the main thread"
            )
        identity = _resolve_repository_identity(self.source)
        base_ref = _git_output(
            [
                "-C",
                str(identity.root),
                "rev-parse",
                "--verify",
                f"{self.ref}^{{commit}}",
            ],
            label="resolve exact source ref",
        )
        if not SHA_PATTERN.fullmatch(base_ref):
            raise ScratchWorkspaceSafetyError(
                "Git did not return an exact full commit ref"
            )
        process = _process_state(os.getpid())
        if not process.alive or process.identity is None:
            raise ScratchWorkspaceSafetyError(
                "cannot prove this owner's process creation identity"
            )
        self._identity = identity
        self._ensure_temp_root_is_external(self.temporary_root, identity)
        self._base_ref = base_ref
        self._process_identity = process.identity
        self._workspace_name = _workspace_name(identity, self.owner)
        self._recovery_report = self.recover_stale(
            self.temporary_root, source=identity.root
        )
        self._install_signal_handlers()
        self._entered = True
        return self

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> bool:
        self.close()
        return False

    @property
    def workspace_path(self) -> Path:
        self._ensure_allocated()
        assert self._workspace_path is not None
        return self._workspace_path

    @property
    def checkout_path(self) -> Path:
        self._ensure_allocated()
        assert self._checkout_path is not None
        return self._checkout_path

    @property
    def allocated_path(self) -> Path | None:
        """The path allocated during this owner context, retained for CLI reporting."""

        return self._allocated_path

    @property
    def recovery_report(self) -> RecoveryReport:
        return self._recovery_report

    @property
    def base_ref(self) -> str:
        if self._base_ref is None:
            raise ScratchWorkspaceError(
                "enter ScratchWorkspace before reading its base ref"
            )
        return self._base_ref

    def _ensure_allocated(self) -> None:
        if not self._entered:
            raise ScratchWorkspaceError(
                "enter ScratchWorkspace before allocating a probe checkout"
            )
        if self._closed:
            raise ScratchWorkspaceError("workspace owner is already closed")
        if self._workspace_path is not None:
            return
        assert self._identity is not None
        assert self._base_ref is not None
        assert self._process_identity is not None
        assert self._workspace_name is not None
        root = self.managed_root(self.temporary_root, create=True)
        root_fd = _open_directory(root, "managed scratch root")
        created = False
        workspace_fd: int | None = None
        checkout_fd: int | None = None
        try:
            if self._owner_quarantine_exists(root_fd, self._workspace_name):
                raise ScratchWorkspaceSafetyError(
                    "owner workspace quarantine remains and cannot be safely replaced"
                )
            if self._live_owner_lease_exists(root_fd, self._identity, self.owner):
                raise ScratchWorkspaceSafetyError(
                    "this live owner already has a managed workspace; reuse its context"
                )
            try:
                os.mkdir(self._workspace_name, mode=0o700, dir_fd=root_fd)
                created = True
            except FileExistsError as error:
                # A matching live lease proves another object/process already owns
                # this logical boundary.  A stale matching lease was recovered at
                # entry; an unprovable one is deliberately preserved.
                try:
                    marker = self._read_marker(
                        root_fd, self._workspace_name, self._identity
                    )
                except ScratchWorkspaceSafetyError:
                    raise ScratchWorkspaceSafetyError(
                        "owner workspace already exists but cannot be safely claimed"
                    ) from error
                if marker.get("owner") == self.owner and self._lease_is_live(marker):
                    raise ScratchWorkspaceSafetyError(
                        "this live owner already has a managed workspace; reuse its context"
                    ) from error
                raise ScratchWorkspaceSafetyError(
                    "owner workspace already exists and is not safe to replace"
                ) from error
            self._workspace_path = root / self._workspace_name
            self._checkout_path = self._workspace_path / CHECKOUT_NAME
            self._allocated_path = self._workspace_path
            workspace_fd = _open_child_directory(
                root_fd, self._workspace_name, "new workspace candidate"
            )
            os.mkdir(CHECKOUT_NAME, mode=0o700, dir_fd=workspace_fd)
            checkout_fd = _open_child_directory(
                workspace_fd, CHECKOUT_NAME, "new workspace checkout"
            )
            checkout_status = os.fstat(checkout_fd)
            self._checkout_device = checkout_status.st_dev
            self._checkout_inode = checkout_status.st_ino
            self._write_marker(root_fd)
            self._owned_root_fd = os.dup(root_fd)
            self._owned_workspace_fd = os.dup(workspace_fd)
            self._owned_checkout_fd = os.dup(checkout_fd)
        except BaseException:
            # A successful atomic marker write proves this is our lease and uses the
            # normal validated removal path.  A write that failed before publishing
            # a marker can leave only the empty directory we just created, which is
            # safe to remove without broad cleanup.  Any nonempty/changed candidate
            # is deliberately preserved for a later fail-closed recovery pass.
            if created:
                with contextlib.suppress(ScratchWorkspaceError):
                    self._remove_own_workspace()
                if workspace_fd is not None:
                    with contextlib.suppress(OSError):
                        os.rmdir(CHECKOUT_NAME, dir_fd=workspace_fd)
                    try:
                        workspace_status = os.fstat(workspace_fd)
                        current_status = os.stat(
                            self._workspace_name,
                            dir_fd=root_fd,
                            follow_symlinks=False,
                        )
                    except OSError:
                        pass
                    else:
                        if (
                            stat.S_ISDIR(current_status.st_mode)
                            and not _is_reparse_point(current_status)
                            and current_status.st_dev == workspace_status.st_dev
                            and current_status.st_ino == workspace_status.st_ino
                        ):
                            with contextlib.suppress(OSError):
                                os.rmdir(self._workspace_name, dir_fd=root_fd)
                try:
                    os.stat(
                        self._workspace_name,
                        dir_fd=root_fd,
                        follow_symlinks=False,
                    )
                except FileNotFoundError:
                    self._workspace_path = None
                    self._checkout_path = None
                    self._checkout_device = None
                    self._checkout_inode = None
                else:
                    self._cleanup_refused = True
            if workspace_fd is not None:
                os.close(workspace_fd)
            if checkout_fd is not None:
                os.close(checkout_fd)
            self._close_owned_descriptors()
            os.close(root_fd)
            raise
        if workspace_fd is not None:
            os.close(workspace_fd)
        if checkout_fd is not None:
            os.close(checkout_fd)
        os.close(root_fd)
        try:
            self._clone_exact_ref()
        except BaseException:
            with contextlib.suppress(ScratchWorkspaceSafetyError):
                self._remove_own_workspace()
            if self._workspace_path is not None:
                self._cleanup_refused = True
            raise

    def _marker_payload(self) -> dict[str, object]:
        assert self._identity is not None
        assert self._base_ref is not None
        assert self._process_identity is not None
        assert self._workspace_name is not None
        assert self._checkout_device is not None
        assert self._checkout_inode is not None
        return {
            "format": FORMAT,
            "workspace_id": self._workspace_name,
            "lease_token": self._lease_token,
            "creator_principal": _current_principal(),
            "source_repository": str(self._identity.root),
            "source_common_dir": str(self._identity.common_dir),
            "source_root_device": self._identity.root_device,
            "source_root_inode": self._identity.root_inode,
            "source_common_device": self._identity.common_device,
            "source_common_inode": self._identity.common_inode,
            "owner": self.owner,
            "pid": os.getpid(),
            "process_identity": self._process_identity,
            "base_ref": self._base_ref,
            "checkout_device": self._checkout_device,
            "checkout_inode": self._checkout_inode,
        }

    def _write_marker(self, root_fd: int) -> None:
        assert self._workspace_name is not None
        workspace_fd = _open_child_directory(
            root_fd, self._workspace_name, "workspace candidate"
        )
        payload = json.dumps(
            self._marker_payload(), sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        temporary_name = f".{LEASE_FILENAME}.{self._lease_token}.tmp"
        try:
            descriptor = os.open(
                temporary_name,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0),
                0o600,
                dir_fd=workspace_fd,
            )
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
            # Publishing through a hard link is atomic and refuses an existing
            # destination.  ``rename`` would silently replace a marker planted by
            # another process between our empty-directory allocation and publish.
            os.link(
                temporary_name,
                LEASE_FILENAME,
                src_dir_fd=workspace_fd,
                dst_dir_fd=workspace_fd,
                follow_symlinks=False,
            )
            os.unlink(temporary_name, dir_fd=workspace_fd)
            with contextlib.suppress(OSError):
                os.fsync(workspace_fd)
        except OSError as error:
            with contextlib.suppress(OSError):
                os.unlink(temporary_name, dir_fd=workspace_fd)
            raise ScratchWorkspaceError(
                "cannot create workspace lease marker"
            ) from error
        except BaseException:
            # SIGINT/SIGTERM can arrive after the private staging file exists but
            # before publication.  It is our exact name inside the open workspace,
            # so remove it before the allocation rollback decides whether the
            # freshly-created candidate is empty.
            with contextlib.suppress(OSError):
                os.unlink(temporary_name, dir_fd=workspace_fd)
            raise
        finally:
            os.close(workspace_fd)

    def _clone_exact_ref(self) -> None:
        assert self._identity is not None
        assert self._base_ref is not None
        with self._pinned_checkout(allow_creating=True) as checkout_fd:
            self._run_checked(
                [
                    "git",
                    "-c",
                    "core.symlinks=true",
                    "clone",
                    "--local",
                    "--no-hardlinks",
                    "--no-checkout",
                    "--",
                    str(self._identity.root),
                    ".",
                ],
                label="local clone",
                cwd_fd=checkout_fd,
            )
            self._git_checked(
                ["config", "core.symlinks", "true"],
                label="configure clone symlinks",
                checkout_fd=checkout_fd,
            )
            self._git_checked(
                ["checkout", "--detach", self._base_ref],
                label="checkout exact source ref",
                checkout_fd=checkout_fd,
            )
            if (
                self._git_checked(
                    ["rev-parse", "HEAD"],
                    label="verify exact checkout ref",
                    checkout_fd=checkout_fd,
                )
                != self._base_ref
            ):
                raise ScratchWorkspaceError(
                    "checkout did not resolve to the requested exact base ref"
                )
            self._verify_tracked_symlinks(checkout_fd)

    def _verify_tracked_symlinks(self, checkout_fd: int) -> None:
        listing = self._git_checked(
            ["ls-files", "-s", "-z"],
            label="inspect tracked symlinks",
            checkout_fd=checkout_fd,
        )
        for record in listing.split("\0"):
            if not record:
                continue
            metadata, relative = record.split("\t", 1)
            if metadata.split(maxsplit=1)[0] != "120000":
                continue
            try:
                status = os.stat(relative, dir_fd=checkout_fd, follow_symlinks=False)
            except OSError as error:
                raise ScratchWorkspaceError(
                    f"clone did not preserve tracked symlink contract: {relative}"
                ) from error
            if not stat.S_ISLNK(status.st_mode) and not _is_reparse_point(status):
                raise ScratchWorkspaceError(
                    f"clone did not preserve tracked symlink contract: {relative}"
                )

    def _git_checked(
        self,
        arguments: Sequence[str],
        *,
        label: str,
        checkout_fd: int | None = None,
    ) -> str:
        if checkout_fd is None:
            with self._pinned_checkout() as pinned_checkout_fd:
                return self._git_checked(
                    arguments, label=label, checkout_fd=pinned_checkout_fd
                )
        completed = self._run_checked(
            ["git", "-c", f"core.hooksPath={os.devnull}", *arguments],
            label=label,
            cwd_fd=checkout_fd,
        )
        return completed.stdout.strip()

    def _run_checked(
        self, command: Sequence[str], *, label: str, cwd_fd: int | None = None
    ) -> subprocess.CompletedProcess[str]:
        completed = self._run_child(
            command,
            cwd=None,
            cwd_fd=cwd_fd,
            timeout=None,
            environment=_isolated_git_environment(),
        )
        if completed.returncode:
            detail = (
                completed.stderr.strip()
                or completed.stdout.strip()
                or "no command output"
            )
            raise ScratchWorkspaceError(f"{label} failed: {detail}")
        return completed

    def _run_child(
        self,
        command: Sequence[str],
        *,
        cwd: Path | None,
        cwd_fd: int | None = None,
        timeout: float | None,
        environment: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        """Run an argv below a short-lived POSIX process-group supervisor.

        The supervisor keeps the process-group identifier live until it has
        terminated ordinary descendants.  This avoids the unsafe pattern of
        reaping a command first and later calling ``killpg(command.pid, ...)``
        after that number might identify an unrelated group.  It also directs
        output to owned temporary files, so a background probe cannot hold the
        parent pipe open forever.  Windows has no equivalent stdlib job-object
        primitive, so it deliberately uses the bounded direct fallback below.
        """
        if not command or not all(isinstance(part, str) and part for part in command):
            raise ScratchWorkspaceSafetyError(
                "probe command must be a non-empty argv sequence"
            )
        if cwd is not None and cwd_fd is not None:
            raise ScratchWorkspaceSafetyError(
                "a child may receive either a pathname cwd or a pinned cwd, not both"
            )
        child_cwd: Path | str | None = cwd
        pass_fds: tuple[int, ...] = ()
        preexec_fn: object | None = None
        if cwd_fd is not None:
            if os.name == "nt":
                raise ScratchWorkspaceSafetyError(
                    "this platform cannot pin a managed child cwd by descriptor"
                )
            # macOS exposes `/dev/fd`, but `Popen(cwd=/dev/fd/N)` resolves before
            # its descriptor inheritance in some Python builds.  `fchdir` runs in
            # the forked child on the already-open directory, so no mutable
            # pathname participates in the destructive command's cwd selection.
            child_cwd = None
            pass_fds = (cwd_fd,)

            def enter_pinned_directory() -> None:
                os.fchdir(cwd_fd)

            preexec_fn = enter_pinned_directory
        if os.name == "nt":
            return self._run_direct_child(
                command,
                child_cwd=child_cwd,
                pass_fds=pass_fds,
                preexec_fn=preexec_fn,
                timeout=timeout,
                environment=environment,
            )

        with (
            tempfile.TemporaryFile(mode="w+b") as stdout_file,
            tempfile.TemporaryFile(mode="w+b") as stderr_file,
        ):
            status_read, status_write = os.pipe()
            liveness_read, liveness_write = os.pipe()
            process: subprocess.Popen[str] | None = None
            try:
                os.set_blocking(status_read, False)
                supervisor_command = [
                    sys.executable,
                    "-I",
                    "-c",
                    _POSIX_SUPERVISOR,
                    str(status_write),
                    str(stdout_file.fileno()),
                    str(stderr_file.fileno()),
                    str(liveness_read),
                    *command,
                ]
                try:
                    process = subprocess.Popen(
                        supervisor_command,
                        cwd=child_cwd,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        text=True,
                        start_new_session=True,
                        shell=False,
                        pass_fds=(
                            *pass_fds,
                            status_write,
                            liveness_read,
                            stdout_file.fileno(),
                            stderr_file.fileno(),
                        ),
                        env=environment,
                        preexec_fn=preexec_fn,
                    )
                except OSError as error:
                    raise ScratchWorkspaceError(
                        f"cannot start probe command: {error}"
                    ) from error
                finally:
                    os.close(status_write)
                    status_write = -1
                    os.close(liveness_read)
                    liveness_read = -1
                self._children.add(process)
                payload = self._wait_for_supervisor_result(
                    process, status_read, timeout
                )
                if "spawn_error" in payload:
                    raise ScratchWorkspaceError(
                        f"cannot start probe command: {payload['spawn_error']}"
                    )
                returncode = payload.get("returncode")
                if not isinstance(returncode, int):
                    raise ScratchWorkspaceSafetyError(
                        "managed command supervisor returned an invalid result"
                    )
                try:
                    process.wait(timeout=_DELETE_WAIT_SECONDS)
                except subprocess.TimeoutExpired as error:
                    self._terminate_child(process)
                    raise ScratchWorkspaceSafetyError(
                        "managed command supervisor did not stop after publishing its result"
                    ) from error
                stdout_file.seek(0)
                stderr_file.seek(0)
                return subprocess.CompletedProcess(
                    list(command),
                    returncode,
                    stdout_file.read().decode("utf-8", errors="replace"),
                    stderr_file.read().decode("utf-8", errors="replace"),
                )
            finally:
                if status_write != -1:
                    with contextlib.suppress(OSError):
                        os.close(status_write)
                if liveness_read != -1:
                    with contextlib.suppress(OSError):
                        os.close(liveness_read)
                with contextlib.suppress(OSError):
                    os.close(liveness_write)
                with contextlib.suppress(OSError):
                    os.close(status_read)
                if process is not None and process.poll() is not None:
                    self._children.discard(process)

    def _wait_for_supervisor_result(
        self,
        process: subprocess.Popen[str],
        status_read: int,
        timeout: float | None,
    ) -> dict[str, object]:
        """Wait for the supervisor's private one-line result without pipe EOF."""

        deadline = time.monotonic() + timeout if timeout is not None else None
        buffer = bytearray()
        while True:
            remaining = None if deadline is None else deadline - time.monotonic()
            if remaining is not None and remaining <= 0:
                self._terminate_child(process)
                raise subprocess.TimeoutExpired([], timeout)
            wait_for = 0.05 if remaining is None else min(0.05, remaining)
            readable, _, _ = select.select([status_read], [], [], wait_for)
            if readable:
                try:
                    chunk = os.read(status_read, 4096)
                except BlockingIOError:
                    chunk = b""
                if chunk:
                    buffer.extend(chunk)
                    if b"\n" in buffer:
                        raw, _, _ = bytes(buffer).partition(b"\n")
                        try:
                            decoded = json.loads(raw.decode("utf-8"))
                        except (UnicodeDecodeError, json.JSONDecodeError) as error:
                            raise ScratchWorkspaceSafetyError(
                                "managed command supervisor returned malformed status"
                            ) from error
                        if not isinstance(decoded, dict):
                            raise ScratchWorkspaceSafetyError(
                                "managed command supervisor returned malformed status"
                            )
                        return decoded
                elif process.poll() is not None:
                    raise ScratchWorkspaceSafetyError(
                        "managed command supervisor exited without a result"
                    )
            if process.poll() is not None:
                # The status descriptor is private to the supervisor, so a closed
                # descriptor with no well-formed result is a bounded failure, not
                # an invitation to guess about a now-reused process-group number.
                raise ScratchWorkspaceSafetyError(
                    "managed command supervisor exited without a result"
                )

    def _run_direct_child(
        self,
        command: Sequence[str],
        *,
        child_cwd: Path | str | None,
        pass_fds: tuple[int, ...],
        preexec_fn: object | None,
        timeout: float | None,
        environment: dict[str, str] | None,
    ) -> subprocess.CompletedProcess[str]:
        """Conservative non-POSIX fallback; descriptor pinning is unavailable."""

        try:
            process = subprocess.Popen(
                list(command),
                cwd=child_cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                start_new_session=os.name != "nt",
                shell=False,
                pass_fds=pass_fds,
                env=environment,
                preexec_fn=preexec_fn,
            )
        except OSError as error:
            raise ScratchWorkspaceError(
                f"cannot start probe command: {error}"
            ) from error
        self._children.add(process)
        try:
            stdout, stderr = process.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            self._terminate_child(process)
            stdout, stderr = process.communicate()
            raise
        finally:
            if process.poll() is not None:
                self._children.discard(process)
        return subprocess.CompletedProcess(
            list(command), process.returncode, stdout, stderr
        )

    def _terminate_child(self, process: subprocess.Popen[str]) -> None:
        if os.name != "nt" and process.poll() is None:
            self._signal_process_group(process.pid, signal.SIGTERM)
        elif os.name == "nt" and process.poll() is None:
            with contextlib.suppress(ProcessLookupError, OSError):
                process.terminate()
        if process.poll() is not None:
            return
        try:
            process.wait(timeout=_DELETE_WAIT_SECONDS)
        except subprocess.TimeoutExpired:
            if os.name != "nt":
                self._signal_process_group(process.pid, signal.SIGKILL)
            else:
                with contextlib.suppress(ProcessLookupError, OSError):
                    process.kill()
            try:
                process.wait(timeout=_DELETE_WAIT_SECONDS)
            except subprocess.TimeoutExpired as error:
                raise ScratchWorkspaceSafetyError(
                    f"managed child process {process.pid} did not stop before cleanup"
                ) from error
        if process.poll() is None:
            raise ScratchWorkspaceSafetyError(
                f"managed child process {process.pid} remains live after cleanup"
            )

    @staticmethod
    def _signal_process_group(process_group: int, signum: signal.Signals) -> None:
        with contextlib.suppress(ProcessLookupError, OSError):
            os.killpg(process_group, signum)

    def _terminate_children(self) -> None:
        failure: ScratchWorkspaceSafetyError | None = None
        for child in tuple(self._children):
            try:
                self._terminate_child(child)
            except ScratchWorkspaceSafetyError as error:
                failure = failure or error
        if failure is not None:
            raise failure

    def _assert_own_marker(self, marker: dict[str, object]) -> None:
        """Prove that a validated marker belongs to this live owner object."""

        if (
            marker.get("lease_token") != self._lease_token
            or marker.get("owner") != self.owner
            or marker.get("pid") != os.getpid()
            or marker.get("process_identity") != self._process_identity
            or marker.get("base_ref") != self._base_ref
            or not self._marker_belongs_to_current_user(marker)
        ):
            raise ScratchWorkspaceSafetyError(
                "workspace lease changed while this owner was active"
            )

    @contextlib.contextmanager
    def _pinned_checkout(self, *, allow_creating: bool = False) -> Iterator[int]:
        """Yield the exact checkout directory held open across a child operation.

        The directory's device/inode is part of the owner marker.  Opening it from
        the already-open workspace descriptor and passing that descriptor to the
        child removes the check-then-use window that a path-based `git clean` would
        otherwise expose.
        """

        del (
            allow_creating
        )  # The pre-created checkout has the same boundary in both states.
        if self._workspace_path is None or self._workspace_name is None:
            raise ScratchWorkspaceError("workspace is not allocated")
        assert self._identity is not None
        if (
            self._owned_root_fd is None
            or self._owned_workspace_fd is None
            or self._owned_checkout_fd is None
        ):
            raise ScratchWorkspaceSafetyError(
                "live owner lost its pinned workspace boundary descriptors"
            )
        root_fd = os.dup(self._owned_root_fd)
        workspace_fd = os.dup(self._owned_workspace_fd)
        checkout_fd = os.dup(self._owned_checkout_fd)
        try:
            for descriptor in (root_fd, workspace_fd, checkout_fd):
                status = os.fstat(descriptor)
                if not stat.S_ISDIR(status.st_mode) or _is_reparse_point(status):
                    raise ScratchWorkspaceSafetyError(
                        "managed workspace boundary changed type"
                    )
                if os.name != "nt":
                    os.fchmod(descriptor, 0o700)
            self._restore_directory_permissions(checkout_fd)
            workspace_status = os.fstat(workspace_fd)
            current_workspace = os.stat(
                self._workspace_name, dir_fd=root_fd, follow_symlinks=False
            )
            if (
                not stat.S_ISDIR(current_workspace.st_mode)
                or _is_reparse_point(current_workspace)
                or current_workspace.st_dev != workspace_status.st_dev
                or current_workspace.st_ino != workspace_status.st_ino
            ):
                raise ScratchWorkspaceSafetyError(
                    "owned workspace changed before destructive operation"
                )
            marker, _ = self._read_marker_in_workspace(
                workspace_fd, self._workspace_name, self._identity
            )
            self._assert_own_marker(marker)
            checkout_status = os.fstat(checkout_fd)
            current_checkout = os.stat(
                CHECKOUT_NAME, dir_fd=workspace_fd, follow_symlinks=False
            )
            if (
                not stat.S_ISDIR(current_checkout.st_mode)
                or _is_reparse_point(current_checkout)
                or current_checkout.st_dev != checkout_status.st_dev
                or current_checkout.st_ino != checkout_status.st_ino
                or checkout_status.st_dev != marker["checkout_device"]
                or checkout_status.st_ino != marker["checkout_inode"]
            ):
                raise ScratchWorkspaceSafetyError(
                    "workspace checkout changed before destructive operation"
                )
            yield checkout_fd
        finally:
            os.close(checkout_fd)
            os.close(workspace_fd)
            os.close(root_fd)

    @classmethod
    def _restore_directory_permissions(cls, directory_fd: int) -> None:
        """Restore owner rwx recursively through an already-pinned checkout."""

        if os.name != "nt":
            os.fchmod(directory_fd, 0o700)
        for child_name in os.listdir(directory_fd):
            try:
                child_status = os.stat(
                    child_name, dir_fd=directory_fd, follow_symlinks=False
                )
            except FileNotFoundError:
                continue
            if not stat.S_ISDIR(child_status.st_mode) or _is_reparse_point(
                child_status
            ):
                continue
            cls._grant_directory_access(directory_fd, child_name, child_status)
            child_fd = _open_child_directory(
                directory_fd, child_name, "managed checkout directory"
            )
            try:
                opened = os.fstat(child_fd)
                if (
                    opened.st_dev != child_status.st_dev
                    or opened.st_ino != child_status.st_ino
                ):
                    raise ScratchWorkspaceSafetyError(
                        "managed checkout directory changed while restoring permissions"
                    )
                cls._restore_directory_permissions(child_fd)
            finally:
                os.close(child_fd)

    def reset(self) -> None:
        """Reset only the validated managed clone to its exact base ref."""

        self._ensure_allocated()
        assert self._base_ref is not None
        with self._pinned_checkout() as checkout_fd:
            self._git_checked(
                ["reset", "--hard", self._base_ref],
                label="reset managed workspace",
                checkout_fd=checkout_fd,
            )
            self._git_checked(
                ["clean", "-ffdx"],
                label="clean managed workspace",
                checkout_fd=checkout_fd,
            )
            if (
                self._git_checked(
                    ["rev-parse", "HEAD"],
                    label="verify reset ref",
                    checkout_fd=checkout_fd,
                )
                != self._base_ref
            ):
                raise ScratchWorkspaceError(
                    "managed workspace reset left the wrong commit"
                )

    def prepare(self, *, copy_paths: Sequence[str | Path] = ()) -> Path:
        """Reset the clone, then copy explicit owner files without dereferencing links.

        A local clone starts at committed ``HEAD``.  An implementing worker can
        therefore ask to copy only files it owns from its uncommitted source tree
        before a probe.  Every path is repository-relative; parent symlinks and
        ``..`` are refused so an overlay cannot escape either checkout.
        """

        self.reset()
        if copy_paths:
            assert self._identity is not None
            source_fd = _open_directory(self._identity.root, "source overlay root")
            try:
                source_status = os.fstat(source_fd)
                if (
                    source_status.st_dev != self._identity.root_device
                    or source_status.st_ino != self._identity.root_inode
                ):
                    raise ScratchWorkspaceSafetyError(
                        "source overlay root changed after repository identity resolution"
                    )
                with self._pinned_checkout() as checkout_fd:
                    for relative in copy_paths:
                        self._copy_owned_path(source_fd, checkout_fd, relative)
            finally:
                os.close(source_fd)
        assert self._checkout_path is not None
        return self._checkout_path

    @staticmethod
    def _overlay_parts(relative: str | Path) -> tuple[str, ...]:
        path = PurePath(relative)
        if (
            path.is_absolute()
            or not path.parts
            or any(part in {"", ".", ".."} for part in path.parts)
        ):
            raise ScratchWorkspaceSafetyError(
                "overlay paths must be safe repository-relative paths"
            )
        parts = tuple(path.parts)
        # `.git` can be a linked-worktree gitdir file.  Overlaying it would make
        # later reset/clean commands point at the source worktree's index or
        # common directory, defeating the descriptor-pinned checkout boundary.
        if parts[0].casefold() == ".git":
            raise ScratchWorkspaceSafetyError(
                "overlay paths may not replace the checkout Git administration"
            )
        return parts

    @staticmethod
    def _open_overlay_parent(
        root_fd: int,
        parts: tuple[str, ...],
        *,
        label: str,
        create: bool,
    ) -> int | None:
        """Walk only fd-relative directory components, never a checked pathname."""

        current_fd = os.dup(root_fd)
        try:
            for part in parts[:-1]:
                try:
                    status = os.stat(part, dir_fd=current_fd, follow_symlinks=False)
                except FileNotFoundError:
                    if not create:
                        os.close(current_fd)
                        return None
                    os.mkdir(part, mode=0o700, dir_fd=current_fd)
                    status = os.stat(part, dir_fd=current_fd, follow_symlinks=False)
                if (
                    stat.S_ISLNK(status.st_mode)
                    or _is_reparse_point(status)
                    or not stat.S_ISDIR(status.st_mode)
                ):
                    raise ScratchWorkspaceSafetyError(
                        f"{label} parent is not a safe directory: {part}"
                    )
                next_fd = _open_child_directory(current_fd, part, f"{label} parent")
                os.close(current_fd)
                current_fd = next_fd
            return current_fd
        except BaseException:
            with contextlib.suppress(OSError):
                os.close(current_fd)
            raise

    @classmethod
    def _copy_owned_path(
        cls, source_root_fd: int, checkout_fd: int, relative: str | Path
    ) -> None:
        parts = cls._overlay_parts(relative)
        source_parent_fd = cls._open_overlay_parent(
            source_root_fd, parts, label="source overlay", create=False
        )
        try:
            destination_parent_fd = cls._open_overlay_parent(
                checkout_fd,
                parts,
                label="destination overlay",
                create=source_parent_fd is not None,
            )
            try:
                if source_parent_fd is None:
                    if destination_parent_fd is not None:
                        cls._remove_overlay_entry(destination_parent_fd, parts[-1])
                    return
                try:
                    source_status = os.stat(
                        parts[-1], dir_fd=source_parent_fd, follow_symlinks=False
                    )
                except FileNotFoundError:
                    if destination_parent_fd is not None:
                        cls._remove_overlay_entry(destination_parent_fd, parts[-1])
                    return
                assert destination_parent_fd is not None
                cls._copy_overlay_entry(
                    source_parent_fd,
                    parts[-1],
                    source_status,
                    destination_parent_fd,
                )
            finally:
                if destination_parent_fd is not None:
                    os.close(destination_parent_fd)
        finally:
            if source_parent_fd is not None:
                os.close(source_parent_fd)

    @classmethod
    def _remove_overlay_entry(cls, parent_fd: int, name: str) -> None:
        try:
            status = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        except FileNotFoundError:
            return
        if stat.S_ISDIR(status.st_mode) and not _is_reparse_point(status):
            directory_fd = _open_child_directory(parent_fd, name, "overlay directory")
            try:
                for child in os.listdir(directory_fd):
                    cls._remove_overlay_entry(directory_fd, child)
            finally:
                os.close(directory_fd)
            os.rmdir(name, dir_fd=parent_fd)
            return
        os.unlink(name, dir_fd=parent_fd)

    @classmethod
    def _copy_overlay_entry(
        cls,
        source_parent_fd: int,
        name: str,
        source_status: os.stat_result,
        destination_parent_fd: int,
    ) -> None:
        if stat.S_ISLNK(source_status.st_mode):
            cls._remove_overlay_entry(destination_parent_fd, name)
            os.symlink(
                os.readlink(name, dir_fd=source_parent_fd),
                name,
                dir_fd=destination_parent_fd,
            )
            return
        if stat.S_ISREG(source_status.st_mode):
            cls._copy_overlay_file(
                source_parent_fd, name, source_status, destination_parent_fd
            )
            return
        if not stat.S_ISDIR(source_status.st_mode) or _is_reparse_point(source_status):
            raise ScratchWorkspaceSafetyError(
                f"owned overlay path has an unsafe type: {name}"
            )
        try:
            destination_status = os.stat(
                name, dir_fd=destination_parent_fd, follow_symlinks=False
            )
        except FileNotFoundError:
            os.mkdir(name, mode=0o700, dir_fd=destination_parent_fd)
        else:
            if not stat.S_ISDIR(destination_status.st_mode) or _is_reparse_point(
                destination_status
            ):
                cls._remove_overlay_entry(destination_parent_fd, name)
                os.mkdir(name, mode=0o700, dir_fd=destination_parent_fd)
        source_directory_fd = _open_child_directory(
            source_parent_fd, name, "source overlay directory"
        )
        destination_directory_fd = _open_child_directory(
            destination_parent_fd, name, "destination overlay directory"
        )
        try:
            opened_source_status = os.fstat(source_directory_fd)
            if (
                opened_source_status.st_dev != source_status.st_dev
                or opened_source_status.st_ino != source_status.st_ino
            ):
                raise ScratchWorkspaceSafetyError(
                    f"owned overlay directory changed while copying: {name}"
                )
            source_names = set(os.listdir(source_directory_fd))
            for stale_name in set(os.listdir(destination_directory_fd)) - source_names:
                cls._remove_overlay_entry(destination_directory_fd, stale_name)
            for child_name in source_names:
                child_status = os.stat(
                    child_name,
                    dir_fd=source_directory_fd,
                    follow_symlinks=False,
                )
                cls._copy_overlay_entry(
                    source_directory_fd,
                    child_name,
                    child_status,
                    destination_directory_fd,
                )
            os.chmod(
                name,
                # Git does not track directory modes.  Keep the clone's managed
                # directories owner-writable so the next reset/clean and final
                # fd-based removal can always release this owner's lease.
                stat.S_IMODE(source_status.st_mode) | stat.S_IWUSR | stat.S_IXUSR,
                dir_fd=destination_parent_fd,
                follow_symlinks=False,
            )
        finally:
            os.close(destination_directory_fd)
            os.close(source_directory_fd)

    @classmethod
    def _copy_overlay_file(
        cls,
        source_parent_fd: int,
        name: str,
        source_status: os.stat_result,
        destination_parent_fd: int,
    ) -> None:
        cls._remove_overlay_entry(destination_parent_fd, name)
        source_fd = os.open(
            name,
            os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0),
            dir_fd=source_parent_fd,
        )
        temporary_name = f".scratch-overlay-{uuid.uuid4().hex}"
        destination_fd: int | None = None
        try:
            opened_status = os.fstat(source_fd)
            if not stat.S_ISREG(opened_status.st_mode):
                raise ScratchWorkspaceSafetyError(
                    f"owned overlay path changed type while copying: {name}"
                )
            if (
                opened_status.st_dev != source_status.st_dev
                or opened_status.st_ino != source_status.st_ino
            ):
                raise ScratchWorkspaceSafetyError(
                    f"owned overlay path changed while copying: {name}"
                )
            destination_fd = os.open(
                temporary_name,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                stat.S_IMODE(source_status.st_mode),
                dir_fd=destination_parent_fd,
            )
            while chunk := os.read(source_fd, 1024 * 1024):
                offset = 0
                while offset < len(chunk):
                    offset += os.write(destination_fd, chunk[offset:])
            os.fchmod(destination_fd, stat.S_IMODE(source_status.st_mode))
            os.fsync(destination_fd)
            os.close(destination_fd)
            destination_fd = None
            os.replace(
                temporary_name,
                name,
                src_dir_fd=destination_parent_fd,
                dst_dir_fd=destination_parent_fd,
            )
        except BaseException:
            if destination_fd is not None:
                os.close(destination_fd)
            with contextlib.suppress(OSError):
                os.unlink(temporary_name, dir_fd=destination_parent_fd)
            raise
        finally:
            os.close(source_fd)

    @contextlib.contextmanager
    def operation(self, *, copy_paths: Sequence[str | Path] = ()) -> Iterator[Path]:
        """Expose one clean probe operation and reset or release on every exit."""

        with self._operation_lock:
            self._ensure_allocated()
            checkout = self.prepare(copy_paths=copy_paths)
            try:
                yield checkout
            except BaseException:
                with contextlib.suppress(ScratchWorkspaceError):
                    self.reset()
                self.close()
                raise
            try:
                self.reset()
            except BaseException:
                self.close()
                raise

    def run(
        self,
        command: Sequence[str],
        *,
        timeout: float | None = None,
        copy_paths: Sequence[str | Path] = (),
    ) -> subprocess.CompletedProcess[str]:
        """Run one argv probe in the managed checkout; never invoke a shell."""

        try:
            with self.operation(copy_paths=copy_paths):
                with self._pinned_checkout() as checkout_fd:
                    completed = self._run_child(
                        command,
                        cwd=None,
                        cwd_fd=checkout_fd,
                        timeout=timeout,
                        environment=_isolated_git_environment(),
                    )
                if completed.returncode:
                    raise subprocess.CalledProcessError(
                        completed.returncode,
                        list(command),
                        output=completed.stdout,
                        stderr=completed.stderr,
                    )
                return completed
        except BaseException:
            with contextlib.suppress(ScratchWorkspaceError):
                self.close()
            raise

    def _remove_own_workspace(self) -> None:
        if self._workspace_path is None or self._workspace_name is None:
            return
        assert self._identity is not None
        if self._owned_workspace_fd is not None and os.name != "nt":
            os.fchmod(self._owned_workspace_fd, 0o700)
        if self._owned_checkout_fd is not None:
            self._restore_directory_permissions(self._owned_checkout_fd)
        root = self.managed_root(self.temporary_root, create=False)
        if self._owned_root_fd is not None:
            root_fd = os.dup(self._owned_root_fd)
            if os.name != "nt":
                os.fchmod(root_fd, 0o700)
        else:
            root_fd = _open_directory(root, "managed scratch root")
        try:
            deleting_name = (
                f"{DELETING_PREFIX}{self._workspace_name}-{self._lease_token}"
            )
            for candidate_name in (self._workspace_name, deleting_name):
                try:
                    marker = self._read_marker(root_fd, candidate_name, self._identity)
                except ScratchWorkspaceSafetyError:
                    continue
                self._assert_own_marker(marker)
                self._delete_candidate(
                    root_fd, root, candidate_name, marker, self._identity
                )
                self._workspace_path = None
                self._checkout_path = None
                self._cleanup_refused = False
                self._close_owned_descriptors()
                return
            raise ScratchWorkspaceSafetyError(
                "owned workspace disappeared or cannot be safely released"
            )
        finally:
            os.close(root_fd)

    def _close_owned_descriptors(self) -> None:
        """Release only descriptors retained for this live owner boundary."""

        for attribute in (
            "_owned_checkout_fd",
            "_owned_workspace_fd",
            "_owned_root_fd",
        ):
            descriptor = getattr(self, attribute)
            if descriptor is not None:
                with contextlib.suppress(OSError):
                    os.close(descriptor)
                setattr(self, attribute, None)

    def close(self) -> None:
        """Stop children and release this owner's workspace exactly once."""

        if self._closed or self._closing:
            return
        previous_handlers = dict(self._previous_handlers)
        self._closing = True
        released = False
        try:
            self._terminate_children()
            self._remove_own_workspace()
            released = True
        finally:
            self._restore_signal_handlers()
            self._closing = False
            if released:
                self._closed = True
            if self._pending_signal is not None and not self._handling_signal:
                self._deliver_pending_signal(previous_handlers)

    def _install_signal_handlers(self) -> None:
        for signum in (signal.SIGINT, signal.SIGTERM):
            self._previous_handlers[signum] = signal.getsignal(signum)
            signal.signal(signum, self._handle_signal)

    def _restore_signal_handlers(self) -> None:
        for signum, previous in tuple(self._previous_handlers.items()):
            signal.signal(signum, previous)
        self._previous_handlers.clear()

    def _handle_signal(self, signum: int, frame: FrameType | None) -> None:
        # A second signal is recorded, then delivered only after the first handler's
        # cleanup has stopped/reaped children and released the clone.
        self._pending_signal = (signum, frame)
        if self._closing:
            return
        previous_handlers = dict(self._previous_handlers)
        self._handling_signal = True
        try:
            self.close()
        finally:
            self._handling_signal = False
            self._deliver_pending_signal(previous_handlers)

    def _deliver_pending_signal(
        self, previous_handlers: dict[int, signal.Handlers]
    ) -> None:
        pending = self._pending_signal
        self._pending_signal = None
        if pending is None:
            return
        final_signum, final_frame = pending
        previous = previous_handlers.get(final_signum, signal.SIG_DFL)
        if previous is signal.SIG_IGN:
            return
        if callable(previous):
            previous(final_signum, final_frame)
            return
        if final_signum == signal.SIGINT:
            raise KeyboardInterrupt
        raise SystemExit(128 + final_signum)


def _commands_from_json(value: str) -> list[list[str]]:
    try:
        decoded = json.loads(value)
    except json.JSONDecodeError as error:
        raise argparse.ArgumentTypeError("--commands-json must be JSON") from error
    if not isinstance(decoded, list):
        raise argparse.ArgumentTypeError("--commands-json must be a JSON list")
    commands: list[list[str]] = []
    for command in decoded:
        if (
            not isinstance(command, list)
            or not command
            or not all(isinstance(part, str) and part for part in command)
        ):
            raise argparse.ArgumentTypeError(
                "every batch command must be a non-empty string argv"
            )
        commands.append(command)
    return commands


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="subcommand", required=True)
    batch = subcommands.add_parser(
        "batch", help="run one serialized argv batch in one managed owner workspace"
    )
    batch.add_argument("--source", required=True)
    batch.add_argument("--ref", required=True)
    batch.add_argument("--owner", required=True)
    batch.add_argument("--temporary-root")
    batch.add_argument("--copy-path", action="append", default=[])
    batch.add_argument("--commands-json", required=True, type=_commands_from_json)
    token = subcommands.add_parser(
        "owner-token", help="derive a stable CLI-safe token from an exact artifact path"
    )
    token.add_argument("--value", required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.subcommand == "owner-token":
        try:
            print(owner_token(args.value))
        except ScratchWorkspaceSafetyError as error:
            print(f"scratch workspace: {error}", file=os.sys.stderr)
            return 2
        return 0

    workspace: ScratchWorkspace | None = None
    exit_status = 0
    try:
        workspace = ScratchWorkspace(
            args.source,
            owner=args.owner,
            ref=args.ref,
            temporary_root=args.temporary_root,
        )
        with workspace:
            for command in args.commands_json:
                completed = workspace.run(command, copy_paths=args.copy_path)
                if completed.stdout:
                    print(completed.stdout, end="")
                if completed.stderr:
                    print(completed.stderr, end="", file=os.sys.stderr)
    except subprocess.CalledProcessError as error:
        if isinstance(error.output, str) and error.output:
            print(error.output, end="")
        if isinstance(error.stderr, str) and error.stderr:
            print(error.stderr, end="", file=os.sys.stderr)
        exit_status = error.returncode or 1
    except (ScratchWorkspaceError, subprocess.TimeoutExpired) as error:
        print(f"scratch workspace: {error}", file=os.sys.stderr)
        exit_status = 1
    finally:
        if workspace is not None:
            if workspace.allocated_path is None:
                release = "not-allocated"
            elif not workspace._cleanup_refused and workspace._workspace_path is None:
                release = "released"
            else:
                release = "cleanup-refused"
            receipt = {
                "owner": workspace.owner,
                "base_ref": workspace._base_ref,
                "workspace_path": (
                    str(workspace.allocated_path)
                    if workspace.allocated_path is not None
                    else None
                ),
                "release": release,
                "recovery": {
                    "reaped": [str(path) for path in workspace.recovery_report.reaped],
                    "preserved": [
                        str(path) for path in workspace.recovery_report.preserved
                    ],
                },
            }
            print(
                "SCRATCH_WORKSPACE_LIFECYCLE="
                + json.dumps(receipt, sort_keys=True, separators=(",", ":")),
                file=os.sys.stderr,
            )
    return exit_status


if __name__ == "__main__":
    raise SystemExit(main())
