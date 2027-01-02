#!/usr/bin/env python3
"""Git-native, disposable worktrees for mutation probes.

This module deliberately has one authority for a probe checkout: Git's linked-worktree
registry plus a compact typed ``worktree --lock --reason`` lease.  It never creates a
second registry, marker, ref, daemon, or destructive temp-directory sweeper.  A caller
owns at most one lazily-created detached worktree and reuses it for serial operations.

The public entry points are :class:`ScratchWorkspace`, :func:`recover_stale_workspaces`,
and :func:`audit_workspace`.  The CLI exposes both the read-only audit and the sole
generic managed-probe route:

    python3 references/scratch_workspace.py audit --repo . --assert-clean --json
    python3 references/scratch_workspace.py run-probes --repo . --ref <full-sha> ...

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
import functools
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path, PurePath
import re
import secrets
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from typing import Any


LEASE_KIND = "codex-managed-probe-worktree"
LEASE_SCHEMA_VERSION = 1
AUDIT_SCHEMA_VERSION = 1
RUN_PROBES_SCHEMA_VERSION = 1
MANAGED_ROOT_NAME = "codex-managed-probe-worktrees-v1"
_SHA = re.compile(r"^[0-9a-f]{40}$")
_OWNER = re.compile(r"^(?:worker|integrator|verifier):[A-Za-z0-9][A-Za-z0-9_.:@/-]*$")
_MEASUREMENT_CAPABILITIES = frozenset(
    {"external-temporary-storage", "process-inspection"}
)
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
_UNSAFE_FILTER_NAME = re.compile(r"[\x00-\x1f\x7f=]")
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
_HOST_GIT_CONFIG = ("-c", "core.fsmonitor=false")
_NEUTRAL_ATTRIBUTES_CONFIG = ("-c", f"core.attributesFile={os.devnull}")
_TRUSTED_MUTATION_CONFIG = (
    "-c",
    f"core.hooksPath={os.devnull}",
    *_NEUTRAL_ATTRIBUTES_CONFIG,
    # A target repository's repo-local `submodule.recurse=true` makes the materialising
    # `reset --hard` below fail with `fatal: could not reset submodule index`, exit 128 —
    # measured, and only *after* the checkout is already on disk (CR-05).  The override
    # makes that reset succeed instead of refusing a repository that now works.
    "-c",
    "submodule.recurse=false",
)
_CHILD_SANDBOX_PROFILE = "\n".join(
    (
        "(version 1)",
        "(allow default)",
        "(deny file-link)",
        # file-link checks the source; file-write-create checks the destination.
        # Both must belong to this checkout. In particular, linking shared Git's
        # read-only config into the checkout would otherwise give it a writable alias.
        '(allow file-link (subpath (param "WRITABLE_ROOT")))',
        '(deny file-link (literal (param "WORKTREE_GIT")))',
        "(deny file-clone)",
        "(deny file-write*)",
        '(allow file-write* (literal "/dev/null"))',
        '(allow file-write* (subpath (param "WRITABLE_ROOT")))',
        '(deny file-write* (literal (param "WORKTREE_GIT")))',
    )
)
"""Why a probed test may not bind an `AF_UNIX` socket at an absolute path.

`sun_path` is 104 bytes and holds exactly the bytes handed to `bind`/`connect`,
never the path they resolve to, so the limit is a property of what a fixture
passes rather than of where it writes.  Measured on this host, 2026-09-06:
`tempfile.gettempdir()` resolves to 56 B, so a socket derived under a default
`TemporaryDirectory` with the app-server's own 43 B suffix measures **111 B** —
already over the limit before any containment.  A probe child is longer still:
the managed worktree path is 194 B and the `.scratch-child-tmp` root this module
exports as `TMPDIR` is 213 B, so the same derivation measures about 268 B there.

Neither escape route the two shapes suggest exists.  The system temporary
directory is not one: the profile above denies `file-write*` everywhere except
the null device and the writable checkout, so a node created outside the
checkout is refused before its length is ever weighed.  The home directory is
not one either: `_child_environment` remaps `HOME` to `.scratch-child-home`
inside the same checkout, which is why a fixture that falls back there is
contained in a probe and uncontained everywhere else.

What fits is a short **relative** name from a process that has changed into its
own temporary root — one byte reaches the kernel however long the root is.
`impl-guide/SKILL.md` `### Step 3` states that as the rule a card's DoD owes,
and `tests/test_codex_thread.py` and `tests/test_codex_wave.py` are its two
worked fixtures.
"""

_CHILD_SHIM_DIRECTORY_NAME = ".scratch-child-bin"
_CHILD_HOME_DIRECTORY_NAME = ".scratch-child-home"

GIT_PLUMBING_TIMEOUT_SECONDS = 60.0
"""Seconds one host-Git registry/plumbing query may run before it is killed.

Every call this module makes runs against a local checkout — `rev-parse`,
`ls-tree`, `cat-file`, `check-attr`, `config`, `worktree list/lock/unlock` — and
answers from local metadata in milliseconds.  Most of them also run *inside*
`_registry_transaction`, so a call that never returns does not hang one probe:
it hangs every other owner of that repository, including owners trying to
release their own lease.  A minute is roughly three orders of magnitude above
the observed cost and still covers a cold page cache on a large repository,
which is exactly the margin `references/finding_guard.py` chose for the same
class of call.  Beyond it the process is stuck, not slow, and a named refusal is
strictly better than an unbounded wait nobody can diagnose.
"""

GIT_CHECKOUT_TIMEOUT_SECONDS = 900.0
"""Seconds one host-Git call that materializes a whole checkout may run.

`worktree add`, `worktree remove`, `reset --hard`, `clean -ffdx` and `checkout`
write or delete every path in the tree, so their cost is the repository's size
rather than a metadata lookup and a large repository legitimately takes minutes.
`GIT_PLUMBING_TIMEOUT_SECONDS` is therefore not transferable here — it would
kill ordinary healthy work — and this bound is sized like
`tools/probe_runner.py`'s command bound: a safety backstop against a wedged
process, not a performance budget.
"""

_GIT_MATERIALIZING_COMMANDS = frozenset({"checkout", "clean", "reset"})
_GIT_MATERIALIZING_WORKTREE_ACTIONS = frozenset({"add", "remove"})

REGISTRY_LOCK_TIMEOUT_SECONDS = 120.0
"""Seconds this helper waits for the shared Git-registry transaction lock.

The lock serializes registry mutation for every owner of one repository, and a
bare blocking `flock(LOCK_EX)` made one stuck peer indefinitely fatal for all of
them, with no diagnostic at all.  The bound is deliberately larger than
`GIT_PLUMBING_TIMEOUT_SECONDS` and smaller than
`GIT_CHECKOUT_TIMEOUT_SECONDS`: a healthy peer holds the lock for one
`worktree add` plus its plumbing, while a peer still holding it after two
minutes is wedged and every waiter is better served by a named refusal that
reports the live leases than by waiting forever.
"""

REGISTRY_LOCK_POLL_SECONDS = 0.05

CHILD_PROBE_TIMEOUT_SECONDS = 3600.0
"""Default seconds one managed child may run before it is killed and refused.

The child is `tools/probe_runner.py`, which already bounds each individual probe
command at `COMMAND_TIMEOUT_SECONDS` (900 s) and may run two of them per probe
and several probes per spec.  This outer bound therefore cannot be that number —
it would kill legitimate work — and exists only so an unkillable child cannot
hold the managed checkout, its lease, and the operator's session forever.
`run-probes --timeout` raises or lowers it explicitly per invocation.
"""

CHILD_TERMINATION_GRACE_SECONDS = 5.0
"""Seconds the timed-out child's process group may take to die after `SIGTERM`.

`SIGTERM` before `SIGKILL` is a correctness limit of this kill, not a courtesy.
The child is `tools/probe_runner.py`, which starts each probe command with its
own ``start_new_session=True``: those commands sit in a *different* process
group, so the ``os.killpg`` here never reaches them directly.  They are reached
only through the runner's own `SIGTERM` handling, which restores every mutated
target before it exits.  A bare `SIGKILL` would therefore leave a mutated target
on disk and the command still running.  `SIGKILL` still follows this grace,
because a child that ignores `SIGTERM` must not become the unbounded wait the
bound exists to prevent.
"""

CHILD_GROUP_REAP_SECONDS = 2.0
"""Seconds each bounded reap and drain of a killed child's group may take.

`os.killpg` returns before the group has actually died, so every signal is
followed by a bounded reap.  The reap comes *before* the pipes are drained:
measured, a grandchild that inherited the capture pipes held them open after the
direct child had already exited, and a naive post-kill drain then blocked for
the entire outer bound.  Both waits are bounded because a process wedged
uninterruptibly must not stop the checkout teardown from happening at all.
"""


class ScratchWorkspaceError(RuntimeError):
    """The requested probe operation cannot safely use a managed worktree."""


class ScratchWorkspaceSafetyError(ScratchWorkspaceError):
    """An ownership, containment, or Git-administration boundary was violated."""


class MeasurementOutputLimitError(ScratchWorkspaceError):
    """An ordinary command exceeded its aggregate stdout/stderr byte bound."""

    def __init__(self, limit: int, command: Any, output: str, stderr: str) -> None:
        self.output, self.stderr = output, stderr
        self.command = list(command)
        super().__init__(f"measurement output exceeded its {limit} byte bound")


class MeasurementGroupCleanupError(ScratchWorkspaceSafetyError):
    """The retained process-table observation refused group cleanup."""

    def __init__(self, diagnostic: dict[str, Any]) -> None:
        self.diagnostic = diagnostic
        super().__init__("measurement process group could not be stopped")


@dataclasses.dataclass
class MeasurementCapture:
    """Ephemeral observations; returncode needs a completed pre-cleanup reading.

    observed_returncode may also be a later cleanup-induced termination. It
    never substitutes for the command's missing completed reading.
    """

    command: list[str]
    stdout: str = ""
    stderr: str = ""
    returncode: int | None = None
    observed_returncode: int | None = None
    primary_error: BaseException | None = None
    cleanup_errors: list[BaseException] = dataclasses.field(default_factory=list)


def _measurement_child_exited(
    process: subprocess.Popen[str], capture: MeasurementCapture | None = None
) -> bool:
    """Observe exit without reaping: its process-group identity stays reserved."""
    waitid = getattr(os, "waitid", None)
    if not callable(waitid):
        raise ScratchWorkspaceSafetyError("measurement process supervision unavailable")
    observed = waitid(os.P_PID, process.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT)
    if observed is not None and capture is not None:
        if observed.si_pid != process.pid or observed.si_code not in (
            os.CLD_EXITED,
            os.CLD_KILLED,
            os.CLD_DUMPED,
        ):
            raise ScratchWorkspaceSafetyError(
                "measurement child exit identity/status unproven"
            )
        capture.observed_returncode = (
            observed.si_status
            if observed.si_code == os.CLD_EXITED
            else -observed.si_status
        )
    return observed is not None


def _signal_measurement_group(
    process: subprocess.Popen[str],
    number: int,
    capture: MeasurementCapture | None = None,
) -> None:
    """Signal the still-reserved group; Darwin refuses signals to zombies."""
    try:
        os.killpg(process.pid, number)
    except ProcessLookupError:
        return
    except PermissionError:
        if not _measurement_child_exited(process, capture):
            raise
        observed = subprocess.run(
            ["/bin/ps", "-axo", "pgid=,stat="],
            check=True,
            capture_output=True,
            text=True,
            timeout=CHILD_GROUP_REAP_SECONDS,
        )
        live_rows = [
            {"pgid": int(fields[0]), "status": fields[1]}
            for line in observed.stdout.splitlines()
            if len(fields := line.split()) == 2
            and fields[0] == str(process.pid)
            and not fields[1].startswith("Z")
        ]
        if live_rows:
            raise MeasurementGroupCleanupError(
                {
                    "pgid": process.pid,
                    "signal": number,
                    "live_group_rows": live_rows,
                    "ps": {
                        "command": list(observed.args),
                        "returncode": observed.returncode,
                        "stdout": observed.stdout,
                        "stderr": observed.stderr,
                    },
                }
            ) from None


def _bounded_measurement_output(
    process: subprocess.Popen[str],
    timeout: float,
    limit: int,
    capture: MeasurementCapture,
) -> None:
    """Drain both native pipes without an unbounded buffer or post-exit wait."""
    captured = [bytearray(), bytearray()]
    deadline = time.monotonic() + timeout

    def decoded() -> tuple[str, str]:
        return (
            captured[0].decode("utf-8", errors="replace"),
            captured[1].decode("utf-8", errors="replace"),
        )

    try:
        with selectors.DefaultSelector() as selector:
            for index, stream in enumerate((process.stdout, process.stderr)):
                if stream is not None:
                    selector.register(stream, selectors.EVENT_READ, index)
            while selector.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    stdout, stderr = decoded()
                    raise subprocess.TimeoutExpired(
                        process.args, timeout, stdout, stderr
                    )
                for key, _ in selector.select(remaining):
                    room = limit - sum(map(len, captured))
                    chunk = os.read(key.fd, min(65536, room + 1))
                    if not chunk:
                        selector.unregister(key.fileobj)
                        continue
                    captured[key.data].extend(chunk[:room])
                    if len(chunk) > room:
                        raise MeasurementOutputLimitError(
                            limit, process.args, *decoded()
                        )
            while not _measurement_child_exited(process, capture):
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(process.args, timeout, *decoded())
                time.sleep(min(0.05, remaining))
    finally:
        capture.stdout, capture.stderr = decoded()


class CapacityAdmissionError(ScratchWorkspaceSafetyError):
    """A managed checkout could not be admitted without violating its explicit limits."""

    def __init__(self, evidence: AdmissionEvidence) -> None:
        self.evidence = evidence
        super().__init__(
            "managed checkout capacity admission refused: "
            f"{evidence.refusal_reason or 'unspecified'}"
        )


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
    capabilities: tuple[str, ...] = ()
    external_temp_identity: tuple[int, int] | None = None

    def to_reason(self) -> str:
        """Return compact, newline-free JSON suitable for ``--reason``."""
        payload: dict[str, Any] = {
            "base": self.base_sha,
            "kind": LEASE_KIND,
            "nonce": self.nonce,
            "owner": self.owner,
            "pid": self.pid,
            "process_start": self.process_start,
            "repo": self.repository,
            "v": LEASE_SCHEMA_VERSION,
        }
        if self.capabilities:
            payload["capabilities"] = list(self.capabilities)
        if self.external_temp_identity is not None:
            payload["external_temp_identity"] = list(self.external_temp_identity)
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
        base_keys = {
            "base",
            "kind",
            "nonce",
            "owner",
            "pid",
            "process_start",
            "repo",
            "v",
        }
        if not isinstance(value, dict) or frozenset(value) not in {
            frozenset(base_keys),
            frozenset(base_keys | {"capabilities"}),
            frozenset(base_keys | {"capabilities", "external_temp_identity"}),
        }:
            return None
        capabilities = value.get("capabilities", [])
        if (
            not isinstance(capabilities, list)
            or any(not isinstance(item, str) for item in capabilities)
            or len(capabilities) != len(set(capabilities))
            or capabilities != sorted(capabilities)
            or not set(capabilities) <= _MEASUREMENT_CAPABILITIES
        ):
            return None
        external_temp_identity: tuple[int, int] | None = None
        if "external_temp_identity" in value:
            raw_identity = value["external_temp_identity"]
            if (
                not isinstance(raw_identity, list)
                or len(raw_identity) != 2
                or any(
                    isinstance(part, bool) or not isinstance(part, int) or part < 0
                    for part in raw_identity
                )
                or raw_identity[1] == 0
                or "external-temporary-storage" not in capabilities
            ):
                return None
            external_temp_identity = (raw_identity[0], raw_identity[1])
        elif "external-temporary-storage" in capabilities:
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
            capabilities=tuple(capabilities),
            external_temp_identity=external_temp_identity,
        )

    @property
    def external_temp_path(self) -> bool:
        """Whether this lease requests external temporary storage."""
        return "external-temporary-storage" in self.capabilities

    @property
    def process_inspection(self) -> bool:
        """Whether this exact lease may execute the system process observer."""
        return "process-inspection" in self.capabilities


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


@dataclasses.dataclass(frozen=True)
class CapacityLimits:
    """The three explicit positive limits required for every managed allocation."""

    max_live_owners: int
    max_managed_bytes: int
    min_free_bytes: int

    def __post_init__(self) -> None:
        for name, value in dataclasses.asdict(self).items():
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ScratchWorkspaceSafetyError(
                    f"{name.replace('_', '-')} must be a positive integer"
                )

    def as_dict(self) -> dict[str, int]:
        return dataclasses.asdict(self)


@dataclasses.dataclass(frozen=True)
class CheckoutEstimate:
    """Conservative allocated-byte estimate for one pinned materialized tree."""

    allocated_bytes: int
    logical_bytes: int
    lfs_bytes: int
    method: str
    neutralized_filters: tuple[str, ...] = ()
    """Declared checkout-filter driver names every materializing call must neutralize.

    The estimate is what proves the checkout's size, and it only holds for a checkout
    that materializes raw blobs.  Carrying the names here rather than re-reading the
    attributes at each materialization point keeps the number and the overrides that make
    it true derived from the same single attribute read.
    """

    def __post_init__(self) -> None:
        if min(self.allocated_bytes, self.logical_bytes, self.lfs_bytes) < 0:
            raise ScratchWorkspaceSafetyError(
                "checkout capacity estimates must not be negative"
            )
        if not self.method:
            raise ScratchWorkspaceSafetyError(
                "checkout capacity estimates require a method"
            )

    def as_dict(self) -> dict[str, Any]:
        return {
            **dataclasses.asdict(self),
            "neutralized_filters": list(self.neutralized_filters),
        }


@dataclasses.dataclass(frozen=True)
class _OverlayTreeEntry:
    relative: Path
    kind: str
    data: bytes
    mode: int


@dataclasses.dataclass(frozen=True)
class _OverlaySnapshot:
    """One immutable live source input measured before checkout allocation."""

    relative: Path
    kind: str
    data: bytes
    mode: int | None
    atime_ns: int | None
    mtime_ns: int | None
    entries: tuple[_OverlayTreeEntry, ...] = ()


@dataclasses.dataclass(frozen=True)
class _PinnedTreeEntry:
    """One pinned blob entry used for checkout-free semantic validation."""

    kind: str
    object_sha: str
    mode: str


@dataclasses.dataclass(frozen=True)
class _PinnedAttributeSnapshot:
    """One safe pinned attribute leaf restored before Git reads the worktree."""

    relative: Path
    data: bytes
    mode: int


@dataclasses.dataclass(frozen=True)
class AdmissionEvidence:
    """Inputs and observations for one allocation decision."""

    admitted: bool
    limits: CapacityLimits
    estimate: CheckoutEstimate | None
    live_owners_before: tuple[str, ...]
    live_owners_after: tuple[str, ...]
    managed_logical_bytes_before: int | None
    managed_allocated_bytes_before: int | None
    managed_logical_bytes_after: int | None
    managed_allocated_bytes_after: int | None
    free_bytes_before: int | None
    free_bytes_after: int | None
    refusal_reason: str | None

    def as_dict(self) -> dict[str, Any]:
        return {
            "admitted": self.admitted,
            "limits": self.limits.as_dict(),
            "estimate": self.estimate.as_dict() if self.estimate is not None else None,
            "live_owners_before": list(self.live_owners_before),
            "live_owners_after": list(self.live_owners_after),
            "managed_logical_bytes_before": self.managed_logical_bytes_before,
            "managed_allocated_bytes_before": self.managed_allocated_bytes_before,
            "managed_logical_bytes_after": self.managed_logical_bytes_after,
            "managed_allocated_bytes_after": self.managed_allocated_bytes_after,
            "free_bytes_before": self.free_bytes_before,
            "free_bytes_after": self.free_bytes_after,
            "refusal_reason": self.refusal_reason,
        }


@dataclasses.dataclass(frozen=True)
class OwnerCloseoutEvidence:
    """Exact owner-local absence proof that deliberately ignores valid peer owners."""

    owner: str
    path: str | None
    lease_absent: bool | None
    registration_absent: bool | None
    path_absent: bool | None
    resource_path: str | None = None
    resource_path_absent: bool | None = True
    proof_error: str | None = None

    @property
    def clean(self) -> bool:
        return (
            self.lease_absent is True
            and self.registration_absent is True
            and self.path_absent is True
            and self.resource_path_absent is True
            and self.proof_error is None
        )

    def as_dict(self) -> dict[str, Any]:
        return {**dataclasses.asdict(self), "clean": self.clean}


@dataclasses.dataclass(frozen=True)
class _CapacitySnapshot:
    live_owners: tuple[str, ...]
    logical_bytes: int
    allocated_bytes: int


def capacity_refusal(
    owner: str,
    limits: CapacityLimits,
    live_owners: Sequence[str],
    managed_allocated_bytes: int,
    estimate_bytes: int,
    free_bytes: int,
) -> str | None:
    """Return the first explicit allocation limit this checkout would exceed."""
    if owner in live_owners:
        return "duplicate-owner"
    if len(live_owners) + 1 > limits.max_live_owners:
        return "max-live-owners-exceeded"
    if managed_allocated_bytes + estimate_bytes > limits.max_managed_bytes:
        return "max-managed-bytes-exceeded"
    if free_bytes - estimate_bytes < limits.min_free_bytes:
        return "min-free-bytes-reserve"
    return None


CapacityEstimator = Callable[[RepositoryIdentity, str, Path], CheckoutEstimate]
DiskUsageReader = Callable[[Path], tuple[int, int, int]]
ProbeSpecRequirements = Callable[[bytes, str], tuple[tuple[str, ...], tuple[str, ...]]]
ProbeSpecValidator = Callable[
    [bytes, str, Mapping[str, tuple[str, bytes]]], tuple[str, ...]
]
ProbeGroupingSelector = Callable[[bytes, str], dict[str, Any]]
NodeTestPathPredicate = Callable[[Path], bool]
PythonTestPathPredicate = Callable[[Path], bool]
ProbeBaselineInheritance = Callable[
    [str, str, str | None, str | None, str | None, str | None], bool
]


def _host_git_invocation(
    source_root: Path, args: Sequence[str]
) -> tuple[list[str], dict[str, str]]:
    """Build a host-Git call insulated from caller routing and configuration.

    Host Git reads repository-local configuration while it manages the linked-worktree
    registry, so every such invocation must also disable the executable fsmonitor hook.
    Caller-provided ``GIT_*`` variables can redirect that registry access or inject config;
    discard them all before installing the small, explicit safe configuration below.
    """
    environment = {
        key: value for key, value in os.environ.items() if not key.startswith("GIT_")
    }
    environment.update(
        {
            "GIT_ATTR_NOSYSTEM": "1",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0",
        }
    )
    return (
        ["git", *_HOST_GIT_CONFIG, "-C", os.fspath(source_root), *args],
        environment,
    )


def _git_positional_words(args: Sequence[str]) -> tuple[str, ...]:
    """Return the argv words that name a subcommand, skipping options and their values."""
    words: list[str] = []
    skip_value = False
    for arg in args:
        if skip_value:
            skip_value = False
            continue
        if arg in {"-c", "-C", "--config-env", "--git-dir", "--work-tree"}:
            skip_value = True
            continue
        if arg.startswith("-"):
            continue
        words.append(arg)
        if len(words) == 2:
            break
    return tuple(words)


def _git_timeout_seconds(args: Sequence[str]) -> float:
    """Bound one host-Git call by what it materializes, not by which call site made it.

    Deriving the bound here rather than passing it per call site is deliberate: a new
    call site cannot forget to carry one, and the choice stays readable next to the two
    constants that explain it.
    """
    words = _git_positional_words(args)
    if not words:
        return GIT_PLUMBING_TIMEOUT_SECONDS
    if words[0] in _GIT_MATERIALIZING_COMMANDS:
        return GIT_CHECKOUT_TIMEOUT_SECONDS
    if (
        words[0] == "worktree"
        and len(words) > 1
        and words[1] in _GIT_MATERIALIZING_WORKTREE_ACTIONS
    ):
        return GIT_CHECKOUT_TIMEOUT_SECONDS
    return GIT_PLUMBING_TIMEOUT_SECONDS


def _git_timeout_error(
    command: Sequence[str], args: Sequence[str], error: subprocess.TimeoutExpired
) -> ScratchWorkspaceError:
    """Convert a killed host-Git call into this module's own typed refusal.

    Every caller already handles `ScratchWorkspaceError`; leaving `TimeoutExpired` to
    escape would turn a bounded plumbing call into an untyped crash that skips the exact
    cleanup paths built around this error type.
    """
    return ScratchWorkspaceError(
        f"Git command exceeded its {error.timeout:g}s bound and was killed: "
        f"{' '.join(list(command[:1]) + list(args))}"
    )


def _run_git(
    source_root: Path, args: Sequence[str], *, text: bool = True, check: bool = True
) -> subprocess.CompletedProcess[str] | subprocess.CompletedProcess[bytes]:
    """Run insulated host Git with argv only and retain useful safety stderr."""
    command, environment = _host_git_invocation(source_root, args)
    try:
        completed = subprocess.run(
            command,
            check=False,
            capture_output=True,
            env=environment,
            text=text,
            encoding="utf-8" if text else None,
            errors="replace" if text else None,
            timeout=_git_timeout_seconds(args),
        )
    except subprocess.TimeoutExpired as error:
        raise _git_timeout_error(command, args, error) from error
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


def _assert_no_symlink_components(path: Path) -> None:
    """Refuse symlink routing except macOS's fixed /var and /tmp system aliases."""
    absolute = Path(os.path.abspath(path))
    current = Path(absolute.anchor)
    for index, component in enumerate(absolute.parts[1:]):
        current /= component
        info = _lstat(current)
        if info is None:
            return
        system_alias = {
            Path("/var"): Path("/private/var"),
            Path("/tmp"): Path("/private/tmp"),
        }.get(current)
        allowed_system_alias = stat.S_ISLNK(info.st_mode) and (
            sys.platform == "darwin"
            and system_alias is not None
            and current.resolve(strict=True) == system_alias
        )
        if stat.S_ISLNK(info.st_mode) and not allowed_system_alias:
            raise ScratchWorkspaceSafetyError(
                f"external temporary root has an unsafe path component: {current}"
            )
        if (
            index < len(absolute.parts[1:]) - 1
            and not stat.S_ISDIR(info.st_mode)
            and not allowed_system_alias
        ):
            raise ScratchWorkspaceSafetyError(
                f"external temporary root has an unsafe path component: {current}"
            )


