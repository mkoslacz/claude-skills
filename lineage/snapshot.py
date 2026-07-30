"""Canonical, host-agnostic repository snapshot manifests for V4.

The graph must be able to name a dirty worktree without falling back to a
branch name or an absolute path.  This module deliberately snapshots bytes,
the executable bit, symlink targets and the complete in-scope path set.  It
does not interpret ``.gitignore``: an ignored source file is still part of the
actual worktree unless the caller explicitly excludes it in the manifest, or
the repository has recorded it as an exclusion (:func:`recorded_exclusions`).
"""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Iterable, Mapping
from pathlib import Path, PurePosixPath
from typing import Any

from .profile_instrumentation import increment, stage


SNAPSHOT_SCHEMA = "review-lineage/v4-snapshot"
SNAPSHOT_REUSE_SCHEMA = "review-lineage/v4-snapshot-reuse"
# Mandatory for every fresh snapshot: the graph's own append-only ledger, VCS
# metadata, generated Python bytecode, and host-local Finder metadata must
# never be admitted as reviewable source. `_normalise_exclusions` unions
# caller-supplied paths with this tuple; it never lets a caller replace or drop
# any entry in it.
DEFAULT_EXCLUSIONS = (
    ".git",
    ".review-lineage",
    "__pycache__",
    ".pytest_cache",
    ".claude/worktrees",
    ".DS_Store",
)
# Where a project records the exclusions that are *its* convention rather than
# every project's.  It sits inside `.review-lineage` — a `DEFAULT_EXCLUSIONS`
# member — so recording a convention can never move the head it governs.
RECORDED_EXCLUSIONS_PATH = ".review-lineage/snapshot-exclusions.json"
RECORDED_EXCLUSIONS_SCHEMA = "review-lineage/v4-snapshot-exclusions"


class SnapshotError(ValueError):
    """A snapshot manifest is malformed or no longer describes its tree."""


def _canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def _tree_digest(value: bytes) -> str:
    return "tree:sha256:" + hashlib.sha256(value).hexdigest()


def file_digest(path: Path | str) -> str:
    """Return the immutable raw-byte digest of a finalized artifact file."""

    try:
        with stage("snapshot.hash"):
            contents = Path(path).read_bytes()
            increment("snapshot.file_bytes", len(contents))
            return _sha256_bytes(contents)
    except OSError as exc:
        raise SnapshotError(f"ARTIFACT_UNREADABLE:{Path(path).name}") from exc


def _normalise_component(component: str) -> str:
    if not isinstance(component, str) or not component or component in {".", ".."}:
        raise SnapshotError("INVALID_COMPONENT")
    candidate = PurePosixPath(component)
    if candidate.is_absolute() or any(
        part in {"", ".", ".."} for part in candidate.parts
    ):
        raise SnapshotError("INVALID_COMPONENT")
    return candidate.as_posix()


def _normalise_exclusions(
    exclusions: Iterable[str] | None,
    *,
    defaults: Iterable[str] | None = None,
) -> list[str]:
    """Validate caller exclusions and union them with `DEFAULT_EXCLUSIONS`.

    Caller-supplied paths always extend the immutable defaults; they can
    never replace or narrow them, regardless of what is passed or omitted.
    There is deliberately no route for a caller to get `.review-lineage`
    itself admitted into a snapshot — it is this graph's own event log, and
    letting a review capture it was exactly the footgun this function exists
    to close. A caller who wants that has no override here and should not
    get one.

    ``defaults`` is an internal verification seam. Fresh snapshots use
    :data:`DEFAULT_EXCLUSIONS`; an existing manifest is rebuilt with exactly
    the exclusion list it recorded, so a default introduced later cannot
    rewrite that manifest's historical meaning.
    """

    default_values = DEFAULT_EXCLUSIONS if defaults is None else tuple(defaults)
    caller_values = () if exclusions is None else tuple(exclusions)
    normalised: list[str] = []
    for raw in (*default_values, *caller_values):
        if not isinstance(raw, str) or not raw:
            raise SnapshotError("INVALID_SNAPSHOT_EXCLUSION")
        candidate = PurePosixPath(raw.removesuffix("/"))
        if candidate.is_absolute() or any(
            part in {"", ".", ".."} for part in candidate.parts
        ):
            raise SnapshotError("INVALID_SNAPSHOT_EXCLUSION")
        normalised.append(candidate.as_posix())
    return sorted(set(normalised))


