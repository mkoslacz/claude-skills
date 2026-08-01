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

import hashlib
import json
import os
import re
import subprocess
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .schema import LedgerError, canonical_json


STORAGE_SCHEMA = "review-lineage/v4-sidecar-transaction"
"""Schema of the non-semantic transaction descriptor in each Git tree."""

TRANSACTION_NAMESPACE = "refs/review-lineage/v4/transactions/"
"""Namespace whose immutable refs are the authoritative sidecar ledger."""

CUTOVER_MARKER = Path(".review-lineage") / "v4" / "cutover.json"
"""Working-tree marker written only by the explicit migration/cutover flow."""

CUTOVER_MARKER_SCHEMA = "review-lineage/v4-sidecar-cutover"
"""Schema of the tracked receipt that proves a legacy import is complete."""

LEGACY_EVENTS_DIRECTORY = Path(".review-lineage") / "v4" / "events"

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
class EventRecord:
    """A parsed event paired with its original, immutable JSON bytes."""

    event: dict[str, Any]
    raw_bytes: bytes

    @property
    def digest(self) -> str:
        return self.event["event_digest"]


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


def git_common_dir(root: Path | str) -> Path:
    """Return Git's shared metadata directory for a checkout or worktree.

    A linked worktree has its own administrative directory but shares refs and
    object storage with its primary checkout.  Sidecar publication must use
    that common repository, which ``rev-parse --git-common-dir`` supplies.
    The function is deliberately informational: storage writes still happen
    through Git plumbing rather than direct filesystem writes here.
    """

    raw = _line(
        _git(root, "rev-parse", "--git-common-dir"),
        error="SIDECAR_GIT_COMMON_DIR_UNAVAILABLE",
    )
    path = Path(raw)
    if not path.is_absolute():
        path = Path(root) / path
    try:
        return path.resolve(strict=True)
    except OSError as exc:
        raise SidecarError("SIDECAR_GIT_COMMON_DIR_UNAVAILABLE") from exc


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

    git_common_dir(root)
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


def _read_tree_file(root: Path | str, commit: str, path: str) -> bytes:
    return _git(root, "show", f"{commit}:{path}")


def _tree_paths(root: Path | str, commit: str) -> dict[str, tuple[str, str, str]]:
    output = _git(root, "ls-tree", "-r", "-z", commit)
    entries: dict[str, tuple[str, str, str]] = {}
    for raw_entry in output.split(b"\0"):
        if not raw_entry:
            continue
        try:
            header, raw_path = raw_entry.split(b"\t", 1)
            mode, object_type, object_id = header.decode("ascii").split(" ", 2)
            path = raw_path.decode("ascii")
        except (UnicodeDecodeError, ValueError) as exc:
            raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID") from exc
        if path in entries:
            raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID")
        entries[path] = (mode, object_type, object_id)
    return entries


def _commit_from_ref(root: Path | str, transaction: TransactionRef) -> str:
    object_type = _line(
        _git(root, "cat-file", "-t", transaction.object_id),
        error="SIDECAR_TRANSACTION_OBJECT_INVALID",
    )
    if object_type != "commit":
        raise SidecarError("SIDECAR_TRANSACTION_OBJECT_INVALID")
    return transaction.object_id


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