def _validate_external_temp_placement(
    identity: RepositoryIdentity,
    managed_root: Path,
    temporary_root: str | os.PathLike[str] | None,
) -> dict[str, Any]:
    """Prove the existing allocation ancestor is outside every Git repository."""
    raw_base = (
        Path(temporary_root)
        if temporary_root is not None
        else Path(tempfile.gettempdir())
    ).expanduser()
    _assert_no_symlink_components(raw_base)
    physical_base = raw_base.resolve(strict=False)
    _assert_no_symlink_components(physical_base)
    managed_family = physical_base / MANAGED_ROOT_NAME
    canonical_managed_root = managed_root.resolve(strict=False)
    if (
        canonical_managed_root.parent != managed_family
        or re.fullmatch(r"[0-9a-f]{64}", canonical_managed_root.name) is None
    ):
        raise ScratchWorkspaceSafetyError(
            "external temporary path is not under the canonical managed-root family for its physical temp directory"
        )
    allocation_root = _nearest_existing_directory(managed_root)
    _assert_no_symlink_components(allocation_root)
    for protected_root in (identity.source_root, identity.common_dir):
        if (
            allocation_root == protected_root
            or protected_root in allocation_root.parents
        ):
            raise ScratchWorkspaceSafetyError(
                "external temporary placement is inside a Git checkout or shared Git administration"
            )
    observations: dict[str, Any] = {
        "path": os.fspath(managed_root),
        "configured_temp_root": os.fspath(raw_base),
        "physical_temp_root": os.fspath(physical_base),
        "checked_directory": os.fspath(allocation_root),
        "outside_git": True,
    }
    for option in ("--show-toplevel", "--git-dir"):
        completed = _run_git(
            identity.source_root,
            ["-C", os.fspath(allocation_root), "rev-parse", option],
            check=False,
        )
        stderr = (
            completed.stderr.decode("utf-8", "replace")
            if isinstance(completed.stderr, bytes)
            else completed.stderr
        )
        observation = {
            "exit_code": completed.returncode,
            "stdout": completed.stdout.strip(),
            "stderr": stderr.strip(),
        }
        observations[option.removeprefix("--").replace("-", "_")] = observation
        if completed.returncode == 0:
            raise ScratchWorkspaceSafetyError(
                "external temporary placement resolves inside a Git checkout or repository"
            )
        if "not a git repository" not in stderr.casefold():
            raise ScratchWorkspaceSafetyError(
                "Git could not prove external temporary placement is outside every repository"
            )
    return observations


def _run_git_input(
    source_root: Path, args: Sequence[str], input_bytes: bytes
) -> subprocess.CompletedProcess[bytes]:
    """Run one insulated host-Git plumbing query with byte input and output."""
    command, environment = _host_git_invocation(source_root, args)
    try:
        completed = subprocess.run(
            command,
            input=input_bytes,
            check=False,
            capture_output=True,
            close_fds=True,
            env=environment,
            timeout=_git_timeout_seconds(args),
        )
    except subprocess.TimeoutExpired as error:
        raise _git_timeout_error(command, args, error) from error
    if completed.returncode:
        raise ScratchWorkspaceError(
            f"Git command failed ({completed.returncode}): {' '.join(command[:1] + list(args))}\n"
            f"{completed.stderr.decode('utf-8', 'replace').strip()}"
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


def _external_temp_path(root: Path, owner: str) -> Path:
    """Name the temporary directory owned by one exact Git lease."""
    return root / f"{_owner_path_name(owner)}-tmp"


_REGISTRY_LOCAL = threading.local()


@contextlib.contextmanager
def _registry_transaction(identity: RepositoryIdentity) -> Iterator[None]:
    """Serialize this helper's registry mutations without creating lifecycle state.

    The kernel-held advisory lock is attached to the existing Git common directory, not a marker
    or lockfile; it disappears with the file descriptor (a crash included), while Git's worktree
    registry and typed lock reason stay the only durable authority. The process-local RLock closes
    the gap between independent descriptors in threads.

    A thread already holding this transaction can reach here reentrantly (the SIGINT/SIGTERM
    handler's `close()` fired inside an earlier `_registry_transaction` block). BSD `flock` treats
    every `open()` as an independent lock even within one process, so a nested `os.open` +
    `flock(LOCK_EX)` would deadlock on the lock this thread holds; track the thread's held
    identities and skip re-opening on reentry.
    """
    with _REGISTRY_THREAD_GUARD:
        thread_lock = _REGISTRY_THREAD_LOCKS.setdefault(
            identity.value, threading.RLock()
        )
    with thread_lock:
        held: set[str] | None = getattr(_REGISTRY_LOCAL, "held", None)
        if held is None:
            held = set()
            _REGISTRY_LOCAL.held = held
        if identity.value in held:
            yield
            return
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
            deadline = time.monotonic() + REGISTRY_LOCK_TIMEOUT_SECONDS
            while True:
                try:
                    fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() >= deadline:
                        raise ScratchWorkspaceSafetyError(
                            "Git registry transaction lock is still held after "
                            f"{REGISTRY_LOCK_TIMEOUT_SECONDS:g}s; "
                            f"{_registry_lock_holders(identity)}"
                        ) from None
                    time.sleep(REGISTRY_LOCK_POLL_SECONDS)
                except OSError as error:
                    raise ScratchWorkspaceSafetyError(
                        f"cannot lock Git common directory for a registry transaction: {error}"
                    ) from error
            held.add(identity.value)
            try:
                yield
            finally:
                held.discard(identity.value)
                with contextlib.suppress(OSError):
                    fcntl.flock(descriptor, fcntl.LOCK_UN)
        finally:
            os.close(descriptor)


def _registry_lock_holders(identity: RepositoryIdentity) -> str:
    """Name the live managed leases a refused lock waiter should look at.

    An advisory `flock` records no holder, so the actionable evidence is Git's own
    registry: the typed leases that exist for this repository and the processes they
    name.  This reads only what `audit` already reads, never blocks on the lock it is
    reporting about, and degrades to an explicit non-claim rather than masking the
    refusal it is being formatted into.
    """
    try:
        records = list_worktree_records(identity)
    except (ScratchWorkspaceError, OSError) as error:
        return f"the live managed leases could not be read ({error})"
    holders = []
    for record in records:
        lease = (
            Lease.from_reason(record.locked_reason)
            if record.locked_reason is not None
            else None
        )
        if lease is None or lease.repository != identity.value:
            continue
        holders.append(f"{lease.owner} (pid {lease.pid}, {_lease_state(lease)})")
    if not holders:
        return "no live managed lease for this repository holds it"
    return "live managed leases: " + ", ".join(sorted(holders))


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
    try:
        completed = subprocess.run(
            ["ps", "-o", "lstart=", "-p", str(pid)],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            # A single process-table lookup; an unbounded one here would hang allocation
            # before a lease even exists, with nothing for audit to point at.
            timeout=GIT_PLUMBING_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return None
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
        identity.source_root, ["worktree", "list", "--porcelain", "-z"], text=False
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


def _managed_record_root(
    record: WorktreeRecord, identity: RepositoryIdentity, current_root: Path
) -> Path | None:
    """Resolve only the current prefix or one registry-proven prior-digest prefix.

    Relocation changes the path-derived repository digest, but Git carries the exact
    linked-worktree row forward in the moved common directory.  A prior root is authority
    only when the typed lease digest, deterministic owner leaf, managed-root family, and
    registry path all agree.  Nothing scans platform temporary siblings.
    """
    if _lexically_below(record.path, current_root):
        return current_root
    lease = Lease.from_reason(record.locked_reason or "")
    if lease is None:
        return None
    prior_digest = lease.repository.removeprefix("sha256:")
    prior_root = record.path.parent
    if (
        prior_digest == identity.digest
        or prior_root.name != prior_digest
        or prior_root.parent.absolute() != current_root.parent.absolute()
        or record.path.name != _owner_path_name(lease.owner)
    ):
        return None
    return prior_root


def _record_matches_repository(
    record: WorktreeRecord,
    identity: RepositoryIdentity,
    root: Path,
    *,
    expected_repository: str | None = None,
) -> tuple[Lease | None, tuple[str, ...]]:
    """Return a matching lease and every reason this registry row fails closed."""
    issues: list[str] = []
    if not _lexically_below(record.path, root):
        return None, ("outside-managed-prefix",)
    lease = Lease.from_reason(record.locked_reason or "")
    if lease is None:
        issues.append("invalid-or-unlocked-lease")
    elif lease.repository != (expected_repository or identity.value):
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
    identity: RepositoryIdentity,
    root: Path,
    path: Path,
    reason: str,
    *,
    allow_prior_digest: bool = False,
) -> WorktreeRecord | None:
    for record in list_worktree_records(identity):
        if record.path.absolute() != path.absolute():
            continue
        if record.locked_reason != reason:
            continue
        expected_repository = (
            f"sha256:{root.name}" if allow_prior_digest else identity.value
        )
        lease, issues = _record_matches_repository(
            record, identity, root, expected_repository=expected_repository
        )
        if lease is not None and not issues:
            return record
    return None


def _registered_missing_stale_row(
    identity: RepositoryIdentity, root: Path, path: Path, reason: str
) -> WorktreeRecord | None:
    """Mirror `_registered_row`, but only for the exact missing-path + stale combination.

    Every other registry defect — a foreign or invalid lease, an owner/path mismatch, a
    base-SHA drift, or a live/unprovable lease — still returns ``None`` here and falls
    through to ordinary preservation; this widens nothing beyond the one combination
    `IMPL-06` targets.
    """
    for record in list_worktree_records(identity):
        if record.path.absolute() != path.absolute():
            continue
        if record.locked_reason != reason:
            continue
        lease, issues = _record_matches_repository(record, identity, root)
        if lease is not None or issues != ("missing-or-symlinked-path",):
            continue
        reclaimable = Lease.from_reason(reason)
        if reclaimable is not None and _lease_state(reclaimable) == "stale":
            return record
    return None


def _reclaim_missing_stale_path(
    identity: RepositoryIdentity, root: Path, path: Path, reason: str
) -> None:
    """Unlock and remove one exact stale lease whose checkout directory is already gone.

    A registry row whose only defect is a missing directory otherwise wedges every future
    allocation for this repository (`_capacity_snapshot` refuses categorically), and an
    ordinary temp reaper can delete a dead owner's checkout after a SIGKILL or a reboot.
    Nothing physical can be lost here because the directory does not exist: this never
    runs `clean -ffdx` (nothing to clean) and never calls `git worktree prune` (forbidden;
    see `references/review-lifecycle.md`), only the same typed `worktree unlock` +
    `worktree remove --force` pair `_remove_registered_path` uses for a present checkout.
    """
    if _registered_missing_stale_row(identity, root, path, reason) is None:
        raise ScratchWorkspaceSafetyError(
            f"refusing to reclaim {path}: it is not the exact missing-path stale lease"
        )
    lease = Lease.from_reason(reason)
    if lease is None:
        raise ScratchWorkspaceSafetyError(
            f"refusing to reclaim {path}: its exact typed lease is unavailable"
        )
    _remove_external_temp_resource(identity, root, lease)
    _run_git(
        identity.source_root,
        [*_TRUSTED_MUTATION_CONFIG, "worktree", "unlock", os.fspath(path)],
    )
    _run_git(
        identity.source_root,
        [*_TRUSTED_MUTATION_CONFIG, "worktree", "remove", "--force", os.fspath(path)],
    )
    if any(
        record.path.absolute() == path.absolute()
        for record in list_worktree_records(identity)
    ):
        raise ScratchWorkspaceSafetyError(
            f"Git left the exact registry row for {path} after reclaiming its missing checkout"
        )
    if _lstat(path) is not None:
        raise ScratchWorkspaceSafetyError(
            f"a path reappeared at {path} while reclaiming its missing checkout"
        )
    _empty_parent_if_safe(root)


def _remove_external_temp_resource(
    identity: RepositoryIdentity, root: Path, lease: Lease
) -> None:
    """Remove only the optional temp directory whose owner is named by this lease."""
    if not lease.external_temp_path:
        return
    _validate_external_temp_placement(identity, root, root.parent.parent)
    path = _external_temp_path(root, lease.owner)
    info = _lstat(path)
    if info is None:
        return
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
        raise ScratchWorkspaceSafetyError(
            f"refusing to remove an unsafe external temporary resource: {path}"
        )
    if lease.external_temp_identity != (info.st_dev, info.st_ino):
        raise ScratchWorkspaceSafetyError(
            f"refusing to remove an external temporary path not proven by its lease: {path}"
        )
    try:
        shutil.rmtree(path)
    except OSError as error:
        raise ScratchWorkspaceSafetyError(
            f"could not remove the exact external temporary resource {path}: {error}"
        ) from error
    if _lstat(path) is not None:
        raise ScratchWorkspaceSafetyError(
            f"external temporary resource remains after cleanup: {path}"
        )


def _empty_parent_if_safe(root: Path) -> None:
    """Remove one exact empty repository root, leaving the shared family stable."""
    try:
        root.rmdir()
    except OSError:
        return


def _repair_exact_relocated_git_pointer(
    identity: RepositoryIdentity, root: Path, path: Path, lease: Lease
) -> None:
    """Repair only one proven stale checkout pointer after its source repository moved."""
    git_file = path / ".git"
    try:
        info = os.lstat(git_file)
        raw = git_file.read_bytes()
    except OSError as error:
        raise ScratchWorkspaceSafetyError(
            f"cannot read relocated worktree Git pointer: {git_file}"
        ) from error
    if not stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode):
        raise ScratchWorkspaceSafetyError(
            "relocated worktree Git pointer must be a non-symlink regular file"
        )
    prefix = b"gitdir: "
    if not raw.startswith(prefix) or raw.count(b"\n") != 1 or not raw.endswith(b"\n"):
        raise ScratchWorkspaceSafetyError(
            "relocated worktree Git pointer has unsupported contents"
        )
    pointed_admin = Path(os.fsdecode(raw[len(prefix) : -1]))
    if not pointed_admin.is_absolute() or pointed_admin.name in {"", ".", ".."}:
        raise ScratchWorkspaceSafetyError(
            "relocated worktree Git pointer does not name an exact admin directory"
        )
    if lease.repository != f"sha256:{root.name}":
        raise ScratchWorkspaceSafetyError(
            "relocated worktree Git pointer does not agree with the prior digest"
        )
    current_admin = identity.common_dir / "worktrees" / pointed_admin.name
    already_current = pointed_admin.absolute() == current_admin.absolute()
    if not already_current:
        prior_common = pointed_admin.parent.parent
        if (
            pointed_admin.parent.name != "worktrees"
            or hashlib.sha256(os.fsencode(prior_common)).hexdigest() != root.name
        ):
            raise ScratchWorkspaceSafetyError(
                "relocated worktree Git pointer does not agree with the prior digest"
            )
    try:
        current_info = os.lstat(current_admin)
        admin_gitdir = (current_admin / "gitdir").read_bytes()
    except OSError as error:
        raise ScratchWorkspaceSafetyError(
            "current Git registry cannot prove the relocated worktree admin row"
        ) from error
    if stat.S_ISLNK(current_info.st_mode) or not stat.S_ISDIR(current_info.st_mode):
        raise ScratchWorkspaceSafetyError(
            "relocated worktree admin row must be a non-symlink directory"
        )
    expected_gitdir = os.fsencode(path / ".git") + b"\n"
    if admin_gitdir != expected_gitdir:
        raise ScratchWorkspaceSafetyError(
            "current Git registry row does not point back to the exact relocated path"
        )
    if already_current:
        if (
            _registered_row(
                identity, root, path, lease.to_reason(), allow_prior_digest=True
            )
            is None
        ):
            raise ScratchWorkspaceSafetyError(
                "current relocated pointer no longer has the exact prior-digest registry row"
            )
        return
    replacement = prefix + os.fsencode(current_admin) + b"\n"
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=".scratch-relocated-git-", dir=path
    )
    temporary = Path(temporary_name)
    try:
        os.fchmod(descriptor, stat.S_IMODE(info.st_mode))
        with os.fdopen(descriptor, "wb", closefd=True) as stream:
            stream.write(replacement)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, git_file)
    except BaseException:
        with contextlib.suppress(OSError):
            os.close(descriptor)
        with contextlib.suppress(OSError):
            temporary.unlink()
        raise


def _restore_owner_directory_access(path: Path) -> None:
    """Restore owner traverse/write bits on directories inside one proven lease path.

    A project's test suite can leave a directory its owner cannot write (`0500` suffices), so `git
    clean -ffdx` exits non-zero, which aborted teardown after `close()` latched `_closed` and
    wedged every later probe for the repository.

    Deliberately narrow: the caller must already have proven through `_registered_row` that `path`
    is this owner's exact registered lease under the managed root without symlinked components;
    nothing here re-derives that or may run on a foreign or unregistered path. The walk never
    follows a symlink or leaves the subtree, changes directories only, and adds only the owner
    bits Git needs to delete what it created. A chmod this process may not make is left alone: the
    registered-row and physical-path proofs after removal must fail closed, not a partial repair
    here.
    """
    for current, directories, _files in os.walk(path, topdown=True, followlinks=False):
        candidates = [Path(current), *(Path(current) / name for name in directories)]
        for candidate in candidates:
            try:
                info = os.lstat(candidate)
            except OSError:
                continue
            if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
                continue
            mode = stat.S_IMODE(info.st_mode)
            restored = mode | stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR
            if restored == mode:
                continue
            # `lstat` already proved this is a directory, but only a no-follow `chmod` keeps
            # that true against a swap.  Hosts without `lchmod` fall back to the plain call.
            follow = os.chmod not in os.supports_follow_symlinks
            with contextlib.suppress(OSError):
                os.chmod(candidate, restored, follow_symlinks=follow)


def _remove_registered_path(
    identity: RepositoryIdentity, root: Path, path: Path, reason: str
) -> None:
    """Clean, revalidate, unlock, and remove one exact registered lease path."""
    lease = Lease.from_reason(reason)
    prior_digest = lease is not None and lease.repository != identity.value
    if (
        _registered_row(identity, root, path, reason, allow_prior_digest=prior_digest)
        is None
    ):
        raise ScratchWorkspaceSafetyError(
            f"refusing to remove {path}: it is not the exact valid registered lease"
        )
    if prior_digest:
        assert lease is not None
        _repair_exact_relocated_git_pointer(identity, root, path, lease)
        if (
            _registered_row(identity, root, path, reason, allow_prior_digest=True)
            is None
        ):
            raise ScratchWorkspaceSafetyError(
                f"refusing to remove {path}: relocation repair changed the exact lease"
            )
    # Only now, with the exact registered lease proven above, may this touch the tree.
    _restore_owner_directory_access(path)
    clean_error: ScratchWorkspaceError | None = None
    try:
        _run_git(path, [*_TRUSTED_MUTATION_CONFIG, "clean", "-ffdx"])
    except ScratchWorkspaceSafetyError:
        # An ownership or containment refusal is never something to continue past; only the
        # clean's own non-zero exit is.
        raise
    except ScratchWorkspaceError as error:
        # That exit is not a reason to abandon the lease: `close()` has already latched
        # `_closed`, so aborting here left a registered checkout no documented route could
        # remove.  Carry the failure and let the typed unlock/remove pair below try, with the
        # registered-row and physical-path proofs deciding whether teardown really succeeded.
        clean_error = error
    if (
        _registered_row(identity, root, path, reason, allow_prior_digest=prior_digest)
        is None
    ):
        raise ScratchWorkspaceSafetyError(
            f"refusing to remove {path}: the exact registered lease changed after clean"
        )
    assert lease is not None
    _remove_external_temp_resource(identity, root, lease)
    if (
        _registered_row(identity, root, path, reason, allow_prior_digest=prior_digest)
        is None
    ):
        raise ScratchWorkspaceSafetyError(
            f"refusing to remove {path}: the exact registered lease changed during resource cleanup"
        )
    _run_git(
        identity.source_root,
        [*_TRUSTED_MUTATION_CONFIG, "worktree", "unlock", os.fspath(path)],
    )
    try:
        _run_git(
            identity.source_root,
            [
                *_TRUSTED_MUTATION_CONFIG,
                "worktree",
                "remove",
                "--force",
                os.fspath(path),
            ],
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
        ) from clean_error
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
    if root_issue is not None:
        return RecoveryReport((), ())
    with _registry_transaction(identity):
        return _recover_stale_workspaces_locked(identity, root)


def _recover_stale_workspaces_locked(
    identity: RepositoryIdentity, root: Path
) -> RecoveryReport:
    """Recover one stable registry snapshot while the helper's transaction is held."""
    reclaimed: list[Path] = []
    preserved: list[Path] = []
    records_with_roots = tuple(
        (record, record_root)
        for record in list_worktree_records(identity)
        if (record_root := _managed_record_root(record, identity, root)) is not None
    )
    owner_counts: dict[str, int] = {}
    for record, _record_root in records_with_roots:
        lease = Lease.from_reason(record.locked_reason or "")
        if lease is not None:
            owner_counts[lease.owner] = owner_counts.get(lease.owner, 0) + 1
    for record, record_root in records_with_roots:
        expected_repository = (
            identity.value if record_root == root else f"sha256:{record_root.name}"
        )
        lease, issues = _record_matches_repository(
            record, identity, record_root, expected_repository=expected_repository
        )
        # A checkout directory an ordinary temp reaper already deleted (SIGKILL, reboot) always
        # carries `missing-or-symlinked-path`, which nulls `lease` above and would wedge this
        # repository for every later allocation. Recover the typed lease directly, only when that
        # is the *sole* defect and the lease is under this repository's own managed root: any
        # other combination (a foreign or invalid lease, an owner/path mismatch, a base-SHA drift,
        # relocation to a prior digest) still falls through to ordinary preservation.
        reclaim_missing = False
        if (
            lease is None
            and issues == ("missing-or-symlinked-path",)
            and record_root == root
        ):
            lease = Lease.from_reason(record.locked_reason or "")
            reclaim_missing = lease is not None
        if (
            lease is None
            or (issues and not reclaim_missing)
            or owner_counts.get(lease.owner, 0) != 1
            or _lease_state(lease) != "stale"
        ):
            preserved.append(record.path)
            continue
        try:
            current_owner_count = sum(
                1
                for current in list_worktree_records(identity)
                if _managed_record_root(current, identity, root) is not None
                and (current_lease := Lease.from_reason(current.locked_reason or ""))
                is not None
                and current_lease.owner == lease.owner
            )
            if current_owner_count != 1:
                preserved.append(record.path)
                continue
            if reclaim_missing:
                _reclaim_missing_stale_path(
                    identity, record_root, record.path, lease.to_reason()
                )
            else:
                _remove_registered_path(
                    identity, record_root, record.path, lease.to_reason()
                )
        except ScratchWorkspaceError:
            # A race after the snapshot is intentionally preservation, not a broader retry.
            preserved.append(record.path)
        else:
            reclaimed.append(record.path)
    return RecoveryReport(tuple(reclaimed), tuple(preserved))