def recorded_exclusions(root: Path | str) -> tuple[str, ...]:
    """Return the exclusion set this repository recorded, or an empty tuple.

    Which paths a project treats as generated output or machine-local state is
    a property of that project, not of this module, and not of whichever skill
    happens to take the snapshot.  Measured on this toolkit's own ledger before
    this function existed: one run snapshotted with the defaults only and four
    with the defaults plus two `docs/` directories, so two recorded heads of one
    unchanged tree disagreed and nothing on the graph said why.  Recording the
    set once ends the per-run choice.

    The file is deliberately *not* a graph event.  Authority stays with each
    manifest, which records the effective set it was built with; this file only
    decides what a **new** snapshot starts from, so editing it can never reach
    backwards into a ref set already recorded.

    Every entry must carry its own ``reason``.  The exclusion and the argument
    for it belong in the same place — a reason that lives only in the guide that
    added the entry is gone by the time the next reader asks why a path is
    outside the audited tree.
    """

    path = Path(root).joinpath(*RECORDED_EXCLUSIONS_PATH.split("/"))
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ()
    except OSError as exc:
        raise SnapshotError("RECORDED_EXCLUSIONS_UNREADABLE") from exc
    try:
        document = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SnapshotError("INVALID_RECORDED_EXCLUSIONS") from exc
    if (
        not isinstance(document, dict)
        or document.get("schema") != RECORDED_EXCLUSIONS_SCHEMA
    ):
        raise SnapshotError("INVALID_RECORDED_EXCLUSIONS")
    entries = document.get("exclusions")
    if not isinstance(entries, list):
        raise SnapshotError("INVALID_RECORDED_EXCLUSIONS")
    collected: list[str] = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise SnapshotError("INVALID_RECORDED_EXCLUSION")
        value = entry.get("path")
        if not isinstance(value, str) or not value:
            raise SnapshotError("INVALID_RECORDED_EXCLUSION")
        reason = entry.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            raise SnapshotError("RECORDED_EXCLUSION_WITHOUT_REASON")
        collected.append(value)
    return tuple(collected)


def canonical_exclusions(root: Path | str) -> list[str]:
    """The set a snapshot of this repository uses when the call adds nothing.

    `DEFAULT_EXCLUSIONS` is what every project excludes; this is what *this*
    project excludes.  Anywhere the word "canonical" means "not hand-picked at
    call time", it means this function and not the bare tuple — a recorded
    convention is exactly as canonical as a default, and strictly more so than
    an `--exclude` typed into one invocation.
    """

    return _normalise_exclusions(recorded_exclusions(root))


def _is_excluded(relative: PurePosixPath, exclusions: set[str]) -> bool:
    """Match a bare directory name at any depth; a path only where it sits.

    The distinction is what the two kinds of entry mean. `docs/audits` names one
    location and must not silently exclude some other `audits/` deeper in the
    tree, so it matches by prefix. `__pycache__` names a *kind* of directory the
    toolchain scatters through every package, and prefix matching made that
    default inert everywhere it actually occurs: `lineage/__pycache__` and
    `tests/__pycache__` were admitted as reviewable source, so a recorded head
    changed whenever anyone ran the tests under a different interpreter or
    runner. A head that moves without the source moving is not a head.
    """

    parts = relative.parts
    for excluded in exclusions:
        candidate = PurePosixPath(excluded)
        if relative == candidate or candidate in relative.parents:
            return True
        # A single-segment entry is a name, not a location.
        if len(candidate.parts) == 1 and candidate.parts[0] in parts:
            return True
    return False


