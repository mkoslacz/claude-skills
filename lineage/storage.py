"""Git-sidecar storage for immutable review-lineage V4 transactions.

The original V4 ledger stores one JSON file per event below the checked-out
repository.  That is convenient for inspection, but it makes the act of
recording an event dirty the very worktree whose clean Git identity an
implementation pipeline is about to observe.  This module moves the durable
storage plane into the repository's Git common directory without weakening the
clean-tree check:

* one immutable transaction lives in a Git commit tree;
* its event bytes live unchanged at ``events/<event-digest>.json``;
* a content-addressed ref under :data:`TRANSACTION_NAMESPACE` publishes the
  whole tree atomically with ``git update-ref``;
* readers union every transaction ref and reject a byte collision instead of
  silently selecting one branch.

No working-tree path is written by this module.  In particular, it does not
write the cutover marker; a migration caller writes that separately only after
the transaction ref has been published.  That ordering makes a marker without
sidecar refs a fail-closed state rather than a request to recreate history.

The module deliberately does not import :mod:`lineage.model` at import time.
``model`` can therefore route its own loader through this adapter without an
import cycle.  Envelope validation is imported lazily at the public read/write
boundary once ``model`` has finished defining it.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import select
import stat
import subprocess
from collections import OrderedDict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from .schema import LedgerError, canonical_json


STORAGE_SCHEMA = "review-lineage/v4-sidecar-transaction"
"""Schema of the non-semantic transaction descriptor in each Git tree."""

TRANSACTION_NAMESPACE = "refs/review-lineage/v4/transactions/"
"""Namespace whose immutable refs are the authoritative sidecar ledger."""

CUTOVER_MARKER = Path(".review-lineage") / "v4" / "cutover.json"
"""Working-tree marker written only by the explicit migration/cutover flow."""

CUTOVER_MARKER_SCHEMA = "review-lineage/v4-sidecar-cutover"
"""Schema of the tracked receipt that proves a legacy import is complete."""

CUTOVER_MARKER_SEAL_SCHEMA = "review-lineage/v4-sidecar-cutover-seal"
"""Path-and-byte-freeze schema emitted by the current marker writer.

The earlier five-field schema remains readable for repositories that already
committed it.  A new schema identifier matters: an older reader correctly
rejects a marker it cannot validate instead of silently accepting extra proof
fields that its own exact-schema contract never understood.
"""

LEGACY_EVENTS_DIRECTORY = Path(".review-lineage") / "v4" / "events"

SIDECAR_WRITE_HANDOFF_SCHEMA = "review-lineage/v4-sidecar-write-handoff"
"""Schema of one local, bounded delegation from the primary worktree."""

_WRITE_HANDOFF_RELATIVE_PATH = (
    Path("review-lineage") / "v4" / "sidecar-write-handoff.json"
)

_LEGACY_RECOVERY_JOURNALS = (
    Path(".review-lineage") / "v4" / ".initialization-recovery.json",
    Path(".review-lineage") / "v4" / ".verification-batch-recovery.json",
)

_GIT_TIMEOUT_SECONDS = 10
_EVENT_DIGEST_PATTERN = re.compile(r"^sha256:([0-9a-f]{64})$")
_TRANSACTION_REF_PATTERN = re.compile(
    rf"^{re.escape(TRANSACTION_NAMESPACE)}([0-9a-f]{{64}})$"
)
_REPOSITORY_SELECTING_GIT_ENVIRONMENT_KEYS = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_COMMON_DIR",
)

# A cutover proof can be expensive on a repository with a long immutable
# history: it binds a tracked marker, every visible legacy JSON byte and the
# immutable transaction named by the marker.  The cache intentionally lives in
# this process only.  Its key contains every byte/object input to that proof,
# so a file mutation, addition, deletion, rename, marker rewrite or ref move
# selects a new entry rather than reusing evidence from an earlier state.
# Keeping the small LRU bounded prevents a long-lived CLI host from turning
# proof reuse into unbounded host metadata.
_CUTOVER_PROOF_CACHE_MAX = 16
_CUTOVER_PROOF_CACHE: OrderedDict[
    tuple[
        str,
        str,
        tuple[tuple[str, str, str], ...],
        tuple[tuple[str, str], ...],
    ],
    _CutoverProofCacheEntry,
] = OrderedDict()


class SidecarError(LedgerError):
    """The sidecar is absent, malformed, or cannot be published safely."""


@dataclass(frozen=True)
class TransactionRef:
    """One immutable sidecar transaction ref and the commit it names."""

    ref: str
    object_id: str
    digest: str


@dataclass(frozen=True)
class PublishedTransaction:
    """The transaction committed by :func:`publish_events` or migration."""

    ref: TransactionRef
    event_digests: tuple[str, ...]
    created: bool


@dataclass(frozen=True)
class SidecarStatus:
    """Storage mode visible to routing and recovery preflight callers."""

    mode: str
    transaction_refs: tuple[TransactionRef, ...]
    legacy_event_count: int
    cutover_marker_present: bool


@dataclass(frozen=True)
class RepositoryPlane:
    """Canonical Git identity of a checkout sharing one sidecar plane.

    ``worktree_root`` remains distinct from ``common_dir`` for linked
    worktrees.  Callers that need tracked legacy material use the former;
    sidecar refs and local operational metadata use the latter.
    """

    worktree_root: Path
    common_dir: Path
    git_dir: Path
    is_primary: bool


@dataclass(frozen=True)
class SidecarWriteHandoff:
    """A bounded primary-to-linked-worktree sidecar write delegation."""

    primary_worktree: Path
    writer_worktree: Path
    primary_head: str
    writer_head: str


@dataclass(frozen=True)
class EventRecord:
    """A parsed event paired with its original, immutable JSON bytes."""

    event: dict[str, Any]
    raw_bytes: bytes

    @property
    def digest(self) -> str:
        return self.event["event_digest"]


@dataclass(frozen=True)
class _LegacyFile:
    """One exact JSON byte sequence under the sealed legacy directory."""

    relative_path: str
    raw_bytes: bytes


@dataclass(frozen=True)
class _BatchObject:
    """One immutable Git object returned by a single ``cat-file --batch``."""

    object_id: str
    object_type: str
    raw_bytes: bytes


@dataclass(frozen=True)
class _CutoverProofCacheEntry:
    """Validated marker proof and replay bytes for one exact input state."""

    imported_legacy: tuple[tuple[str, bytes], ...]
    legacy_records: tuple[EventRecord, ...]
    records_by_transaction: tuple[tuple[str, tuple[EventRecord, ...]], ...]


@dataclass(frozen=True)
class _CutoverMarker:
    """The parsed marker paired with its exact tracked input bytes."""

    value: dict[str, Any]
    raw_bytes: bytes


def _isolated_git_environment(
    overrides: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Keep Git pinned to ``root`` even when a caller exports Git selectors."""

    environment = dict(os.environ)
    for key in _REPOSITORY_SELECTING_GIT_ENVIRONMENT_KEYS:
        environment.pop(key, None)
    if overrides is not None:
        environment.update(overrides)
    return environment