def _path_metadata(path: Path) -> tuple[int, int | None, bool]:
    """Measure below one exact path without following symlinks or leaving its subtree.

    A live peer mutates its own checkout outside the registry lock (`reset --hard`,
    `clean -ffdx`, child writes under `.scratch-child-tmp`), so an entry this walk has
    already queued can vanish before its `lstat`/`scandir` call runs.  That race is
    benign: skip the vanished entry and count it as zero rather than failing the whole
    measurement.  Any other `OSError` (permission denied, I/O error, ...) is a real
    failure and still sets `failed`, on this owner's own root exactly as on a peer's.
    """
    logical = 0
    allocated: int | None = 0
    failed = False
    stack = [path]
    while stack:
        current = stack.pop()
        try:
            info = os.lstat(current)
        except FileNotFoundError:
            continue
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
            except FileNotFoundError:
                pass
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
    owned_temp_paths: set[str] = set()
    temp_placement_checked: set[str] = set()
    managed_physical_paths: set[str] = set(paths_by_key)
    root_issue = _managed_root_issue(root)
    if root_issue is not None:
        violations.append(f"{root}: {root_issue}")
        divergence.append(os.fspath(root))

    for record in records:
        record_root = _managed_record_root(record, identity, root)
        if record_root is None:
            continue
        key = os.fspath(record.path.absolute())
        registered_paths.add(key)
        typed_lease = Lease.from_reason(record.locked_reason or "")
        expected_repository = (
            identity.value if record_root == root else f"sha256:{record_root.name}"
        )
        lease, record_issues = _record_matches_repository(
            record, identity, record_root, expected_repository=expected_repository
        )
        exists = record.path.exists() and not _path_has_symlink_component(
            record.path, record_root
        )
        issues = list(record_issues)
        if record_root != root and lease is not None and not record_issues:
            issues.append("prior-digest-lease")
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
            managed_physical_paths.add(key)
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
                and record_root == root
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
        if lease is not None and lease.external_temp_path:
            temp_path = _external_temp_path(record_root, lease.owner)
            temp_key = os.fspath(temp_path.absolute())
            owned_temp_paths.add(temp_key)
            root_key = os.fspath(record_root)
            if root_key not in temp_placement_checked:
                temp_placement_checked.add(root_key)
                try:
                    _validate_external_temp_placement(
                        identity, record_root, root.parent.parent
                    )
                except (OSError, ScratchWorkspaceError):
                    issues.append("unsafe-external-temp-placement")
            temp_info = _lstat(temp_path)
            if temp_info is None:
                issues.append("missing-external-temp-path")
                divergence.append(os.fspath(temp_path))
            elif stat.S_ISLNK(temp_info.st_mode) or not stat.S_ISDIR(temp_info.st_mode):
                issues.append("unsafe-external-temp-path")
                divergence.append(os.fspath(temp_path))
            else:
                managed_physical_paths.add(temp_key)
                if lease.external_temp_identity != (temp_info.st_dev, temp_info.st_ino):
                    issues.append("external-temp-ownership-mismatch")
                temp_logical, temp_allocated, temp_failed = _path_metadata(temp_path)
                logical = (logical or 0) + temp_logical
                if allocated is None or temp_allocated is None:
                    allocated = None
                else:
                    allocated += temp_allocated
                if temp_failed:
                    issues.append("external-temp-measurement-failed")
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
        if key in registered_paths or key in owned_temp_paths:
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
        managed_path_count=len(managed_physical_paths),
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


def _remove_overlay_tree(target: Path) -> None:
    info = _lstat(target)
    if info is None:
        return
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
        target.unlink()
        return
    try:
        os.chmod(target, stat.S_IMODE(info.st_mode) | 0o700)
        with os.scandir(target) as entries:
            children = tuple(Path(entry.path) for entry in entries)
        for child in children:
            _remove_overlay_tree(child)
        target.rmdir()
    except OSError as error:
        raise ScratchWorkspaceSafetyError(
            f"could not remove the declared overlay tree {target}: {error}"
        ) from error


def _remove_overlay_snapshot(target: Path, snapshot: _OverlaySnapshot) -> None:
    if snapshot.kind == "directory-tree":
        _remove_overlay_tree(target)
    else:
        _remove_overlay_leaf(target)


def _copy_overlay_snapshot(snapshot: _OverlaySnapshot, target: Path) -> None:
    """Materialize exactly the live overlay input admitted before allocation."""
    if snapshot.kind == "missing":
        _remove_overlay_leaf(target)
        return
    if snapshot.kind == "directory-tree":
        _remove_overlay_tree(target)
        try:
            directories = [
                entry for entry in snapshot.entries if entry.kind == "directory"
            ]
            for entry in directories:
                destination = target / entry.relative
                destination.mkdir(mode=0o700)
            for entry in snapshot.entries:
                destination = target / entry.relative
                if entry.kind == "regular":
                    with destination.open("xb") as stream:
                        stream.write(entry.data)
                        stream.flush()
                    destination.chmod(entry.mode, follow_symlinks=False)
                elif entry.kind == "symlink":
                    os.symlink(os.fsdecode(entry.data), destination)
            for entry in reversed(directories):
                (target / entry.relative).chmod(entry.mode, follow_symlinks=False)
        except OSError as error:
            raise ScratchWorkspaceSafetyError(
                f"cannot materialize admitted directory overlay: {snapshot.relative}: {error}"
            ) from error
        return
    if snapshot.kind == "symlink":
        _remove_overlay_leaf(target)
        os.symlink(os.fsdecode(snapshot.data), target)
        return
    if snapshot.kind != "regular" or snapshot.mode is None:
        raise ScratchWorkspaceSafetyError(
            f"unsupported admitted overlay snapshot kind: {snapshot.kind}"
        )
    _remove_overlay_leaf(target)
    try:
        with target.open("xb") as stream:
            stream.write(snapshot.data)
            stream.flush()
        target.chmod(snapshot.mode, follow_symlinks=False)
        if snapshot.atime_ns is not None and snapshot.mtime_ns is not None:
            os.utime(
                target, ns=(snapshot.atime_ns, snapshot.mtime_ns), follow_symlinks=False
            )
    except OSError as error:
        raise ScratchWorkspaceSafetyError(
            f"cannot materialize admitted overlay snapshot: {snapshot.relative}: {error}"
        ) from error


def _sanitize_worktree_attributes(
    root: Path,
    pinned_directories: frozenset[Path],
    snapshots: Sequence[_PinnedAttributeSnapshot],
) -> None:
    """Remove every effective worktree attribute leaf, then restore pinned raw blobs.

    The traversal is confined to the exact registered checkout and never follows a
    symlink.  A non-directory occupying a pinned directory, or an attribute leaf
    whose type is not a regular file, is ambiguous reset topology and fails closed.
    """
    root_info = _lstat(root)
    if (
        root_info is None
        or stat.S_ISLNK(root_info.st_mode)
        or not stat.S_ISDIR(root_info.st_mode)
    ):
        raise ScratchWorkspaceSafetyError(
            "managed checkout root changed before attribute sanitation"
        )
    pending: list[tuple[Path, Path]] = [(root, Path())]
    while pending:
        directory, relative_directory = pending.pop()
        info = _lstat(directory)
        if info is None or stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
            raise ScratchWorkspaceSafetyError(
                f"attribute sanitation encountered an ambiguous directory: {directory}"
            )
        try:
            with os.scandir(directory) as iterator:
                children = sorted(iterator, key=lambda entry: entry.name)
        except OSError as error:
            raise ScratchWorkspaceSafetyError(
                f"cannot scan managed checkout attributes under {directory}: {error}"
            ) from error
        for child in children:
            relative = relative_directory / child.name
            try:
                child_info = child.stat(follow_symlinks=False)
            except OSError as error:
                raise ScratchWorkspaceSafetyError(
                    f"cannot inspect managed checkout attribute path {relative}: {error}"
                ) from error
            if child.name == ".gitattributes":
                if not stat.S_ISREG(child_info.st_mode):
                    raise ScratchWorkspaceSafetyError(
                        f"managed .gitattributes has ambiguous non-regular type: {relative}"
                    )
                try:
                    os.unlink(child.path)
                except OSError as error:
                    raise ScratchWorkspaceSafetyError(
                        f"cannot remove managed .gitattributes {relative}: {error}"
                    ) from error
                continue
            if stat.S_ISDIR(child_info.st_mode):
                pending.append((Path(child.path), relative))
            elif relative in pinned_directories:
                raise ScratchWorkspaceSafetyError(
                    f"pinned directory became a non-directory before reset: {relative}"
                )

    for snapshot in snapshots:
        target = _ensure_non_symlink_parents(root, snapshot.relative)
        if _lstat(target) is not None:
            raise ScratchWorkspaceSafetyError(
                f"managed .gitattributes unexpectedly survived sanitation: {snapshot.relative}"
            )
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
        descriptor: int | None = None
        try:
            descriptor = os.open(target, flags, snapshot.mode)
            with os.fdopen(descriptor, "wb", closefd=True) as stream:
                stream.write(snapshot.data)
                stream.flush()
                os.fchmod(stream.fileno(), snapshot.mode)
        except OSError as error:
            if descriptor is not None:
                with contextlib.suppress(OSError):
                    os.close(descriptor)
            raise ScratchWorkspaceSafetyError(
                f"cannot restore pinned .gitattributes {snapshot.relative}: {error}"
            ) from error
        except BaseException:
            if descriptor is not None:
                with contextlib.suppress(OSError):
                    os.close(descriptor)
            raise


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
    try:
        # Qualify the operation needed by no-clobber publication, not merely SBPL syntax.
        # Failure here is an environment refusal before allocation or any product test.
        # This temporary directory is not a checkout or another workspace backend.
        with tempfile.TemporaryDirectory(prefix="scratch-link-capability-") as root:
            probe = subprocess.run(
                _sandboxed_child_command(
                    os.fspath(_CHILD_SANDBOX_EXECUTABLE),
                    Path(root),
                    (
                        sys.executable,
                        "-I",
                        "-B",
                        "-c",
                        "import os; from pathlib import Path; "
                        "Path('source').write_bytes(b'publication'); "
                        "os.link('source', 'published'); "
                        "assert Path('published').read_bytes() == b'publication'",
                    ),
                ),
                cwd=root,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                close_fds=True,
                # A capability question, not product work: use the plumbing bound.
                timeout=GIT_PLUMBING_TIMEOUT_SECONDS,
            )
    except subprocess.TimeoutExpired as error:
        raise ScratchWorkspaceSafetyError(
            "native sandbox-exec did not answer the managed child profile probe within "
            f"{GIT_PLUMBING_TIMEOUT_SECONDS:g}s"
        ) from error
    if probe.returncode:
        if "sandbox_apply: Operation not permitted" in probe.stderr:
            raise ScratchWorkspaceSafetyError(
                "generic child probes cannot nest the native filesystem-write boundary"
            )
        raise ScratchWorkspaceSafetyError(
            "environment-hard-link-capability: native sandbox-exec rejected the "
            "managed child profile or contained publication: "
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
            # A read-only toolchain query; it answers instantly or the host is wedged.
            timeout=GIT_PLUMBING_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired as error:
        raise ScratchWorkspaceSafetyError(
            "system xcode-select did not resolve the developer toolchain within "
            f"{GIT_PLUMBING_TIMEOUT_SECONDS:g}s"
        ) from error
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
    sandbox_executable: str,
    worktree: Path,
    command: Sequence[str],
    *,
    external_temp_path: Path | None = None,
    process_inspection: bool = False,
) -> tuple[str, ...]:
    """Wrap a child so it can write only working files, never shared Git administration."""
    canonical_worktree = worktree.resolve(strict=True)
    git_file = canonical_worktree / ".git"
    profile = _child_sandbox_profile(
        external_temp_path=external_temp_path, process_inspection=process_inspection
    )
    parameters = [
        "-D",
        f"WRITABLE_ROOT={canonical_worktree}",
        "-D",
        f"WORKTREE_GIT={git_file}",
    ]
    if external_temp_path is not None:
        parameters.extend(
            ("-D", f"TEMP_ROOT={external_temp_path.resolve(strict=True)}")
        )
    return (sandbox_executable, *parameters, "-p", profile, *command)


def _child_sandbox_profile(
    *, external_temp_path: Path | None = None, process_inspection: bool = False
) -> str:
    """Add only the request capabilities bound into this owner's Git lease."""
    lines = _CHILD_SANDBOX_PROFILE.splitlines()
    final_git_denial = lines.pop()
    if external_temp_path is not None:
        lines.extend(
            (
                '(allow file-link (subpath (param "TEMP_ROOT")))',
                '(allow file-write* (subpath (param "TEMP_ROOT")))',
            )
        )
    lines.append(final_git_denial)
    if process_inspection:
        # Only the immutable system observer escapes the inherited sandbox. Its caller and
        # every other executable continue under the ordinary child profile.
        lines.append('(allow process-exec (literal "/bin/ps") (with no-sandbox))')
    return "\n".join(lines)


def _nearest_existing_directory(path: Path) -> Path:
    """Return an existing directory on the allocation filesystem without creating it."""
    candidate = path
    while True:
        try:
            info = os.lstat(candidate)
        except FileNotFoundError:
            parent = candidate.parent
            if parent == candidate:
                raise ScratchWorkspaceSafetyError(
                    f"cannot locate an existing allocation filesystem for {path}"
                ) from None
            candidate = parent
            continue
        except OSError as error:
            raise ScratchWorkspaceSafetyError(
                f"cannot inspect allocation filesystem for {path}: {error}"
            ) from error
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
            raise ScratchWorkspaceSafetyError(
                f"allocation filesystem ancestor must be a non-symlink directory: {candidate}"
            )
        return candidate


def _allocation_unit(path: Path) -> int:
    try:
        filesystem = os.statvfs(path)
    except OSError as error:
        raise ScratchWorkspaceSafetyError(
            f"cannot read filesystem allocation metadata: {error}"
        ) from error
    unit = filesystem.f_frsize or filesystem.f_bsize
    if unit <= 0:
        raise ScratchWorkspaceSafetyError(
            "filesystem did not expose a positive allocation unit"
        )
    return unit