def _entry(root: Path, relative: PurePosixPath) -> dict[str, str]:
    candidate = root.joinpath(*relative.parts)
    try:
        stat = candidate.lstat()
    except OSError as exc:
        raise SnapshotError(f"SNAPSHOT_UNREADABLE:{relative.as_posix()}") from exc
    mode = stat.st_mode
    if os.path.islink(candidate):
        try:
            target = os.readlink(candidate)
        except OSError as exc:
            raise SnapshotError(f"SNAPSHOT_UNREADABLE:{relative.as_posix()}") from exc
        return {
            "path": relative.as_posix(),
            "type": "symlink",
            "target": target,
            "mode": "symlink",
        }
    if not os.path.isfile(candidate):
        raise SnapshotError(f"SNAPSHOT_UNSUPPORTED_TYPE:{relative.as_posix()}")
    return {
        "path": relative.as_posix(),
        "type": "file",
        "digest": file_digest(candidate),
        "mode": "executable" if mode & 0o111 else "regular",
    }


def _entries(root: Path, exclusions: list[str]) -> list[dict[str, str]]:
    """Walk an eligible tree under one observable snapshot seam."""

    with stage("snapshot.walk"):
        return _walk_entries(root, exclusions)


def _walk_entries(root: Path, exclusions: list[str]) -> list[dict[str, str]]:
    excluded = set(exclusions)
    collected: list[dict[str, str]] = []
    for current, directories, files in os.walk(root, topdown=True, followlinks=False):
        current_path = Path(current)
        relative_current = (
            PurePosixPath(current_path.relative_to(root).as_posix())
            if current_path != root
            else None
        )
        directories[:] = sorted(
            directory
            for directory in directories
            if not _is_excluded(
                PurePosixPath(directory)
                if relative_current is None
                else relative_current / directory,
                excluded,
            )
        )
        for name in sorted(files):
            relative = (
                PurePosixPath(name)
                if relative_current is None
                else relative_current / name
            )
            if not _is_excluded(relative, excluded):
                collected.append(_entry(root, relative))
        # os.walk lists symlinked directories in ``directories``.  They are
        # entries in the snapshot, not recursion targets.
        symlink_directories = [
            directory
            for directory in directories
            if os.path.islink(current_path / directory)
        ]
        for name in symlink_directories:
            directories.remove(name)
            relative = (
                PurePosixPath(name)
                if relative_current is None
                else relative_current / name
            )
            collected.append(_entry(root, relative))
    return sorted(collected, key=lambda item: item["path"])


def _core(
    repository: dict[str, str],
    component: str,
    exclusions: list[str],
    entries: list[dict[str, str]],
) -> dict[str, Any]:
    return {
        "schema": SNAPSHOT_SCHEMA,
        "repository": repository,
        "component": component,
        "exclusions": exclusions,
        "entries": entries,
    }


def _normalise_snapshot_purpose(purpose: str) -> str:
    """Validate the explicit operation a reusable manifest belongs to.

    A tree identity alone is deliberately not a quality-gate identity.  The
    caller must say which operation wants to reuse the manifest, so a manifest
    made for a routine read cannot be silently substituted for a boundary that
    requires a new authoritative identity.
    """

    if not isinstance(purpose, str) or not purpose or purpose != purpose.strip():
        raise SnapshotError("INVALID_SNAPSHOT_REUSE_PURPOSE")
    return purpose