def _git_result(
    root: Path | str,
    *args: str,
    input_bytes: bytes | None = None,
    overrides: Mapping[str, str] | None = None,
) -> subprocess.CompletedProcess[bytes]:
    """Run one bounded local Git command with no shell interpolation."""

    try:
        return subprocess.run(
            ["git", "-C", str(Path(root)), *args],
            input=input_bytes,
            capture_output=True,
            stdin=subprocess.DEVNULL if input_bytes is None else None,
            timeout=_GIT_TIMEOUT_SECONDS,
            env=_isolated_git_environment(overrides),
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        command = args[0] if args else "-"
        raise SidecarError(f"SIDECAR_GIT_TIMEOUT:{command}") from exc
    except OSError as exc:
        raise SidecarError("SIDECAR_GIT_UNAVAILABLE") from exc


def _git(
    root: Path | str,
    *args: str,
    input_bytes: bytes | None = None,
    overrides: Mapping[str, str] | None = None,
) -> bytes:
    """Run Git and collapse local diagnostics into a stable storage error."""

    completed = _git_result(root, *args, input_bytes=input_bytes, overrides=overrides)
    if completed.returncode != 0:
        command = args[0] if args else "-"
        raise SidecarError(f"SIDECAR_GIT_FAILED:{command}")
    return completed.stdout


def _line(value: bytes, *, error: str) -> str:
    try:
        text = value.decode("ascii").strip()
    except UnicodeDecodeError as exc:
        raise SidecarError(error) from exc
    if not text:
        raise SidecarError(error)
    return text


def _resolved_git_path(root: Path | str, raw: str) -> Path:
    """Resolve one Git-reported path against the exact ``git -C`` root."""

    path = Path(raw)
    if not path.is_absolute():
        path = Path(root).resolve() / path
    try:
        return path.resolve(strict=True)
    except OSError as exc:
        raise SidecarError("SIDECAR_GIT_COMMON_DIR_UNAVAILABLE") from exc


def _has_discoverable_git_marker(root: Path | str) -> bool:
    """Cheaply reject filesystem-only roots before canonical Git discovery.

    This is only a no-Git fast path.  It deliberately walks ancestors so a
    nested repository path and a linked worktree's `.git` *file* reach the
    canonical ``git rev-parse`` discovery path below; a marker never itself selects a
    sidecar plane.  Keeping this distinction in storage prevents callers from
    recreating a root-local `.git` probe while preserving deterministic legacy
    behavior for detached filesystem fixtures.
    """

    try:
        candidate = Path(root).absolute()
    except OSError:
        return False
    for directory in (candidate, *candidate.parents):
        if (directory / ".git").exists():
            return True
    return False


def repository_plane(root: Path | str) -> RepositoryPlane | None:
    """Discover the one canonical storage plane for a checkout.

    ``None`` is the deterministic answer for a non-Git directory.  It is
    intentionally different from a malformed Git checkout, which raises a
    stable sidecar error instead of being mistaken for a legacy ledger.  The
    result makes callers independent of a ``root/.git`` directory/file probe:
    it works from repository subdirectories and linked worktrees alike.
    """

    if not _has_discoverable_git_marker(root):
        return None
    inside = _git_result(root, "rev-parse", "--is-inside-work-tree")
    if inside.returncode != 0 or inside.stdout.strip() != b"true":
        return None
    try:
        worktree_root = _resolved_git_path(
            root,
            _line(
                _git(root, "rev-parse", "--show-toplevel"),
                error="SIDECAR_GIT_COMMON_DIR_UNAVAILABLE",
            ),
        )
        common_dir = _resolved_git_path(
            root,
            _line(
                _git(root, "rev-parse", "--git-common-dir"),
                error="SIDECAR_GIT_COMMON_DIR_UNAVAILABLE",
            ),
        )
        git_dir = _resolved_git_path(
            root,
            _line(
                _git(root, "rev-parse", "--git-dir"),
                error="SIDECAR_GIT_COMMON_DIR_UNAVAILABLE",
            ),
        )
    except SidecarError as exc:
        raise SidecarError("SIDECAR_GIT_COMMON_DIR_UNAVAILABLE") from exc
    return RepositoryPlane(
        worktree_root=worktree_root,
        common_dir=common_dir,
        git_dir=git_dir,
        is_primary=git_dir == common_dir,
    )


def _require_repository_plane(root: Path | str) -> RepositoryPlane:
    plane = repository_plane(root)
    if plane is None:
        raise SidecarError("SIDECAR_GIT_COMMON_DIR_UNAVAILABLE")
    return plane


def _worktree_root(root: Path | str) -> Path:
    return _require_repository_plane(root).worktree_root


def git_common_dir(root: Path | str) -> Path:
    """Return the canonical shared metadata directory for ``root``.

    This compatibility helper is also the storage-owned repository-plane
    lookup for callers that only need the common directory.
    """

    return _require_repository_plane(root).common_dir


def _checkout_identity(plane: RepositoryPlane) -> dict[str, str]:
    """Return the immutable checkpoint used to bound a write handoff."""

    head = _line(
        _git(plane.worktree_root, "rev-parse", "HEAD"),
        error="SIDECAR_WRITE_HANDOFF_HEAD_UNAVAILABLE",
    )
    if re.fullmatch(r"[0-9a-f]{40,64}", head) is None:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_HEAD_UNAVAILABLE")
    return {
        "worktree_root": str(plane.worktree_root),
        "git_dir": str(plane.git_dir),
        "head": head,
    }


def _handoff_path(plane: RepositoryPlane) -> Path:
    return plane.common_dir / _WRITE_HANDOFF_RELATIVE_PATH


def _handoff_identity(value: Any) -> dict[str, str]:
    if not isinstance(value, dict) or set(value) != {
        "worktree_root",
        "git_dir",
        "head",
    }:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_INVALID")
    worktree_root = value.get("worktree_root")
    git_dir = value.get("git_dir")
    head = value.get("head")
    if (
        not isinstance(worktree_root, str)
        or not Path(worktree_root).is_absolute()
        or not isinstance(git_dir, str)
        or not Path(git_dir).is_absolute()
        or not isinstance(head, str)
        or re.fullmatch(r"[0-9a-f]{40,64}", head) is None
    ):
        raise SidecarError("SIDECAR_WRITE_HANDOFF_INVALID")
    return {
        "worktree_root": worktree_root,
        "git_dir": git_dir,
        "head": head,
    }


def _handoff_from_value(value: Any) -> SidecarWriteHandoff:
    if not isinstance(value, dict) or set(value) != {"schema", "primary", "writer"}:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_INVALID")
    if value.get("schema") != SIDECAR_WRITE_HANDOFF_SCHEMA:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_INVALID")
    primary = _handoff_identity(value.get("primary"))
    writer = _handoff_identity(value.get("writer"))
    if primary["worktree_root"] == writer["worktree_root"]:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_INVALID")
    return SidecarWriteHandoff(
        primary_worktree=Path(primary["worktree_root"]),
        writer_worktree=Path(writer["worktree_root"]),
        primary_head=primary["head"],
        writer_head=writer["head"],
    )


def _handoff_value(
    handoff: SidecarWriteHandoff, *, primary_git_dir: Path, writer_git_dir: Path
) -> dict[str, Any]:
    return {
        "schema": SIDECAR_WRITE_HANDOFF_SCHEMA,
        "primary": {
            "worktree_root": str(handoff.primary_worktree),
            "git_dir": str(primary_git_dir),
            "head": handoff.primary_head,
        },
        "writer": {
            "worktree_root": str(handoff.writer_worktree),
            "git_dir": str(writer_git_dir),
            "head": handoff.writer_head,
        },
    }


def _read_write_handoff(
    plane: RepositoryPlane,
) -> tuple[SidecarWriteHandoff, dict[str, str], dict[str, str]] | None:
    path = _handoff_path(plane)
    if not path.exists():
        return None
    if not path.is_file():
        raise SidecarError("SIDECAR_WRITE_HANDOFF_INVALID")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_UNREADABLE") from exc
    handoff = _handoff_from_value(value)
    if not isinstance(value, dict):  # Kept explicit for type narrowing above.
        raise SidecarError("SIDECAR_WRITE_HANDOFF_INVALID")
    return (
        handoff,
        _handoff_identity(value["primary"]),
        _handoff_identity(value["writer"]),
    )


def _fsync_parent(path: Path) -> None:
    try:
        descriptor = os.open(path, os.O_RDONLY)
    except OSError as exc:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_UNWRITABLE") from exc
    try:
        os.fsync(descriptor)
    except OSError as exc:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_UNWRITABLE") from exc
    finally:
        os.close(descriptor)


def _fsync_cutover_marker_parent(path: Path) -> None:
    """Durably publish a marker directory entry with marker-specific errors."""

    try:
        descriptor = os.open(path, os.O_RDONLY)
    except OSError as exc:
        raise SidecarError("SIDECAR_CUTOVER_MARKER_UNWRITABLE") from exc
    try:
        os.fsync(descriptor)
    except OSError as exc:
        raise SidecarError("SIDECAR_CUTOVER_MARKER_UNWRITABLE") from exc
    finally:
        os.close(descriptor)


def _write_handoff(
    plane: RepositoryPlane, value: dict[str, Any]
) -> tuple[SidecarWriteHandoff, dict[str, str], dict[str, str]]:
    path = _handoff_path(plane)
    encoded = (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        existing = _read_write_handoff(plane)
        if existing is None:
            raise SidecarError("SIDECAR_WRITE_HANDOFF_UNREADABLE") from None
        expected = _handoff_from_value(value)
        if existing[0] != expected:
            raise SidecarError("SIDECAR_WRITE_HANDOFF_CONFLICT") from None
        return existing
    except OSError as exc:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_UNWRITABLE") from exc
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        _fsync_parent(path.parent)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    created = _handoff_from_value(value)
    return (
        created,
        _handoff_identity(value["primary"]),
        _handoff_identity(value["writer"]),
    )


def grant_sidecar_write_handoff(
    primary_root: Path | str, writer_root: Path | str
) -> SidecarWriteHandoff:
    """Delegate sidecar publication to one linked worktree at fixed heads.

    The primary checkout remains responsible for granting or explicitly
    reclaiming the handoff.  A delegate may publish only while both checkout
    identities still name the exact commits captured here.
    """

    primary = _require_repository_plane(primary_root)
    writer = _require_repository_plane(writer_root)
    if primary.common_dir != writer.common_dir:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_REPOSITORY_MISMATCH")
    if not primary.is_primary:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_PRIMARY_REQUIRED")
    if writer.is_primary:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_TARGET_PRIMARY")
    primary_identity = _checkout_identity(primary)
    writer_identity = _checkout_identity(writer)
    candidate = SidecarWriteHandoff(
        primary_worktree=Path(primary_identity["worktree_root"]),
        writer_worktree=Path(writer_identity["worktree_root"]),
        primary_head=primary_identity["head"],
        writer_head=writer_identity["head"],
    )
    stored, _stored_primary, _stored_writer = _write_handoff(
        primary,
        _handoff_value(
            candidate,
            primary_git_dir=primary.git_dir,
            writer_git_dir=writer.git_dir,
        ),
    )
    return stored


def reclaim_sidecar_write_handoff(primary_root: Path | str) -> bool:
    """Explicitly restore the implicit primary owner after a handoff.

    Reclaim intentionally verifies the primary checkout identity but not its
    recorded head: a moved primary head is exactly the failure state that must
    be recoverable by an explicit primary-owner action.
    """

    primary = _require_repository_plane(primary_root)
    if not primary.is_primary:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_PRIMARY_REQUIRED")
    stored = _read_write_handoff(primary)
    if stored is None:
        return False
    _handoff, stored_primary, _stored_writer = stored
    current = _checkout_identity(primary)
    if (
        current["worktree_root"] != stored_primary["worktree_root"]
        or current["git_dir"] != stored_primary["git_dir"]
    ):
        raise SidecarError("SIDECAR_WRITE_HANDOFF_PRIMARY_UNAVAILABLE")
    try:
        _handoff_path(primary).unlink()
        _fsync_parent(_handoff_path(primary).parent)
    except OSError as exc:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_UNWRITABLE") from exc
    return True


def require_sidecar_write_owner(root: Path | str) -> None:
    """Refuse a linked writer unless the primary granted a live handoff."""

    plane = _require_repository_plane(root)
    stored = _read_write_handoff(plane)
    if stored is None:
        if plane.is_primary:
            return
        raise SidecarError("SIDECAR_WRITE_PRIMARY_OWNER_REQUIRED")
    _handoff, stored_primary, stored_writer = stored
    current = _checkout_identity(plane)
    same_writer_checkout = (
        current["worktree_root"] == stored_writer["worktree_root"]
        and current["git_dir"] == stored_writer["git_dir"]
    )
    if not same_writer_checkout:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_UNAUTHORIZED")
    primary_plane = repository_plane(stored_primary["worktree_root"])
    if (
        primary_plane is None
        or primary_plane.common_dir != plane.common_dir
        or not primary_plane.is_primary
    ):
        raise SidecarError("SIDECAR_WRITE_HANDOFF_PRIMARY_UNAVAILABLE")
    current_primary = _checkout_identity(primary_plane)
    if current_primary != stored_primary or current != stored_writer:
        raise SidecarError("SIDECAR_WRITE_HANDOFF_DISPLACED")


def _object_null_id(root: Path | str) -> str:
    object_format = _line(
        _git(root, "rev-parse", "--show-object-format"),
        error="SIDECAR_GIT_OBJECT_FORMAT_UNAVAILABLE",
    )
    if object_format == "sha1":
        return "0" * 40
    if object_format == "sha256":
        return "0" * 64
    raise SidecarError("SIDECAR_GIT_OBJECT_FORMAT_UNSUPPORTED")


def _byte_digest(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def _transaction_digest(value: Mapping[str, Any]) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def _event_filename(event_digest: str) -> str:
    match = _EVENT_DIGEST_PATTERN.fullmatch(event_digest)
    if match is None:
        raise SidecarError("SIDECAR_EVENT_DIGEST_INVALID")
    return match.group(1) + ".json"


def _legacy_filename_matches(path: Path, event_digest: str) -> bool:
    expected = _event_filename(event_digest).removesuffix(".json")
    return path.stem in {expected, event_digest}


def transaction_ref_name(transaction_digest: str) -> str:
    """Return the immutable sidecar ref for a canonical transaction digest."""

    match = _EVENT_DIGEST_PATTERN.fullmatch(transaction_digest)
    if match is None:
        raise SidecarError("SIDECAR_TRANSACTION_DIGEST_INVALID")
    return TRANSACTION_NAMESPACE + match.group(1)


def _parse_ref(ref: str, object_id: str) -> TransactionRef:
    match = _TRANSACTION_REF_PATTERN.fullmatch(ref)
    if match is None:
        raise SidecarError("SIDECAR_TRANSACTION_REF_INVALID")
    if not re.fullmatch(r"[0-9a-f]{40,64}", object_id):
        raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID")
    return TransactionRef(
        ref=ref, object_id=object_id, digest="sha256:" + match.group(1)
    )


def transaction_refs(root: Path | str) -> tuple[TransactionRef, ...]:
    """List immutable transaction refs from Git's common repository.

    ``git for-each-ref`` already resolves linked worktrees through the common
    directory.  Calling :func:`git_common_dir` first is intentional: it makes a
    broken common-dir setup refuse before a caller mistakes an empty namespace
    in a worktree-local administrative directory for a new ledger.
    """

    _require_repository_plane(root)
    output = _git(
        root,
        "for-each-ref",
        "--format=%(refname)%09%(objectname)",
        TRANSACTION_NAMESPACE,
    )
    refs: list[TransactionRef] = []
    for line in output.decode("ascii", errors="strict").splitlines():
        if not line:
            continue
        try:
            ref, object_id = line.split("\t", 1)
        except ValueError as exc:
            raise SidecarError("SIDECAR_TRANSACTION_REF_INVALID") from exc
        refs.append(_parse_ref(ref, object_id))
    return tuple(sorted(refs, key=lambda item: item.ref))


def _validate_envelope(raw: Any) -> dict[str, Any]:
    """Use the graph schema without creating a storage/model import cycle."""

    try:
        from .model import validate_envelope
    except ImportError as exc:  # pragma: no cover - only an incomplete package.
        raise SidecarError("SIDECAR_ENVELOPE_VALIDATOR_UNAVAILABLE") from exc
    try:
        return validate_envelope(raw)
    except (TypeError, ValueError, LedgerError) as exc:
        raise SidecarError("SIDECAR_EVENT_INVALID") from exc


def _record_from_bytes(raw_bytes: bytes) -> EventRecord:
    try:
        raw = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SidecarError("SIDECAR_EVENT_UNREADABLE") from exc
    return EventRecord(event=_validate_envelope(raw), raw_bytes=raw_bytes)


def event_bytes(event: Mapping[str, Any]) -> bytes:
    """Serialize one already-sealed event in the legacy writer's byte form.

    Callers holding source bytes should pass those bytes directly to
    :func:`publish_events`; this helper exists for ordinary graph writers which
    hold a sealed mapping.  The format intentionally matches
    ``lineage.model._write_event_file`` so a sidecar migration and a fresh
    append share the same human-readable representation.
    """

    normalized = _validate_envelope(dict(event))
    return (
        json.dumps(normalized, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")


def _coerce_records(
    events: Iterable[Mapping[str, Any] | bytes | bytearray],
) -> tuple[EventRecord, ...]:
    records: dict[str, EventRecord] = {}
    for item in events:
        if isinstance(item, (bytes, bytearray)):
            record = _record_from_bytes(bytes(item))
        elif isinstance(item, Mapping):
            record = _record_from_bytes(event_bytes(item))
        else:
            raise SidecarError("SIDECAR_EVENT_INPUT_INVALID")
        existing = records.get(record.digest)
        if existing is None:
            records[record.digest] = record
        elif existing.raw_bytes != record.raw_bytes:
            raise SidecarError("SIDECAR_EVENT_BYTE_COLLISION")
    if not records:
        raise SidecarError("SIDECAR_TRANSACTION_EMPTY")
    return tuple(records[digest] for digest in sorted(records))


def _transaction_payload(records: Iterable[EventRecord]) -> dict[str, Any]:
    entries = [
        {
            "event_digest": record.digest,
            "byte_digest": _byte_digest(record.raw_bytes),
            "path": "events/" + _event_filename(record.digest),
        }
        for record in records
    ]
    entries.sort(key=lambda item: item["event_digest"])
    return {"schema": STORAGE_SCHEMA, "events": entries}


def _transaction_metadata(records: Iterable[EventRecord]) -> tuple[dict[str, Any], str]:
    payload = _transaction_payload(records)
    digest = _transaction_digest(payload)
    return {**payload, "transaction_digest": digest}, digest


def _metadata_bytes(metadata: Mapping[str, Any]) -> bytes:
    return (
        json.dumps(metadata, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")


def _hash_object(root: Path | str, value: bytes) -> str:
    return _line(
        _git(root, "hash-object", "-w", "--stdin", input_bytes=value),
        error="SIDECAR_OBJECT_WRITE_FAILED",
    )


def _mktree(root: Path | str, entries: list[tuple[str, str, str, str]]) -> str:
    """Create a tree without touching the worktree's index.

    Each entry is ``(mode, object_type, object_id, name)``.  Names here are
    generated from digests and fixed literals, never caller-controlled paths.
    """

    body = b"".join(
        f"{mode} {object_type} {object_id}\t{name}\n".encode("ascii")
        for mode, object_type, object_id, name in entries
    )
    return _line(
        _git(root, "mktree", input_bytes=body), error="SIDECAR_TREE_WRITE_FAILED"
    )


def _commit_tree(root: Path | str, tree_id: str) -> str:
    """Create a sidecar-only commit with a deterministic identity label."""

    return _line(
        _git(
            root,
            "commit-tree",
            tree_id,
            "-m",
            "review-lineage v4 sidecar transaction",
            overrides={
                "GIT_AUTHOR_NAME": "review-lineage",
                "GIT_AUTHOR_EMAIL": "review-lineage@local.invalid",
                "GIT_COMMITTER_NAME": "review-lineage",
                "GIT_COMMITTER_EMAIL": "review-lineage@local.invalid",
            },
        ),
        error="SIDECAR_COMMIT_WRITE_FAILED",
    )


def _write_transaction_commit(
    root: Path | str, records: tuple[EventRecord, ...], metadata: Mapping[str, Any]
) -> str:
    event_entries = [
        (
            "100644",
            "blob",
            _hash_object(root, record.raw_bytes),
            _event_filename(record.digest),
        )
        for record in records
    ]
    events_tree = _mktree(root, event_entries)
    transaction_blob = _hash_object(root, _metadata_bytes(metadata))
    root_tree = _mktree(
        root,
        [
            ("100644", "blob", transaction_blob, "transaction.json"),
            ("040000", "tree", events_tree, "events"),
        ],
    )
    return _commit_tree(root, root_tree)


class _GitObjectBatch:
    """One bounded, on-demand ``git cat-file --batch`` child.

    Transaction trees reveal the next object IDs only after their own bytes
    arrive.  Keeping this one child open lets a complete graph replay discover
    commits, trees, metadata and event blobs incrementally without spawning a
    child per transaction or event.
    """

    def __init__(self, root: Path | str) -> None:
        try:
            self._process = subprocess.Popen(
                ["git", "-C", str(_worktree_root(root)), "cat-file", "--batch"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                bufsize=0,
                env=_isolated_git_environment(),
            )
        except OSError as exc:
            raise SidecarError("SIDECAR_GIT_UNAVAILABLE") from exc
        assert self._process.stdin is not None
        assert self._process.stdout is not None
        self._input = self._process.stdin
        self._output = self._process.stdout
        self._buffer = bytearray()
        self._values: dict[str, _BatchObject] = {}
        self._closed = False

    def __enter__(self) -> _GitObjectBatch:
        return self

    def __exit__(self, exc_type: Any, _exc: Any, _traceback: Any) -> Literal[False]:
        self.close(raise_on_error=exc_type is None)
        return False

    def _fail_timeout(self) -> None:
        self.close(raise_on_error=False)
        raise SidecarError("SIDECAR_GIT_TIMEOUT:cat-file")

    def _fill(self) -> None:
        if self._closed:
            raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID")
        try:
            ready, _write, _error = select.select(
                [self._output.fileno()], [], [], _GIT_TIMEOUT_SECONDS
            )
        except (OSError, ValueError) as exc:
            self.close(raise_on_error=False)
            raise SidecarError("SIDECAR_GIT_FAILED:cat-file") from exc
        if not ready:
            self._fail_timeout()
        try:
            chunk = os.read(self._output.fileno(), 65536)
        except OSError as exc:
            self.close(raise_on_error=False)
            raise SidecarError("SIDECAR_GIT_FAILED:cat-file") from exc
        if not chunk:
            self.close(raise_on_error=False)
            raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID")
        self._buffer.extend(chunk)

    def _read_line(self) -> bytes:
        while b"\n" not in self._buffer:
            self._fill()
        newline = self._buffer.index(b"\n")
        value = bytes(self._buffer[:newline])
        del self._buffer[: newline + 1]
        return value

    def _read_exact(self, count: int) -> bytes:
        while len(self._buffer) < count:
            self._fill()
        value = bytes(self._buffer[:count])
        del self._buffer[:count]
        return value

    def read(self, object_id: str) -> _BatchObject:
        """Return one exact object, requesting it once from this batch child."""

        cached = self._values.get(object_id)
        if cached is not None:
            return cached
        if re.fullmatch(r"[0-9a-f]{40,64}", object_id) is None:
            raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID")
        try:
            self._input.write(object_id.encode("ascii") + b"\n")
            self._input.flush()
        except OSError as exc:
            self.close(raise_on_error=False)
            raise SidecarError("SIDECAR_GIT_FAILED:cat-file") from exc
        try:
            header = self._read_line().decode("ascii").split(" ")
        except UnicodeDecodeError as exc:
            raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID") from exc
        if len(header) != 3 or header[0] != object_id:
            raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID")
        returned_id, object_type, raw_size = header
        try:
            size = int(raw_size)
        except ValueError as exc:
            raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID") from exc
        if size < 0:
            raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID")
        raw_bytes = self._read_exact(size)
        if self._read_exact(1) != b"\n":
            raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID")
        value = _BatchObject(returned_id, object_type, raw_bytes)
        self._values[object_id] = value
        return value

    def close(self, *, raise_on_error: bool) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            self._input.close()
            self._process.wait(timeout=_GIT_TIMEOUT_SECONDS)
        except (OSError, subprocess.TimeoutExpired):
            self._process.terminate()
            try:
                self._process.wait(timeout=_GIT_TIMEOUT_SECONDS)
            except (OSError, subprocess.TimeoutExpired):
                self._process.kill()
                self._process.wait()
            if raise_on_error:
                raise SidecarError("SIDECAR_GIT_TIMEOUT:cat-file") from None
        finally:
            self._output.close()
            if self._process.stderr is not None:
                self._process.stderr.close()
        if raise_on_error and self._process.returncode != 0:
            raise SidecarError("SIDECAR_GIT_FAILED:cat-file")


def _commit_tree_id(commit: _BatchObject) -> str:
    if commit.object_type != "commit":
        raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID")
    try:
        headers = commit.raw_bytes.split(b"\n\n", 1)[0].decode("ascii").splitlines()
    except UnicodeDecodeError as exc:
        raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID") from exc
    trees = [line.removeprefix("tree ") for line in headers if line.startswith("tree ")]
    if len(trees) != 1 or re.fullmatch(r"[0-9a-f]{40,64}", trees[0]) is None:
        raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID")
    return trees[0]


def _tree_entries(
    tree: _BatchObject, *, object_width: int
) -> dict[str, tuple[str, str]]:
    if tree.object_type != "tree" or object_width not in {20, 32}:
        raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID")
    entries: dict[str, tuple[str, str]] = {}
    raw = tree.raw_bytes
    offset = 0
    while offset < len(raw):
        nul = raw.find(b"\0", offset)
        if nul < 0:
            raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID")
        try:
            mode, name = raw[offset:nul].split(b" ", 1)
            decoded_mode = mode.decode("ascii")
            decoded_name = name.decode("ascii")
        except (UnicodeDecodeError, ValueError) as exc:
            raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID") from exc
        offset = nul + 1
        if (
            not decoded_name
            or "/" in decoded_name
            or decoded_name in {".", ".."}
            or decoded_name in entries
            or offset + object_width > len(raw)
        ):
            raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID")
        object_id = raw[offset : offset + object_width].hex()
        offset += object_width
        entries[decoded_name] = (decoded_mode, object_id)
    return entries


def _metadata_entries(
    metadata: Any, *, transaction: TransactionRef
) -> list[dict[str, str]]:
    if not isinstance(metadata, dict):
        raise SidecarError("SIDECAR_TRANSACTION_METADATA_INVALID")
    if set(metadata) != {"schema", "events", "transaction_digest"}:
        raise SidecarError("SIDECAR_TRANSACTION_METADATA_INVALID")
    payload = {"schema": metadata.get("schema"), "events": metadata.get("events")}
    if payload["schema"] != STORAGE_SCHEMA or not isinstance(payload["events"], list):
        raise SidecarError("SIDECAR_TRANSACTION_METADATA_INVALID")
    expected_digest = _transaction_digest(payload)
    if metadata.get("transaction_digest") != expected_digest:
        raise SidecarError("SIDECAR_TRANSACTION_DIGEST_MISMATCH")
    if transaction.digest != expected_digest:
        raise SidecarError("SIDECAR_TRANSACTION_REF_DIGEST_MISMATCH")
    entries: list[dict[str, str]] = []
    seen: set[str] = set()
    previous = ""
    for raw in payload["events"]:
        if not isinstance(raw, dict) or set(raw) != {
            "event_digest",
            "byte_digest",
            "path",
        }:
            raise SidecarError("SIDECAR_TRANSACTION_METADATA_INVALID")
        event_digest = raw.get("event_digest")
        byte_digest = raw.get("byte_digest")
        path = raw.get("path")
        if (
            not isinstance(event_digest, str)
            or _EVENT_DIGEST_PATTERN.fullmatch(event_digest) is None
            or not isinstance(byte_digest, str)
            or _EVENT_DIGEST_PATTERN.fullmatch(byte_digest) is None
            or path != "events/" + _event_filename(event_digest)
            or event_digest in seen
            or event_digest <= previous
        ):
            raise SidecarError("SIDECAR_TRANSACTION_METADATA_INVALID")
        seen.add(event_digest)
        previous = event_digest
        entries.append(
            {
                "event_digest": event_digest,
                "byte_digest": byte_digest,
                "path": path,
            }
        )
    if not entries:
        raise SidecarError("SIDECAR_TRANSACTION_EMPTY")
    return entries


def _records_from_transaction_batch(
    transaction: TransactionRef, batch: _GitObjectBatch
) -> tuple[EventRecord, ...]:
    """Validate one transaction by walking its immutable objects in ``batch``."""

    object_width = len(transaction.object_id) // 2
    commit = batch.read(transaction.object_id)
    root_tree_id = _commit_tree_id(commit)
    if len(root_tree_id) != len(transaction.object_id):
        raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID")
    root_entries = _tree_entries(batch.read(root_tree_id), object_width=object_width)
    if set(root_entries) != {"transaction.json", "events"}:
        raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID")
    metadata_mode, metadata_id = root_entries["transaction.json"]
    events_mode, events_id = root_entries["events"]
    if metadata_mode != "100644" or events_mode not in {"40000", "040000"}:
        raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID")
    metadata_object = batch.read(metadata_id)
    events_tree = batch.read(events_id)
    if metadata_object.object_type != "blob" or events_tree.object_type != "tree":
        raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID")
    try:
        metadata = json.loads(metadata_object.raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SidecarError("SIDECAR_TRANSACTION_METADATA_INVALID") from exc
    entries = _metadata_entries(metadata, transaction=transaction)
    event_entries = _tree_entries(events_tree, object_width=object_width)
    expected_names = {entry["path"].removeprefix("events/") for entry in entries}
    if set(event_entries) != expected_names:
        raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID")

    records: list[EventRecord] = []
    for entry in entries:
        name = entry["path"].removeprefix("events/")
        mode, object_id = event_entries[name]
        raw_object = batch.read(object_id)
        if mode != "100644" or raw_object.object_type != "blob":
            raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID")
        raw_bytes = raw_object.raw_bytes
        if _byte_digest(raw_bytes) != entry["byte_digest"]:
            raise SidecarError("SIDECAR_EVENT_BYTE_DIGEST_MISMATCH")
        record = _record_from_bytes(raw_bytes)
        if record.digest != entry["event_digest"]:
            raise SidecarError("SIDECAR_EVENT_DIGEST_MISMATCH")
        records.append(record)
    return tuple(records)


def _records_from_transactions(
    root: Path | str, transactions: Iterable[TransactionRef]
) -> dict[str, tuple[EventRecord, ...]]:
    """Validate a transaction set with one batched immutable-object reader.

    No ``ls-tree`` or ``show`` subprocess accompanies this walk.  The one
    ``cat-file --batch`` child discovers each tree and blob lazily, so the
    number of immutable-object reader children is one for 1, 111 or 1,000
    events and for any number of transaction refs in this graph load.
    """

    ordered = tuple(transactions)
    if not ordered:
        return {}
    with _GitObjectBatch(root) as batch:
        loaded = {
            transaction.ref: _records_from_transaction_batch(transaction, batch)
            for transaction in ordered
        }
    return loaded


def _records_from_transaction(
    root: Path | str, transaction: TransactionRef
) -> tuple[EventRecord, ...]:
    return _records_from_transactions(root, (transaction,))[transaction.ref]


def _sidecar_records(
    root: Path | str,
    transactions: Iterable[TransactionRef] | None = None,
    *,
    records_by_transaction: Mapping[str, tuple[EventRecord, ...]] | None = None,
) -> tuple[EventRecord, ...]:
    ordered = tuple(transaction_refs(root) if transactions is None else transactions)
    loaded = (
        _records_from_transactions(root, ordered)
        if records_by_transaction is None
        else records_by_transaction
    )
    records: dict[str, EventRecord] = {}
    for transaction in ordered:
        try:
            transaction_records = loaded[transaction.ref]
        except KeyError as exc:
            raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID") from exc
        for record in transaction_records:
            existing = records.get(record.digest)
            if existing is None:
                records[record.digest] = record
            elif existing.raw_bytes != record.raw_bytes:
                raise SidecarError("SIDECAR_EVENT_BYTE_COLLISION")
    return tuple(records[digest] for digest in sorted(records))


def _legacy_files(root: Path | str) -> tuple[_LegacyFile, ...]:
    """Read the complete sealed legacy JSON inventory as exact input bytes."""

    directory = _worktree_root(root) / LEGACY_EVENTS_DIRECTORY
    if not directory.exists() and not directory.is_symlink():
        return ()
    try:
        root_status = os.lstat(directory)
    except OSError as exc:
        raise SidecarError("SIDECAR_LEGACY_UNREADABLE") from exc
    if stat.S_ISLNK(root_status.st_mode) or not stat.S_ISDIR(root_status.st_mode):
        raise SidecarError("SIDECAR_LEGACY_UNREADABLE")
    files: list[_LegacyFile] = []

    def visit(current: Path, relative: Path) -> None:
        try:
            entries = sorted(os.scandir(current), key=lambda entry: entry.name)
        except OSError as exc:
            raise SidecarError("SIDECAR_LEGACY_UNREADABLE") from exc
        for entry in entries:
            path = current / entry.name
            child_relative = relative / entry.name
            try:
                child_status = os.lstat(path)
            except OSError as exc:
                raise SidecarError("SIDECAR_LEGACY_UNREADABLE") from exc
            if stat.S_ISLNK(child_status.st_mode):
                # Do not let a symlinked directory hide JSON from the sealed
                # inventory, and do not follow a symlinked file as evidence.
                raise SidecarError("SIDECAR_LEGACY_UNREADABLE")
            if stat.S_ISDIR(child_status.st_mode):
                visit(path, child_relative)
                continue
            if not stat.S_ISREG(child_status.st_mode) or path.suffix != ".json":
                continue
            try:
                files.append(_LegacyFile(child_relative.as_posix(), path.read_bytes()))
            except OSError as exc:
                raise SidecarError("SIDECAR_LEGACY_UNREADABLE") from exc

    visit(directory, Path())
    return tuple(files)


def _legacy_records_from_files(
    files: Iterable[_LegacyFile],
) -> tuple[EventRecord, ...]:
    records: dict[str, EventRecord] = {}
    for legacy_file in files:
        record = _record_from_bytes(legacy_file.raw_bytes)
        if not _legacy_filename_matches(Path(legacy_file.relative_path), record.digest):
            raise SidecarError("SIDECAR_LEGACY_FILENAME_DIGEST_MISMATCH")
        existing = records.get(record.digest)
        if existing is None:
            records[record.digest] = record
        elif existing.raw_bytes != record.raw_bytes:
            raise SidecarError("SIDECAR_EVENT_BYTE_COLLISION")
    return tuple(records[digest] for digest in sorted(records))


def _legacy_records(root: Path | str) -> tuple[EventRecord, ...]:
    return _legacy_records_from_files(_legacy_files(root))


def _legacy_manifest(files: Iterable[_LegacyFile]) -> list[dict[str, str]]:
    return [
        {"path": item.relative_path, "byte_digest": _byte_digest(item.raw_bytes)}
        for item in files
    ]


def _read_cutover_marker(root: Path | str) -> _CutoverMarker | None:
    """Read the tracked migration receipt without accepting a lookalike file."""

    path = _worktree_root(root) / CUTOVER_MARKER
    if not path.exists():
        return None
    if not path.is_file() or path.is_symlink():
        raise SidecarError("SIDECAR_CUTOVER_MARKER_UNREADABLE")
    try:
        raw_bytes = path.read_bytes()
        value = json.loads(raw_bytes.decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SidecarError("SIDECAR_CUTOVER_MARKER_UNREADABLE") from exc
    if not isinstance(value, dict):
        raise SidecarError("SIDECAR_CUTOVER_MARKER_INVALID")
    return _CutoverMarker(value=value, raw_bytes=raw_bytes)


def _validate_marker_legacy_manifest(
    value: Any, files: tuple[_LegacyFile, ...]
) -> None:
    """Validate the optional path-and-byte freeze added after early cutovers."""

    if not isinstance(value, list) or not value:
        raise SidecarError("SIDECAR_CUTOVER_MARKER_INVALID")
    expected = _legacy_manifest(files)
    normalized: list[dict[str, str]] = []
    previous = ""
    for entry in value:
        if not isinstance(entry, dict) or set(entry) != {"path", "byte_digest"}:
            raise SidecarError("SIDECAR_CUTOVER_MARKER_INVALID")
        path = entry.get("path")
        byte_digest = entry.get("byte_digest")
        if (
            not isinstance(path, str)
            or not path
            or path.startswith("/")
            or "\\" in path
            or any(part in {"", ".", ".."} for part in path.split("/"))
            or path <= previous
            or not isinstance(byte_digest, str)
            or _EVENT_DIGEST_PATTERN.fullmatch(byte_digest) is None
        ):
            raise SidecarError("SIDECAR_CUTOVER_MARKER_INVALID")
        previous = path
        normalized.append({"path": path, "byte_digest": byte_digest})
    if normalized != expected:
        raise SidecarError("SIDECAR_CUTOVER_LEGACY_MISMATCH")


def _validate_legacy_marker_paths(
    files: tuple[_LegacyFile, ...], records: tuple[EventRecord, ...]
) -> None:
    """Give the pre-freeze marker a conservative, deterministic path proof.

    The old receipt did not serialize paths.  Its writer, however, emitted
    each legacy event directly under ``events/`` as its lowercase digest name.
    Continuing to accept any alternative historical filename would make an
    addition or rename unobservable after a marker exists.  Therefore an old
    receipt remains readable only while that original canonical layout is
    intact; non-canonical old layouts fail closed rather than pretending to
    supply a path proof they never recorded.
    """

    expected_paths = tuple(_event_filename(record.digest) for record in records)
    actual_paths = tuple(item.relative_path for item in files)
    if actual_paths != expected_paths or len(files) != len(records):
        raise SidecarError("SIDECAR_CUTOVER_LEGACY_MISMATCH")


def _validate_cutover_marker(
    marker: dict[str, Any],
    *,
    transactions: tuple[TransactionRef, ...],
    legacy_files: tuple[_LegacyFile, ...],
    records_by_transaction: Mapping[str, tuple[EventRecord, ...]],
) -> tuple[tuple[EventRecord, ...], tuple[EventRecord, ...]]:
    """Prove that a marker names the exact byte-preserving legacy import.

    A path merely named ``cutover.json`` is not a storage boundary.  The marker
    must bind one published transaction and its complete legacy byte set.  New
    transactions may appear after that migration; they are intentionally not
    compared to the legacy directory.
    """

    required = {
        "schema",
        "storage",
        "transaction_ref",
        "transaction_digest",
        "event_digests",
    }
    marker_keys = set(marker)
    schema = marker.get("schema")
    if schema == CUTOVER_MARKER_SCHEMA:
        if marker_keys != required:
            raise SidecarError("SIDECAR_CUTOVER_MARKER_INVALID")
    elif schema == CUTOVER_MARKER_SEAL_SCHEMA:
        if marker_keys != required | {"legacy_files"}:
            raise SidecarError("SIDECAR_CUTOVER_MARKER_INVALID")
    else:
        raise SidecarError("SIDECAR_CUTOVER_MARKER_INVALID")
    if marker.get("storage") != "git-ref-sidecar":
        raise SidecarError("SIDECAR_CUTOVER_MARKER_INVALID")
    transaction_ref = marker.get("transaction_ref")
    transaction_digest = marker.get("transaction_digest")
    event_digests = marker.get("event_digests")
    if (
        not isinstance(transaction_ref, str)
        or _TRANSACTION_REF_PATTERN.fullmatch(transaction_ref) is None
        or not isinstance(transaction_digest, str)
        or _EVENT_DIGEST_PATTERN.fullmatch(transaction_digest) is None
        or not isinstance(event_digests, list)
        or not event_digests
        or any(
            not isinstance(digest, str)
            or _EVENT_DIGEST_PATTERN.fullmatch(digest) is None
            for digest in event_digests
        )
        or event_digests != sorted(event_digests)
        or len(set(event_digests)) != len(event_digests)
    ):
        raise SidecarError("SIDECAR_CUTOVER_MARKER_INVALID")
    transaction = next(
        (item for item in transactions if item.ref == transaction_ref), None
    )
    if transaction is None:
        raise SidecarError("SIDECAR_CUTOVER_TRANSACTION_MISSING")
    if transaction.digest != transaction_digest:
        raise SidecarError("SIDECAR_CUTOVER_TRANSACTION_MISMATCH")
    try:
        imported_records = records_by_transaction[transaction.ref]
    except KeyError as exc:
        raise SidecarError("SIDECAR_CUTOVER_TRANSACTION_MISSING") from exc
    if tuple(record.digest for record in imported_records) != tuple(event_digests):
        raise SidecarError("SIDECAR_CUTOVER_EVENT_SET_MISMATCH")
    if not legacy_files:
        raise SidecarError("SIDECAR_CUTOVER_LEGACY_MISMATCH")
    if schema == CUTOVER_MARKER_SEAL_SCHEMA:
        _validate_marker_legacy_manifest(marker["legacy_files"], legacy_files)
    try:
        legacy_records = _legacy_records_from_files(legacy_files)
    except SidecarError as exc:
        # After the marker exists every legacy JSON byte is sealed evidence.
        # A deletion, bad filename, mutation or stray non-event JSON must not
        # fall back to a lower-level parse reason that tempts an operator to
        # append beside the sealed source.
        raise SidecarError("SIDECAR_CUTOVER_LEGACY_MISMATCH") from exc
    if not legacy_records:
        raise SidecarError("SIDECAR_CUTOVER_LEGACY_MISMATCH")
    if schema == CUTOVER_MARKER_SCHEMA:
        _validate_legacy_marker_paths(legacy_files, legacy_records)
    legacy_by_digest = {record.digest: record.raw_bytes for record in legacy_records}
    imported_by_digest = {
        record.digest: record.raw_bytes for record in imported_records
    }
    if legacy_by_digest != imported_by_digest:
        raise SidecarError("SIDECAR_CUTOVER_LEGACY_MISMATCH")
    return legacy_records, imported_records


def _cutover_cache_key(
    root: Path | str,
    marker: _CutoverMarker,
    transactions: tuple[TransactionRef, ...],
    legacy_files: tuple[_LegacyFile, ...],
) -> tuple[
    str,
    str,
    tuple[tuple[str, str, str], ...],
    tuple[tuple[str, str], ...],
]:
    plane = _require_repository_plane(root)
    return (
        str(plane.worktree_root) + "\0" + str(plane.common_dir),
        _byte_digest(marker.raw_bytes),
        tuple((item.ref, item.object_id, item.digest) for item in transactions),
        tuple(
            (item.relative_path, _byte_digest(item.raw_bytes)) for item in legacy_files
        ),
    )


def _copy_records(records: Iterable[EventRecord]) -> tuple[EventRecord, ...]:
    return tuple(
        EventRecord(event=copy.deepcopy(record.event), raw_bytes=record.raw_bytes)
        for record in records
    )


def _validated_cutover_cache(
    root: Path | str,
    marker: _CutoverMarker,
    transactions: tuple[TransactionRef, ...],
    legacy_files: tuple[_LegacyFile, ...],
) -> _CutoverProofCacheEntry:
    key = _cutover_cache_key(root, marker, transactions, legacy_files)
    cached = _CUTOVER_PROOF_CACHE.get(key)
    if cached is not None:
        _CUTOVER_PROOF_CACHE.move_to_end(key)
        return cached
    records_by_transaction = _records_from_transactions(root, transactions)
    legacy_records, imported_records = _validate_cutover_marker(
        marker.value,
        transactions=transactions,
        legacy_files=legacy_files,
        records_by_transaction=records_by_transaction,
    )
    entry = _CutoverProofCacheEntry(
        imported_legacy=tuple(
            (record.digest, record.raw_bytes) for record in imported_records
        ),
        legacy_records=_copy_records(legacy_records),
        records_by_transaction=tuple(
            (ref, _copy_records(records))
            for ref, records in sorted(records_by_transaction.items())
        ),
    )
    _CUTOVER_PROOF_CACHE[key] = entry
    _CUTOVER_PROOF_CACHE.move_to_end(key)
    while len(_CUTOVER_PROOF_CACHE) > _CUTOVER_PROOF_CACHE_MAX:
        _CUTOVER_PROOF_CACHE.popitem(last=False)
    return entry


def cutover_marker_value(
    root: Path | str, published: PublishedTransaction
) -> dict[str, Any]:
    """Build the one tracked receipt that seals an imported legacy set."""

    files = _legacy_files(root)
    if not files:
        raise SidecarError("SIDECAR_LEGACY_UNAVAILABLE")
    return {
        "schema": CUTOVER_MARKER_SEAL_SCHEMA,
        "storage": "git-ref-sidecar",
        "transaction_ref": published.ref.ref,
        "transaction_digest": published.ref.digest,
        "event_digests": list(published.event_digests),
        # New markers bind names as well as bytes.  Old five-field receipts
        # remain readable, but cannot provide the same rename proof.
        "legacy_files": _legacy_manifest(files),
    }


def legacy_cutover_marker_value(
    root: Path | str, published: PublishedTransaction
) -> dict[str, Any]:
    """Return the exact pre-seal marker shape for compatibility recognition.

    Current callers must write the sealed marker through
    :func:`write_cutover_marker`.  Keeping the compatibility projection here
    rather than reconstructing its five fields in callers gives the existing
    marker writer and the narrowly scoped legacy-fixture route one source of
    truth for the old on-disk schema.
    """

    marker = cutover_marker_value(root, published)
    return {
        key: copy.deepcopy(marker[key])
        for key in (
            "schema",
            "storage",
            "transaction_ref",
            "transaction_digest",
            "event_digests",
        )
    } | {"schema": CUTOVER_MARKER_SCHEMA}


def write_cutover_marker(root: Path | str, published: PublishedTransaction) -> bool:
    """Create the canonical marker once, always under the real worktree root."""

    path = _worktree_root(root) / CUTOVER_MARKER
    value = cutover_marker_value(root, published)
    encoded = (
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    except FileExistsError:
        if path.is_symlink() or not path.is_file():
            raise SidecarError("SIDECAR_CUTOVER_MARKER_UNREADABLE") from None
        try:
            existing_bytes = path.read_bytes()
            existing = json.loads(existing_bytes.decode("utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SidecarError("SIDECAR_CUTOVER_MARKER_UNREADABLE") from exc
        legacy_value = legacy_cutover_marker_value(root, published)
        if existing != value and existing != legacy_value:
            raise SidecarError("SIDECAR_CUTOVER_MARKER_CONFLICT") from None
        return False
    except OSError as exc:
        raise SidecarError("SIDECAR_CUTOVER_MARKER_UNWRITABLE") from exc
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        _fsync_cutover_marker_parent(path.parent)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return True


def sidecar_status(root: Path | str) -> SidecarStatus:
    """Describe whether a root is sidecar, legacy, empty, or cutover-broken."""

    refs = transaction_refs(root)
    marker = _read_cutover_marker(root)
    marker_present = marker is not None
    try:
        legacy_files = _legacy_files(root)
    except SidecarError as exc:
        # Once a marker exists, every legacy directory entry is sealed proof
        # input. A newly unreadable/symlinked path is a proof mismatch, not a
        # lower-level legacy read failure that might invite an unsafe append.
        if marker is not None:
            raise SidecarError("SIDECAR_CUTOVER_LEGACY_MISMATCH") from exc
        raise
    if marker is not None:
        if not refs:
            # Preserve the legacy reader's validation contract even when the
            # marker itself cannot name any immutable transaction.
            legacy_count = len(_legacy_records_from_files(legacy_files))
            mode = "cutover-broken"
        else:
            cached = _validated_cutover_cache(root, marker, refs, legacy_files)
            legacy_count = len(cached.legacy_records)
            mode = "sidecar"
    else:
        # Before a marker lands, a status result is a validation result too:
        # malformed bytes, bad filenames and conflicting duplicate events must
        # never look like a healthy legacy ledger merely because a file exists.
        legacy_count = len(_legacy_records_from_files(legacy_files))
        if refs and legacy_count:
            # The migration transaction is published first so a marker can
            # never point at invented history. Until the tracked receipt
            # lands, readers must stop instead of selecting one of two stores.
            mode = "cutover-pending"
        elif refs:
            # A graph born directly in the sidecar has no legacy set to
            # receipt.
            mode = "sidecar"
        elif legacy_count:
            mode = "legacy"
        else:
            mode = "empty"
    return SidecarStatus(
        mode=mode,
        transaction_refs=refs,
        legacy_event_count=legacy_count,
        cutover_marker_present=marker_present,
    )


def _inventory_ref_rows(root: Path | str) -> list[dict[str, Any]]:
    """Read every namespace name without making one bad ref hide its peers."""

    output = _git(
        root,
        "for-each-ref",
        "--format=%(refname)%09%(objectname)",
        TRANSACTION_NAMESPACE,
    )
    try:
        lines = output.decode("ascii", errors="strict").splitlines()
    except UnicodeDecodeError:
        return [
            {
                "ref": "-",
                "object_id": "-",
                "state": "unreadable",
                "reason": "SIDECAR_TRANSACTION_REF_INVALID",
            }
        ]
    rows: list[dict[str, Any]] = []
    for line in lines:
        if not line:
            continue
        try:
            ref, object_id = line.split("\t", 1)
            transaction = _parse_ref(ref, object_id)
        except (ValueError, SidecarError) as exc:
            rows.append(
                {
                    "ref": line.split("\t", 1)[0],
                    "object_id": "-",
                    "state": "unreadable",
                    "reason": (
                        str(exc)
                        if isinstance(exc, SidecarError)
                        else "SIDECAR_TRANSACTION_REF_INVALID"
                    ),
                }
            )
            continue
        rows.append(
            {
                "ref": transaction.ref,
                "object_id": transaction.object_id,
                "transaction_digest": transaction.digest,
                "_transaction": transaction,
                "state": "pending",
            }
        )
    return rows


def _inventory_transaction_records(
    root: Path | str, rows: list[dict[str, Any]]
) -> None:
    """Fill valid inventory rows through one batch child, retaining failures."""

    pending = [row for row in rows if row["state"] == "pending"]
    if not pending:
        return
    try:
        with _GitObjectBatch(root) as batch:
            for row in pending:
                transaction = row["_transaction"]
                assert isinstance(transaction, TransactionRef)
                try:
                    records = _records_from_transaction_batch(transaction, batch)
                except SidecarError as exc:
                    row.update({"state": "unreadable", "reason": str(exc)})
                else:
                    row.update(
                        {
                            "state": "valid",
                            "_records": records,
                            "event_digests": [record.digest for record in records],
                        }
                    )
    except SidecarError as exc:
        for row in pending:
            if row["state"] == "pending":
                row.update({"state": "unreadable", "reason": str(exc)})


def _classify_inventory_rows(
    rows: list[dict[str, Any]], *, marker_ref: str | None
) -> None:
    """Classify graph contribution without silently treating a ref as safe."""

    sources: dict[str, list[tuple[dict[str, Any], bytes]]] = {}
    for row in rows:
        if row["state"] != "valid":
            continue
        records = row["_records"]
        assert isinstance(records, tuple)
        for record in records:
            sources.setdefault(record.digest, []).append((row, record.raw_bytes))
    conflicting: set[int] = set()
    for contributors in sources.values():
        if len({raw_bytes for _row, raw_bytes in contributors}) > 1:
            conflicting.update(id(row) for row, _raw_bytes in contributors)
    for row in rows:
        state = row["state"]
        if state == "unreadable":
            row["removable"] = False
            row["removal_refusal"] = "transaction_unreadable"
            continue
        if state != "valid":
            continue
        records = row["_records"]
        assert isinstance(records, tuple)
        if id(row) in conflicting:
            row.update(
                {
                    "state": "conflicting",
                    "removable": False,
                    "removal_refusal": "event_byte_collision",
                }
            )
            continue
        redundant = all(len(sources[record.digest]) > 1 for record in records)
        if redundant:
            row["state"] = "orphaned"
            if row["ref"] == marker_ref:
                row.update(
                    {
                        "removable": False,
                        "removal_refusal": "cutover_marker_authority",
                    }
                )
            else:
                row.update(
                    {
                        "removable": True,
                        "graph_impact": "unchanged",
                        "removal_requirements": [
                            "exact_ref_and_object_confirmation",
                            "matching_remote_object",
                            "compare_and_delete",
                        ],
                    }
                )
            continue
        row.update(
            {
                "state": "reachable",
                "removable": False,
                "removal_refusal": "graph_impact_changes_authoritative_history",
            }
        )


def _public_inventory_row(row: Mapping[str, Any]) -> dict[str, Any]:
    """Strip immutable-reader implementation details from one inventory row."""

    fields = (
        "ref",
        "object_id",
        "transaction_digest",
        "state",
        "reason",
        "event_digests",
        "removable",
        "graph_impact",
        "removal_refusal",
        "removal_requirements",
    )
    return {field: copy.deepcopy(row[field]) for field in fields if field in row}


def _inventory_counts(rows: Iterable[Mapping[str, Any]]) -> dict[str, int]:
    """Return a complete, deterministic local transaction-state census."""

    materialized = tuple(rows)
    return {
        "total": len(materialized),
        "reachable": sum(row.get("state") == "reachable" for row in materialized),
        "orphaned": sum(row.get("state") == "orphaned" for row in materialized),
        "unreadable": sum(row.get("state") == "unreadable" for row in materialized),
        "conflicting": sum(row.get("state") == "conflicting" for row in materialized),
    }


def _remote_only_inventory_rows(
    rows: Iterable[Mapping[str, Any]], remote_refs: Iterable[TransactionRef]
) -> list[dict[str, Any]]:
    """Surface remote-only refs without relabelling them as local candidates."""

    local_refs = {row.get("ref") for row in rows if isinstance(row.get("ref"), str)}
    return [
        {
            "ref": transaction.ref,
            "object_id": transaction.object_id,
            "transaction_digest": transaction.digest,
            "state": "remote_only",
            "removable": False,
            "removal_refusal": "not_a_local_compare_and_delete_target",
        }
        for transaction in remote_refs
        if transaction.ref not in local_refs
    ]


def sidecar_transaction_inventory(
    root: Path | str, *, remote: str | None = None
) -> dict[str, Any]:
    """Return a deterministic, read-only census of every sidecar ref state.

    ``reachable`` rows contribute unique immutable event bytes; ``orphaned``
    rows are byte-for-byte redundant and are the only possible removal
    candidates. ``unreadable`` and ``conflicting`` rows are evidence of a
    damaged namespace, not permission to clean it. The ordinary ``gc`` route
    remains non-destructive; a separate, explicit removal preflight below is
    required even for an orphaned row.
    """

    if repository_plane(root) is None:
        return {
            "repository_state": "not-git",
            "storage_mode": "legacy",
            "transactions": [],
            "counts": {
                "total": 0,
                "reachable": 0,
                "orphaned": 0,
                "unreadable": 0,
                "conflicting": 0,
            },
            "remote_only_transactions": [],
        }
    rows = _inventory_ref_rows(root)
    _inventory_transaction_records(root, rows)
    try:
        status = sidecar_status(root)
    except SidecarError as exc:
        storage_mode = "unreadable"
        storage_reason: str | None = str(exc)
    else:
        storage_mode = status.mode
        storage_reason = None
    try:
        marker = _read_cutover_marker(root)
    except SidecarError as exc:
        marker_ref = None
        if storage_reason is None:
            storage_mode = "unreadable"
            storage_reason = str(exc)
    else:
        marker_ref = (
            marker.value.get("transaction_ref")
            if marker is not None
            and isinstance(marker.value.get("transaction_ref"), str)
            else None
        )
    _classify_inventory_rows(rows, marker_ref=marker_ref)
    row_states = {str(row["state"]) for row in rows}
    if "conflicting" in row_states:
        storage_mode = "conflicting"
        storage_reason = "SIDECAR_EVENT_BYTE_COLLISION"
    elif "unreadable" in row_states:
        storage_mode = "unreadable"
        storage_reason = "SIDECAR_TRANSACTION_UNREADABLE"
    inventory: dict[str, Any] = {
        "repository_state": "git",
        "storage_mode": storage_mode,
        "transactions": [_public_inventory_row(row) for row in rows],
        "counts": _inventory_counts(rows),
        "remote_only_transactions": [],
    }
    if remote is not None:
        remote_name = _require_remote(remote)
        inventory["remote_only_transactions"] = _remote_only_inventory_rows(
            rows,
            _remote_transaction_refs(root, remote_name),
        )
        inventory["remote"] = remote_name
    if storage_reason is not None:
        inventory["storage_reason"] = storage_reason
    return inventory


def impl_save_anchor_inventory(root: Path | str) -> list[dict[str, str]]:
    """List immutable ``impl-save`` recovery anchors so they are auditable.

    The anchors are worktree-salvage provenance that ``lint`` and
    ``project-cases`` deliberately never read; this read-only census makes them
    visible to the operator instead of dormant until the next ``/start-impl``
    preflight trips over them.  Nothing here mutates or classifies a tag.
    """

    _require_repository_plane(root)
    output = _git(
        root,
        "for-each-ref",
        "--format=%(refname)%00%(objectname)",
        "refs/tags/impl-save/",
    )
    anchors: list[dict[str, str]] = []
    for line in output.decode("utf-8", errors="replace").splitlines():
        if "\x00" not in line:
            continue
        refname, objectname = line.split("\x00", 1)
        anchors.append({"ref": refname, "object_id": objectname})
    return anchors


def preflight_orphaned_transaction_removal(
    root: Path | str,
    *,
    ref: str,
    object_id: str,
    confirmation: str,
    remote: str,
) -> dict[str, str]:
    """Validate a possible redundant-ref removal without mutating a ref.

    This is intentionally narrower than a generic ref prune. The operator
    states the precise immutable ``ref@object`` twice (target and confirmation),
    the inventory proves that removing it leaves the byte projection unchanged,
    and the declared remote must still retain the same object. This function is
    deliberately a preflight only: inventory and normal ``gc`` never delete
    authoritative refs. A separately authorized maintenance operation must
    repeat this exact validation immediately before any compare-and-delete.
    """

    target = _parse_ref(ref, object_id)
    if confirmation != f"{target.ref}@{target.object_id}":
        raise SidecarError("SIDECAR_GC_REMOVAL_CONFIRMATION_REQUIRED")
    remote = _require_remote(remote)
    require_sidecar_write_owner(root)
    inventory = sidecar_transaction_inventory(root)
    if inventory["storage_mode"] in {
        "cutover-pending",
        "cutover-broken",
        "unreadable",
        "conflicting",
    }:
        raise SidecarError("SIDECAR_GC_REMOVAL_STORAGE_UNAVAILABLE")
    row = next(
        (item for item in inventory["transactions"] if item["ref"] == target.ref),
        None,
    )
    if row is None:
        raise SidecarError("SIDECAR_GC_REMOVAL_TARGET_MISSING")
    if row.get("object_id") != target.object_id:
        raise SidecarError("SIDECAR_GC_REMOVAL_OBJECT_MISMATCH")
    if row.get("state") != "orphaned" or row.get("removable") is not True:
        raise SidecarError("SIDECAR_GC_REMOVAL_GRAPH_IMPACT")
    remote_ref = next(
        (
            item
            for item in _remote_transaction_refs(root, remote)
            if item.ref == target.ref
        ),
        None,
    )
    if remote_ref is None or remote_ref.object_id != target.object_id:
        raise SidecarError("SIDECAR_GC_REMOVAL_REMOTE_PROOF_REQUIRED")
    return {
        "ref": target.ref,
        "object_id": target.object_id,
        "graph_impact": "unchanged",
        "remote_state": "exact_object_present",
        "mutation": "not_performed",
    }


def remove_orphaned_transaction(
    root: Path | str,
    *,
    ref: str,
    object_id: str,
    confirmation: str,
    remote: str,
) -> dict[str, str]:
    """Execute one operator-confirmed compare-and-delete of an orphaned ref.

    This is the separately authorized maintenance operation the removal
    preflight names: it repeats that exact validation immediately before the
    mutation, then deletes through Git's native compare-and-delete
    (``update-ref -d <ref> <expected object>``), so a ref that moved or
    vanished between validation and deletion is refused by Git rather than
    removed.  The preflight has already proven the byte projection is
    unchanged without this ref and that the declared remote still retains the
    exact object, so the deleted object stays recoverable from that remote.
    Nothing here widens the target: one exact ref, one exact object, stated
    twice, never a namespace or wildcard.
    """

    proof = preflight_orphaned_transaction_removal(
        root,
        ref=ref,
        object_id=object_id,
        confirmation=confirmation,
        remote=remote,
    )
    deleted = _git_result(root, "update-ref", "-d", ref, object_id)
    if deleted.returncode != 0:
        raise SidecarError("SIDECAR_GC_REMOVAL_RACE_LOST")
    return {**proof, "mutation": "performed"}


def load_event_records(root: Path | str) -> tuple[EventRecord, ...]:
    """Load and validate the authoritative storage plane, fail-closed on cutover.

    The sidecar wins as soon as at least one transaction ref exists.  An
    explicit migration must import the complete legacy ledger in one transaction
    before its caller writes the marker, so silently unioning a partial legacy
    directory here would be a history rewrite disguised as recovery.
    """

    status = sidecar_status(root)
    if status.mode == "sidecar":
        marker = _read_cutover_marker(root)
        if marker is None:
            return _copy_records(_sidecar_records(root, status.transaction_refs))
        legacy_files = _legacy_files(root)
        cached = _validated_cutover_cache(
            root,
            marker,
            status.transaction_refs,
            legacy_files,
        )
        return _copy_records(
            _sidecar_records(
                root,
                status.transaction_refs,
                records_by_transaction=dict(cached.records_by_transaction),
            )
        )
    if status.mode == "cutover-pending":
        raise SidecarError("SIDECAR_CUTOVER_MARKER_REQUIRED")
    if status.mode == "cutover-broken":
        raise SidecarError("SIDECAR_CUTOVER_MISSING")
    return _copy_records(_legacy_records(root))


def load_events(root: Path | str) -> list[dict[str, Any]]:
    """Return schema-validated event mappings from sidecar or legacy storage."""

    return [copy.deepcopy(record.event) for record in load_event_records(root)]


def _existing_ref(root: Path | str, ref: str) -> str | None:
    completed = _git_result(root, "rev-parse", "--verify", "--quiet", ref)
    if completed.returncode == 1:
        return None
    if completed.returncode != 0:
        raise SidecarError("SIDECAR_GIT_FAILED:rev-parse")
    return _line(completed.stdout, error="SIDECAR_TRANSACTION_OBJECT_INVALID")


def _published_transaction(
    root: Path | str,
    ref: str,
    digest: str,
    records: tuple[EventRecord, ...],
    *,
    created: bool,
) -> PublishedTransaction:
    object_id = _existing_ref(root, ref)
    if object_id is None:
        raise SidecarError("SIDECAR_TRANSACTION_PUBLISH_FAILED")
    transaction = _parse_ref(ref, object_id)
    try:
        existing = _records_from_transaction(root, transaction)
    except SidecarError as exc:
        raise SidecarError("SIDECAR_TRANSACTION_COLLISION") from exc
    expected = {record.digest: record.raw_bytes for record in records}
    actual = {record.digest: record.raw_bytes for record in existing}
    if actual != expected or transaction.digest != digest:
        raise SidecarError("SIDECAR_TRANSACTION_COLLISION")
    return PublishedTransaction(
        ref=transaction,
        event_digests=tuple(record.digest for record in records),
        created=created,
    )


def _publish_records(
    root: Path | str,
    records: tuple[EventRecord, ...],
    *,
    allow_legacy: bool,
) -> PublishedTransaction:
    require_sidecar_write_owner(root)
    status = sidecar_status(root)
    existing_refs = status.transaction_refs
    if status.mode == "cutover-broken":
        raise SidecarError("SIDECAR_CUTOVER_MISSING")
    if status.mode == "cutover-pending" and not allow_legacy:
        raise SidecarError("SIDECAR_CUTOVER_MARKER_REQUIRED")
    if not existing_refs and not allow_legacy and _legacy_records(root):
        raise SidecarError("SIDECAR_LEGACY_MIGRATION_REQUIRED")
    metadata, digest = _transaction_metadata(records)
    ref = transaction_ref_name(digest)
    existing = _existing_ref(root, ref)
    if existing is not None:
        return _published_transaction(root, ref, digest, records, created=False)

    # Reject an overlapping, differently-batched event before writing a new
    # immutable transaction.  Replaying the *same* transaction is handled
    # above; a partially overlapping one would make retries ambiguous.
    existing_by_digest = {
        record.digest: record.raw_bytes for record in _sidecar_records(root)
    }
    for record in records:
        prior = existing_by_digest.get(record.digest)
        if prior is not None:
            if prior != record.raw_bytes:
                raise SidecarError("SIDECAR_EVENT_BYTE_COLLISION")
            raise SidecarError("SIDECAR_EVENT_ALREADY_PUBLISHED")

    commit = _write_transaction_commit(root, records, metadata)
    result = _git_result(
        root,
        "update-ref",
        ref,
        commit,
        _object_null_id(root),
    )
    if result.returncode == 0:
        return _published_transaction(root, ref, digest, records, created=True)
    # A competing publisher may have won the same content-addressed ref.  Its
    # tree must be exact; otherwise this is a ref collision, never a retry.
    return _published_transaction(root, ref, digest, records, created=False)


def publish_events(
    root: Path | str, events: Iterable[Mapping[str, Any] | bytes | bytearray]
) -> PublishedTransaction:
    """Publish one immutable sidecar transaction without changing HEAD/index.

    A root with an uncut legacy ledger must use :func:`migrate_legacy` first;
    allowing an ordinary append to create a sidecar beside only *some* legacy
    events would make the next reader lose history.  Fresh repositories and
    already-cut-over repositories may publish directly.
    """

    return _publish_records(
        _worktree_root(root), _coerce_records(events), allow_legacy=False
    )


def migrate_legacy(root: Path | str) -> PublishedTransaction:
    """Import every legacy event's original bytes into one sidecar transaction.

    This function intentionally leaves the source files alone.  The caller may
    inspect the returned immutable ref, run an independent graph lint, and only
    then write the separate cutover marker.  Calling it again with unchanged
    legacy bytes returns the same content-addressed transaction idempotently.
    """

    worktree_root = _worktree_root(root)
    if any((worktree_root / journal).exists() for journal in _LEGACY_RECOVERY_JOURNALS):
        # A legacy journal is the only deterministic description of an
        # interrupted multi-event batch.  Importing the visible subset would
        # make that recovery unreachable once the sidecar becomes authority.
        raise SidecarError("SIDECAR_LEGACY_RECOVERY_REQUIRED")
    records = _legacy_records(worktree_root)
    if not records:
        raise SidecarError("SIDECAR_LEGACY_UNAVAILABLE")
    return _publish_records(worktree_root, records, allow_legacy=True)


def _require_remote(remote: str) -> str:
    if (
        not isinstance(remote, str)
        or not remote
        or remote.startswith("-")
        or "\x00" in remote
    ):
        raise SidecarError("SIDECAR_REMOTE_INVALID")
    return remote


def _remote_transaction_refs(
    root: Path | str, remote: str
) -> tuple[TransactionRef, ...]:
    """Read the remote immutable namespace without accepting a branch view."""

    completed = _git_result(
        root,
        "ls-remote",
        "--refs",
        "--",
        remote,
        TRANSACTION_NAMESPACE + "*",
    )
    if completed.returncode != 0:
        raise SidecarError("SIDECAR_REMOTE_UNAVAILABLE")
    refs: dict[str, TransactionRef] = {}
    try:
        lines = completed.stdout.decode("ascii", errors="strict").splitlines()
    except UnicodeDecodeError as exc:
        raise SidecarError("SIDECAR_REMOTE_RESULT_INVALID") from exc
    for line in lines:
        try:
            object_id, ref = line.split("\t", 1)
        except ValueError as exc:
            raise SidecarError("SIDECAR_REMOTE_RESULT_INVALID") from exc
        transaction = _parse_ref(ref, object_id)
        if transaction.ref in refs:
            raise SidecarError("SIDECAR_REMOTE_RESULT_INVALID")
        refs[transaction.ref] = transaction
    return tuple(refs[ref] for ref in sorted(refs))


def _validated_transaction_refs(root: Path | str) -> tuple[TransactionRef, ...]:
    refs = transaction_refs(root)
    for transaction in refs:
        _records_from_transaction(root, transaction)
    return refs


def _require_no_transaction_collision(
    local: Iterable[TransactionRef], remote: Iterable[TransactionRef]
) -> None:
    remote_by_ref = {transaction.ref: transaction for transaction in remote}
    for transaction in local:
        existing = remote_by_ref.get(transaction.ref)
        if existing is not None and existing.object_id != transaction.object_id:
            raise SidecarError("SIDECAR_TRANSACTION_COLLISION")


def _remote_contains_local(
    local: Iterable[TransactionRef], remote: Iterable[TransactionRef]
) -> bool:
    remote_by_ref = {transaction.ref: transaction for transaction in remote}
    return all(
        (existing := remote_by_ref.get(transaction.ref)) is not None
        and existing.object_id == transaction.object_id
        for transaction in local
    )


def push_namespace(root: Path | str, remote: str) -> tuple[TransactionRef, ...]:
    """Create-only publish of every validated local transaction to ``remote``.

    A same-name/same-object remote ref is an idempotent retry.  A same-name
    ref naming another object is refused before any push, and a race is checked
    again against the remote result.  No force refspec appears on this route.
    """

    root = _worktree_root(root)
    require_sidecar_write_owner(root)
    remote = _require_remote(remote)
    local = _validated_transaction_refs(root)
    remote_before = _remote_transaction_refs(root, remote)
    _require_no_transaction_collision(local, remote_before)
    missing = [
        transaction
        for transaction in local
        if transaction.ref not in {item.ref for item in remote_before}
    ]
    if missing:
        result = _git_result(
            root,
            "push",
            "--porcelain",
            "--atomic",
            "--no-verify",
            "--",
            remote,
            *[f"{transaction.ref}:{transaction.ref}" for transaction in missing],
        )
        remote_after = _remote_transaction_refs(root, remote)
        _require_no_transaction_collision(local, remote_after)
        if result.returncode != 0 and not _remote_contains_local(local, remote_after):
            raise SidecarError("SIDECAR_REMOTE_PUBLISH_FAILED")
    else:
        remote_after = remote_before
    if not _remote_contains_local(local, remote_after):
        raise SidecarError("SIDECAR_REMOTE_PUBLISH_FAILED")
    return local


def fetch_namespace(root: Path | str, remote: str) -> tuple[TransactionRef, ...]:
    """Create-only import of sidecar refs; ordinary fetches remain irrelevant."""

    root = _worktree_root(root)
    require_sidecar_write_owner(root)
    remote = _require_remote(remote)
    remote_refs = _remote_transaction_refs(root, remote)
    local_before = transaction_refs(root)
    _require_no_transaction_collision(local_before, remote_refs)
    _validated_transaction_refs(root)
    if remote_refs:
        # Immutable transaction refs must never be force-updated.  The same
        # collision rule as push protects an existing name before Git sees the
        # refspec, and the post-fetch comparison covers a concurrent update.
        refspec = TRANSACTION_NAMESPACE + "*:" + TRANSACTION_NAMESPACE + "*"
        result = _git_result(root, "fetch", "--no-tags", "--", remote, refspec)
        local_after = transaction_refs(root)
        _require_no_transaction_collision(local_after, remote_refs)
        _validated_transaction_refs(root)
        if result.returncode != 0 and not _remote_contains_local(
            remote_refs, local_after
        ):
            raise SidecarError("SIDECAR_REMOTE_FETCH_FAILED")
    else:
        local_after = local_before
    if not _remote_contains_local(remote_refs, local_after):
        raise SidecarError("SIDECAR_REMOTE_FETCH_FAILED")
    return local_after


__all__ = [
    "CUTOVER_MARKER",
    "CUTOVER_MARKER_SCHEMA",
    "CUTOVER_MARKER_SEAL_SCHEMA",
    "EventRecord",
    "LEGACY_EVENTS_DIRECTORY",
    "PublishedTransaction",
    "RepositoryPlane",
    "SIDECAR_WRITE_HANDOFF_SCHEMA",
    "STORAGE_SCHEMA",
    "SidecarWriteHandoff",
    "SidecarError",
    "SidecarStatus",
    "TRANSACTION_NAMESPACE",
    "TransactionRef",
    "cutover_marker_value",
    "event_bytes",
    "fetch_namespace",
    "git_common_dir",
    "grant_sidecar_write_handoff",
    "push_namespace",
    "reclaim_sidecar_write_handoff",
    "preflight_orphaned_transaction_removal",
    "repository_plane",
    "require_sidecar_write_owner",
    "load_event_records",
    "load_events",
    "legacy_cutover_marker_value",
    "migrate_legacy",
    "publish_events",
    "sidecar_status",
    "sidecar_transaction_inventory",
    "transaction_ref_name",
    "transaction_refs",
    "write_cutover_marker",
]