def _round_allocation(value: int, unit: int) -> int:
    return max(unit, ((value + unit - 1) // unit) * unit)


def _stat_fingerprint(info: os.stat_result) -> tuple[int, int, int, int, int, int]:
    return (
        info.st_dev,
        info.st_ino,
        info.st_mode,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )


def _missing_path_is_skip_worktree(source_root: Path, relative: Path) -> bool:
    """Distinguish an intentional missing leaf from a sparse/skip-worktree omission."""
    completed = _run_git(
        source_root,
        ["--literal-pathspecs", "ls-files", "-v", "-z", "--", os.fspath(relative)],
        text=False,
    )
    assert isinstance(completed.stdout, bytes)
    rows = [row for row in completed.stdout.split(b"\0") if row]
    if not rows:
        return False
    if len(rows) != 1 or len(rows[0]) < 3 or rows[0][1:2] != b" ":
        raise ScratchWorkspaceSafetyError(
            f"cannot prove index state for missing overlay: {relative}"
        )
    return rows[0][:1].upper() == b"S"


def _snapshot_overlay_tree(
    source: Path, relative: Path
) -> tuple[tuple[_OverlayTreeEntry, ...], int]:
    entries: list[_OverlayTreeEntry] = []
    fingerprints: dict[Path, tuple[int, int, int, int, int, int]] = {}
    directory_names: dict[Path, tuple[str, ...]] = {}
    source_root = source.resolve(strict=True)

    def walk(directory: Path, inside: Path) -> None:
        before = _lstat(directory)
        if (
            before is None
            or stat.S_ISLNK(before.st_mode)
            or not stat.S_ISDIR(before.st_mode)
        ):
            raise ScratchWorkspaceSafetyError(
                f"directory overlay changed during snapshot: {relative / inside}"
            )
        try:
            with os.scandir(directory) as stream:
                names = tuple(sorted(entry.name for entry in stream))
        except OSError as error:
            raise ScratchWorkspaceSafetyError(
                f"cannot read directory overlay entries: {relative / inside}: {error}"
            ) from error
        fingerprints[directory] = _stat_fingerprint(before)
        directory_names[directory] = names
        entries.append(
            _OverlayTreeEntry(inside, "directory", b"", stat.S_IMODE(before.st_mode))
        )
        for name in names:
            child = directory / name
            child_inside = inside / name
            info = _lstat(child)
            if info is None:
                raise ScratchWorkspaceSafetyError(
                    f"directory overlay changed during snapshot: {relative / child_inside}"
                )
            if stat.S_ISDIR(info.st_mode) and not stat.S_ISLNK(info.st_mode):
                walk(child, child_inside)
                continue
            if stat.S_ISLNK(info.st_mode):
                try:
                    target_text = os.readlink(child)
                    final = os.lstat(child)
                except OSError as error:
                    raise ScratchWorkspaceSafetyError(
                        f"cannot read directory overlay symlink: {relative / child_inside}: {error}"
                    ) from error
                if _stat_fingerprint(info) != _stat_fingerprint(final):
                    raise ScratchWorkspaceSafetyError(
                        f"directory overlay changed during snapshot: {relative / child_inside}"
                    )
                target_path = Path(target_text)
                if target_path.is_absolute():
                    raise ScratchWorkspaceSafetyError(
                        f"directory overlay contains an absolute symlink: {relative / child_inside}"
                    )
                try:
                    resolved_target = Path(os.path.realpath(child, strict=True))
                except FileNotFoundError:
                    resolved_target = Path(os.path.realpath(child))
                except (OSError, RuntimeError) as error:
                    raise ScratchWorkspaceSafetyError(
                        f"cannot resolve directory overlay symlink: {relative / child_inside}: {error}"
                    ) from error
                if not resolved_target.is_relative_to(source_root):
                    raise ScratchWorkspaceSafetyError(
                        f"directory overlay contains an escaping symlink: {relative / child_inside}"
                    )
                fingerprints[child] = _stat_fingerprint(final)
                entries.append(
                    _OverlayTreeEntry(
                        child_inside,
                        "symlink",
                        os.fsencode(target_text),
                        stat.S_IMODE(info.st_mode),
                    )
                )
                continue
            if not stat.S_ISREG(info.st_mode):
                raise ScratchWorkspaceSafetyError(
                    f"directory overlay contains a special file: {relative / child_inside}"
                )
            try:
                descriptor = os.open(child, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
            except OSError as error:
                raise ScratchWorkspaceSafetyError(
                    f"cannot read directory overlay file: {relative / child_inside}: {error}"
                ) from error
            try:
                opened = os.fstat(descriptor)
                with os.fdopen(descriptor, "rb", closefd=True) as stream:
                    data = stream.read()
                    final = os.fstat(stream.fileno())
            except BaseException:
                with contextlib.suppress(OSError):
                    os.close(descriptor)
                raise
            if (
                _stat_fingerprint(info) != _stat_fingerprint(opened)
                or _stat_fingerprint(opened) != _stat_fingerprint(final)
                or len(data) != final.st_size
            ):
                raise ScratchWorkspaceSafetyError(
                    f"directory overlay file changed during snapshot: {relative / child_inside}"
                )
            fingerprints[child] = _stat_fingerprint(final)
            entries.append(
                _OverlayTreeEntry(
                    child_inside, "regular", data, stat.S_IMODE(final.st_mode)
                )
            )

    walk(source, Path("."))
    for path, expected in fingerprints.items():
        current = _lstat(path)
        if current is None or _stat_fingerprint(current) != expected:
            raise ScratchWorkspaceSafetyError(
                f"directory overlay changed during snapshot: {path}"
            )
        if path in directory_names:
            try:
                with os.scandir(path) as stream:
                    names = tuple(sorted(entry.name for entry in stream))
            except OSError as error:
                raise ScratchWorkspaceSafetyError(
                    f"cannot recheck directory overlay entries: {path}: {error}"
                ) from error
            if names != directory_names[path]:
                raise ScratchWorkspaceSafetyError(
                    f"directory overlay changed during snapshot: {path}"
                )
    return tuple(entries), entries[0].mode


def _snapshot_declared_overlays(
    source_root: Path,
    paths: Sequence[Path],
    allocation_root: Path,
    *,
    required_regular_paths: frozenset[Path] = frozenset(),
    generated_specs: Mapping[Path, bytes] | None = None,
) -> tuple[tuple[_OverlaySnapshot, ...], CheckoutEstimate]:
    """Snapshot and conservatively measure every declared live mutation input."""
    if len(set(paths)) != len(paths):
        raise ScratchWorkspaceSafetyError(
            "declared live mutation paths must not contain duplicates"
        )
    if not required_regular_paths.issubset(paths):
        raise ScratchWorkspaceSafetyError(
            "required regular inputs must be included in the live declaration"
        )
    generated = dict(generated_specs or {})
    if not generated.keys() <= required_regular_paths or not all(
        isinstance(data, bytes) for data in generated.values()
    ):
        raise ScratchWorkspaceSafetyError(
            "generated inputs must be required probe spec bytes"
        )
    unit = _allocation_unit(allocation_root)
    snapshots: list[_OverlaySnapshot] = []
    logical_bytes = 0
    allocated_bytes = 0
    directories: set[Path] = set()
    for relative in sorted(paths, key=os.fspath):
        if _source_has_symlink_parent(source_root, relative):
            raise ScratchWorkspaceSafetyError(
                f"overlay source crosses a symlink component: {relative}"
            )
        for parent in relative.parents:
            if parent == Path("."):
                break
            directories.add(parent)
        source = source_root / relative
        before = _lstat(source)
        if relative in generated:
            if before is not None:
                raise ScratchWorkspaceSafetyError(
                    f"generated probe spec would replace a source path: {relative}"
                )
            data = generated[relative]
            logical_bytes += len(data)
            allocated_bytes += _round_allocation(len(data), unit)
            snapshots.append(
                _OverlaySnapshot(relative, "regular", data, 0o600, None, None)
            )
            continue
        if before is None:
            if relative in required_regular_paths:
                raise ScratchWorkspaceSafetyError(
                    f"probe spec must exist as a regular source file: {relative}"
                )
            if _missing_path_is_skip_worktree(source_root, relative):
                raise ScratchWorkspaceSafetyError(
                    f"missing overlay is sparse or skip-worktree omitted: {relative}"
                )
            snapshots.append(
                _OverlaySnapshot(relative, "missing", b"", None, None, None)
            )
            continue
        if stat.S_ISDIR(before.st_mode) and not stat.S_ISLNK(before.st_mode):
            if relative in required_regular_paths:
                raise ScratchWorkspaceSafetyError(
                    f"probe spec must be a regular source file: {relative}"
                )
            entries, root_mode = _snapshot_overlay_tree(source, relative)
            for entry in entries:
                if entry.kind == "regular":
                    logical_bytes += len(entry.data)
                    allocated_bytes += _round_allocation(len(entry.data), unit)
                elif entry.kind == "symlink":
                    logical_bytes += len(entry.data) + 1
                    allocated_bytes += _round_allocation(len(entry.data), unit) + unit
                else:
                    logical_bytes += 1
                    allocated_bytes += unit
            snapshots.append(
                _OverlaySnapshot(
                    relative=relative,
                    kind="directory-tree",
                    data=b"",
                    mode=root_mode,
                    atime_ns=None,
                    mtime_ns=None,
                    entries=entries,
                )
            )
            continue
        if stat.S_ISLNK(before.st_mode):
            if relative in required_regular_paths:
                raise ScratchWorkspaceSafetyError(
                    f"probe spec must not be a symlink: {relative}"
                )
            try:
                target = os.readlink(source)
                after = os.lstat(source)
            except OSError as error:
                raise ScratchWorkspaceSafetyError(
                    f"cannot measure overlay symlink: {source}: {error}"
                ) from error
            if _stat_fingerprint(before) != _stat_fingerprint(after):
                raise ScratchWorkspaceSafetyError(
                    f"overlay symlink changed during measurement: {relative}"
                )
            data = os.fsencode(target)
            logical_bytes += len(data)
            allocated_bytes += _round_allocation(len(data), unit)
            snapshots.append(
                _OverlaySnapshot(relative, "symlink", data, None, None, None)
            )
            continue
        if not stat.S_ISREG(before.st_mode):
            raise ScratchWorkspaceSafetyError(
                f"overlay accepts regular files, symlinks, directories, or missing leaves: {source}"
            )
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        try:
            descriptor = os.open(source, flags)
        except OSError as error:
            raise ScratchWorkspaceSafetyError(
                f"cannot open overlay source without following symlinks: {source}: {error}"
            ) from error
        try:
            opened = os.fstat(descriptor)
            if (
                relative in required_regular_paths
                and opened.st_size > 0
                and getattr(opened, "st_blocks", 0) * 512 < opened.st_size
            ):
                raise ScratchWorkspaceSafetyError(
                    f"probe spec must not be sparse: {relative}"
                )
            with os.fdopen(descriptor, "rb", closefd=True) as stream:
                data = stream.read()
                final = os.fstat(stream.fileno())
        except BaseException:
            with contextlib.suppress(OSError):
                os.close(descriptor)
            raise
        if (
            _stat_fingerprint(before) != _stat_fingerprint(opened)
            or _stat_fingerprint(opened) != _stat_fingerprint(final)
            or len(data) != final.st_size
        ):
            raise ScratchWorkspaceSafetyError(
                f"overlay regular file changed during measurement: {relative}"
            )
        logical_bytes += len(data)
        allocated_bytes += _round_allocation(len(data), unit)
        snapshots.append(
            _OverlaySnapshot(
                relative=relative,
                kind="regular",
                data=data,
                mode=stat.S_IMODE(final.st_mode),
                atime_ns=final.st_atime_ns,
                mtime_ns=final.st_mtime_ns,
            )
        )
    logical_bytes += len(directories)
    allocated_bytes += len(directories) * unit
    return tuple(snapshots), CheckoutEstimate(
        allocated_bytes=allocated_bytes,
        logical_bytes=logical_bytes,
        lfs_bytes=0,
        method=(
            "live declared spec/overlay bytes, tree directories, symlink entries and "
            "targets, and parent directories rounded to filesystem allocation unit "
            f"{unit}"
        ),
    )


def _combined_checkout_estimate(
    pinned: CheckoutEstimate, live: CheckoutEstimate
) -> CheckoutEstimate:
    return CheckoutEstimate(
        allocated_bytes=pinned.allocated_bytes + live.allocated_bytes,
        logical_bytes=pinned.logical_bytes + live.logical_bytes,
        lfs_bytes=pinned.lfs_bytes,
        method=f"{pinned.method}; {live.method}",
        neutralized_filters=pinned.neutralized_filters,
    )


def _pinned_tree_entries(
    identity: RepositoryIdentity, base_sha: str
) -> tuple[dict[Path, _PinnedTreeEntry], frozenset[Path]]:
    """Read pinned blob topology without materializing a checkout."""
    listing = _run_git(
        identity.source_root,
        ["ls-tree", "-r", "-z", "--full-tree", base_sha],
        text=False,
    ).stdout
    assert isinstance(listing, bytes)
    entries: dict[Path, _PinnedTreeEntry] = {}
    directories: set[Path] = set()
    for raw_entry in listing.split(b"\0"):
        if not raw_entry:
            continue
        metadata, separator, raw_path = raw_entry.partition(b"\t")
        fields = metadata.split()
        if not separator or len(fields) != 3:
            raise ScratchWorkspaceSafetyError(
                "pinned tree topology could not be validated"
            )
        mode_bytes, object_type, object_sha_bytes = fields
        if object_type == b"commit" and mode_bytes == b"160000":
            # A submodule gitlink materializes as one empty directory: `git worktree add`
            # never populates it.  Record it as pinned topology so a declared overlay still
            # cannot replace it, and read no blob for it.
            try:
                gitlink = _safe_relative_path(os.fsdecode(raw_path))
            except (UnicodeDecodeError, ValueError) as error:
                raise ScratchWorkspaceSafetyError(
                    "pinned tree has unsupported path or object metadata"
                ) from error
            directories.add(gitlink)
            for parent in gitlink.parents:
                if parent == Path("."):
                    break
                directories.add(parent)
            continue
        if object_type != b"blob" or mode_bytes not in {
            b"100644",
            b"100755",
            b"120000",
        }:
            raise ScratchWorkspaceSafetyError(
                "pinned tree contains a non-blob semantic input"
            )
        try:
            relative = _safe_relative_path(os.fsdecode(raw_path))
            object_sha = object_sha_bytes.decode("ascii")
        except (UnicodeDecodeError, ValueError) as error:
            raise ScratchWorkspaceSafetyError(
                "pinned tree has unsupported path or object metadata"
            ) from error
        if relative in entries:
            raise ScratchWorkspaceSafetyError("pinned tree contains duplicate paths")
        mode = mode_bytes.decode("ascii")
        entries[relative] = _PinnedTreeEntry(
            "symlink" if mode == "120000" else "regular", object_sha, mode
        )
        for parent in relative.parents:
            if parent == Path("."):
                break
            directories.add(parent)
    return entries, frozenset(directories)


def _pinned_attribute_snapshots(
    identity: RepositoryIdentity,
    entries: Mapping[Path, _PinnedTreeEntry],
    directories: frozenset[Path],
) -> tuple[_PinnedAttributeSnapshot, ...]:
    """Read exact regular `.gitattributes` blobs; refuse ambiguous tree topology."""
    if any(path.name == ".gitattributes" for path in directories):
        raise ScratchWorkspaceSafetyError(
            "pinned .gitattributes must be a regular file, not a directory"
        )
    snapshots: list[_PinnedAttributeSnapshot] = []
    for relative, entry in sorted(entries.items(), key=lambda item: os.fspath(item[0])):
        if relative.name != ".gitattributes":
            continue
        if entry.kind != "regular" or entry.mode not in {"100644", "100755"}:
            raise ScratchWorkspaceSafetyError(
                f"pinned .gitattributes must be a regular file: {relative}"
            )
        data = _run_git(
            identity.source_root, ["cat-file", "blob", entry.object_sha], text=False
        ).stdout
        assert isinstance(data, bytes)
        snapshots.append(
            _PinnedAttributeSnapshot(
                relative=relative,
                data=data,
                mode=0o755 if entry.mode == "100755" else 0o644,
            )
        )
    return tuple(snapshots)


def _has_prefix_collision(paths: Sequence[Path]) -> bool:
    ordered = tuple(paths)
    return any(
        left != right and (left in right.parents or right in left.parents)
        for index, left in enumerate(ordered)
        for right in ordered[index + 1 :]
    )


def _validate_virtual_input_topology(
    declared_paths: Sequence[Path],
    target_paths: Sequence[str],
    entries: Mapping[Path, _PinnedTreeEntry],
    directories: frozenset[Path],
) -> tuple[Path, ...]:
    """Reject path structure that an admitted overlay cannot safely reproduce."""
    if _has_prefix_collision(declared_paths):
        raise ScratchWorkspaceSafetyError(
            "declared spec/overlay paths must not have prefix collisions"
        )
    safe_targets: list[Path] = []
    for raw_target in target_paths:
        try:
            target = _safe_relative_path(raw_target)
        except ScratchWorkspaceSafetyError:
            continue
        safe_targets.append(target)
        for declared in declared_paths:
            if target != declared and (
                declared in target.parents or target in declared.parents
            ):
                raise ScratchWorkspaceSafetyError(
                    "probe target and declared input paths must not have prefix collisions"
                )
    for declared in declared_paths:
        if declared in directories:
            raise ScratchWorkspaceSafetyError(
                f"declared input would replace a pinned directory: {declared}"
            )
        for parent in declared.parents:
            if parent == Path("."):
                break
            entry = entries.get(parent)
            if entry is not None:
                raise ScratchWorkspaceSafetyError(
                    f"declared input crosses a pinned non-directory parent: {parent}"
                )
    return tuple(safe_targets)


def _virtual_probe_files(
    identity: RepositoryIdentity,
    entries: Mapping[Path, _PinnedTreeEntry],
    directories: frozenset[Path],
    snapshots: Sequence[_OverlaySnapshot],
    target_paths: Sequence[Path],
    node_test_path: NodeTestPathPredicate,
    python_test_path: PythonTestPathPredicate,
) -> dict[str, tuple[str, bytes]]:
    """Build only semantic target/test bytes from Git blobs plus admitted snapshots."""
    needed: set[Path] = set(target_paths)
    for target in target_paths:
        needed.update(parent for parent in target.parents if parent != Path("."))
    needed.update(
        path
        for path in entries
        if path.parts and (python_test_path(path) or node_test_path(path))
    )
    for snapshot in snapshots:
        needed.add(snapshot.relative)
        needed.update(
            parent for parent in snapshot.relative.parents if parent != Path(".")
        )

    files: dict[str, tuple[str, bytes]] = {}
    for relative in sorted(needed, key=os.fspath):
        entry = entries.get(relative)
        if entry is not None:
            raw = _run_git(
                identity.source_root, ["cat-file", "blob", entry.object_sha], text=False
            ).stdout
            assert isinstance(raw, bytes)
            files[relative.as_posix()] = (entry.kind, raw)
        elif relative in directories:
            files[relative.as_posix()] = ("directory", b"")
        else:
            files[relative.as_posix()] = ("missing", b"")
    for snapshot in snapshots:
        kind = "directory" if snapshot.kind == "directory-tree" else snapshot.kind
        files[snapshot.relative.as_posix()] = (kind, snapshot.data)
    return files


def _declared_filter_name(value: bytes) -> str:
    """Decode one declared `filter=` attribute value into a neutralizable driver name.

    The name becomes a `-c filter.<name>.…=` key, so a value carrying `=` or a control
    byte cannot be expressed as one override and would silently leave the project's own
    smudge program in charge of the checkout.  That is exactly the execution this module
    refuses, so an inexpressible name fails closed by name instead.
    """
    try:
        name = value.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ScratchWorkspaceSafetyError(
            "declared checkout filter name is not decodable text"
        ) from error
    if not name or len(name) > 128 or _UNSAFE_FILTER_NAME.search(name):
        raise ScratchWorkspaceSafetyError(
            f"declared checkout filter cannot be neutralized per command: {name!r}"
        )
    return name


def _filter_neutralization_config(names: Sequence[str]) -> tuple[str, ...]:
    """Build the per-command `-c` overrides that disable one declared filter each.

    Git resolves a filter driver as `process`, else `clean`/`smudge`; an empty value for all three
    leaves the driver undefined for this call only, and `required=false` makes an undefined driver
    pass the raw blob through instead of failing the checkout. Measured on a repository declaring
    `a.txt filter=expando` with smudge program `sed s/RAW/SMUDGED-XXXXXXXXXXXXXXXXXXXX/` against
    an 18-byte blob: the ambient checkout wrote 43 bytes and ran the program, the neutralized one
    wrote exactly 18 and ran nothing. These are argv words for one call, never shared Git
    configuration: the lifecycle contract forbids a probe writing anything shared, and a
    repository-level override would leak into the operator's own work.
    """
    arguments: list[str] = []
    for name in names:
        arguments.extend(
            (
                "-c",
                f"filter.{name}.process=",
                "-c",
                f"filter.{name}.clean=",
                "-c",
                f"filter.{name}.smudge=",
                "-c",
                f"filter.{name}.required=false",
            )
        )
    return tuple(arguments)


def _checkout_config_values(
    identity: RepositoryIdentity, key: str
) -> tuple[bytes, ...]:
    """Read every effective checkout-affecting config value without mutating config."""
    completed = _run_git(
        identity.source_root,
        ["config", "--null", "--get-all", key],
        text=False,
        check=False,
    )
    if completed.returncode == 1:
        return ()
    if completed.returncode:
        assert isinstance(completed.stderr, bytes)
        raise ScratchWorkspaceSafetyError(
            f"cannot prove checkout configuration {key}: "
            f"{completed.stderr.decode('utf-8', 'replace').strip()}"
        )
    assert isinstance(completed.stdout, bytes)
    values = completed.stdout.split(b"\0")
    if values and values[-1] == b"":
        values.pop()
    if not values or any(not value for value in values):
        raise ScratchWorkspaceSafetyError(f"checkout configuration {key} was ambiguous")
    return tuple(values)


def _line_ending_worst_case(size: int) -> int:
    """Bound a materialized blob whose LF bytes may each become CRLF."""
    return size * 2


def _ident_worst_case(size: int) -> int:
    """Bound a materialized blob whose `$Id$` keywords are all expanded.

    `$Id$` is four bytes and checks out as `$Id: <40 hex> $` — note the space before the
    closing `$` — forty-three bytes longer, so a blob made of nothing but keywords is the
    worst case.
    """
    return size + (size // 4) * 43


def _encoding_worst_case(size: int) -> int:
    """Bound a materialized blob re-encoded to a declared `working-tree-encoding`.

    Git re-encodes through iconv, and every encoding iconv can target spends at most four
    bytes per Unicode code point — UTF-32 is exactly four, and four is also UTF-8's own
    maximum — while the pinned blob Git re-encodes *from* is UTF-8 and spends at least one
    byte per code point.  The blob therefore carries at most `size` code points and the
    working-tree file at most `size * 4` bytes, plus a byte-order mark of at most four
    bytes for the widest encoding that emits one.
    """
    return size * 4 + 4


def _estimate_checkout_capacity(
    identity: RepositoryIdentity, base_sha: str, allocation_root: Path
) -> CheckoutEstimate:
    """Conservatively estimate one checkout from its pinned tree and attributes.

    A transform that changes materialized *size* is bounded rather than refused: the
    estimator only owes a number that is never smaller than what lands on disk, and
    `* text=auto` — the single most common `.gitattributes` line there is — used to refuse
    the mandated probe route outright on an enormous share of real repositories.  A
    declared checkout filter is not bounded but *removed*: the returned estimate names the
    drivers every materializing call must neutralize, and the raw blob it then measures is
    exact rather than a bound.  What still refuses is a shape Git metadata cannot describe
    at all — an unreadable attribute state, an unsupported tree entry, an unmeasurable
    listing, and a filter name that cannot be expressed as one `-c` override.
    """
    # `input` keeps LF in the working tree; only `true`/`crlf`-style values expand.  An
    # unrecognised value is treated as expanding, which is the conservative direction.
    config_line_endings_expand = any(
        value.strip().lower() not in {b"false", b"input"}
        for value in _checkout_config_values(identity, "core.autocrlf")
    ) or any(
        value.strip().lower() != b"lf"
        for value in _checkout_config_values(identity, "core.eol")
    )
    # `git worktree add` copies `info/sparse-checkout` into the new worktree, so an enabled
    # cone materializes a *subset* of this full-tree walk.  A subset never costs more, so
    # the number stays a truthful upper bound — the only property this estimate owes — and
    # `method` says so rather than letting a reader take it for a measured checkout.  The
    # risk sparse checkout really carries is a probe input that never lands on disk, and
    # `_assert_required_paths_materialized` is what names that after allocation.
    sparse_checkout = any(
        value.strip().lower() not in {b"false", b"0", b"no", b"off"}
        for value in _checkout_config_values(identity, "core.sparseCheckout")
    )
    listing = _run_git(
        identity.source_root,
        ["ls-tree", "-r", "-z", "-l", "--full-tree", base_sha],
        text=False,
    ).stdout
    assert isinstance(listing, bytes)
    entries: list[tuple[str, int, bytes]] = []
    paths: list[bytes] = []
    submodule_paths: list[bytes] = []
    for raw_entry in listing.split(b"\0"):
        if not raw_entry:
            continue
        metadata, separator, raw_path = raw_entry.partition(b"\t")
        fields = metadata.split()
        if not separator or len(fields) != 4:
            raise ScratchWorkspaceSafetyError(
                "Git tree listing could not be measured conservatively"
            )
        mode_bytes, object_type, object_sha_bytes, size_bytes = fields
        try:
            mode = mode_bytes.decode("ascii")
            object_sha_bytes.decode("ascii")
        except UnicodeDecodeError as error:
            raise ScratchWorkspaceSafetyError(
                "Git tree entry has unsupported metadata"
            ) from error
        if object_type == b"commit" and mode == "160000":
            # `git worktree add` leaves a gitlink as an empty directory, so it costs one
            # directory entry and no bytes.  Its size column is `-`, never an integer.
            submodule_paths.append(raw_path)
            continue
        if object_type != b"blob" or mode == "160000":
            raise ScratchWorkspaceSafetyError(
                "non-blob checkout entries cannot be estimated safely"
            )
        try:
            size = int(size_bytes)
        except ValueError as error:
            raise ScratchWorkspaceSafetyError(
                "Git tree entry has unsupported size metadata"
            ) from error
        if mode not in {"100644", "100755", "120000"} or size < 0:
            raise ScratchWorkspaceSafetyError(
                f"unsupported checkout entry mode: {mode}"
            )
        entries.append((mode, size, raw_path))
        paths.append(raw_path)

    checkout_attributes = (
        b"filter",
        b"text",
        b"eol",
        b"working-tree-encoding",
        b"ident",
    )
    attributes = _run_git_input(
        identity.source_root,
        [
            *_NEUTRAL_ATTRIBUTES_CONFIG,
            "--literal-pathspecs",
            "check-attr",
            f"--source={base_sha}",
            "-z",
            "--stdin",
            *(attribute.decode("ascii") for attribute in checkout_attributes),
        ],
        b"\0".join(paths) + (b"\0" if paths else b""),
    ).stdout
    fields = attributes.split(b"\0")
    if fields and fields[-1] == b"":
        fields.pop()
    if len(fields) != len(entries) * len(checkout_attributes) * 3:
        raise ScratchWorkspaceSafetyError(
            "Git checkout attributes could not be measured conservatively"
        )
    attribute_values: dict[tuple[bytes, bytes], bytes] = {}
    known_paths = frozenset(paths)
    for index in range(0, len(fields), 3):
        path_value, attribute, value = fields[index : index + 3]
        key = (path_value, attribute)
        if (
            path_value not in known_paths
            or attribute not in checkout_attributes
            or key in attribute_values
        ):
            raise ScratchWorkspaceSafetyError(
                "Git checkout materialization attributes were ambiguous"
            )
        attribute_values[key] = value

    unit = _allocation_unit(allocation_root)
    logical_bytes = 0
    allocated_bytes = 0
    line_ending_bounded = 0
    ident_bounded = 0
    encoding_bounded = 0
    neutralized_filters: set[str] = set()
    directories: set[bytes] = {b""}
    for mode, blob_size, raw_path in entries:
        values = {
            attribute: attribute_values.get((raw_path, attribute))
            for attribute in checkout_attributes
        }
        if any(value is None for value in values.values()):
            raise ScratchWorkspaceSafetyError(
                "Git checkout materialization attribute state was incomplete"
            )
        filter_value = values[b"filter"]
        assert isinstance(filter_value, bytes)
        materialized_size = blob_size
        if filter_value not in {b"unspecified", b"unset"}:
            # Every declared driver — `lfs` included — is neutralized per materializing
            # command, so the blob lands raw at exactly the size `ls-tree` already reported
            # and no project-controlled program runs.  An LFS path therefore materializes as
            # its pointer file, which is the whole reason this size is exact.
            neutralized_filters.add(_declared_filter_name(filter_value))
        # A symlink's blob is its target path and Git rewrites nothing inside it.
        if mode != "120000":
            # Git checks a blob out in this order — `ident`, then line endings, then
            # `working-tree-encoding` — so the bounds compose in that order and each one
            # sees the bytes the previous one already expanded.
            if values[b"ident"] not in {b"unspecified", b"unset"}:
                materialized_size = _ident_worst_case(materialized_size)
                ident_bounded += 1
            text_value = values[b"text"]
            eol_value = values[b"eol"]
            # `unset` is `-text`, an explicitly binary path Git never rewrites, and an
            # explicit `eol=lf` pins the checkout to LF.  Any other declared value —
            # `set`, `auto`, `crlf`, `native` — can turn each LF into CRLF, and
            # `unspecified` falls back to this repository's own `core.autocrlf`/`core.eol`.
            declared = text_value != b"unspecified" or eol_value not in {
                b"unspecified",
                b"unset",
            }
            if (
                text_value != b"unset"
                and eol_value != b"lf"
                and (declared or config_line_endings_expand)
            ):
                materialized_size = _line_ending_worst_case(materialized_size)
                line_ending_bounded += 1
            if values[b"working-tree-encoding"] not in {b"unspecified", b"unset"}:
                materialized_size = _encoding_worst_case(materialized_size)
                encoding_bounded += 1
        logical_bytes += materialized_size
        allocated_bytes += _round_allocation(materialized_size, unit)
        components = raw_path.split(b"/")[:-1]
        current = b""
        for component in components:
            current = component if not current else current + b"/" + component
            directories.add(current)

    # A gitlink costs the empty directory `git worktree add` leaves behind, and nothing else.
    for raw_path in submodule_paths:
        current = b""
        for component in raw_path.split(b"/"):
            current = component if not current else current + b"/" + component
            directories.add(current)

    # Count every materialized directory plus the linked-worktree `.git` control file.
    allocated_bytes += (len(directories) + 1) * unit
    logical_bytes += len(directories) + 1
    ordered_filters = tuple(sorted(neutralized_filters))
    return CheckoutEstimate(
        allocated_bytes=allocated_bytes,
        logical_bytes=logical_bytes,
        lfs_bytes=0,
        method=(
            "git ls-tree blob sizes rounded to filesystem allocation unit "
            f"{unit}, plus directory/.git overhead; "
            f"repository line-ending config expands={config_line_endings_expand}; "
            f"CRLF worst case (every LF doubled) applied to {line_ending_bounded} paths; "
            f"$Id$ keyword worst case applied to {ident_bounded} paths; "
            "working-tree-encoding worst case (four bytes per code point plus a byte-order "
            f"mark) applied to {encoding_bounded} paths; "
            f"{len(ordered_filters)} declared checkout filters neutralized per command "
            f"({', '.join(ordered_filters) or 'none'}), so every filtered path — a Git LFS "
            "pointer file included — materializes as its raw blob at exactly this size; "
            f"sparse checkout enabled={sparse_checkout}"
            + (
                ", so this full-tree figure is an upper bound on a checkout that "
                "materializes only part of the tree, not a measurement of it"
                if sparse_checkout
                else ""
            )
            + f"; {len(submodule_paths)} submodule entries counted as empty directories"
        ),
        neutralized_filters=ordered_filters,
    )


def _capacity_snapshot(
    identity: RepositoryIdentity, current_root: Path
) -> _CapacitySnapshot:
    """Measure exact valid live rows; refuse every ambiguous managed state."""
    root_issue = _managed_root_issue(current_root)
    if root_issue is not None:
        raise ScratchWorkspaceSafetyError(root_issue)
    records = list_worktree_records(identity)
    scoped_records: list[tuple[WorktreeRecord, Path, Lease]] = []
    owners: list[str] = []
    registered_current_paths: set[str] = set()
    for record in records:
        record_root = _managed_record_root(record, identity, current_root)
        if record_root is None:
            continue
        expected_repository = (
            identity.value
            if record_root == current_root
            else f"sha256:{record_root.name}"
        )
        lease, issues = _record_matches_repository(
            record, identity, record_root, expected_repository=expected_repository
        )
        if lease is None or issues:
            raise ScratchWorkspaceSafetyError(
                f"unsupported managed registry state at {record.path}"
            )
        state = _lease_state(lease)
        if record_root != current_root:
            raise ScratchWorkspaceSafetyError(
                f"prior-digest lease is {state}; relocation must be recovered exactly first"
            )
        if state != "live":
            raise ScratchWorkspaceSafetyError(
                f"managed lease is {state} after recovery: {record.path}"
            )
        key = os.fspath(record.path.absolute())
        registered_current_paths.add(key)
        scoped_records.append((record, record_root, lease))
        owners.append(lease.owner)
    if len(set(owners)) != len(owners):
        raise ScratchWorkspaceSafetyError("duplicate managed owners are ambiguous")
    if any(lease.external_temp_path for _record, _root, lease in scoped_records):
        _validate_external_temp_placement(
            identity, current_root, current_root.parent.parent
        )
    direct_current_paths = {
        os.fspath(path.absolute()) for path in _direct_paths(current_root)
    }
    owned_temp_paths: dict[str, Path] = {}
    for _record, record_root, lease in scoped_records:
        if not lease.external_temp_path:
            continue
        temp_path = _external_temp_path(record_root, lease.owner)
        info = _lstat(temp_path)
        if (
            info is None
            or stat.S_ISLNK(info.st_mode)
            or not stat.S_ISDIR(info.st_mode)
            or lease.external_temp_identity != (info.st_dev, info.st_ino)
        ):
            raise ScratchWorkspaceSafetyError(
                f"external temporary resource is missing, unsafe, or differs from its lease identity: {temp_path}"
            )
        owned_temp_paths[os.fspath(temp_path.absolute())] = temp_path
    if direct_current_paths != registered_current_paths | set(owned_temp_paths):
        raise ScratchWorkspaceSafetyError(
            "managed registry/path state diverges; capacity cannot be proven"
        )
    logical_total = 0
    allocated_total = 0
    for record, _record_root, lease in scoped_records:
        logical, allocated, failed = _path_metadata(record.path)
        if failed or allocated is None:
            raise ScratchWorkspaceSafetyError(
                f"filesystem allocation metadata unavailable for {record.path}"
            )
        logical_total += logical
        allocated_total += allocated
        if lease.external_temp_path:
            temp_path = _external_temp_path(_record_root, lease.owner)
            temp_logical, temp_allocated, temp_failed = _path_metadata(temp_path)
            if temp_failed or temp_allocated is None:
                raise ScratchWorkspaceSafetyError(
                    f"external temporary allocation metadata unavailable for {temp_path}"
                )
            logical_total += temp_logical
            allocated_total += temp_allocated
    return _CapacitySnapshot(
        live_owners=tuple(sorted(owners)),
        logical_bytes=logical_total,
        allocated_bytes=allocated_total,
    )


def _free_bytes(path: Path, reader: DiskUsageReader) -> int:
    try:
        usage = reader(path)
        free = usage[2]
    except (IndexError, OSError, TypeError, ValueError) as error:
        raise ScratchWorkspaceSafetyError(
            f"free-space measurement failed: {error}"
        ) from error
    if isinstance(free, bool) or not isinstance(free, int) or free < 0:
        raise ScratchWorkspaceSafetyError(
            "free-space measurement did not return a non-negative integer"
        )
    return free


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
        capacity_limits: CapacityLimits | None = None,
        temporary_root: str | os.PathLike[str] | None = None,
        capabilities: Sequence[str] = (),
        owned_paths: Sequence[str | os.PathLike[str]] = (),
        required_regular_paths: Sequence[str | os.PathLike[str]] = (),
        _probe_spec_requirements: ProbeSpecRequirements | None = None,
        _probe_spec_validator: ProbeSpecValidator | None = None,
        _node_test_path: NodeTestPathPredicate | None = None,
        _python_test_path: PythonTestPathPredicate | None = None,
        _preselected_probe_selections: Mapping[Path, Mapping[str, Any]] | None = None,
        _probe_grouping_selector: ProbeGroupingSelector | None = None,
        _generated_specs: Mapping[Path, bytes] | None = None,
        _capacity_estimator: CapacityEstimator = _estimate_checkout_capacity,
        _disk_usage_reader: DiskUsageReader = shutil.disk_usage,
    ) -> None:
        self.identity = resolve_repository(repository)
        self.owner = _safe_owner(owner)
        self.base_sha = resolve_full_sha(self.identity, ref)
        self.managed_root = managed_root_for(self.identity, temporary_root)
        self.capacity_limits = capacity_limits
        if not isinstance(capabilities, Sequence) or isinstance(
            capabilities, (str, bytes)
        ):
            raise ScratchWorkspaceSafetyError("invalid measurement capability request")
        requested_capabilities = tuple(capabilities)
        if (
            any(not isinstance(value, str) for value in requested_capabilities)
            or len(requested_capabilities) != len(set(requested_capabilities))
            or not set(requested_capabilities) <= _MEASUREMENT_CAPABILITIES
        ):
            raise ScratchWorkspaceSafetyError("invalid measurement capability request")
        self.capabilities = tuple(sorted(requested_capabilities))
        self.temporary_root = temporary_root
        self.external_temp_placement: dict[str, Any] | None = None
        self._external_temp_created = False
        self._capacity_estimator = _capacity_estimator
        self._disk_usage_reader = _disk_usage_reader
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
            capabilities=self.capabilities,
        )
        declared_paths = tuple(_safe_relative_path(path) for path in owned_paths)
        if len(set(declared_paths)) != len(declared_paths):
            raise ScratchWorkspaceSafetyError(
                "declared live mutation paths must not contain duplicates"
            )
        if _has_prefix_collision(declared_paths):
            raise ScratchWorkspaceSafetyError(
                "declared live mutation paths must not have prefix collisions"
            )
        self._allowed_paths = frozenset(declared_paths)
        required_paths = frozenset(
            _safe_relative_path(path) for path in required_regular_paths
        )
        if not required_paths.issubset(self._allowed_paths):
            raise ScratchWorkspaceSafetyError(
                "required regular inputs must be included in owned paths"
            )
        self._required_regular_paths = required_paths
        self._generated_specs = dict(_generated_specs or {})
        if not self._generated_specs.keys() <= required_paths:
            raise ScratchWorkspaceSafetyError(
                "generated input is not a required probe spec"
            )
        self._probe_spec_requirements = _probe_spec_requirements
        self._probe_spec_validator = _probe_spec_validator
        self._node_test_path = _node_test_path
        self._python_test_path = _python_test_path
        preselected_selections: dict[Path, dict[str, Any]] = {}
        for raw_path, selection in (_preselected_probe_selections or {}).items():
            path = _safe_relative_path(raw_path)
            if path not in required_paths:
                raise ScratchWorkspaceSafetyError(
                    "preselected probe selection names a non-required input: "
                    f"{path.as_posix()}"
                )
            if not isinstance(selection, Mapping):
                raise ScratchWorkspaceSafetyError(
                    "preselected probe selection must be an object"
                )
            preselected_selections[path] = dict(selection)
        if preselected_selections and _probe_grouping_selector is None:
            raise ScratchWorkspaceSafetyError(
                "preselected probe selections require the pure grouping selector"
            )
        self._preselected_probe_selections = preselected_selections
        self._probe_grouping_selector = _probe_grouping_selector
        self._overlay_snapshots: dict[Path, _OverlaySnapshot] = {}
        self._pinned_attribute_snapshots: tuple[_PinnedAttributeSnapshot, ...] = ()
        self._pinned_directories: frozenset[Path] = frozenset()
        self._filter_config: tuple[str, ...] = ()
        self._required_checkout_paths: frozenset[Path] = frozenset()
        self._path: Path | None = None
        self._allocation_attempted = False
        self._allocation_created: bool | None = False
        self._admission_evidence: AdmissionEvidence | None = None
        self._reset_count = 0
        self._reset_failures = 0
        self._reset_duration_seconds = 0.0
        self._child_start_count = 0
        self._active_measurement: subprocess.Popen[str] | None = None
        self.measurement_capture: MeasurementCapture | None = None
        self._closed = False
        self._entered = False
        self._previous_handlers: dict[int, Any] = {}

    @property
    def path(self) -> Path | None:
        """The lazily allocated path, or ``None`` when no probe was needed."""
        return self._path

    @property
    def external_temp_path(self) -> Path | None:
        """The exact lease-owned external temp directory, when requested."""
        if not self.lease.external_temp_path:
            return None
        return _external_temp_path(self.managed_root, self.owner)

    @property
    def checkout_path(self) -> Path:
        """The allocated checkout, raising rather than allocating unexpectedly."""
        if self._path is None:
            raise ScratchWorkspaceSafetyError("no scratch worktree has been allocated")
        return self._path

    @property
    def _planned_checkout_path(self) -> Path:
        return self.managed_root / _owner_path_name(self.owner)

    @property
    def admission_evidence(self) -> AdmissionEvidence | None:
        """The immutable allocation decision, once allocation was attempted."""
        return self._admission_evidence

    @property
    def allocation_attempted(self) -> bool:
        """Whether this invocation reached the mutating ``git worktree add`` call."""
        return self._allocation_attempted

    @property
    def allocation_created(self) -> bool | None:
        """Whether add created path/registry state; ``None`` means inspection failed."""
        return self._allocation_created

    @property
    def reset_count(self) -> int:
        """Number of serial checkout reset attempts in this ephemeral owner."""
        return self._reset_count

    @property
    def reset_failures(self) -> int:
        """Number of reset attempts that raised before the child could start."""
        return self._reset_failures

    @property
    def reset_duration_seconds(self) -> float:
        """Cumulative ``time.monotonic`` duration of reset attempts."""
        return self._reset_duration_seconds

    @property
    def child_start_count(self) -> int:
        """Number of managed children whose process launch succeeded."""
        return self._child_start_count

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
        except BaseException as error:
            if self.measurement_capture is not None:
                self.measurement_capture.cleanup_errors.append(error)
            raise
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
                if self._active_measurement is not None:
                    capture = self.measurement_capture
                    assert capture is not None
                    if capture.primary_error is None:
                        capture.primary_error = (
                            KeyboardInterrupt()
                            if received == signal.SIGINT
                            else SystemExit(128 + received)
                        )
                    cleanup_count = len(capture.cleanup_errors)
                    self._stop_measurement(self._active_measurement, capture)
                    if len(capture.cleanup_errors) != cleanup_count:
                        raise capture.primary_error
                    self._active_measurement = None
                try:
                    self.close()
                except Exception as error:
                    if self.measurement_capture is not None:
                        self.measurement_capture.cleanup_errors.append(error)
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

    def _allocate(self, initial_overlay: Sequence[Path]) -> Path:
        if self._closed:
            raise ScratchWorkspaceSafetyError(
                "cannot allocate a closed scratch workspace"
            )
        if self._path is not None:
            return self._path
        limits = self.capacity_limits
        if limits is None:
            raise ScratchWorkspaceSafetyError(
                "managed allocation requires explicit max-live-owners, "
                "max-managed-bytes, and min-free-bytes limits"
            )
        with _registry_transaction(self.identity):
            if self.lease.external_temp_path:
                self.external_temp_placement = _validate_external_temp_placement(
                    self.identity, self.managed_root, self.temporary_root
                )
            _recover_stale_workspaces_locked(self.identity, self.managed_root)
            allocation_root = _nearest_existing_directory(self.managed_root)
            try:
                before = _capacity_snapshot(self.identity, self.managed_root)
            except ScratchWorkspaceError as error:
                evidence = AdmissionEvidence(
                    admitted=False,
                    limits=limits,
                    estimate=None,
                    live_owners_before=(),
                    live_owners_after=(),
                    managed_logical_bytes_before=None,
                    managed_allocated_bytes_before=None,
                    managed_logical_bytes_after=None,
                    managed_allocated_bytes_after=None,
                    free_bytes_before=None,
                    free_bytes_after=None,
                    refusal_reason=f"unsupported-managed-state:{error}",
                )
                self._admission_evidence = evidence
                raise CapacityAdmissionError(evidence) from error
            safe_targets: tuple[Path, ...] = ()
            try:
                pinned_estimate = self._capacity_estimator(
                    self.identity, self.base_sha, allocation_root
                )
                entries, directories = _pinned_tree_entries(
                    self.identity, self.base_sha
                )
                pinned_attribute_snapshots = _pinned_attribute_snapshots(
                    self.identity, entries, directories
                )
                if self._generated_specs.keys() & (entries.keys() | directories):
                    raise ScratchWorkspaceSafetyError(
                        "generated probe spec would replace a pinned source path"
                    )
                snapshots, live_estimate = _snapshot_declared_overlays(
                    self.identity.source_root,
                    tuple(self._allowed_paths),
                    allocation_root,
                    required_regular_paths=self._required_regular_paths,
                    generated_specs=self._generated_specs,
                )
                snapshot_by_path = {
                    snapshot.relative: snapshot for snapshot in snapshots
                }
                if self._preselected_probe_selections:
                    assert self._probe_grouping_selector is not None
                    for required, expected_selection in sorted(
                        self._preselected_probe_selections.items(),
                        key=lambda item: item[0],
                    ):
                        snapshot = snapshot_by_path.get(required)
                        if snapshot is None or snapshot.kind != "regular":
                            raise ScratchWorkspaceSafetyError(
                                "preselected probe selection did not materialize as a "
                                f"regular source file before allocation: {required.as_posix()}"
                            )
                        actual_selection = self._probe_grouping_selector(
                            snapshot.data, required.as_posix()
                        )
                        if actual_selection != expected_selection:
                            raise ScratchWorkspaceSafetyError(
                                "preselected probe grouping selection drifted before "
                                f"allocation: {required.as_posix()}"
                            )
                if self._required_regular_paths:
                    if (
                        self._probe_spec_requirements is None
                        or self._probe_spec_validator is None
                        or self._node_test_path is None
                        or self._python_test_path is None
                    ):
                        raise ScratchWorkspaceSafetyError(
                            "required probe specs need the toolkit's pure semantic validator"
                        )
                    target_paths: list[str] = []
                    for required in sorted(self._required_regular_paths, key=os.fspath):
                        snapshot = snapshot_by_path[required]
                        errors, required_targets = self._probe_spec_requirements(
                            snapshot.data, required.as_posix()
                        )
                        if errors:
                            raise ScratchWorkspaceSafetyError(
                                "invalid probe spec before allocation: "
                                + "; ".join(errors)
                            )
                        target_paths.extend(required_targets)
                    safe_targets = _validate_virtual_input_topology(
                        tuple(self._allowed_paths), target_paths, entries, directories
                    )
                    virtual_files = _virtual_probe_files(
                        self.identity,
                        entries,
                        directories,
                        snapshots,
                        safe_targets,
                        self._node_test_path,
                        self._python_test_path,
                    )
                    for required in sorted(self._required_regular_paths, key=os.fspath):
                        snapshot = snapshot_by_path[required]
                        errors = self._probe_spec_validator(
                            snapshot.data, required.as_posix(), virtual_files
                        )
                        if errors:
                            raise ScratchWorkspaceSafetyError(
                                "invalid probe semantics before allocation: "
                                + "; ".join(errors)
                            )
                estimate = _combined_checkout_estimate(pinned_estimate, live_estimate)
                if self.lease.external_temp_path:
                    temp_unit = _allocation_unit(allocation_root)
                    estimate = CheckoutEstimate(
                        allocated_bytes=estimate.allocated_bytes + temp_unit,
                        logical_bytes=estimate.logical_bytes + 1,
                        lfs_bytes=estimate.lfs_bytes,
                        method=(
                            f"{estimate.method}; one lease-owned external temp directory "
                            f"bounded at allocation unit {temp_unit}"
                        ),
                        neutralized_filters=estimate.neutralized_filters,
                    )
                # Only a path the pinned tree itself carries as a regular blob is owed to
                # the checkout.  A declared input that is legitimately absent at this SHA
                # is an allowed shape, and a target the spec creates has nothing to check.
                required_checkout_paths = frozenset(
                    path
                    for path in (*self._allowed_paths, *safe_targets)
                    if (pinned := entries.get(path)) is not None
                    and pinned.kind == "regular"
                )
            except (OSError, ScratchWorkspaceError) as error:
                evidence = AdmissionEvidence(
                    admitted=False,
                    limits=limits,
                    estimate=None,
                    live_owners_before=before.live_owners,
                    live_owners_after=before.live_owners,
                    managed_logical_bytes_before=before.logical_bytes,
                    managed_allocated_bytes_before=before.allocated_bytes,
                    managed_logical_bytes_after=before.logical_bytes,
                    managed_allocated_bytes_after=before.allocated_bytes,
                    free_bytes_before=None,
                    free_bytes_after=None,
                    refusal_reason=f"estimate-unavailable:{error}",
                )
                self._admission_evidence = evidence
                raise CapacityAdmissionError(evidence) from error
            try:
                free_before = _free_bytes(allocation_root, self._disk_usage_reader)
            except ScratchWorkspaceError as error:
                evidence = AdmissionEvidence(
                    admitted=False,
                    limits=limits,
                    estimate=estimate,
                    live_owners_before=before.live_owners,
                    live_owners_after=before.live_owners,
                    managed_logical_bytes_before=before.logical_bytes,
                    managed_allocated_bytes_before=before.allocated_bytes,
                    managed_logical_bytes_after=before.logical_bytes,
                    managed_allocated_bytes_after=before.allocated_bytes,
                    free_bytes_before=None,
                    free_bytes_after=None,
                    refusal_reason=f"free-space-unavailable:{error}",
                )
                self._admission_evidence = evidence
                raise CapacityAdmissionError(evidence) from error

            refusal_reason = capacity_refusal(
                self.owner,
                limits,
                before.live_owners,
                before.allocated_bytes,
                estimate.allocated_bytes,
                free_before,
            )
            if refusal_reason is not None:
                evidence = AdmissionEvidence(
                    admitted=False,
                    limits=limits,
                    estimate=estimate,
                    live_owners_before=before.live_owners,
                    live_owners_after=before.live_owners,
                    managed_logical_bytes_before=before.logical_bytes,
                    managed_allocated_bytes_before=before.allocated_bytes,
                    managed_logical_bytes_after=before.logical_bytes,
                    managed_allocated_bytes_after=before.allocated_bytes,
                    free_bytes_before=free_before,
                    free_bytes_after=free_before,
                    refusal_reason=refusal_reason,
                )
                self._admission_evidence = evidence
                raise CapacityAdmissionError(evidence)
            # Admission is complete before any mutation.  Retain this truthful decision if a
            # later add/setup step fails and exact cleanup returns observations to the baseline.
            self._admission_evidence = AdmissionEvidence(
                admitted=True,
                limits=limits,
                estimate=estimate,
                live_owners_before=before.live_owners,
                live_owners_after=before.live_owners,
                managed_logical_bytes_before=before.logical_bytes,
                managed_allocated_bytes_before=before.allocated_bytes,
                managed_logical_bytes_after=None,
                managed_allocated_bytes_after=None,
                free_bytes_before=free_before,
                free_bytes_after=None,
                refusal_reason=None,
            )
            self._overlay_snapshots = {
                snapshot.relative: snapshot for snapshot in snapshots
            }
            self._pinned_attribute_snapshots = pinned_attribute_snapshots
            self._pinned_directories = directories
            self._filter_config = _filter_neutralization_config(
                estimate.neutralized_filters
            )
            self._required_checkout_paths = required_checkout_paths
            try:
                self.managed_root.mkdir(mode=0o700, parents=True, exist_ok=True)
                root_info = os.lstat(self.managed_root)
                if stat.S_ISLNK(root_info.st_mode) or not stat.S_ISDIR(
                    root_info.st_mode
                ):
                    raise ScratchWorkspaceSafetyError(
                        "managed root must be a non-symlink directory"
                    )
                if self.lease.external_temp_path:
                    self.external_temp_placement = _validate_external_temp_placement(
                        self.identity, self.managed_root, self.temporary_root
                    )
                path = self._planned_checkout_path
                temp_path = self.external_temp_path
                if temp_path is not None:
                    try:
                        temp_path.mkdir(mode=0o700)
                    except FileExistsError as error:
                        raise ScratchWorkspaceSafetyError(
                            "refusing to adopt an existing external temporary path"
                        ) from error
                    self._external_temp_created = True
                    temp_info = _lstat(temp_path)
                    if (
                        temp_info is None
                        or stat.S_ISLNK(temp_info.st_mode)
                        or not stat.S_ISDIR(temp_info.st_mode)
                    ):
                        raise ScratchWorkspaceSafetyError(
                            "new external temporary path changed before its lease was recorded"
                        )
                    self.lease = dataclasses.replace(
                        self.lease,
                        external_temp_identity=(temp_info.st_dev, temp_info.st_ino),
                    )
                self._allocation_attempted = True
                _run_git(
                    self.identity.source_root,
                    [
                        *_TRUSTED_MUTATION_CONFIG,
                        *self._filter_config,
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
                self._allocation_created = True
                if (
                    _registered_row(
                        self.identity, self.managed_root, path, self.lease.to_reason()
                    )
                    is None
                ):
                    raise ScratchWorkspaceSafetyError(
                        "Git did not register the exact new managed lease"
                    )
                # The registered lease is exact and proven from here on, so an interrupt
                # (SIGINT/SIGTERM) reaching the installed handler mid-allocation now has a
                # real path to release instead of finding `_path` still `None` and no-op'ing.
                self._path = path
                if temp_path is not None:
                    current_temp_info = _lstat(temp_path)
                    if (
                        current_temp_info is None
                        or self.lease.external_temp_identity
                        != (current_temp_info.st_dev, current_temp_info.st_ino)
                    ):
                        raise ScratchWorkspaceSafetyError(
                            "external temporary path no longer matches its registered lease"
                        )
                self._materialize_overlay(path, initial_overlay, reset=True)
                own_logical, own_allocated, own_measurement_failed = _path_metadata(
                    path
                )
                if temp_path is not None:
                    temp_logical, temp_allocated, temp_failed = _path_metadata(
                        temp_path
                    )
                    own_logical += temp_logical
                    if own_allocated is not None and temp_allocated is not None:
                        own_allocated += temp_allocated
                    else:
                        own_allocated = None
                    own_measurement_failed = own_measurement_failed or temp_failed
                after = _capacity_snapshot(self.identity, self.managed_root)
                free_after = _free_bytes(allocation_root, self._disk_usage_reader)
                post_refusal: str | None = None
                if own_measurement_failed or own_allocated is None:
                    post_refusal = "checkout-measurement-unavailable"
                elif own_allocated > estimate.allocated_bytes:
                    post_refusal = "checkout-exceeded-conservative-estimate"
                elif after.allocated_bytes > limits.max_managed_bytes:
                    post_refusal = "post-allocation-managed-bytes-exceeded"
                elif free_after < limits.min_free_bytes:
                    post_refusal = "post-allocation-free-space-reserve"
                evidence = AdmissionEvidence(
                    admitted=post_refusal is None,
                    limits=limits,
                    estimate=estimate,
                    live_owners_before=before.live_owners,
                    live_owners_after=after.live_owners,
                    managed_logical_bytes_before=before.logical_bytes,
                    managed_allocated_bytes_before=before.allocated_bytes,
                    managed_logical_bytes_after=after.logical_bytes,
                    managed_allocated_bytes_after=after.allocated_bytes,
                    free_bytes_before=free_before,
                    free_bytes_after=free_after,
                    refusal_reason=post_refusal,
                )
                self._admission_evidence = evidence
                if post_refusal is not None:
                    _remove_registered_path(
                        self.identity, self.managed_root, path, self.lease.to_reason()
                    )
                    self._overlay_snapshots.clear()
                    self._preselected_probe_selections.clear()
                    self._pinned_attribute_snapshots = ()
                    self._pinned_directories = frozenset()
                    self._filter_config = ()
                    self._required_checkout_paths = frozenset()
                    raise CapacityAdmissionError(evidence)
            except BaseException:
                if (
                    self._allocation_attempted
                    and self._allocation_created is False
                    and "path" in locals()
                ):
                    try:
                        self._allocation_created = _lstat(path) is not None or any(
                            record.path.absolute() == path.absolute()
                            for record in list_worktree_records(self.identity)
                        )
                    except ScratchWorkspaceError:
                        self._allocation_created = None
                if "path" in locals():
                    with contextlib.suppress(Exception):
                        rows = list_worktree_records(self.identity)
                        path_registered = any(
                            record.path.absolute() == path.absolute() for record in rows
                        )
                        if path_registered:
                            _remove_registered_path(
                                self.identity,
                                self.managed_root,
                                path,
                                self.lease.to_reason(),
                            )
                            self._external_temp_created = False
                        elif self._external_temp_created:
                            _remove_external_temp_resource(
                                self.identity, self.managed_root, self.lease
                            )
                            self._external_temp_created = False
                _empty_parent_if_safe(self.managed_root)
                self._path = None
                self._overlay_snapshots.clear()
                self._preselected_probe_selections.clear()
                self._pinned_attribute_snapshots = ()
                self._pinned_directories = frozenset()
                self._filter_config = ()
                self._required_checkout_paths = frozenset()
                raise
        return path

    def _reset_checkout(self, path: Path) -> None:
        """Reset/clean once while recording monotonic ephemeral evidence."""
        started = time.monotonic()
        failed = False
        try:
            # A previous operation may have installed a live `.gitattributes`
            # leaf. Git reads worktree attributes while resetting, so allowing
            # that leaf to survive until `reset --hard` could activate a
            # repository-configured filter before immutable snapshots return.
            for relative in sorted(self._overlay_snapshots, key=os.fspath):
                target = _ensure_non_symlink_parents(path, relative)
                _remove_overlay_snapshot(target, self._overlay_snapshots[relative])
            _sanitize_worktree_attributes(
                path, self._pinned_directories, self._pinned_attribute_snapshots
            )
            _run_git(
                path,
                [
                    *_TRUSTED_MUTATION_CONFIG,
                    *self._filter_config,
                    "-c",
                    "core.symlinks=true",
                    "reset",
                    "--hard",
                    self.base_sha,
                ],
            )
            _run_git(path, [*_TRUSTED_MUTATION_CONFIG, "clean", "-ffdx"])
        except BaseException:
            failed = True
            raise
        finally:
            duration = time.monotonic() - started
            self._reset_count += 1
            self._reset_duration_seconds += duration
            if failed:
                self._reset_failures += 1

    def _materialize_overlay(
        self, path: Path, overlays: Sequence[Path], *, reset: bool
    ) -> None:
        if reset:
            self._reset_checkout(path)
        required = set(self._required_checkout_paths)
        for relative in overlays:
            snapshot = self._overlay_snapshots.get(relative)
            if snapshot is None:
                raise ScratchWorkspaceSafetyError(
                    f"overlay was not included in pre-allocation admission: {relative}"
                )
            target = _ensure_non_symlink_parents(path, relative)
            _copy_overlay_snapshot(snapshot, target)
            # An overlay decides this path, not the pinned tree: a regular leaf must land,
            # and a declared deletion legitimately removes one the pinned tree carried.
            if snapshot.kind == "regular":
                required.add(relative)
            else:
                required.discard(relative)
        self._assert_required_paths_materialized(path, required)

    def _assert_required_paths_materialized(
        self, path: Path, required: Iterable[Path]
    ) -> None:
        """Refuse by name when a required regular input is absent from the checkout.

        Spec validation reads targets with `cat-file blob`, so a path the pinned tree
        carries passes admission whether or not the checkout materializes it.  Sparse
        checkout is the shape that makes those differ — `git worktree add` copies
        `info/sparse-checkout`, so a target outside the cone is admitted and then simply
        absent — but nothing here is conditioned on that config: a probe input missing from
        the tree it is about to mutate is wrong however it went missing.
        """
        for relative in sorted(required, key=os.fspath):
            target = path / relative
            info = _lstat(target)
            if info is None or not stat.S_ISREG(info.st_mode):
                raise ScratchWorkspaceSafetyError(
                    "required checkout input did not materialize as a regular file: "
                    f"{relative.as_posix()}"
                )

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
        if self._path is None:
            return self._allocate(paths)
        path = self._path
        try:
            self._materialize_overlay(path, paths, reset=True)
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
        self, worktree: Path, extra: Mapping[str, str] | None, git_executable: str
    ) -> dict[str, str]:
        env = dict(os.environ)
        for key in tuple(env):
            if key.startswith("GIT_"):
                env.pop(key, None)
        env.pop("DEVELOPER_DIR", None)
        env.pop("CLANG_MODULE_CACHE_PATH", None)
        env.pop("SWIFTPM_MODULECACHE_OVERRIDE", None)
        env.pop("DIRHELPER_USER_DIR_SUFFIX", None)
        env.pop("xcrun_verbose", None)
        env.pop("xcrun_nocache", None)
        child_home = worktree / _CHILD_HOME_DIRECTORY_NAME
        child_temp = self.external_temp_path or worktree / ".scratch-child-tmp"
        child_cache = worktree / ".scratch-child-cache"
        child_shims = worktree / _CHILD_SHIM_DIRECTORY_NAME
        directories = [child_home, child_cache, child_shims]
        if self.external_temp_path is None:
            directories.append(child_temp)
        else:
            self.external_temp_placement = _validate_external_temp_placement(
                self.identity, self.managed_root, self.temporary_root
            )
            info = _lstat(child_temp)
            if (
                info is None
                or stat.S_ISLNK(info.st_mode)
                or not stat.S_ISDIR(info.st_mode)
                or self.lease.external_temp_identity != (info.st_dev, info.st_ino)
            ):
                raise ScratchWorkspaceSafetyError(
                    "lease-owned external temporary path is missing, unsafe, or has a different identity"
                )
        for directory in directories:
            directory.mkdir(mode=0o700, exist_ok=True)
        # Avoid ambient hooks/config and direct every routine child write into the isolated tree.
        env["GIT_CONFIG_NOSYSTEM"] = "1"
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        env["GIT_TERMINAL_PROMPT"] = "0"
        env["HOME"] = os.fspath(child_home)
        # Default probes and measurements keep every child `tempfile` call inside the checkout.
        # An ordinary measurement, or a probe whose own subject requested
        # `external-temporary-storage`, uses the separate lease-owned temp root instead; a probe
        # that did not request it never receives that root. `tools/probe_runner.py` reads these
        # same selectors in order and refuses a contained temp-root observation by name.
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
                    "CLANG_MODULE_CACHE_PATH",
                    "SWIFTPM_MODULECACHE_OVERRIDE",
                    "DIRHELPER_USER_DIR_SUFFIX",
                    "xcrun_verbose",
                    "xcrun_nocache",
                }:
                    raise ScratchWorkspaceSafetyError(
                        f"child environment may not restore Git routing or write paths: {key}"
                    )
                env[key] = value
        # This must run after caller extras: a bare Git spawned by an interpreter has to use the
        # regular developer binary, not an ambient `/usr/bin/git` xcrun shim.
        #
        # Prepend a child-local directory holding exactly one link to that binary, not the
        # developer `bin` itself: that directory also carries a `python3` (3.9.6 on a stock Xcode
        # host), so prepending it shadowed the operator's interpreter while `PYTHONPATH` stayed
        # inherited and every documented `python3 -m unittest ...` probe crashed at import. It
        # lives inside the checkout and the Git lease teardown removes it.
        shim = child_shims / "git"
        shim.unlink(missing_ok=True)
        shim.symlink_to(git_executable)
        env["PATH"] = os.pathsep.join(
            (os.fspath(child_shims), env.get("PATH", os.defpath))
        )
        return env

    @staticmethod
    def _validate_child_command(
        command: Sequence[str | os.PathLike[str]], *, ordinary_measurement: bool = False
    ) -> tuple[str, ...]:
        if not command:
            raise ScratchWorkspaceSafetyError(
                "probe command must be a non-empty argv sequence"
            )
        argv = tuple(os.fspath(part) for part in command)
        if any("\x00" in part for part in argv):
            raise ScratchWorkspaceSafetyError("probe argv may not contain NUL")
        executable = Path(argv[0]).name.casefold()
        if ordinary_measurement:
            # A reading can name .git/config or the word "git" as input data.
            # Do not apply the probe-spec intent heuristic to arbitrary argv.
            # Native filesystem confinement still denies administrative writes,
            # including when an ordinary gate contains an exact shell block.
            if executable in {"git", "git.exe"}:
                ScratchWorkspace._validate_read_only_git_command(argv)
            return argv
        if executable in _SHELLS and not ordinary_measurement:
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

    @staticmethod
    def _kill_child_group(
        process: subprocess.Popen[str],
        *,
        drain: bool = True,
        capture: MeasurementCapture | None = None,
    ) -> None:
        """Kill a timed-out child's whole process group, reaping before draining.

        Signal order is load-bearing. `SIGTERM` first, because `tools/probe_runner.py` starts each
        probe command with its own ``start_new_session=True``: those commands sit in a *different*
        process group ``os.killpg`` cannot reach, and only the runner's `SIGTERM` handling
        restores every mutated target before exiting. A bare `SIGKILL` would leave a mutated
        target on disk and the command alive. `SIGKILL` still follows, because a child ignoring
        `SIGTERM` must not become the unbounded wait the bound prevents.

        ``os.killpg`` returns before the group has died, so each signal is followed by a bounded
        reap, and the reap happens *before* the pipes are drained: a grandchild holding the
        capture pipes keeps them open after the direct child is gone, and a post-kill drain would
        block for the whole outer bound.
        """
        if not drain:
            # The ordinary reader observes exit with WNOWAIT. Stop the group
            # before reaping the leader, so a recycled PID cannot select an
            # unrelated group. After a repeated cancellation, only close pipes.
            if process.returncode is None:
                _signal_measurement_group(process, signal.SIGTERM, capture)
                deadline = time.monotonic() + CHILD_TERMINATION_GRACE_SECONDS
                while (
                    not _measurement_child_exited(process, capture)
                    and time.monotonic() < deadline
                ):
                    time.sleep(0.05)
                _signal_measurement_group(process, signal.SIGKILL, capture)
                process.wait(timeout=CHILD_GROUP_REAP_SECONDS)
            for stream in (process.stdout, process.stderr):
                if stream is not None:
                    stream.close()
            return
        # `start_new_session=True` made the child a session leader, so its group id is
        # its own pid; it is also unreaped at this point — at worst a zombie — so that
        # pid cannot have been recycled onto some other group.
        try:
            group = os.getpgid(process.pid)
        except OSError:
            group = process.pid
        for number, grace in (
            (signal.SIGTERM, CHILD_TERMINATION_GRACE_SECONDS),
            (signal.SIGKILL, CHILD_GROUP_REAP_SECONDS),
        ):
            try:
                os.killpg(group, number)
            except OSError:
                # The group is already gone; there is nothing left to escalate against.
                break
            try:
                process.wait(timeout=grace)
            except subprocess.TimeoutExpired:
                continue
            break
        try:
            process.communicate(timeout=CHILD_GROUP_REAP_SECONDS)
        except subprocess.TimeoutExpired:
            # Something in the group still holds the capture pipes open.  Close this
            # end rather than letting a drain outlive the bound it is enforcing.
            for stream in (process.stdout, process.stderr):
                if stream is not None:
                    with contextlib.suppress(OSError):
                        stream.close()

    def run(
        self,
        command: Sequence[str | os.PathLike[str]],
        *,
        overlay: Sequence[str | os.PathLike[str]] = (),
        env: Mapping[str, str] | None = None,
        timeout: float | None = None,
        check: bool = True,
        _measurement_output_bytes: int | None = None,
        _managed_probe: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        """Run one argv-only child behind the native shared-Git write boundary."""
        if not self._entered:
            with self:
                return self.run(
                    command,
                    overlay=overlay,
                    env=env,
                    timeout=timeout,
                    check=check,
                    _measurement_output_bytes=_measurement_output_bytes,
                    _managed_probe=_managed_probe,
                )
        argv = self._validate_child_command(
            command, ordinary_measurement=_measurement_output_bytes is not None
        )
        sandbox_executable = _child_sandbox_executable()
        if _managed_probe and (
            _measurement_output_bytes is not None
            or argv[:4]
            != (sys.executable, "-I", "-B", os.fspath(_resolved_probe_runner()))
        ):
            raise ScratchWorkspaceSafetyError(
                "managed handoff requires the installed probe runner"
            )
        git_executable = _child_git_executable()
        if Path(argv[0]).name.casefold() in {"git", "git.exe"}:
            argv = (git_executable, *argv[1:])
        path = self.prepare(overlay)
        # An unbounded child holds this owner's checkout, its lease, and every peer waiting
        # for the registry lock, so the default is a bound rather than `None`.
        child_timeout = CHILD_PROBE_TIMEOUT_SECONDS if timeout is None else timeout
        try:
            child_env = self._child_environment(path, env, git_executable)
            handoff = None
            if _managed_probe:
                temp = Path(child_env["TMPDIR"]).resolve(strict=True)
                temp_info = temp.stat()
                handoff = json.dumps(
                    {
                        "parent": os.getpid(),
                        "runner": argv[3],
                        "root": os.fspath(path.resolve(strict=True)),
                        "source": os.fspath(self.identity.source_root),
                        "common": os.fspath(self.identity.common_dir),
                        "lease": self.lease.to_reason(),
                        "temp": os.fspath(temp),
                        "temp_identity": [temp_info.st_dev, temp_info.st_ino],
                    }
                )
                argv = (*argv, "--managed-handoff")
            child_command = _sandboxed_child_command(
                sandbox_executable,
                path,
                argv,
                external_temp_path=self.external_temp_path,
                process_inspection=self.lease.process_inspection,
            )
            # The child gets its own session so the bound below can reach everything it
            # started rather than only the direct pid.  `subprocess.run(..., timeout=)`
            # kills that one pid, and the child here is `tools/probe_runner.py`, which
            # starts commands of its own: measured, a grandchild outlived the bound and
            # then raced the checkout removal.
            process = subprocess.Popen(
                child_command,
                cwd=path,
                env=child_env,
                stdin=subprocess.PIPE if handoff is not None else None,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                close_fds=True,
                start_new_session=True,
            )
            self._child_start_count += 1
            if _measurement_output_bytes is not None:
                self._active_measurement = process
                self.measurement_capture = MeasurementCapture(list(child_command))
        except BaseException:
            with contextlib.suppress(Exception):
                self.close()
            raise
        if _measurement_output_bytes is not None:
            return self._run_measurement(
                process, child_timeout, _measurement_output_bytes, check
            )
        try:
            if handoff is None:
                stdout, stderr = process.communicate(timeout=child_timeout)
            else:
                stdout, stderr = process.communicate(handoff, timeout=child_timeout)
        except subprocess.TimeoutExpired as error:
            self._kill_child_group(process, drain=_measurement_output_bytes is None)
            enforced = (
                f"probe child exceeded its {child_timeout:g}s bound and was killed: "
                f"{' '.join(argv)}"
            )
            try:
                self.close()
            except Exception as teardown:
                # `close()` latches `_closed` before the registry transaction, so a
                # suppressed failure here strands this owner's lease permanently while
                # the operator reads the bound as cleanly enforced.  Name the teardown
                # in the message the caller actually sees, and keep the expired bound as
                # the chained cause.
                raise ScratchWorkspaceError(
                    f"{enforced}\nits managed checkout was not released: "
                    f"{type(teardown).__name__}: {teardown}"
                ) from error
            raise ScratchWorkspaceError(enforced) from error
        except BaseException:
            self._kill_child_group(process, drain=_measurement_output_bytes is None)
            with contextlib.suppress(Exception):
                self.close()
            raise
        finally:
            self._active_measurement = None
        completed = subprocess.CompletedProcess(
            child_command, process.returncode, stdout, stderr
        )
        if completed.returncode:
            if _measurement_output_bytes is None:
                self.close()
            if check:
                raise ScratchWorkspaceError(
                    f"probe child failed ({completed.returncode}): {' '.join(argv)}\n"
                    f"{completed.stderr.strip()}"
                )
        return completed

    def _run_measurement(
        self, process: subprocess.Popen[str], timeout: float, limit: int, check: bool
    ) -> subprocess.CompletedProcess[str]:
        capture = self.measurement_capture
        assert capture is not None
        try:
            _bounded_measurement_output(process, timeout, limit, capture)
            capture.returncode = capture.observed_returncode
        except BaseException as error:
            if capture.primary_error is None:
                capture.primary_error = error
        finally:
            self._stop_measurement(process, capture)
            self._active_measurement = None
        if capture.primary_error is not None:
            raise capture.primary_error
        if capture.cleanup_errors:
            raise capture.cleanup_errors[0]
        completed = subprocess.CompletedProcess(
            capture.command, process.returncode, capture.stdout, capture.stderr
        )
        if check and completed.returncode:
            raise ScratchWorkspaceError(
                f"measurement child failed ({completed.returncode}): {' '.join(capture.command)}\n"
                f"{completed.stderr.strip()}"
            )
        return completed

    def _stop_measurement(
        self, process: subprocess.Popen[str], capture: MeasurementCapture
    ) -> None:
        try:
            self._kill_child_group(process, drain=False, capture=capture)
        except BaseException as error:
            capture.cleanup_errors.append(error)
        finally:
            if process.returncode is not None:
                capture.observed_returncode = process.returncode

    def close(self) -> None:
        """Release only the exact registered lease and leave all ambiguity to audit."""
        if self._closed:
            return
        path = self._path
        self._closed = True
        self._overlay_snapshots.clear()
        self._generated_specs.clear()
        self._preselected_probe_selections.clear()
        self._pinned_attribute_snapshots = ()
        self._pinned_directories = frozenset()
        self._filter_config = ()
        self._required_checkout_paths = frozenset()
        if path is None:
            return
        with _registry_transaction(self.identity):
            _remove_registered_path(
                self.identity, self.managed_root, path, self.lease.to_reason()
            )
        self._external_temp_created = False


def _owner_closeout(
    workspace: ScratchWorkspace, *, allocation_created: bool | None = None
) -> OwnerCloseoutEvidence:
    """Prove only this invocation's deterministic owner path and exact lease are absent."""
    path = workspace.managed_root / _owner_path_name(workspace.owner)
    records = list_worktree_records(workspace.identity)
    reason = workspace.lease.to_reason()
    # Invocation history may explain why a path should be absent, but it cannot prove the
    # filesystem fact.  Retain this keyword for callers that record that history while always
    # reporting a pre-existing foreign control exactly.
    del allocation_created
    return OwnerCloseoutEvidence(
        owner=workspace.owner,
        path=os.fspath(path),
        lease_absent=all(record.locked_reason != reason for record in records),
        registration_absent=all(
            record.path.absolute() != path.absolute() for record in records
        ),
        path_absent=_lstat(path) is None,
        resource_path=(
            os.fspath(resource_path)
            if (resource_path := workspace.external_temp_path) is not None
            else None
        ),
        resource_path_absent=(
            _lstat(resource_path) is None if resource_path is not None else True
        ),
    )


def _unallocated_owner_closeout(
    identity: RepositoryIdentity,
    owner: str,
    temporary_root: str | os.PathLike[str] | None = None,
    capabilities: Sequence[str] = (),
) -> OwnerCloseoutEvidence:
    """Audit a validated deterministic owner path when no invocation lease was created."""
    path = managed_root_for(identity, temporary_root) / _owner_path_name(owner)
    resource_path = (
        _external_temp_path(path.parent, owner)
        if "external-temporary-storage" in capabilities
        else None
    )
    records = list_worktree_records(identity)
    return OwnerCloseoutEvidence(
        owner=owner,
        path=os.fspath(path),
        lease_absent=True,
        registration_absent=all(
            record.path.absolute() != path.absolute() for record in records
        ),
        path_absent=_lstat(path) is None,
        resource_path=os.fspath(resource_path) if resource_path is not None else None,
        resource_path_absent=(
            _lstat(resource_path) is None if resource_path is not None else True
        ),
    )


def _unproven_owner_closeout(owner: str, error: str) -> OwnerCloseoutEvidence:
    """Return explicit non-claims when repository/owner closeout cannot be proven."""
    return OwnerCloseoutEvidence(
        owner=owner,
        path=None,
        lease_absent=None,
        registration_absent=None,
        path_absent=None,
        resource_path=None,
        resource_path_absent=None,
        proof_error=error,
    )


def _validation_admission_payload(
    limits: CapacityLimits, refusal_reason: str
) -> dict[str, Any]:
    """Uniform non-claiming admission evidence for a refusal before registry inspection."""
    return {
        "admitted": False,
        "limits": limits.as_dict(),
        "estimate": None,
        "live_owners_before": None,
        "live_owners_after": None,
        "managed_logical_bytes_before": None,
        "managed_allocated_bytes_before": None,
        "managed_logical_bytes_after": None,
        "managed_allocated_bytes_after": None,
        "free_bytes_before": None,
        "free_bytes_after": None,
        "refusal_reason": refusal_reason,
    }


def _resolved_probe_runner() -> Path:
    """Resolve the installed toolkit's private child, independent of cwd/target layout."""
    module = Path(__file__).resolve(strict=True)
    candidate = (module.parent.parent / "tools" / "probe_runner.py").resolve(
        strict=True
    )
    info = os.lstat(candidate)
    if not stat.S_ISREG(info.st_mode):
        raise ScratchWorkspaceSafetyError(
            "installed toolkit probe runner must be a regular file"
        )
    return candidate


def _probe_spec_tools(
    runner: Path,
) -> tuple[
    ProbeSpecRequirements,
    ProbeSpecValidator,
    ProbeGroupingSelector,
    NodeTestPathPredicate,
    ProbeBaselineInheritance,
    PythonTestPathPredicate,
    Callable[[bytes, str], bool],
]:
    """Load the installed runner's pure validators and plan rule, never its CLI route."""
    module_name = "_codex_managed_probe_runner_schema"
    module_spec = importlib.util.spec_from_file_location(module_name, runner)
    if module_spec is None or module_spec.loader is None:
        raise ScratchWorkspaceSafetyError(
            "installed toolkit probe runner schema validator cannot be loaded"
        )
    module = importlib.util.module_from_spec(module_spec)
    previous = sys.modules.get(module_name)
    sys.modules[module_name] = module
    try:
        module_spec.loader.exec_module(module)
    except BaseException as error:
        raise ScratchWorkspaceSafetyError(
            f"installed toolkit probe runner schema validator failed to load: {error}"
        ) from error
    finally:
        if previous is None:
            sys.modules.pop(module_name, None)
        else:
            sys.modules[module_name] = previous
    requirements_candidate = getattr(module, "spec_requirements", None)
    validator_candidate = getattr(module, "validate_preflight_spec_bytes", None)
    selector_candidate = getattr(module, "read_grouping_selection", None)
    swift_test_path = getattr(module, "is_swift_test_path", None)
    node_test_path_candidate = getattr(module, "is_node_test_path", None)
    python_test_path_candidate = getattr(module, "is_python_test_path", None)
    swift_usage_candidate = getattr(module, "spec_uses_swift", None)
    baseline_inheritance_candidate = getattr(
        module, "baseline_inheritance_allowed", None
    )
    if (
        not callable(requirements_candidate)
        or not callable(validator_candidate)
        or not callable(selector_candidate)
        or not callable(node_test_path_candidate)
        or not callable(python_test_path_candidate)
        or not callable(baseline_inheritance_candidate)
        or not callable(swift_usage_candidate)
    ):
        raise ScratchWorkspaceSafetyError(
            "installed toolkit probe runner lacks the pure preflight selection validators"
        )

    def requirements(
        data: bytes, source: str
    ) -> tuple[tuple[str, ...], tuple[str, ...]]:
        result = requirements_candidate(data, source)
        if (
            not isinstance(result, tuple)
            or len(result) != 2
            or not isinstance(result[0], tuple)
            or not isinstance(result[1], tuple)
            or any(not isinstance(error, str) for error in result[0])
            or any(not isinstance(target, str) for target in result[1])
        ):
            raise ScratchWorkspaceSafetyError(
                "installed toolkit probe runner requirements returned invalid evidence"
            )
        return result

    def validate(
        data: bytes, source: str, files: Mapping[str, tuple[str, bytes]]
    ) -> tuple[str, ...]:
        result = validator_candidate(data, source, files, managed=True)
        if not isinstance(result, tuple) or any(
            not isinstance(error, str) for error in result
        ):
            raise ScratchWorkspaceSafetyError(
                "installed toolkit probe runner semantic validator returned invalid evidence"
            )
        return result

    def select(data: bytes, source: str) -> dict[str, Any]:
        result = selector_candidate(data, source)
        if not isinstance(result, dict):
            raise ScratchWorkspaceSafetyError(
                "installed toolkit probe runner grouping selector returned invalid evidence"
            )
        required = {
            "schema_version",
            "mode",
            "reason",
            "input_sha256",
            "evidence_plan_sha256",
            "sha256",
        }
        if set(result) != required:
            raise ScratchWorkspaceSafetyError(
                "installed toolkit probe runner grouping selector returned an invalid schema"
            )
        if (
            result["schema_version"] != 2
            or result["mode"] not in {"singleton", "grouped", "refused"}
            or not isinstance(result["reason"], str)
            or not result["reason"].strip()
            or not isinstance(result["input_sha256"], str)
            or re.fullmatch(r"[0-9a-f]{64}", result["input_sha256"]) is None
            or result["evidence_plan_sha256"] is not None
            and (
                not isinstance(result["evidence_plan_sha256"], str)
                or re.fullmatch(r"[0-9a-f]{64}", result["evidence_plan_sha256"]) is None
            )
            or not isinstance(result["sha256"], str)
            or re.fullmatch(r"[0-9a-f]{64}", result["sha256"]) is None
        ):
            raise ScratchWorkspaceSafetyError(
                "installed toolkit probe runner grouping selector returned invalid values"
            )
        if hashlib.sha256(data).hexdigest() != result["input_sha256"]:
            raise ScratchWorkspaceSafetyError(
                "installed toolkit probe runner grouping selector lost its input binding"
            )
        expected_digest = hashlib.sha256(
            json.dumps(
                {key: value for key, value in result.items() if key != "sha256"},
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()
        if expected_digest != result["sha256"]:
            raise ScratchWorkspaceSafetyError(
                "installed toolkit probe runner grouping selector has an invalid digest"
            )
        if result["mode"] == "grouped" and (
            result["reason"] != "valid-attributable-evidence-plan"
        ):
            raise ScratchWorkspaceSafetyError(
                "installed toolkit probe runner read grouping without a valid plan"
            )
        return result

    def node_test_path(relative: Path) -> bool:
        result = (
            swift_test_path(relative)
            if relative.suffix == ".swift" and callable(swift_test_path)
            else node_test_path_candidate(relative)
        )
        if not isinstance(result, bool):
            raise ScratchWorkspaceSafetyError(
                "installed toolkit Node test path predicate returned invalid evidence"
            )
        return result

    def python_test_path(relative: Path) -> bool:
        result = python_test_path_candidate(relative)
        if not isinstance(result, bool):
            raise ScratchWorkspaceSafetyError(
                "installed toolkit Python test path predicate returned invalid evidence"
            )
        return result

    def baseline_inheritance(
        command: str,
        target_path: str,
        scenario_identity: str | None,
        previous_command: str | None,
        previous_target_path: str | None,
        previous_scenario_identity: str | None,
    ) -> bool:
        result = baseline_inheritance_candidate(
            command,
            target_path,
            scenario_identity,
            previous_command,
            previous_target_path,
            previous_scenario_identity,
        )
        if not isinstance(result, bool):
            raise ScratchWorkspaceSafetyError(
                "installed toolkit probe runner baseline rule returned invalid evidence"
            )
        return result

    return (
        requirements,
        validate,
        select,
        node_test_path,
        baseline_inheritance,
        python_test_path,
        swift_usage_candidate,
    )


@functools.lru_cache(maxsize=1)
def _probe_baseline_inheritance_rule() -> ProbeBaselineInheritance:
    return _probe_spec_tools(_resolved_probe_runner())[4]


def _validated_probe_evidence(
    stdout: str,
    returncode: int,
    *,
    expected_mode: str | None = None,
    expected_selection: Mapping[str, Any] | None = None,
    baseline_inheritance_rule: ProbeBaselineInheritance | None = None,
) -> dict[str, Any]:
    """Accept exactly one runner JSON object with internally consistent status."""
    if baseline_inheritance_rule is None:
        baseline_inheritance_rule = _probe_baseline_inheritance_rule()
    try:
        raw = json.loads(stdout)
    except (ValueError, RecursionError) as error:
        raise ScratchWorkspaceSafetyError(
            f"probe runner did not emit one JSON evidence object ({error})"
        ) from error
    if not isinstance(raw, dict):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON evidence must be an object"
        )
    required = {
        "schema_version",
        "mode",
        "errors",
        "plan",
        "pre_run_action_plan",
        "economics",
        "counters",
        "groups",
        "results",
        "fail_stop",
        "duration",
        "success",
    }
    missing = sorted(required - raw.keys())
    if missing:
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON evidence is missing: " + ", ".join(missing)
        )
    if raw["schema_version"] != 1 or raw["mode"] not in {"grouped", "singleton"}:
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON evidence has an unsupported schema or mode"
        )
    if expected_mode is not None and raw["mode"] != expected_mode:
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON mode disagrees with the source spec"
        )
    if expected_selection is not None and raw.get("selection") != dict(
        expected_selection
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON grouping selection does not exactly echo the pre-allocation digest"
        )
    if not isinstance(raw["success"], bool) or raw["success"] != (returncode == 0):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON success disagrees with its process return code"
        )
    if not all(
        isinstance(raw[key], expected)
        for key, expected in (
            ("plan", dict),
            ("pre_run_action_plan", dict),
            ("economics", dict),
            ("counters", dict),
            ("groups", list),
            ("results", list),
            ("fail_stop", dict),
            ("duration", dict),
        )
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON evidence contains an invalid batch field type"
        )
    if not isinstance(raw["errors"], list) or any(
        not isinstance(error, str) for error in raw["errors"]
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON errors must be a list of strings"
        )
    plan = raw["plan"]
    pre_run = raw["pre_run_action_plan"]
    economics = raw["economics"]
    counters = raw["counters"]
    fail_stop = raw["fail_stop"]
    duration = raw["duration"]
    nested_required = {
        "plan": (
            plan,
            {
                "raw_assertion_count",
                "valid",
                "grouping_requested",
                "sample_formula",
                "sample_size",
                "selected_assertions",
                "G",
                "C",
                "pilot_group_ids",
            },
        ),
        "pre_run_action_plan": (
            pre_run,
            {
                "basis",
                "groups",
                "planned_measured_baselines",
                "planned_inherited_baselines",
                "planned_baseline_actions",
                "planned_mutation_actions",
                "planned_total_actions",
            },
        ),
        "economics": (
            economics,
            {
                "A",
                "formula",
                "S",
                "G",
                "G_planned",
                "C",
                "F",
                "planned_grouped_actions_C_plus_G",
                "full_singleton_actions_2S",
                "observed_command_actions",
            },
        ),
        "counters": (
            counters,
            {
                "groups_planned",
                "groups_started",
                "groups_matched",
                "groups_skipped",
                "baselines_measured",
                "baselines_inherited",
                "baseline_actions",
                "mutation_actions",
                "command_actions",
                "restorations_verified",
            },
        ),
        "fail_stop": (
            fail_stop,
            {
                "triggered",
                "failed_group_id",
                "remaining_skipped",
                "recommendation",
                "automatic_fallback_executed",
            },
        ),
        "duration": (
            duration,
            {
                "clock",
                "started_seconds",
                "ended_seconds",
                "total_seconds",
                "baseline_seconds",
                "mutation_seconds",
            },
        ),
    }
    for name, (section, names) in nested_required.items():
        missing_nested = sorted(names - section.keys())
        if missing_nested:
            raise ScratchWorkspaceSafetyError(
                f"probe runner JSON {name} is missing: " + ", ".join(missing_nested)
            )

    def non_negative_integer(value: object) -> bool:
        return isinstance(value, int) and not isinstance(value, bool) and value >= 0

    def string_list(value: object) -> bool:
        return isinstance(value, list) and all(
            isinstance(item, str) and bool(item.strip()) for item in value
        )

    if (
        not isinstance(plan["valid"], bool)
        or not isinstance(plan["grouping_requested"], bool)
        or not isinstance(plan["sample_formula"], str)
        or not non_negative_integer(plan["sample_size"])
        or not non_negative_integer(plan["G"])
        or not non_negative_integer(plan["C"])
        or not string_list(plan["selected_assertions"])
        or not string_list(plan["pilot_group_ids"])
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON plan contains invalid formula, identities, or counts"
        )
    if plan["grouping_requested"] != (raw["mode"] == "grouped"):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON plan mode/request evidence is inconsistent"
        )
    expected_formula = (
        "S=ceil(sqrt(A)) (integer arithmetic)"
        if raw["mode"] == "grouped" and plan["valid"]
        else (
            "S=ceil(sqrt(A)) unavailable: invalid evidence_plan"
            if raw["mode"] == "grouped"
            else "singleton (no evidence plan; raw A unavailable)"
        )
    )
    if plan["sample_formula"] != expected_formula:
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON plan formula does not match its execution mode"
        )
    if raw["mode"] == "grouped" and plan["valid"]:
        if (
            not non_negative_integer(plan["raw_assertion_count"])
            or plan["raw_assertion_count"] == 0
            or plan["sample_size"] != math.isqrt(plan["raw_assertion_count"] - 1) + 1
            or len(plan["selected_assertions"]) != plan["sample_size"]
            or not 1 <= len(plan["pilot_group_ids"]) <= 2
        ):
            raise ScratchWorkspaceSafetyError(
                "grouped probe runner JSON plan has invalid A/S/pilot evidence"
            )
    elif raw["mode"] == "grouped":
        if (
            plan["raw_assertion_count"] is not None
            or plan["sample_size"] != 0
            or plan["selected_assertions"]
            or plan["pilot_group_ids"]
            or plan["G"] != 0
            or plan["C"] != 0
            or not raw["errors"]
        ):
            raise ScratchWorkspaceSafetyError(
                "invalid grouped JSON must expose an empty refused plan and errors"
            )
    elif not plan["valid"] or plan["raw_assertion_count"] is not None:
        raise ScratchWorkspaceSafetyError(
            "legacy singleton JSON must carry a valid plan without raw A"
        )
    integer_economics = (
        "S",
        "G",
        "G_planned",
        "C",
        "F",
        "planned_grouped_actions_C_plus_G",
        "full_singleton_actions_2S",
        "observed_command_actions",
    )
    if not isinstance(economics["formula"], str) or any(
        not non_negative_integer(economics[key]) for key in integer_economics
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON economics contains invalid formula or counters"
        )
    pre_integer_fields = (
        "planned_measured_baselines",
        "planned_inherited_baselines",
        "planned_baseline_actions",
        "planned_mutation_actions",
        "planned_total_actions",
    )
    if (
        pre_run["basis"] != "declared-and-validated-before-execution"
        or not isinstance(pre_run["groups"], list)
        or any(not non_negative_integer(pre_run[key]) for key in pre_integer_fields)
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON pre-run action plan has invalid fields"
        )
    planned_group_rows = pre_run["groups"]
    planned_required = {
        "group_id",
        "probe_id",
        "command_group_id",
        "planned_baseline_source",
        "planned_baseline_actions",
        "planned_mutation_actions",
        "planned_total_actions",
    }
    if len(planned_group_rows) != plan["G"] or not all(
        isinstance(row, dict)
        and planned_required.issubset(row)
        and all(
            isinstance(row[key], str) and bool(row[key].strip())
            for key in ("group_id", "probe_id", "command_group_id")
        )
        and row["planned_baseline_source"] in {"measured", "inherited"}
        and all(
            non_negative_integer(row[key])
            for key in (
                "planned_baseline_actions",
                "planned_mutation_actions",
                "planned_total_actions",
            )
        )
        and row["planned_baseline_actions"]
        == int(row["planned_baseline_source"] == "measured")
        and row["planned_mutation_actions"] == 1
        and row["planned_total_actions"]
        == row["planned_baseline_actions"] + row["planned_mutation_actions"]
        for row in planned_group_rows
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON pre-run group action plan is invalid"
        )
    if (
        pre_run["planned_measured_baselines"]
        != sum(row["planned_baseline_actions"] for row in planned_group_rows)
        or pre_run["planned_inherited_baselines"]
        != sum(
            row["planned_baseline_source"] == "inherited" for row in planned_group_rows
        )
        or pre_run["planned_baseline_actions"] != pre_run["planned_measured_baselines"]
        or pre_run["planned_mutation_actions"]
        != sum(row["planned_mutation_actions"] for row in planned_group_rows)
        or pre_run["planned_total_actions"]
        != sum(row["planned_total_actions"] for row in planned_group_rows)
        or pre_run["planned_measured_baselines"] != plan["C"]
        or economics["planned_grouped_actions_C_plus_G"]
        != pre_run["planned_total_actions"]
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON pre-run action totals are internally inconsistent"
        )
    if any(not non_negative_integer(value) for value in counters.values()):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON execution counters must be non-negative integers"
        )
    if (
        counters["command_actions"]
        != counters["baseline_actions"] + counters["mutation_actions"]
        or counters["groups_planned"] != plan["G"]
        or economics["observed_command_actions"] != counters["command_actions"]
        or economics["G_planned"] != plan["G"]
        or economics["C"] != plan["C"]
        or economics["A"] != plan["raw_assertion_count"]
        or economics["S"] != plan["sample_size"]
        or economics["formula"] != plan["sample_formula"]
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON action/group counters are internally inconsistent"
        )
    if (
        not isinstance(fail_stop["triggered"], bool)
        or not non_negative_integer(fail_stop["remaining_skipped"])
        or fail_stop["failed_group_id"] is not None
        and not isinstance(fail_stop["failed_group_id"], str)
        or fail_stop["recommendation"] is not None
        and not isinstance(fail_stop["recommendation"], str)
        or not isinstance(fail_stop["automatic_fallback_executed"], bool)
        or fail_stop["automatic_fallback_executed"]
        or fail_stop["triggered"]
        and fail_stop["recommendation"] != "singleton"
        or not fail_stop["triggered"]
        and (
            fail_stop["failed_group_id"] is not None
            or fail_stop["remaining_skipped"] != 0
            or fail_stop["recommendation"] is not None
        )
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON fail-stop evidence is invalid"
        )
    timing_values = (
        duration["started_seconds"],
        duration["ended_seconds"],
        duration["total_seconds"],
        duration["baseline_seconds"],
        duration["mutation_seconds"],
    )
    if (
        duration["clock"] != "time.monotonic"
        or any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or value != value
            or abs(value) == float("inf")
            for value in timing_values
        )
        or duration["ended_seconds"] < duration["started_seconds"]
        or any(value < 0 for value in timing_values[2:])
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON monotonic duration evidence is invalid"
        )

    def valid_actions(value: object) -> bool:
        return (
            isinstance(value, dict)
            and {"baseline", "mutation", "total"}.issubset(value)
            and all(
                non_negative_integer(value[key])
                for key in ("baseline", "mutation", "total")
            )
            and value["total"] == value["baseline"] + value["mutation"]
        )

    group_required = {
        "group_id",
        "probe_id",
        "pilot",
        "pilot_compile_safety",
        "members",
        "target_path",
        "command",
        "predicted_reddened_tests",
        "direct_member_prediction_union",
        "observed_reddened_tests",
        "verdict",
        "baseline_source",
        "restore_verified",
        "actions",
        "command_group_id",
        "planned_actions",
    }
    if len(raw["groups"]) != plan["G"] or not all(
        isinstance(group, dict) and group_required.issubset(group)
        for group in raw["groups"]
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON group rows do not match the planned group count/schema"
        )
    group_by_probe: dict[str, dict[str, Any]] = {}
    previous_group: dict[str, Any] | None = None
    previous_command_group = ""
    command_groups_seen: set[str] = set()
    for index, group in enumerate(raw["groups"]):
        planned = planned_group_rows[index]
        members = group["members"]
        actual_actions = group["actions"]
        planned_actions = group["planned_actions"]
        if (
            not all(
                isinstance(group[key], str) and bool(group[key].strip())
                for key in (
                    "group_id",
                    "probe_id",
                    "target_path",
                    "command",
                    "verdict",
                    "command_group_id",
                )
            )
            or not isinstance(group["pilot"], bool)
            or not isinstance(group["pilot_compile_safety"], str)
            or not isinstance(group["restore_verified"], bool)
            or not isinstance(group["baseline_source"], str)
            or group["baseline_source"] not in {"", "measured", "inherited"}
            or not isinstance(members, list)
            or not string_list(group["predicted_reddened_tests"])
            or not string_list(group["direct_member_prediction_union"])
            or not string_list(group["observed_reddened_tests"])
            or not valid_actions(actual_actions)
            or not isinstance(planned_actions, dict)
            or not {"baseline_source", "baseline", "mutation", "total"}.issubset(
                planned_actions
            )
            or not isinstance(planned_actions["baseline_source"], str)
            or planned_actions["baseline_source"] not in {"measured", "inherited"}
            or not valid_actions(
                {
                    "baseline": planned_actions["baseline"],
                    "mutation": planned_actions["mutation"],
                    "total": planned_actions["total"],
                }
            )
        ):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON group action/identity evidence is invalid"
            )
        scenario_identity = group.get("scenario_identity")
        if (
            "scenario_identity" in group
            and scenario_identity is not None
            and (
                not isinstance(scenario_identity, str) or not scenario_identity.strip()
            )
        ):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON group action/identity evidence is invalid"
            )
        member_required = {
            "assertion_id",
            "predicted_reddened_tests",
            "observed_discrimination",
        }
        if not members or not all(
            isinstance(member, dict)
            and member_required.issubset(member)
            and isinstance(member["assertion_id"], str)
            and bool(member["assertion_id"].strip())
            and string_list(member["predicted_reddened_tests"])
            and isinstance(member["observed_discrimination"], bool)
            for member in members
        ):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON group member evidence is invalid"
            )
        member_union = {
            name for member in members for name in member["predicted_reddened_tests"]
        }
        observed = set(group["observed_reddened_tests"])
        if (
            set(group["predicted_reddened_tests"]) != member_union
            or set(group["direct_member_prediction_union"]) != member_union
            or any(
                member["observed_discrimination"]
                != set(member["predicted_reddened_tests"]).issubset(observed)
                for member in members
            )
            or group["group_id"] != planned["group_id"]
            or group["probe_id"] != planned["probe_id"]
            or group["command_group_id"] != planned["command_group_id"]
            or planned_actions["baseline_source"] != planned["planned_baseline_source"]
            or planned_actions["baseline"] != planned["planned_baseline_actions"]
            or planned_actions["mutation"] != planned["planned_mutation_actions"]
            or planned_actions["total"] != planned["planned_total_actions"]
            or group["pilot"] != (group["group_id"] in plan["pilot_group_ids"])
            or group["pilot"]
            and not group["pilot_compile_safety"].strip()
            or raw["mode"] == "grouped"
            and group["verdict"] == "match"
            and (
                observed != member_union
                or not all(member["observed_discrimination"] for member in members)
            )
        ):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON group predictions/planned actions are inconsistent"
            )
        expected_source = (
            "inherited"
            if previous_group is not None
            and baseline_inheritance_rule(
                group["command"],
                group["target_path"],
                scenario_identity,
                previous_group["command"],
                previous_group["target_path"],
                previous_group.get("scenario_identity"),
            )
            else "measured"
        )
        if (
            planned_actions["baseline_source"] != expected_source
            or expected_source == "inherited"
            and group["command_group_id"] != previous_command_group
            or expected_source == "measured"
            and group["command_group_id"] in command_groups_seen
        ):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON baseline inheritance plan is unsafe"
            )
        if group["baseline_source"] == "inherited" and (
            expected_source != "inherited"
            or index == 0
            or not raw["groups"][index - 1]["restore_verified"]
        ):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON inherited baseline lacks an exact restored predecessor"
            )
        if group["probe_id"] in group_by_probe:
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON group probe identities must be unique"
            )
        group_by_probe[group["probe_id"]] = group
        command_groups_seen.add(group["command_group_id"])
        previous_group = group
        previous_command_group = group["command_group_id"]

    group_ids = [group["group_id"] for group in raw["groups"]]
    assertion_ids = [
        member["assertion_id"] for group in raw["groups"] for member in group["members"]
    ]
    grouped_predictions = [
        name
        for group in raw["groups"]
        for member in group["members"]
        for name in member["predicted_reddened_tests"]
    ]
    normalized_prediction_owners: dict[str, set[str]] = {}
    normalized_prediction_ids: dict[str, set[str]] = {}
    for group in raw["groups"]:
        for member in group["members"]:
            for name in member["predicted_reddened_tests"]:
                normalized = name.rsplit(".", 1)[-1]
                normalized_prediction_owners.setdefault(normalized, set()).add(
                    member["assertion_id"]
                )
                normalized_prediction_ids.setdefault(normalized, set()).add(name)
    if (
        len(set(group_ids)) != len(group_ids)
        or len(set(plan["selected_assertions"])) != len(plan["selected_assertions"])
        or group_ids[: len(plan["pilot_group_ids"])] != plan["pilot_group_ids"]
        or plan["valid"]
        and assertion_ids != plan["selected_assertions"]
        or raw["mode"] == "grouped"
        and plan["valid"]
        and any(
            re.fullmatch(r"(?:[A-Za-z_]\w*\.){2,}test_\w+", name) is None
            for name in grouped_predictions
        )
        or raw["mode"] == "grouped"
        and any(len(owners) > 1 for owners in normalized_prediction_owners.values())
        or raw["mode"] == "grouped"
        and any(len(names) > 1 for names in normalized_prediction_ids.values())
        or fail_stop["failed_group_id"] is not None
        and fail_stop["failed_group_id"] not in group_ids
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON group identities/pilots are inconsistent"
        )

    result_required = {
        "probe_id",
        "verdict",
        "reasons",
        "predicted_observed",
        "reddened",
        "healed",
        "baseline",
        "ran",
        "baseline_ran",
        "baseline_source",
        "restore_verified",
        "actions",
        "duration",
    }
    result_rows: list[dict[str, Any]] = []
    for result in raw["results"]:
        if not isinstance(result, dict) or not result_required.issubset(result):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON result row/schema is invalid"
            )
        result_duration = result["duration"]
        if (
            not all(
                isinstance(result[key], str)
                for key in (
                    "probe_id",
                    "verdict",
                    "ran",
                    "baseline_ran",
                    "baseline_source",
                )
            )
            or not result["probe_id"].strip()
            or result["verdict"]
            not in {
                "match",
                "mismatch",
                "green-control",
                "refused",
                "restore-failed",
                "valid",
                "skipped",
                "abandoned",
            }
            or result["baseline_source"] not in {"", "measured", "inherited"}
            or not isinstance(result["restore_verified"], bool)
            or any(
                not string_list(result[key])
                for key in (
                    "reasons",
                    "predicted_observed",
                    "reddened",
                    "healed",
                    "baseline",
                )
            )
            or result["predicted_observed"] != result["reddened"]
            or not valid_actions(result["actions"])
            or not isinstance(result_duration, dict)
            or not {
                "clock",
                "baseline_seconds",
                "mutation_seconds",
                "total_seconds",
            }.issubset(result_duration)
        ):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON result row evidence is invalid"
            )
        result_times = (
            result_duration["baseline_seconds"],
            result_duration["mutation_seconds"],
            result_duration["total_seconds"],
        )
        if (
            result_duration["clock"] != "time.monotonic"
            or any(
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or value != value
                or abs(value) == float("inf")
                or value < 0
                for value in result_times
            )
            or abs(result_times[2] - result_times[0] - result_times[1]) > 1e-9
        ):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON result duration evidence is invalid"
            )
        group = group_by_probe.get(result["probe_id"])
        if group is not None and (
            group["verdict"] != result["verdict"]
            or group["baseline_source"] != result["baseline_source"]
            or group["restore_verified"] != result["restore_verified"]
            or group["actions"] != result["actions"]
            or group["observed_reddened_tests"] != result["reddened"]
        ):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON group/result evidence disagrees"
            )
        result_rows.append(result)

    if plan["valid"] and [result["probe_id"] for result in result_rows] != list(
        group_by_probe
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON result identities must exactly cover planned groups once"
        )
    if any(result["verdict"] == "valid" for result in result_rows):
        raise ScratchWorkspaceSafetyError(
            "managed probe execution must not accept validate-only result evidence"
        )

    def scenario_reading(value: object) -> bool:
        return (
            isinstance(value, dict)
            and set(value) == {"status", "declared_scope_count", "reddened"}
            and non_negative_integer(value["status"])
            and non_negative_integer(value["declared_scope_count"])
            and value["declared_scope_count"] > 0
            and isinstance(value["reddened"], list)
            and all(isinstance(name, str) and name for name in value["reddened"])
        )

    for result in result_rows:
        group = group_by_probe.get(result["probe_id"])
        if group is None:
            continue
        scenario_identity = group.get("scenario_identity")
        scenario = result.get("scenario_result")
        baseline = result.get("baseline_scenario_result")
        has_scenario_reading = scenario is not None or baseline is not None
        if has_scenario_reading and not (
            isinstance(scenario_identity, str) and scenario_identity.strip()
        ):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON group/result evidence disagrees"
            )
        if scenario_identity is not None and (result["ran"] or result["baseline_ran"]):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON group/result evidence disagrees"
            )
        if has_scenario_reading and not (
            isinstance(scenario, dict)
            and isinstance(baseline, dict)
            and scenario_reading(scenario)
            and scenario_reading(baseline)
            and scenario["reddened"]
            == ([] if scenario["status"] == 0 else [scenario_identity])
            and baseline["reddened"]
            == ([] if baseline["status"] == 0 else [scenario_identity])
            and scenario["declared_scope_count"] == baseline["declared_scope_count"]
            and result["ran"] == ""
            and result["baseline_ran"] == ""
        ):
            raise ScratchWorkspaceSafetyError(
                "probe runner JSON group/result evidence disagrees"
            )

    def collection_evidence(result: dict[str, Any]) -> bool:
        # A declared script reports one scenario reading beside an empty test count;
        # every other probe must have collected at least one test in both runs.
        scenario = result.get("scenario_result")
        baseline = result.get("baseline_scenario_result")
        group = group_by_probe.get(result["probe_id"])
        scenario_identity = (
            group.get("scenario_identity") if group is not None else None
        )
        if scenario is None and baseline is None:
            return (
                scenario_identity is None
                and re.fullmatch(r"[1-9][0-9]*", result["ran"]) is not None
                and re.fullmatch(r"[1-9][0-9]*", result["baseline_ran"]) is not None
            )
        return (
            isinstance(scenario_identity, str)
            and bool(scenario_identity.strip())
            and scenario_reading(scenario)
            and scenario_reading(baseline)
            and result["ran"] == ""
            and result["baseline_ran"] == ""
        )

    if raw["success"] and any(
        result["baseline_source"]
        != planned_group_rows[index]["planned_baseline_source"]
        or result["actions"]["baseline"]
        != planned_group_rows[index]["planned_baseline_actions"]
        or result["actions"]["mutation"]
        != planned_group_rows[index]["planned_mutation_actions"]
        or result["actions"]["total"]
        != planned_group_rows[index]["planned_total_actions"]
        or not result["restore_verified"]
        or not collection_evidence(result)
        for index, result in enumerate(result_rows)
    ):
        raise ScratchWorkspaceSafetyError(
            "successful managed probe execution lacks complete action, restore, or "
            "collection evidence"
        )
    if raw["success"] and (
        counters["groups_started"] != plan["G"]
        or counters["groups_skipped"] != 0
        or counters["command_actions"] != pre_run["planned_total_actions"]
        or counters["restorations_verified"] != plan["G"]
    ):
        raise ScratchWorkspaceSafetyError(
            "successful managed probe aggregate does not complete its pre-run plan"
        )

    if raw["mode"] == "singleton" and fail_stop["triggered"]:
        raise ScratchWorkspaceSafetyError(
            "singleton JSON must not invent grouped fail-stop evidence"
        )
    if raw["mode"] == "grouped" and plan["valid"]:
        failed_indices = [
            index
            for index, result in enumerate(result_rows)
            if result["verdict"] not in {"match", "valid", "skipped"}
        ]
        if failed_indices:
            failed_index = failed_indices[0]
            if (
                len(failed_indices) != 1
                or not fail_stop["triggered"]
                or fail_stop["failed_group_id"] != group_ids[failed_index]
                or any(
                    result["verdict"] != "skipped"
                    for result in result_rows[failed_index + 1 :]
                )
            ):
                raise ScratchWorkspaceSafetyError(
                    "grouped probe runner JSON did not fail-stop at its first failure"
                )
        elif fail_stop["triggered"] or any(
            result["verdict"] == "skipped" for result in result_rows
        ):
            raise ScratchWorkspaceSafetyError(
                "grouped probe runner JSON invented a fail-stop without a failure"
            )
    elif raw["mode"] == "grouped" and (
        not fail_stop["triggered"]
        or fail_stop["failed_group_id"] is not None
        or any(
            result["verdict"] != "skipped"
            or result["baseline_source"]
            or result["restore_verified"]
            or result["actions"]["total"] != 0
            or result["ran"]
            or result["baseline_ran"]
            for result in result_rows
        )
    ):
        raise ScratchWorkspaceSafetyError(
            "invalid grouped JSON must retain a fail-stopped no-action skipped shape"
        )

    skipped_count = sum(result["verdict"] == "skipped" for result in result_rows)
    if (
        counters["groups_started"]
        != sum(result["verdict"] != "skipped" for result in result_rows)
        or counters["groups_matched"]
        != sum(result["verdict"] == "match" for result in result_rows)
        or counters["groups_skipped"] != skipped_count
        or counters["baselines_measured"]
        != sum(result["baseline_source"] == "measured" for result in result_rows)
        or counters["baselines_inherited"]
        != sum(result["baseline_source"] == "inherited" for result in result_rows)
        or counters["baseline_actions"]
        != sum(result["actions"]["baseline"] for result in result_rows)
        or counters["mutation_actions"]
        != sum(result["actions"]["mutation"] for result in result_rows)
        or counters["restorations_verified"]
        != sum(result["restore_verified"] for result in result_rows)
        or fail_stop["remaining_skipped"] != skipped_count
        or economics["G"] != counters["groups_matched"]
        or economics["F"]
        != sum(
            group["pilot"] and group["verdict"] not in {"match", "valid", "skipped"}
            for group in raw["groups"]
        )
        or economics["full_singleton_actions_2S"] != 2 * economics["S"]
        or abs(
            duration["total_seconds"]
            - (duration["ended_seconds"] - duration["started_seconds"])
        )
        > 1e-9
        or abs(
            duration["baseline_seconds"]
            - sum(result["duration"]["baseline_seconds"] for result in result_rows)
        )
        > 1e-9
        or abs(
            duration["mutation_seconds"]
            - sum(result["duration"]["mutation_seconds"] for result in result_rows)
        )
        > 1e-9
        or raw["success"]
        != (
            not raw["errors"]
            and all(
                result["verdict"]
                in (
                    {"match"}
                    if raw["mode"] == "grouped"
                    else {"match", "green-control"}
                )
                for result in result_rows
            )
        )
    ):
        raise ScratchWorkspaceSafetyError(
            "probe runner JSON results/counters are internally inconsistent"
        )
    return raw