def _manifest_reuse_identity(manifest: Mapping[str, Any]) -> tuple[str, list[str]]:
    """Return the digest and canonical exclusions a reusable manifest proves.

    This is stricter than :func:`verify_snapshot` on purpose. Verification must
    keep accepting an old manifest under the exclusions it recorded; reuse is a
    fresh optimisation and therefore refuses a candidate whose exclusion list
    is not already the complete, normalised identity it claims to represent.
    """

    if not isinstance(manifest, Mapping) or manifest.get("schema") != SNAPSHOT_SCHEMA:
        raise SnapshotError("INVALID_SNAPSHOT_MANIFEST")
    repository = manifest.get("repository")
    if not isinstance(repository, Mapping):
        raise SnapshotError("INVALID_SNAPSHOT_MANIFEST")
    repo_id = repository.get("repo_id")
    repo_key = repository.get("repo_key")
    if not isinstance(repo_id, str) or not repo_id:
        raise SnapshotError("INVALID_SNAPSHOT_MANIFEST")
    if not isinstance(repo_key, str) or not repo_key:
        raise SnapshotError("INVALID_SNAPSHOT_MANIFEST")
    component = manifest.get("component")
    if not isinstance(component, str) or component != _normalise_component(component):
        raise SnapshotError("INVALID_SNAPSHOT_MANIFEST")
    exclusions = manifest.get("exclusions")
    if not isinstance(exclusions, list):
        raise SnapshotError("INVALID_SNAPSHOT_MANIFEST")
    normalised_exclusions = _normalise_exclusions(exclusions, defaults=())
    if exclusions != normalised_exclusions:
        raise SnapshotError("SNAPSHOT_REUSE_EXCLUSIONS_NOT_NORMALIZED")
    entries = manifest.get("entries")
    if not isinstance(entries, list) or not all(
        isinstance(entry, Mapping) for entry in entries
    ):
        raise SnapshotError("INVALID_SNAPSHOT_MANIFEST")
    normalized_entries = [dict(entry) for entry in entries]
    core = _core(
        {"repo_id": repo_id, "repo_key": repo_key},
        component,
        normalised_exclusions,
        normalized_entries,
    )
    core_bytes = _canonical_json(core)
    snapshot_digest = _sha256_bytes(core_bytes)
    if manifest.get("snapshot_digest") != snapshot_digest:
        raise SnapshotError("SNAPSHOT_MANIFEST_DIGEST_MISMATCH")
    expected_ref_set = [
        {
            "repo_id": repo_id,
            "component": component,
            "head": snapshot_digest,
            "tree": _tree_digest(core_bytes),
            "content_digest": snapshot_digest,
        }
    ]
    if manifest.get("ref_set") != expected_ref_set:
        raise SnapshotError("SNAPSHOT_REF_SET_MISMATCH")
    if manifest.get("ref_set_digest") != _sha256_bytes(
        _canonical_json(expected_ref_set)
    ):
        raise SnapshotError("SNAPSHOT_REF_SET_DIGEST_MISMATCH")
    return snapshot_digest, normalised_exclusions


def snapshot_reuse_record(
    manifest: Mapping[str, Any], *, purpose: str
) -> dict[str, Any]:
    """Build the complete identity required to reuse one snapshot manifest.

    The explicit exclusion list is present even though the snapshot digest also
    covers it.  That makes a policy mismatch inspectable at the cache boundary
    instead of relying on a reader to reverse-engineer a digest.  The record is
    data only; it grants no graph or artifact authority.
    """

    normalised_purpose = _normalise_snapshot_purpose(purpose)
    snapshot_digest, exclusions = _manifest_reuse_identity(manifest)
    record_without_key = {
        "schema": SNAPSHOT_REUSE_SCHEMA,
        "purpose": normalised_purpose,
        "snapshot_digest": snapshot_digest,
        "exclusions": exclusions,
        "exclusions_digest": _sha256_bytes(_canonical_json(exclusions)),
    }
    return {
        **record_without_key,
        "reuse_key": _sha256_bytes(_canonical_json(record_without_key)),
    }


def _create_snapshot(
    root: Path | str,
    *,
    repo_id: str,
    repo_key: str,
    component: str,
    exclusions: Iterable[str] | None = None,
    apply_recorded_exclusions: bool = True,
    default_exclusions: Iterable[str],
) -> dict[str, Any]:
    """Build a snapshot under an explicitly supplied default-policy version."""

    root_path = Path(root).resolve()
    if not root_path.is_dir():
        raise SnapshotError("SNAPSHOT_ROOT_UNAVAILABLE")
    if not isinstance(repo_id, str) or not repo_id:
        raise SnapshotError("INVALID_REPOSITORY_ID")
    if not isinstance(repo_key, str) or not repo_key:
        raise SnapshotError("INVALID_REPOSITORY_KEY")
    normalised_component = _normalise_component(component)
    recorded = recorded_exclusions(root_path) if apply_recorded_exclusions else ()
    normalised_exclusions = _normalise_exclusions(
        [*recorded, *(() if exclusions is None else exclusions)],
        defaults=default_exclusions,
    )
    repository = {"repo_id": repo_id, "repo_key": repo_key}
    core = _core(
        repository,
        normalised_component,
        normalised_exclusions,
        _entries(root_path, normalised_exclusions),
    )
    core_bytes = _canonical_json(core)
    snapshot_digest = _sha256_bytes(core_bytes)
    ref_set = [
        {
            "repo_id": repo_id,
            "component": normalised_component,
            "head": snapshot_digest,
            "tree": _tree_digest(core_bytes),
            "content_digest": snapshot_digest,
        }
    ]
    return {
        **core,
        "snapshot_digest": snapshot_digest,
        "ref_set": ref_set,
        "ref_set_digest": _sha256_bytes(_canonical_json(ref_set)),
    }