def _records_from_transaction(
    root: Path | str, transaction: TransactionRef
) -> tuple[EventRecord, ...]:
    commit = _commit_from_ref(root, transaction)
    metadata_bytes = _read_tree_file(root, commit, "transaction.json")
    try:
        metadata = json.loads(metadata_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SidecarError("SIDECAR_TRANSACTION_METADATA_INVALID") from exc
    entries = _metadata_entries(metadata, transaction=transaction)
    tree_paths = _tree_paths(root, commit)
    expected_paths = {"transaction.json", *(entry["path"] for entry in entries)}
    if set(tree_paths) != expected_paths:
        raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID")
    if tree_paths["transaction.json"][:2] != ("100644", "blob"):
        raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID")

    records: list[EventRecord] = []
    for entry in entries:
        if tree_paths[entry["path"]][:2] != ("100644", "blob"):
            raise SidecarError("SIDECAR_TRANSACTION_TREE_INVALID")
        raw_bytes = _read_tree_file(root, commit, entry["path"])
        if _byte_digest(raw_bytes) != entry["byte_digest"]:
            raise SidecarError("SIDECAR_EVENT_BYTE_DIGEST_MISMATCH")
        record = _record_from_bytes(raw_bytes)
        if record.digest != entry["event_digest"]:
            raise SidecarError("SIDECAR_EVENT_DIGEST_MISMATCH")
        records.append(record)
    return tuple(records)


def _sidecar_records(root: Path | str) -> tuple[EventRecord, ...]:
    records: dict[str, EventRecord] = {}
    for transaction in transaction_refs(root):
        for record in _records_from_transaction(root, transaction):
            existing = records.get(record.digest)
            if existing is None:
                records[record.digest] = record
            elif existing.raw_bytes != record.raw_bytes:
                raise SidecarError("SIDECAR_EVENT_BYTE_COLLISION")
    return tuple(records[digest] for digest in sorted(records))


def _legacy_records(root: Path | str) -> tuple[EventRecord, ...]:
    directory = Path(root) / LEGACY_EVENTS_DIRECTORY
    if not directory.exists():
        return ()
    try:
        paths = sorted(path for path in directory.glob("*.json") if path.is_file())
    except OSError as exc:
        raise SidecarError("SIDECAR_LEGACY_UNREADABLE") from exc
    records: dict[str, EventRecord] = {}
    for path in paths:
        try:
            raw_bytes = path.read_bytes()
        except OSError as exc:
            raise SidecarError("SIDECAR_LEGACY_UNREADABLE") from exc
        record = _record_from_bytes(raw_bytes)
        if not _legacy_filename_matches(path, record.digest):
            raise SidecarError("SIDECAR_LEGACY_FILENAME_DIGEST_MISMATCH")
        existing = records.get(record.digest)
        if existing is None:
            records[record.digest] = record
        elif existing.raw_bytes != record.raw_bytes:
            raise SidecarError("SIDECAR_EVENT_BYTE_COLLISION")
    return tuple(records[digest] for digest in sorted(records))


def _read_cutover_marker(root: Path | str) -> dict[str, Any] | None:
    """Read the tracked migration receipt without accepting a lookalike file."""

    path = Path(root) / CUTOVER_MARKER
    if not path.exists():
        return None
    if not path.is_file():
        raise SidecarError("SIDECAR_CUTOVER_MARKER_UNREADABLE")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SidecarError("SIDECAR_CUTOVER_MARKER_UNREADABLE") from exc
    if not isinstance(value, dict):
        raise SidecarError("SIDECAR_CUTOVER_MARKER_INVALID")
    return value


def _validate_cutover_marker(
    marker: dict[str, Any],
    *,
    transactions: tuple[TransactionRef, ...],
    legacy_records: tuple[EventRecord, ...],
    root: Path | str,
) -> None:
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
    if set(marker) != required:
        raise SidecarError("SIDECAR_CUTOVER_MARKER_INVALID")
    if marker.get("schema") != CUTOVER_MARKER_SCHEMA:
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
    imported_records = _records_from_transaction(root, transaction)
    if tuple(record.digest for record in imported_records) != tuple(event_digests):
        raise SidecarError("SIDECAR_CUTOVER_EVENT_SET_MISMATCH")
    if not legacy_records:
        raise SidecarError("SIDECAR_CUTOVER_LEGACY_MISSING")
    legacy_by_digest = {record.digest: record.raw_bytes for record in legacy_records}
    imported_by_digest = {
        record.digest: record.raw_bytes for record in imported_records
    }
    if legacy_by_digest != imported_by_digest:
        raise SidecarError("SIDECAR_CUTOVER_LEGACY_MISMATCH")


def sidecar_status(root: Path | str) -> SidecarStatus:
    """Describe whether a root is sidecar, legacy, empty, or cutover-broken."""

    refs = transaction_refs(root)
    legacy_records = _legacy_records(root)
    legacy_count = len(legacy_records)
    marker = _read_cutover_marker(root)
    marker_present = marker is not None
    if marker is not None:
        if not refs:
            mode = "cutover-broken"
        else:
            _validate_cutover_marker(
                marker,
                transactions=refs,
                legacy_records=legacy_records,
                root=root,
            )
            mode = "sidecar"
    elif refs and legacy_count:
        # The migration transaction is published first so a marker can never
        # point at invented history.  Until the tracked receipt lands, readers
        # must stop instead of selecting one of two stores.
        mode = "cutover-pending"
    elif refs:
        # A graph born directly in the sidecar has no legacy set to receipt.
        mode = "sidecar"
    elif marker_present:
        mode = "cutover-broken"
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


def load_event_records(root: Path | str) -> tuple[EventRecord, ...]:
    """Load and validate the authoritative storage plane, fail-closed on cutover.

    The sidecar wins as soon as at least one transaction ref exists.  An
    explicit migration must import the complete legacy ledger in one transaction
    before its caller writes the marker, so silently unioning a partial legacy
    directory here would be a history rewrite disguised as recovery.
    """

    status = sidecar_status(root)
    if status.mode == "sidecar":
        return _sidecar_records(root)
    if status.mode == "cutover-pending":
        raise SidecarError("SIDECAR_CUTOVER_MARKER_REQUIRED")
    if status.mode == "cutover-broken":
        raise SidecarError("SIDECAR_CUTOVER_MISSING")
    return _legacy_records(root)


def load_events(root: Path | str) -> list[dict[str, Any]]:
    """Return schema-validated event mappings from sidecar or legacy storage."""

    return [record.event for record in load_event_records(root)]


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
    existing_refs = transaction_refs(root)
    marker_present = (Path(root) / CUTOVER_MARKER).is_file()
    if marker_present and not existing_refs:
        raise SidecarError("SIDECAR_CUTOVER_MISSING")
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

    return _publish_records(root, _coerce_records(events), allow_legacy=False)


def migrate_legacy(root: Path | str) -> PublishedTransaction:
    """Import every legacy event's original bytes into one sidecar transaction.

    This function intentionally leaves the source files alone.  The caller may
    inspect the returned immutable ref, run an independent graph lint, and only
    then write the separate cutover marker.  Calling it again with unchanged
    legacy bytes returns the same content-addressed transaction idempotently.
    """

    if any((Path(root) / journal).exists() for journal in _LEGACY_RECOVERY_JOURNALS):
        # A legacy journal is the only deterministic description of an
        # interrupted multi-event batch.  Importing the visible subset would
        # make that recovery unreachable once the sidecar becomes authority.
        raise SidecarError("SIDECAR_LEGACY_RECOVERY_REQUIRED")
    records = _legacy_records(root)
    if not records:
        raise SidecarError("SIDECAR_LEGACY_UNAVAILABLE")
    return _publish_records(root, records, allow_legacy=True)


def fetch_namespace(root: Path | str, remote: str) -> tuple[TransactionRef, ...]:
    """Explicitly fetch sidecar refs; ordinary clone/fetch does not carry them."""

    if not isinstance(remote, str) or not remote or remote.startswith("-"):
        raise SidecarError("SIDECAR_REMOTE_INVALID")
    refspec = "+" + TRANSACTION_NAMESPACE + "*:" + TRANSACTION_NAMESPACE + "*"
    _git(root, "fetch", "--no-tags", "--", remote, refspec)
    return transaction_refs(root)


__all__ = [
    "CUTOVER_MARKER",
    "CUTOVER_MARKER_SCHEMA",
    "EventRecord",
    "LEGACY_EVENTS_DIRECTORY",
    "PublishedTransaction",
    "STORAGE_SCHEMA",
    "SidecarError",
    "SidecarStatus",
    "TRANSACTION_NAMESPACE",
    "TransactionRef",
    "event_bytes",
    "fetch_namespace",
    "git_common_dir",
    "load_event_records",
    "load_events",
    "migrate_legacy",
    "publish_events",
    "sidecar_status",
    "transaction_ref_name",
    "transaction_refs",
]