def _skipped_spec_evidence(
    spec: Path,
    reason: str,
    moment: float,
    *,
    grouping_requested: bool = False,
    selection: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """One explicit no-action row for a grouped batch stopped before this spec."""
    return {
        "spec": spec.as_posix(),
        "returncode": None,
        "stdout": "",
        "stderr": "",
        "evidence": None,
        "grouping_requested": grouping_requested,
        "expected_mode": "grouped" if grouping_requested else "singleton",
        "selection": dict(selection) if selection is not None else None,
        "child_started": False,
        "child_attempts": 0,
        "skipped": True,
        "skip_reason": reason,
        "reset": {"count": 0, "failures": 0, "duration_seconds": 0.0},
        "duration": {
            "clock": "time.monotonic",
            "started_seconds": moment,
            "ended_seconds": moment,
            "total_seconds": 0.0,
        },
        "evidence_error": None,
    }


def _read_regular_source_spec(source_root: Path, spec: Path) -> bytes:
    """Take the existing safe regular-file snapshot before selecting a route.

    This deliberately reuses the source-side snapshot primitive rather than making a
    second, subtly weaker reader for the candidate selector.  In particular, it
    preserves the established refusal vocabulary for missing, symlinked, sparse, or
    changing probe specs while doing no scratch allocation.
    """
    snapshots, _ = _snapshot_declared_overlays(
        source_root, (spec,), source_root, required_regular_paths=frozenset({spec})
    )
    return snapshots[0].data


def _derive_diff_overlay_paths(
    identity: RepositoryIdentity, diff_ref: str
) -> tuple[Path, ...]:
    """Derive this round's overlay leaves from one ref's diff plus untracked work.

    ``--ref`` pins a committed tree, so uncommitted work reaches the checkout only
    through an overlay.  Reading that set from Git here replaces retyping one
    ``--overlay`` per changed file.  A derived path the leaf rules would reject is
    named rather than dropped: a silently partial overlay set would run the probe
    against a tree the caller never described.
    """
    changed = _run_git(
        identity.source_root,
        ["diff", "--name-only", "--no-renames", "-z", diff_ref, "--"],
    ).stdout
    untracked = _run_git(
        identity.source_root, ["ls-files", "--others", "--exclude-standard", "-z"]
    ).stdout
    assert isinstance(changed, str)
    assert isinstance(untracked, str)
    names: list[str] = []
    for chunk in (changed, untracked):
        for name in chunk.split("\0"):
            if name and name not in names:
                names.append(name)
    derived: list[Path] = []
    unsafe: list[str] = []
    absent: list[str] = []
    for name in names:
        try:
            path = _safe_relative_path(name)
        except ScratchWorkspaceSafetyError:
            unsafe.append(name)
            continue
        if _lstat(identity.source_root / path) is None:
            absent.append(name)
            continue
        derived.append(path)
    if unsafe:
        raise ScratchWorkspaceSafetyError(
            "--overlay-from-diff derived unsafe overlay paths: "
            + ", ".join(sorted(unsafe))
        )
    if absent:
        raise ScratchWorkspaceSafetyError(
            "--overlay-from-diff derived overlay paths with no source leaf: "
            + ", ".join(sorted(absent))
        )
    return tuple(derived)


def _warm_swift_xcrun_cache(home: Path) -> None:
    """Ask `xcrun` once, outside the fence, for the child tool lookups.

    Fenced probes need cache entries keyed to their HOME. A failed query leaves
    the probe to report the actual outcome, and a query that hangs ends warming.
    """
    with contextlib.suppress(subprocess.TimeoutExpired):
        _ask_xcrun_for_swift(home)


def _ask_xcrun_for_swift(home: Path) -> None:
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"DEVELOPER_DIR", "TOOLCHAINS", "SDKROOT", "xcrun_nocache"}
    }
    env["HOME"] = os.fspath(home)

    def query(*args: str) -> str:
        try:
            result = subprocess.run(
                ["/usr/bin/xcrun", *args],
                env=env,
                capture_output=True,
                text=True,
                errors="replace",
                # An uncached answer takes up to 5 s on a busy Mac.
                timeout=30,
            )
        except OSError:
            return ""
        return result.stdout.strip() if result.returncode == 0 else ""

    sdk_path = query("--sdk", "macosx", "--show-sdk-path")
    if not sdk_path:
        return
    # `xcrun xcodebuild` looks itself up without an SDK.
    query("--find", "xcodebuild")
    sdk = Path(sdk_path)
    sdk_paths = [sdk]
    if sdk.name != "MacOSX.sdk":
        sdk_paths.append(sdk.with_name("MacOSX.sdk"))
    else:
        # Some Xcode installs put the SDK at the unversioned path and link to it.
        with contextlib.suppress(OSError, ValueError, TypeError, KeyError):
            settings = json.loads((sdk / "SDKSettings.json").read_bytes())
            sdk_paths.append(sdk.with_name(f"MacOSX{settings['Version']}.sdk"))
    for path in sdk_paths:
        env["SDKROOT"] = os.fspath(path)
        query("--show-sdk-platform-path")
        for tool in ("swift", "vtool", "xctest", "metal", "git", "clang"):
            query("--find", tool)