def create_snapshot(
    root: Path | str,
    *,
    repo_id: str,
    repo_key: str,
    component: str,
    exclusions: Iterable[str] | None = None,
    apply_recorded_exclusions: bool = True,
) -> dict[str, Any]:
    """Create a deterministic manifest for the exact tree visible to a review.

    The effective set is ``DEFAULT_EXCLUSIONS`` union the repository's recorded
    convention union whatever this call adds — three additive layers, none of
    which can narrow another.

    ``apply_recorded_exclusions=False`` drops the middle layer and exists for
    exactly one caller: :func:`verify_snapshot`, which must rebuild an old
    manifest with the set *that* manifest was built from.  It also suppresses
    today's defaults there: every manifest carries its full effective list, so
    verification can reproduce historical default-policy versions exactly.
    """

    return _create_snapshot(
        root,
        repo_id=repo_id,
        repo_key=repo_key,
        component=component,
        exclusions=exclusions,
        apply_recorded_exclusions=apply_recorded_exclusions,
        default_exclusions=DEFAULT_EXCLUSIONS,
    )


def create_or_reuse_snapshot(
    root: Path | str,
    *,
    repo_id: str,
    repo_key: str,
    component: str,
    purpose: str,
    cached_manifest: Mapping[str, Any] | None = None,
    cached_reuse_record: Mapping[str, Any] | None = None,
    authority_requires_fresh_snapshot: bool = False,
    exclusions: Iterable[str] | None = None,
    apply_recorded_exclusions: bool = True,
) -> dict[str, Any]:
    """Create a current snapshot, reusing only an exactly identical manifest.

    The helper always derives the current manifest before deciding whether a
    saved candidate may stand in for it.  This keeps reuse conservative: a
    source mutation, a recorded-policy change, a different purpose, or a
    malformed cache record becomes a fresh manifest.  An authority boundary
    can request a fresh identity explicitly and never receives a cached one,
    even when the bytes happen to be equal.

    ``cached_manifest`` and ``cached_reuse_record`` are deliberately separate.
    A persisted manifest without the exact purpose-bound record is historical
    evidence, not a reusable cache entry.  This function does not write either
    object and does not establish a graph head; callers decide whether a fresh
    result is authoritative through the normal lifecycle path.
    """

    if not isinstance(authority_requires_fresh_snapshot, bool):
        raise SnapshotError("INVALID_SNAPSHOT_REUSE_AUTHORITY")
    normalised_purpose = _normalise_snapshot_purpose(purpose)
    fresh_manifest = create_snapshot(
        root,
        repo_id=repo_id,
        repo_key=repo_key,
        component=component,
        exclusions=exclusions,
        apply_recorded_exclusions=apply_recorded_exclusions,
    )
    fresh_record = snapshot_reuse_record(fresh_manifest, purpose=normalised_purpose)
    result: dict[str, Any] = {
        "status": "complete",
        "reused": False,
        "manifest": fresh_manifest,
        "reuse_record": fresh_record,
        "reasons": [],
    }
    if authority_requires_fresh_snapshot:
        result["reasons"] = ["SNAPSHOT_REUSE_AUTHORITY_BOUNDARY"]
        return result
    if cached_manifest is None and cached_reuse_record is None:
        result["reasons"] = ["SNAPSHOT_REUSE_CANDIDATE_UNAVAILABLE"]
        return result
    if cached_manifest is None or cached_reuse_record is None:
        result["reasons"] = ["SNAPSHOT_REUSE_CANDIDATE_INCOMPLETE"]
        return result
    if not isinstance(cached_manifest, Mapping) or not isinstance(
        cached_reuse_record, Mapping
    ):
        result["reasons"] = ["SNAPSHOT_REUSE_CANDIDATE_INVALID"]
        return result
    try:
        expected_cached_record = snapshot_reuse_record(
            cached_manifest, purpose=normalised_purpose
        )
    except (SnapshotError, TypeError, ValueError):
        result["reasons"] = ["SNAPSHOT_REUSE_CANDIDATE_INVALID"]
        return result
    if dict(cached_reuse_record) != expected_cached_record:
        result["reasons"] = ["SNAPSHOT_REUSE_RECORD_MISMATCH"]
        return result
    if expected_cached_record != fresh_record:
        result["reasons"] = ["SNAPSHOT_REUSE_IDENTITY_MISMATCH"]
        return result
    result["reused"] = True
    result["reasons"] = ["SNAPSHOT_REUSED"]
    return result