def _run_probes(
    *,
    repository: str | os.PathLike[str],
    ref: str,
    owner: str,
    specs: Sequence[str | os.PathLike[str]],
    overlays: Sequence[str | os.PathLike[str]],
    limits: CapacityLimits,
    overlay_from_diff: str | None = None,
    child_timeout: float = CHILD_PROBE_TIMEOUT_SECONDS,
    temporary_root: str | os.PathLike[str] | None = None,
    capabilities: Sequence[str] = (),
    capacity_estimator: CapacityEstimator = _estimate_checkout_capacity,
    disk_usage_reader: DiskUsageReader = shutil.disk_usage,
    generated_specs: Mapping[str, bytes] | None = None,
) -> tuple[int, dict[str, Any]]:
    """Run one serial spec batch through the sole managed child boundary."""
    batch_started = time.monotonic()
    raw_specs = [os.fspath(path) for path in specs]
    raw_overlays = [os.fspath(path) for path in overlays]
    repository_value: str | None = None
    source_root: str | None = None
    base_sha: str | None = None
    validated_owner: str | None = None
    spec_paths: tuple[Path, ...] = ()
    overlay_paths: tuple[Path, ...] = ()
    results: list[dict[str, Any]] = []
    run_error: str | None = None
    closeout: OwnerCloseoutEvidence | None = None
    admission: dict[str, Any] | None = None
    allocation_attempted = False
    allocation_created: bool | None = False
    identity: RepositoryIdentity | None = None
    workspace: ScratchWorkspace | None = None
    grouped_specs: dict[Path, bool] = {}
    selections: dict[Path, dict[str, Any]] = {}
    generated_documents: dict[Path, bytes] = {}

    def payload() -> dict[str, Any]:
        batch_ended = time.monotonic()
        child_evidence = [
            row["evidence"] for row in results if isinstance(row.get("evidence"), dict)
        ]
        skipped_specs = sum(bool(row.get("skipped")) for row in results)
        child_starts = sum(int(row.get("child_attempts", 0)) for row in results)
        unvalidated_child_starts = sum(
            int(row.get("child_attempts", 0))
            for row in results
            if not isinstance(row.get("evidence"), dict)
        )
        known_command_actions = sum(
            int(child["counters"]["command_actions"]) for child in child_evidence
        )
        grouped_fail_stop = any(
            bool(row.get("grouping_requested"))
            and (
                row.get("returncode") not in {None, 0}
                or bool(row.get("skipped"))
                or isinstance(row.get("evidence"), dict)
                and bool(row["evidence"]["fail_stop"]["triggered"])
            )
            for row in results
        )
        return {
            "schema_version": RUN_PROBES_SCHEMA_VERSION,
            "command": "run-probes",
            "repository": repository_value,
            "source_root": source_root,
            "base_sha": base_sha,
            "owner": validated_owner if validated_owner is not None else owner,
            "capabilities": list(capabilities),
            "limits": limits.as_dict(),
            "child_timeout_seconds": child_timeout,
            "specs": (
                [path.as_posix() for path in spec_paths] if spec_paths else raw_specs
            ),
            "overlays": (
                [path.as_posix() for path in overlay_paths]
                if overlay_paths
                else raw_overlays
            ),
            **(
                {
                    "generated_specs": {
                        path.as_posix(): {
                            "sha256": hashlib.sha256(data).hexdigest(),
                            "byte_count": len(data),
                            "text": data.decode("utf-8"),
                        }
                        for path, data in sorted(generated_documents.items())
                    }
                }
                if generated_documents
                else {}
            ),
            "selections": {
                path.as_posix(): selection
                for path, selection in sorted(
                    selections.items(), key=lambda item: item[0]
                )
            },
            "admission": admission,
            "results": results,
            "owner_closeout": closeout.as_dict() if closeout is not None else None,
            "allocation_attempted": allocation_attempted,
            "allocation_created": allocation_created,
            "error": run_error,
            "batch_evidence": {
                "clock": "time.monotonic",
                "started_seconds": batch_started,
                "ended_seconds": batch_ended,
                "duration_seconds": batch_ended - batch_started,
                "specs_planned": len(raw_specs),
                "specs_started": sum(bool(row.get("child_started")) for row in results),
                "specs_skipped": skipped_specs,
                "reset_count": (
                    workspace.reset_count
                    if workspace is not None
                    else sum(
                        int(row.get("reset", {}).get("count", 0)) for row in results
                    )
                ),
                "reset_failures": (
                    workspace.reset_failures
                    if workspace is not None
                    else sum(
                        int(row.get("reset", {}).get("failures", 0)) for row in results
                    )
                ),
                "reset_duration_seconds": (
                    workspace.reset_duration_seconds
                    if workspace is not None
                    else sum(
                        float(row.get("reset", {}).get("duration_seconds", 0.0))
                        for row in results
                    )
                ),
                "children_started": child_starts,
                "children_without_validated_evidence": unvalidated_child_starts,
                "failed_child_attempts": unvalidated_child_starts,
                "known_command_actions": known_command_actions,
                "command_actions": (
                    None if unvalidated_child_starts else known_command_actions
                ),
                "command_action_evidence": (
                    "partial-unavailable" if unvalidated_child_starts else "complete"
                ),
                "restorations_verified": sum(
                    int(child["counters"].get("restorations_verified", 0))
                    for child in child_evidence
                ),
                "grouped_fail_stop": grouped_fail_stop,
                "recommendation": "singleton" if grouped_fail_stop else None,
                "automatic_fallback_executed": False,
            },
            "success": False,
        }

    try:
        identity = resolve_repository(repository)
        repository_value = identity.value
        source_root = os.fspath(identity.source_root)
        validated_owner = _safe_owner(owner)
        base_sha = resolve_full_sha(identity, ref)
        runner = _resolved_probe_runner()
        (
            spec_requirements,
            spec_validator,
            grouping_selector,
            node_test_path,
            baseline_inheritance_rule,
            python_test_path,
            spec_uses_swift,
        ) = _probe_spec_tools(runner)
        spec_paths = tuple(_safe_relative_path(path) for path in specs)
        overlay_paths = tuple(_safe_relative_path(path) for path in overlays)
        if overlay_from_diff is not None:
            derived_paths = _derive_diff_overlay_paths(identity, overlay_from_diff)
            declared_overlays = set(overlay_paths)
            repeated = sorted(
                path.as_posix() for path in derived_paths if path in declared_overlays
            )
            if repeated:
                raise ScratchWorkspaceSafetyError(
                    "an overlay path may be declared only once: " + ", ".join(repeated)
                )
            # A derived path already declared as a spec is not dropped: a spec is
            # itself carried into the checkout, so re-declaring it as an overlay
            # would only trip the exactly-once rule below.
            declared_specs = set(spec_paths)
            overlay_paths = (
                *overlay_paths,
                *(path for path in derived_paths if path not in declared_specs),
            )
        if not spec_paths:
            raise ScratchWorkspaceSafetyError("at least one probe spec is required")
        for raw_path, data in (generated_specs or {}).items():
            path = _safe_relative_path(raw_path)
            if (
                path not in spec_paths
                or path in generated_documents
                or not isinstance(data, bytes)
            ):
                raise ScratchWorkspaceSafetyError(
                    "generated inputs must name unique declared probe specs"
                )
            data.decode("utf-8")
            generated_documents[path] = data
        declared_paths = (*spec_paths, *overlay_paths)
        if len(set(declared_paths)) != len(declared_paths):
            raise ScratchWorkspaceSafetyError(
                "spec and overlay paths must be declared exactly once"
            )
        selections = {}
        uses_swift = False
        for spec in spec_paths:
            source_spec = (
                generated_documents[spec]
                if spec in generated_documents
                else _read_regular_source_spec(identity.source_root, spec)
            )
            # Selection is independently exported by the runner and happens before
            # any workspace allocation.  Keep the established structural refusal
            # reason when the same bytes are not a usable ordinary probe spec.
            selections[spec] = grouping_selector(source_spec, spec.as_posix())
            errors, _ = spec_requirements(source_spec, spec.as_posix())
            if errors:
                raise ScratchWorkspaceSafetyError(
                    "invalid probe spec before allocation: " + "; ".join(errors)
                )
            uses_swift = uses_swift or spec_uses_swift(source_spec, spec.as_posix())
        refused = [
            spec.as_posix()
            for spec, selection in selections.items()
            if selection["mode"] == "refused"
        ]
        if refused:
            raise ScratchWorkspaceSafetyError(
                "probe spec refused before allocation: " + ", ".join(refused)
            )
        grouped_specs = {
            spec: selection["mode"] == "grouped"
            for spec, selection in selections.items()
        }
        workspace = ScratchWorkspace(
            repository,
            validated_owner,
            ref=base_sha,
            capacity_limits=limits,
            temporary_root=temporary_root,
            capabilities=capabilities,
            owned_paths=declared_paths,
            required_regular_paths=spec_paths,
            _probe_spec_requirements=spec_requirements,
            _probe_spec_validator=spec_validator,
            _node_test_path=node_test_path,
            _python_test_path=python_test_path,
            _preselected_probe_selections=selections,
            _probe_grouping_selector=grouping_selector,
            _generated_specs=generated_documents,
            _capacity_estimator=capacity_estimator,
            _disk_usage_reader=disk_usage_reader,
        )
    except BaseException as error:
        run_error = f"{type(error).__name__}:{error}"
        admission = _validation_admission_payload(
            limits, f"validation-error:{run_error}"
        )
        if identity is not None and validated_owner is not None:
            try:
                closeout = _unallocated_owner_closeout(
                    identity, validated_owner, temporary_root, capabilities
                )
            except BaseException as closeout_error:
                closeout = _unproven_owner_closeout(
                    validated_owner,
                    f"closeout-audit:{type(closeout_error).__name__}:{closeout_error}",
                )
        else:
            closeout = _unproven_owner_closeout(
                owner, "repository identity or owner validation unavailable"
            )
        return 1, payload()

    capacity_refused = False
    assert workspace is not None
    try:
        with workspace:
            if uses_swift:
                _warm_swift_xcrun_cache(
                    workspace._planned_checkout_path / _CHILD_HOME_DIRECTORY_NAME
                )
            for index, spec in enumerate(spec_paths):
                grouping_requested = grouped_specs.get(spec, False)
                expected_mode = "grouped" if grouping_requested else "singleton"
                expected_selection = selections.get(spec)
                reset_count_before = workspace.reset_count
                reset_failures_before = workspace.reset_failures
                reset_duration_before = workspace.reset_duration_seconds
                child_starts_before = workspace.child_start_count
                spec_started = time.monotonic()
                try:
                    completed = workspace.run(
                        (
                            sys.executable,
                            "-I",
                            "-B",
                            os.fspath(runner),
                            "--spec",
                            os.fspath(spec),
                            "--root",
                            ".",
                            "--json",
                        ),
                        overlay=declared_paths,
                        timeout=child_timeout,
                        check=False,
                        _managed_probe=True,
                    )
                except BaseException as error:
                    spec_ended = time.monotonic()
                    run_error = f"probe-child-boundary:{type(error).__name__}:{error}"
                    reset_delta = workspace.reset_count - reset_count_before
                    reset_failure_delta = (
                        workspace.reset_failures - reset_failures_before
                    )
                    child_attempt_delta = (
                        workspace.child_start_count - child_starts_before
                    )
                    if (
                        not grouping_requested
                        and child_attempt_delta == 0
                        and reset_failure_delta == 0
                    ):
                        # Preserve the established legacy preallocation/setup
                        # contract: no child action means no result row. Grouped
                        # opt-in needs explicit skipped rows to prevent fallback.
                        raise
                    preexecution_refusal = (
                        grouping_requested
                        and child_attempt_delta == 0
                        and reset_delta == 0
                        and reset_failure_delta == 0
                    )
                    refusal_reason = (
                        "grouped-preexecution-refusal: no action ran; correct the "
                        "refusal or run a singleton spec separately — no automatic "
                        "fallback was executed"
                        if preexecution_refusal
                        else None
                    )
                    results.append(
                        {
                            "spec": spec.as_posix(),
                            "returncode": None if preexecution_refusal else 1,
                            "stdout": "",
                            "stderr": "",
                            "evidence": None,
                            "grouping_requested": grouping_requested,
                            "expected_mode": expected_mode,
                            "selection": expected_selection,
                            "child_started": (child_attempt_delta > 0),
                            "child_attempts": child_attempt_delta,
                            "skipped": preexecution_refusal,
                            "skip_reason": refusal_reason,
                            "reset": {
                                "count": reset_delta,
                                "failures": reset_failure_delta,
                                "duration_seconds": (
                                    workspace.reset_duration_seconds
                                    - reset_duration_before
                                ),
                            },
                            "duration": {
                                "clock": "time.monotonic",
                                "started_seconds": spec_started,
                                "ended_seconds": spec_ended,
                                "total_seconds": spec_ended - spec_started,
                            },
                            "evidence_error": run_error,
                        }
                    )
                    if grouping_requested:
                        skipped_at = time.monotonic()
                        results.extend(
                            _skipped_spec_evidence(
                                remaining,
                                refusal_reason
                                or (
                                    f"grouped-spec-fail-stop: {spec.as_posix()} "
                                    "failed before child execution; run "
                                    "a singleton spec separately — no automatic "
                                    "fallback was executed"
                                ),
                                skipped_at,
                                grouping_requested=grouped_specs.get(remaining, False),
                                selection=selections.get(remaining),
                            )
                            for remaining in spec_paths[index + 1 :]
                        )
                    break
                spec_ended = time.monotonic()
                child_error: str | None = None
                try:
                    evidence = _validated_probe_evidence(
                        completed.stdout,
                        completed.returncode,
                        expected_mode=expected_mode,
                        expected_selection=expected_selection,
                        baseline_inheritance_rule=baseline_inheritance_rule,
                    )
                except ScratchWorkspaceSafetyError as error:
                    evidence = None
                    child_error = str(error)
                returncode = completed.returncode if child_error is None else 1
                results.append(
                    {
                        "spec": spec.as_posix(),
                        "returncode": returncode,
                        "stdout": completed.stdout,
                        "stderr": completed.stderr,
                        "evidence": evidence,
                        "grouping_requested": grouping_requested,
                        "expected_mode": expected_mode,
                        "selection": expected_selection,
                        "child_started": (
                            workspace.child_start_count > child_starts_before
                        ),
                        "child_attempts": (
                            workspace.child_start_count - child_starts_before
                        ),
                        "skipped": False,
                        "skip_reason": None,
                        "reset": {
                            "count": workspace.reset_count - reset_count_before,
                            "failures": (
                                workspace.reset_failures - reset_failures_before
                            ),
                            "duration_seconds": (
                                workspace.reset_duration_seconds - reset_duration_before
                            ),
                        },
                        "duration": {
                            "clock": "time.monotonic",
                            "started_seconds": spec_started,
                            "ended_seconds": spec_ended,
                            "total_seconds": spec_ended - spec_started,
                        },
                        "evidence_error": child_error,
                    }
                )
                if returncode:
                    if grouping_requested:
                        skipped_at = time.monotonic()
                        results.extend(
                            _skipped_spec_evidence(
                                remaining,
                                (
                                    f"grouped-spec-fail-stop: {spec.as_posix()} "
                                    "failed; run a singleton spec separately — no "
                                    "automatic fallback was executed"
                                ),
                                skipped_at,
                                grouping_requested=grouped_specs.get(remaining, False),
                                selection=selections.get(remaining),
                            )
                            for remaining in spec_paths[index + 1 :]
                        )
                    break
    except CapacityAdmissionError as error:
        capacity_refused = True
        run_error = str(error)
    except BaseException as error:
        run_error = f"{type(error).__name__}:{error}"
    finally:
        admitted_then_refused = (
            workspace.admission_evidence is not None
            and workspace.owner in workspace.admission_evidence.live_owners_after
            and workspace.owner not in workspace.admission_evidence.live_owners_before
        )
        if not capacity_refused or admitted_then_refused:
            try:
                workspace.close()
            except BaseException as error:
                if run_error is None:
                    run_error = f"closeout:{type(error).__name__}:{error}"
        try:
            closeout = _owner_closeout(
                workspace, allocation_created=workspace.allocation_created
            )
        except BaseException as error:
            closeout = _unproven_owner_closeout(
                workspace.owner, f"closeout-audit:{type(error).__name__}:{error}"
            )
            if run_error is None:
                run_error = f"closeout-audit:{type(error).__name__}:{error}"

    allocation_attempted = workspace.allocation_attempted
    allocation_created = workspace.allocation_created
    admission = (
        workspace.admission_evidence.as_dict()
        if workspace.admission_evidence is not None
        else _validation_admission_payload(
            limits, "execution-failed-before-capacity-admission"
        )
    )

    if not results and run_error is not None and any(grouped_specs.values()):
        skipped_at = time.monotonic()
        results.extend(
            _skipped_spec_evidence(
                spec,
                "grouped-preexecution-refusal: no action ran; correct the refusal "
                "or run a singleton spec separately — no automatic fallback was executed",
                skipped_at,
                grouping_requested=grouped_specs.get(spec, False),
                selection=selections.get(spec),
            )
            for spec in spec_paths
        )

    succeeded = (
        run_error is None
        and len(results) == len(spec_paths)
        and all(result["returncode"] == 0 for result in results)
        and closeout is not None
        and closeout.clean
    )
    final_payload = payload()
    final_payload["success"] = succeeded
    return (0 if succeeded else 1), final_payload