def verify_snapshot(root: Path | str, manifest: dict[str, Any]) -> dict[str, Any]:
    """Rebuild and compare a manifest, returning precise non-sensitive reasons."""

    if not isinstance(manifest, dict) or manifest.get("schema") != SNAPSHOT_SCHEMA:
        raise SnapshotError("INVALID_SNAPSHOT_MANIFEST")
    repository = manifest.get("repository")
    if not isinstance(repository, dict):
        raise SnapshotError("INVALID_SNAPSHOT_MANIFEST")
    current = _create_snapshot(
        root,
        repo_id=repository.get("repo_id"),
        repo_key=repository.get("repo_key"),
        component=manifest.get("component"),
        exclusions=manifest.get("exclusions"),
        # A manifest is rebuilt with the set it recorded, never with the set the
        # repository happens to record today. Its effective list contains both
        # its then-current defaults and recorded convention, so suppress both
        # current layers to avoid rewriting an old ref set.
        apply_recorded_exclusions=False,
        default_exclusions=(),
    )
    expected_entries = manifest.get("entries")
    if not isinstance(expected_entries, list):
        raise SnapshotError("INVALID_SNAPSHOT_MANIFEST")
    if manifest.get("snapshot_digest") != _sha256_bytes(
        _canonical_json(
            _core(
                repository,
                manifest.get("component"),
                manifest.get("exclusions"),
                expected_entries,
            )
        )
    ):
        raise SnapshotError("SNAPSHOT_MANIFEST_DIGEST_MISMATCH")
    if manifest.get("ref_set_digest") != _sha256_bytes(
        _canonical_json(manifest.get("ref_set"))
    ):
        raise SnapshotError("SNAPSHOT_REF_SET_DIGEST_MISMATCH")
    expected_by_path = {
        item.get("path"): item for item in expected_entries if isinstance(item, dict)
    }
    actual_by_path = {item["path"]: item for item in current["entries"]}
    missing = sorted(set(expected_by_path) - set(actual_by_path))
    extra = sorted(set(actual_by_path) - set(expected_by_path))
    changed = sorted(
        path
        for path in set(expected_by_path) & set(actual_by_path)
        if expected_by_path[path] != actual_by_path[path]
    )
    if missing or extra or changed:
        return {
            "status": "invalid",
            "reasons": [
                *(f"SNAPSHOT_MISSING:{path}" for path in missing),
                *(f"SNAPSHOT_EXTRA:{path}" for path in extra),
                *(f"SNAPSHOT_CHANGED:{path}" for path in changed),
            ],
        }
    if current["snapshot_digest"] != manifest.get("snapshot_digest"):
        return {"status": "invalid", "reasons": ["SNAPSHOT_DIGEST_MISMATCH"]}
    if current["ref_set"] != manifest.get("ref_set"):
        return {"status": "invalid", "reasons": ["SNAPSHOT_REF_SET_MISMATCH"]}
    return {
        "status": "complete",
        "snapshot_digest": current["snapshot_digest"],
        "ref_set": current["ref_set"],
    }