def _positive_integer(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error
    if parsed <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return parsed


def _positive_number(value: str) -> float:
    try:
        parsed = float(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive number") from error
    if not parsed > 0 or parsed != parsed or parsed == float("inf"):
        raise argparse.ArgumentTypeError("must be a positive number")
    return parsed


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
    run_probes = subcommands.add_parser(
        "run-probes", help="run probe specs through one bounded managed owner"
    )
    run_probes.add_argument("--repo", required=True, help="foreign target repository")
    run_probes.add_argument(
        "--ref", required=True, help="exact 40-character target commit SHA"
    )
    run_probes.add_argument(
        "--owner",
        required=True,
        help="unique worker:<id>, integrator:<id>, or verifier:<id>",
    )
    run_probes.add_argument(
        "--spec",
        action="append",
        required=True,
        help="target-repository-relative probe spec (repeatable)",
    )
    run_probes.add_argument(
        "--overlay",
        action="append",
        default=[],
        help=(
            "target-repository-relative file, symlink, or dependency directory "
            "overlay copied and counted in full (repeatable)"
        ),
    )
    run_probes.add_argument(
        "--generated-specs",
        type=Path,
        help="UTF-8 JSON mapping declared new spec paths to JSON text; writes only the managed checkout",
    )
    run_probes.add_argument(
        "--overlay-from-diff",
        metavar="REF",
        help=(
            "derive overlay leaves from git diff --name-only REF plus every "
            "non-ignored untracked file, unioned with each explicit --overlay"
        ),
    )
    run_probes.add_argument(
        "--capability",
        choices=("external-temporary-storage",),
        default=None,
        help=(
            "request a measurement capability for the managed child; a probe "
            "whose subject builds Git repositories under the temporary root "
            "may request external-temporary-storage (default: none)"
        ),
    )
    run_probes.add_argument("--max-live-owners", type=_positive_integer, required=True)
    run_probes.add_argument(
        "--max-managed-bytes", type=_positive_integer, required=True
    )
    run_probes.add_argument("--min-free-bytes", type=_positive_integer, required=True)
    run_probes.add_argument(
        "--timeout",
        type=_positive_number,
        default=CHILD_PROBE_TIMEOUT_SECONDS,
        help=(
            "seconds one child may run before it is killed and the spec refused "
            f"(default {CHILD_PROBE_TIMEOUT_SECONDS:g})"
        ),
    )
    run_probes.add_argument(
        "--json", action="store_true", required=True, help="emit stable JSON evidence"
    )
    args = parser.parse_args(argv)
    if args.command == "run-probes":
        generated_specs = None
        if args.generated_specs is not None:
            try:
                documents = json.loads(args.generated_specs.read_text(encoding="utf-8"))
                if not isinstance(documents, dict) or not all(
                    isinstance(path, str) and isinstance(data, str)
                    for path, data in documents.items()
                ):
                    raise ValueError("expected a mapping of spec paths to JSON text")
                generated_specs = {
                    path: data.encode("utf-8") for path, data in documents.items()
                }
            except (OSError, ValueError) as error:
                run_probes.error(f"invalid generated specs: {error}")
        limits = CapacityLimits(
            max_live_owners=args.max_live_owners,
            max_managed_bytes=args.max_managed_bytes,
            min_free_bytes=args.min_free_bytes,
        )
        status, payload = _run_probes(
            repository=args.repo,
            ref=args.ref,
            owner=args.owner,
            specs=args.spec,
            overlays=args.overlay,
            overlay_from_diff=args.overlay_from_diff,
            limits=limits,
            child_timeout=args.timeout,
            capabilities=(args.capability,) if args.capability else (),
            generated_specs=generated_specs,
        )
        print(json.dumps(payload, sort_keys=True, separators=(",", ":")))
        return status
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
