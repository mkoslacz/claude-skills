"""Proof-carrying settlement for a pipeline-owned source commit.

The lineage graph can say that a ref moved, but it cannot inspect the checkout
that produced that move.  This module is the deliberately narrow host boundary
for the one move the active pipeline is allowed to make without asking for an
out-of-pipeline recovery: the one direct document-finalisation commit prepared
by this invocation.

The intent and the prepared receipt live below Git's *common* directory, never
in the tracked worktree.  This is important for linked worktrees as well as for
the ordinary checkout: persisting the proof must not itself create another
source change.  The graph writer is intentionally not imported here.  Its
caller seals and publishes the returned event only after this module has
verified the source commit, which keeps the host proof and graph CAS separate.

The recovery boundary is intentionally conservative.  Once a clean final
commit has been checked, a receipt pins its exact result ref set and event
template.  Retrying with that same checkout returns the same result; any later
head movement, dirty tree, different event, or changed intent is refused rather
than silently re-proving a different commit.
"""

from __future__ import annotations

import contextlib
import copy
import hashlib
import json
import os
import re
import subprocess
import time
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

from .schema import LedgerError

try:  # Prefer an advisory lock that also coordinates separate CLI processes.
    import fcntl as _fcntl
except ImportError:  # pragma: no cover - exercised on non-Unix hosts.
    _fcntl = None  # type: ignore[assignment]

try:  # Windows exposes a stdlib byte-range lock instead of ``fcntl``.
    import msvcrt as _msvcrt
except ImportError:  # pragma: no cover - exercised outside Windows.
    _msvcrt = None  # type: ignore[assignment]
from .storage import require_sidecar_write_owner


INTENT_SCHEMA = "review-lineage/v4-pipeline-settlement-intent"
RECEIPT_SCHEMA = "review-lineage/v4-pipeline-settlement-receipt"
_GIT_TIMEOUT_SECONDS = 10
_INVOCATION_ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
_GIT_SHA_PATTERN = re.compile(r"[0-9a-f]{40,64}")
_SHA256_PATTERN = re.compile(r"sha256:[0-9a-f]{64}")
_GIT_SELECTOR_ENVIRONMENT_KEYS = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_COMMON_DIR",
)
_METADATA_LOCK_NAME = "review-lineage-v4.pipeline-settlement.lock"


class SettlementError(ValueError):
    """The active invocation cannot prove a pipeline-owned settlement."""


class SettlementUnavailableError(LedgerError):
    """A settlement request is well-formed but its proof plane is unavailable."""


@dataclass(frozen=True)
class SettlementResult:
    """The event ready for the caller's normal seal/CAS/publication path.

    ``event`` is a deep copy of the input event with its settlement proof
    attached.  ``receipt`` is the same host-local proof persisted below the
    Git common directory; it is returned separately so a CLI can show a
    bounded recovery handle without teaching the graph schema about local
    paths.
    """

    event: dict[str, Any]
    receipt: dict[str, Any]


def _canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha256(value: Any) -> str:
    return (
        "sha256:" + hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()
    )


def _sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def _isolated_git_environment() -> dict[str, str]:
    """Preserve normal Git configuration while refusing inherited repo routing."""

    environment = dict(os.environ)
    for key in _GIT_SELECTOR_ENVIRONMENT_KEYS:
        environment.pop(key, None)
    return environment


def _git(
    root: Path | str, *args: str, check: bool = True
) -> subprocess.CompletedProcess[bytes]:
    """Run one bounded local Git command without exposing host paths in errors."""

    try:
        completed = subprocess.run(
            ["git", "-C", str(root), *args],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=_GIT_TIMEOUT_SECONDS,
            env=_isolated_git_environment(),
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise SettlementError(
            f"PIPELINE_SETTLEMENT_GIT_TIMEOUT:{args[0] if args else '-'}"
        ) from exc
    except OSError as exc:
        raise SettlementError("PIPELINE_SETTLEMENT_GIT_UNAVAILABLE") from exc
    if check and completed.returncode != 0:
        raise SettlementError(
            f"PIPELINE_SETTLEMENT_GIT_FAILED:{args[0] if args else '-'}"
        )
    return completed


def _git_text(root: Path | str, *args: str) -> str:
    return _git(root, *args).stdout.decode("utf-8", errors="strict").rstrip("\r\n")


def _require_invocation_id(value: Any) -> str:
    if not isinstance(value, str) or not _INVOCATION_ID_PATTERN.fullmatch(value):
        raise SettlementError("PIPELINE_SETTLEMENT_INVALID_INVOCATION_ID")
    return value


def _require_sha256(value: Any, label: str) -> str:
    if not isinstance(value, str) or not _SHA256_PATTERN.fullmatch(value):
        raise SettlementError(f"PIPELINE_SETTLEMENT_INVALID_{label}")
    return value


def _require_repo_path(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value or "\x00" in value or "\\" in value:
        raise SettlementError(f"PIPELINE_SETTLEMENT_INVALID_{label}")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise SettlementError(f"PIPELINE_SETTLEMENT_INVALID_{label}")
    # Git reports paths with slash separators even on Windows.  Rejecting a
    # trailing slash also prevents an apparent directory grant from becoming a
    # broad allow-list by accident; this API intentionally accepts exact files.
    if value.endswith("/"):
        raise SettlementError(f"PIPELINE_SETTLEMENT_INVALID_{label}")
    return value


def _normalise_ref_set(value: Any, label: str) -> list[dict[str, str]]:
    """Accept the portable five-field ref shape without importing graph code."""

    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)) or not value:
        raise SettlementError(f"PIPELINE_SETTLEMENT_INVALID_{label}")
    refs: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for index, raw in enumerate(value):
        if not isinstance(raw, Mapping):
            raise SettlementError(f"PIPELINE_SETTLEMENT_INVALID_{label}")
        fields = ("repo_id", "component", "head", "tree", "content_digest")
        if any(
            not isinstance(raw.get(field), str) or not raw.get(field)
            for field in fields
        ):
            raise SettlementError(f"PIPELINE_SETTLEMENT_INVALID_{label}")
        repo_id = str(raw["repo_id"])
        component = str(raw["component"])
        head = str(raw["head"])
        tree = str(raw["tree"])
        content_digest = str(raw["content_digest"])
        if not head.startswith("git:") or not _GIT_SHA_PATTERN.fullmatch(head[4:]):
            raise SettlementError(f"PIPELINE_SETTLEMENT_EXPECTED_REF_NOT_GIT:{index}")
        if not tree.startswith("git-tree:") or not _GIT_SHA_PATTERN.fullmatch(tree[9:]):
            raise SettlementError(f"PIPELINE_SETTLEMENT_INVALID_{label}")
        _require_sha256(content_digest, label)
        key = (repo_id, component)
        if key in seen:
            raise SettlementError(
                f"PIPELINE_SETTLEMENT_DUPLICATE_REF:{repo_id}:{component}"
            )
        seen.add(key)
        refs.append(
            {
                "repo_id": repo_id,
                "component": component,
                "head": head,
                "tree": tree,
                "content_digest": content_digest,
            }
        )
    return sorted(refs, key=lambda item: (item["repo_id"], item["component"]))


def _normalise_allowed_paths(value: Any) -> list[str]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)) or not value:
        raise SettlementError("PIPELINE_SETTLEMENT_ALLOWED_PATHS_REQUIRED")
    paths = [_require_repo_path(item, "ALLOWED_PATH") for item in value]
    if len(set(paths)) != len(paths):
        raise SettlementError("PIPELINE_SETTLEMENT_DUPLICATE_ALLOWED_PATH")
    return sorted(paths)


def _normalise_document_bindings(
    value: Any, allowed_paths: Sequence[str]
) -> list[dict[str, str]]:
    """Normalise the exact raw blobs that the final commit must contain.

    A binding is deliberately small: ``{"path": "docs/report.md",
    "digest": "sha256:..."}``.  The graph layer owns artifact locators; this
    host boundary owns only the Git blob that the locator must later name.
    """

    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)) or not value:
        raise SettlementError("PIPELINE_SETTLEMENT_DOCUMENT_BINDINGS_REQUIRED")
    bindings: list[dict[str, str]] = []
    seen: set[str] = set()
    allowed = set(allowed_paths)
    for raw in value:
        if not isinstance(raw, Mapping) or set(raw) != {"path", "digest"}:
            raise SettlementError("PIPELINE_SETTLEMENT_INVALID_DOCUMENT_BINDING")
        path = _require_repo_path(raw.get("path"), "DOCUMENT_PATH")
        digest = _require_sha256(raw.get("digest"), "DOCUMENT_DIGEST")
        if path not in allowed:
            raise SettlementError(f"PIPELINE_SETTLEMENT_DOCUMENT_NOT_ALLOWED:{path}")
        if path in seen:
            raise SettlementError(f"PIPELINE_SETTLEMENT_DUPLICATE_DOCUMENT:{path}")
        seen.add(path)
        bindings.append({"path": path, "digest": digest})
    return sorted(bindings, key=lambda item: item["path"])


def _normalise_heads(value: Any) -> list[str]:
    if isinstance(value, str):
        heads = [value]
    elif isinstance(value, Sequence) and not isinstance(value, (bytes, bytearray)):
        heads = list(value)
    else:
        raise SettlementError("PIPELINE_SETTLEMENT_INVALID_EXPECTED_HEADS")
    if not heads or any(not isinstance(item, str) or not item for item in heads):
        raise SettlementError("PIPELINE_SETTLEMENT_INVALID_EXPECTED_HEADS")
    if len(set(heads)) != len(heads):
        raise SettlementError("PIPELINE_SETTLEMENT_INVALID_EXPECTED_HEADS")
    return sorted(heads)


def _ref_content_digest(head_sha: str, tree_sha: str) -> str:
    return _sha256({"git_head": f"git:{head_sha}", "git_tree": f"git-tree:{tree_sha}"})


def _require_one_checkout_ref_set(
    root: Path | str, expected_ref_set: list[dict[str, str]]
) -> tuple[str, str]:
    """Prove that every declared component is this checkout at its base commit."""

    repo_ids = {item["repo_id"] for item in expected_ref_set}
    if len(repo_ids) != 1:
        raise SettlementError("PIPELINE_SETTLEMENT_MULTI_REPOSITORY_UNSUPPORTED")
    heads = {item["head"][4:] for item in expected_ref_set}
    if len(heads) != 1:
        raise SettlementError("PIPELINE_SETTLEMENT_MULTI_HEAD_UNSUPPORTED")
    trees = {item["tree"][9:] for item in expected_ref_set}
    if len(trees) != 1:
        raise SettlementError("PIPELINE_SETTLEMENT_MULTI_TREE_UNSUPPORTED")
    base_head = next(iter(heads))
    base_tree = next(iter(trees))
    actual_head = _git_text(root, "rev-parse", "HEAD")
    actual_tree = _git_text(root, "rev-parse", "HEAD^{tree}")
    if actual_head != base_head or actual_tree != base_tree:
        raise SettlementError("PIPELINE_SETTLEMENT_EXPECTED_REF_STALE")
    expected_digest = _ref_content_digest(base_head, base_tree)
    if any(item["content_digest"] != expected_digest for item in expected_ref_set):
        raise SettlementError("PIPELINE_SETTLEMENT_EXPECTED_REF_DIGEST_MISMATCH")
    return base_head, base_tree


def _git_common_dir(root: Path | str) -> Path:
    raw = _git_text(root, "rev-parse", "--git-common-dir")
    common = Path(raw)
    if not common.is_absolute():
        common = Path(root) / common
    # Canonicalization derives a local path only.  It does not dereference any
    # caller-controlled source document path, and keeps linked-worktree
    # metadata attached to the repository's true common directory.
    return common.resolve()


def _intent_directory(root: Path | str) -> Path:
    return (
        _git_common_dir(root)
        / "review-lineage"
        / "v4"
        / "pipeline-settlement"
        / "intents"
    )


def _receipt_directory(root: Path | str) -> Path:
    return (
        _git_common_dir(root)
        / "review-lineage"
        / "v4"
        / "pipeline-settlement"
        / "receipts"
    )


def _intent_path(root: Path | str, invocation_id: str) -> Path:
    # Hashing rather than embedding the identifier also makes the on-disk name
    # independent of a human-facing invocation convention.
    return _intent_directory(root) / (
        hashlib.sha256(invocation_id.encode("utf-8")).hexdigest() + ".json"
    )


def _receipt_path(root: Path | str, intent_digest: str) -> Path:
    return _receipt_directory(root) / (intent_digest.removeprefix("sha256:") + ".json")


def _acquire_metadata_lock(handle: Any) -> None:
    if _fcntl is not None:
        _fcntl.flock(handle.fileno(), _fcntl.LOCK_EX)
        return
    if _msvcrt is not None:  # pragma: no cover - Windows-only runtime path.
        handle.seek(0, os.SEEK_END)
        if handle.tell() == 0:
            handle.write("0")
            handle.flush()
            os.fsync(handle.fileno())
        handle.seek(0)
        _msvcrt.locking(handle.fileno(), _msvcrt.LK_LOCK, 1)
        return
    raise SettlementError("PIPELINE_SETTLEMENT_METADATA_LOCK_UNAVAILABLE")


def _release_metadata_lock(handle: Any) -> None:
    if _fcntl is not None:
        _fcntl.flock(handle.fileno(), _fcntl.LOCK_UN)
    elif _msvcrt is not None:  # pragma: no cover - Windows-only runtime path.
        handle.seek(0)
        _msvcrt.locking(handle.fileno(), _msvcrt.LK_UNLCK, 1)


@contextlib.contextmanager
def _settlement_metadata_lock(root: Path | str) -> Iterator[None]:
    """Serialize metadata writers and exact cleanup in the Git common dir.

    The normal graph writer owns its distinct sidecar/CAS lock before it calls
    settlement. This narrower lock must therefore never call back into that
    lock; its fixed order is ``sidecar lock -> settlement metadata lock``.
    ``gc`` takes only this lock, so an intent/receipt cannot be observed after
    ``O_EXCL`` creation but before its durable JSON body is written.
    """

    try:
        lock_path = _git_common_dir(root) / _METADATA_LOCK_NAME
        lock_path.touch(exist_ok=True)
        handle = lock_path.open("a+")
    except OSError as exc:
        raise SettlementError("PIPELINE_SETTLEMENT_METADATA_UNWRITABLE") from exc
    with handle:
        try:
            _acquire_metadata_lock(handle)
        except OSError as exc:
            raise SettlementError("PIPELINE_SETTLEMENT_METADATA_UNWRITABLE") from exc
        try:
            yield
        finally:
            try:
                _release_metadata_lock(handle)
            except OSError as exc:
                raise SettlementError(
                    "PIPELINE_SETTLEMENT_METADATA_UNWRITABLE"
                ) from exc


def _fsync_directory(path: Path) -> None:
    try:
        descriptor = os.open(path, os.O_RDONLY)
    except OSError as exc:
        raise SettlementError("PIPELINE_SETTLEMENT_METADATA_UNWRITABLE") from exc
    try:
        os.fsync(descriptor)
    except OSError as exc:
        raise SettlementError("PIPELINE_SETTLEMENT_METADATA_UNWRITABLE") from exc
    finally:
        os.close(descriptor)


def _write_immutable_json(
    path: Path, value: dict[str, Any], *, conflict: str
) -> dict[str, Any]:
    """Create one durable metadata record or prove that its bytes already match."""

    encoded = (_canonical_json(value) + "\n").encode("utf-8")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise SettlementError("PIPELINE_SETTLEMENT_METADATA_UNREADABLE") from exc
        if not isinstance(existing, dict) or _canonical_json(
            existing
        ) != _canonical_json(value):
            raise SettlementError(conflict) from None
        return copy.deepcopy(existing)
    except OSError as exc:
        raise SettlementError("PIPELINE_SETTLEMENT_METADATA_UNWRITABLE") from exc
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        _fsync_directory(path.parent)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return copy.deepcopy(value)


def _read_immutable_json(path: Path, *, missing: str) -> dict[str, Any]:
    if not path.exists():
        raise SettlementError(missing)
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SettlementError("PIPELINE_SETTLEMENT_METADATA_UNREADABLE") from exc
    if not isinstance(value, dict):
        raise SettlementError("PIPELINE_SETTLEMENT_METADATA_UNREADABLE")
    return value


def _validate_intent(value: dict[str, Any]) -> dict[str, Any]:
    required = {
        "schema",
        "invocation_id",
        "expected_ref_set",
        "allowed_paths",
        "document_bindings",
        "intent_digest",
    }
    if set(value) != required or value.get("schema") != INTENT_SCHEMA:
        raise SettlementError("PIPELINE_SETTLEMENT_INTENT_INVALID")
    invocation_id = _require_invocation_id(value.get("invocation_id"))
    allowed_paths = _normalise_allowed_paths(value.get("allowed_paths"))
    expected_ref_set = _normalise_ref_set(
        value.get("expected_ref_set"), "EXPECTED_REF_SET"
    )
    document_bindings = _normalise_document_bindings(
        value.get("document_bindings"), allowed_paths
    )
    intent_without_digest = {
        "schema": INTENT_SCHEMA,
        "invocation_id": invocation_id,
        "expected_ref_set": expected_ref_set,
        "allowed_paths": allowed_paths,
        "document_bindings": document_bindings,
    }
    digest = _require_sha256(value.get("intent_digest"), "INTENT_DIGEST")
    if digest != _sha256(intent_without_digest):
        raise SettlementError("PIPELINE_SETTLEMENT_INTENT_DIGEST_MISMATCH")
    return {**intent_without_digest, "intent_digest": digest}


def prepare_pipeline_settlement(
    root: Path | str,
    *,
    invocation_id: str,
    expected_ref_set: Any,
    allowed_paths: Any,
    document_bindings: Any,
) -> dict[str, Any]:
    """Persist the immutable intent before the caller creates its source commit.

    The caller may have already finalised document bytes in its worktree; a
    clean-tree check here would make that normal ordering impossible.  What is
    pinned now is the actual committed base ref set.  The stricter clean-tree
    check happens at settlement, after the caller has committed the bounded
    finalisation set.
    """

    normalized_invocation = _require_invocation_id(invocation_id)
    normalized_paths = _normalise_allowed_paths(allowed_paths)
    normalized_refs = _normalise_ref_set(expected_ref_set, "EXPECTED_REF_SET")
    normalized_bindings = _normalise_document_bindings(
        document_bindings, normalized_paths
    )
    body = {
        "schema": INTENT_SCHEMA,
        "invocation_id": normalized_invocation,
        "expected_ref_set": normalized_refs,
        "allowed_paths": normalized_paths,
        "document_bindings": normalized_bindings,
    }
    intent = {**body, "intent_digest": _sha256(body)}
    # A process may restart after it committed the final document but before
    # it published the graph event.  The checkout is rightly no longer at the
    # expected base then, yet the already-persisted identical intent remains
    # the only deterministic recovery route.  A first preparation still proves
    # the base below; a different retry is refused before it can overwrite the
    # old scope. Hold that complete existence/read/base/write decision under
    # the common-dir metadata lock so cleanup cannot unlink the same pathname
    # between any two of those steps.
    with _settlement_metadata_lock(root):
        path = _intent_path(root, normalized_invocation)
        if path.exists():
            existing = _validate_intent(
                _read_immutable_json(
                    path,
                    missing="PIPELINE_SETTLEMENT_INTENT_MISSING",
                )
            )
            if existing != intent:
                raise SettlementError("PIPELINE_SETTLEMENT_INTENT_CONFLICT")
            return existing
        _require_one_checkout_ref_set(root, normalized_refs)
        stored = _write_immutable_json(
            path,
            intent,
            conflict="PIPELINE_SETTLEMENT_INTENT_CONFLICT",
        )
        return _validate_intent(stored)


def _require_clean_tree(root: Path | str) -> None:
    status = _git(root, "status", "--porcelain=v1", "-z").stdout
    if status:
        count = len([item for item in status.split(b"\0") if item])
        raise SettlementError(f"PIPELINE_SETTLEMENT_GIT_TREE_DIRTY:{count}")


def _result_ref_set(
    root: Path | str, expected_ref_set: list[dict[str, str]]
) -> tuple[list[dict[str, str]], str, str]:
    result_head = _git_text(root, "rev-parse", "HEAD")
    result_tree = _git_text(root, "rev-parse", "HEAD^{tree}")
    result = [
        {
            "repo_id": item["repo_id"],
            "component": item["component"],
            "head": f"git:{result_head}",
            "tree": f"git-tree:{result_tree}",
            "content_digest": _ref_content_digest(result_head, result_tree),
        }
        for item in expected_ref_set
    ]
    return result, result_head, result_tree


def _require_direct_child(root: Path | str, base_sha: str, result_sha: str) -> None:
    """Require the result to be the one non-merge commit directly above base.

    An allow-listed diff proves only *which files* changed across an ancestry
    range.  It cannot prove that every commit in that range belonged to this
    invocation: an unrelated empty commit, or a prior edit to an allowed
    document, would otherwise be invisible.  Pipeline settlement owns exactly
    one final document commit, so its result must have one parent and that
    parent must be the prepared base.
    """

    if base_sha == result_sha:
        raise SettlementError("PIPELINE_SETTLEMENT_RESULT_IDENTITY")
    parents_line = _git_text(root, "rev-list", "--parents", "-n", "1", result_sha)
    parent_fields = parents_line.split()
    if (
        len(parent_fields) != 2
        or parent_fields[0] != result_sha
        or parent_fields[1] != base_sha
    ):
        raise SettlementError("PIPELINE_SETTLEMENT_RESULT_NOT_DIRECT_CHILD")


def _changed_paths(root: Path | str, base_sha: str, result_sha: str) -> list[str]:
    raw = _git(
        root, "diff", "--name-only", "-z", "--no-renames", base_sha, result_sha, "--"
    ).stdout
    paths = [item.decode("utf-8", errors="strict") for item in raw.split(b"\0") if item]
    # Git emits repository-relative names, but validate them nevertheless: a
    # malformed implementation cannot turn an allow-list into a host path.
    return sorted(_require_repo_path(item, "CHANGED_PATH") for item in paths)


def _require_only_allowed_paths(
    changed_paths: Sequence[str], allowed_paths: Sequence[str]
) -> None:
    allowed = set(allowed_paths)
    for path in changed_paths:
        if path not in allowed:
            raise SettlementError(f"PIPELINE_SETTLEMENT_RESTRICTED_PATH:{path}")


def _show_blob(root: Path | str, commit: str, path: str) -> bytes:
    shown = _git(root, "show", f"{commit}:{path}", check=False)
    if shown.returncode != 0:
        raise SettlementError(f"PIPELINE_SETTLEMENT_DOCUMENT_MISSING:{path}")
    return shown.stdout


def _require_document_blobs(
    root: Path | str,
    result_sha: str,
    bindings: Sequence[dict[str, str]],
    changed_paths: Sequence[str],
) -> None:
    changed = set(changed_paths)
    for binding in bindings:
        path = binding["path"]
        if path not in changed:
            raise SettlementError(f"PIPELINE_SETTLEMENT_DOCUMENT_UNCHANGED:{path}")
        actual = _sha256_bytes(_show_blob(root, result_sha, path))
        if actual != binding["digest"]:
            raise SettlementError(
                f"PIPELINE_SETTLEMENT_DOCUMENT_DIGEST_MISMATCH:{path}"
            )


def _normalise_event(
    event: Any,
    *,
    expected_ref_set: list[dict[str, str]],
    result_ref_set: list[dict[str, str]],
    expected_heads: list[str],
    invocation_id: str,
    intent_digest: str,
    document_bindings: list[dict[str, str]],
) -> dict[str, Any]:
    if not isinstance(event, Mapping):
        raise SettlementError("PIPELINE_SETTLEMENT_INVALID_EVENT")
    output = copy.deepcopy(dict(event))
    if output.get("event_type") != "integration_recorded":
        raise SettlementError("PIPELINE_SETTLEMENT_EVENT_TYPE_REQUIRED")
    payload = output.get("payload")
    if not isinstance(payload, dict):
        raise SettlementError("PIPELINE_SETTLEMENT_INVALID_EVENT_PAYLOAD")
    if payload.get("operation") != "pipeline_settlement":
        raise SettlementError("PIPELINE_SETTLEMENT_OPERATION_REQUIRED")
    for field in ("attempt_ids", "case_ids", "attempt_source_ref_sets"):
        if payload.get(field) != []:
            raise SettlementError(f"PIPELINE_SETTLEMENT_{field.upper()}_MUST_BE_EMPTY")
    stated_expected = _normalise_ref_set(
        payload.get("expected_head_set"), "EVENT_EXPECTED_REF_SET"
    )
    if stated_expected != expected_ref_set:
        raise SettlementError("PIPELINE_SETTLEMENT_EVENT_EXPECTED_REF_MISMATCH")
    stated_result = payload.get("result_ref_set")
    if (
        stated_result is not None
        and _normalise_ref_set(stated_result, "EVENT_RESULT_REF_SET") != result_ref_set
    ):
        raise SettlementError("PIPELINE_SETTLEMENT_EVENT_RESULT_REF_MISMATCH")
    supplied_heads = output.get("expected_graph_heads")
    if (
        supplied_heads is not None
        and _normalise_heads(supplied_heads) != expected_heads
    ):
        raise SettlementError("PIPELINE_SETTLEMENT_EVENT_GRAPH_HEAD_MISMATCH")
    supplied_proof = payload.get("pipeline_settlement")
    expected_proof = {
        "invocation_id": invocation_id,
        "intent_digest": intent_digest,
        "expected_ref_set": copy.deepcopy(expected_ref_set),
        "result_ref_set": copy.deepcopy(result_ref_set),
        "document_bindings": copy.deepcopy(document_bindings),
    }
    if supplied_proof is not None and supplied_proof != expected_proof:
        raise SettlementError("PIPELINE_SETTLEMENT_EVENT_PROOF_MISMATCH")
    payload["result_ref_set"] = copy.deepcopy(result_ref_set)
    payload["pipeline_settlement"] = expected_proof
    return output


def _receipt_without_digest(
    *,
    invocation_id: str,
    intent: dict[str, Any],
    expected_heads: list[str],
    result_ref_set: list[dict[str, str]],
    changed_paths: list[str],
    event: dict[str, Any],
) -> dict[str, Any]:
    return {
        "schema": RECEIPT_SCHEMA,
        "invocation_id": invocation_id,
        "intent_digest": intent["intent_digest"],
        "expected_ref_set": copy.deepcopy(intent["expected_ref_set"]),
        "result_ref_set": copy.deepcopy(result_ref_set),
        "document_bindings": copy.deepcopy(intent["document_bindings"]),
        "expected_graph_heads": list(expected_heads),
        "changed_paths": list(changed_paths),
        "event_template_digest": _sha256(event),
    }


def _validate_receipt(value: dict[str, Any]) -> dict[str, Any]:
    required = {
        "schema",
        "invocation_id",
        "intent_digest",
        "expected_ref_set",
        "result_ref_set",
        "document_bindings",
        "expected_graph_heads",
        "changed_paths",
        "event_template_digest",
        "receipt_digest",
    }
    if set(value) != required or value.get("schema") != RECEIPT_SCHEMA:
        raise SettlementError("PIPELINE_SETTLEMENT_RECEIPT_INVALID")
    body = {
        key: copy.deepcopy(item)
        for key, item in value.items()
        if key != "receipt_digest"
    }
    if _require_sha256(value.get("receipt_digest"), "RECEIPT_DIGEST") != _sha256(body):
        raise SettlementError("PIPELINE_SETTLEMENT_RECEIPT_DIGEST_MISMATCH")
    # Reuse the public normalizers so corrupt local metadata cannot widen a
    # future retry's scope.
    _require_invocation_id(value.get("invocation_id"))
    _require_sha256(value.get("intent_digest"), "INTENT_DIGEST")
    allowed_paths = [
        _require_repo_path(path, "CHANGED_PATH")
        for path in value.get("changed_paths", [])
    ]
    expected_refs = _normalise_ref_set(
        value.get("expected_ref_set"), "EXPECTED_REF_SET"
    )
    result_refs = _normalise_ref_set(value.get("result_ref_set"), "RESULT_REF_SET")
    if {(item["repo_id"], item["component"]) for item in expected_refs} != {
        (item["repo_id"], item["component"]) for item in result_refs
    }:
        raise SettlementError("PIPELINE_SETTLEMENT_RECEIPT_INVALID")
    _normalise_document_bindings(value.get("document_bindings"), allowed_paths)
    _normalise_heads(value.get("expected_graph_heads"))
    _require_sha256(value.get("event_template_digest"), "EVENT_TEMPLATE_DIGEST")
    return copy.deepcopy(value)


def _metadata_json_paths(directory: Path) -> tuple[Path, ...]:
    """List only direct, regular metadata files without creating a directory."""

    if not directory.exists():
        return ()
    if not directory.is_dir() or directory.is_symlink():
        raise SettlementError("PIPELINE_SETTLEMENT_METADATA_UNREADABLE")
    try:
        return tuple(
            path
            for path in sorted(directory.iterdir())
            if path.suffix == ".json"
        )
    except OSError as exc:
        raise SettlementError("PIPELINE_SETTLEMENT_METADATA_UNREADABLE") from exc


def _metadata_entry(path: Path, *, kind: str) -> dict[str, Any]:
    """Read one local record into a non-authoritative inventory row."""

    entry: dict[str, Any] = {"name": path.name, "kind": kind, "path": path}
    try:
        if not path.is_file() or path.is_symlink():
            entry["state"] = "invalid"
            return entry
        stat_result = path.stat()
    except OSError:
        entry["state"] = "invalid"
        return entry
    entry.update(
        {
            "modified_at_epoch": stat_result.st_mtime,
            "_metadata_identity": (
                stat_result.st_dev,
                stat_result.st_ino,
                stat_result.st_mtime_ns,
                stat_result.st_size,
            ),
        }
    )
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        entry["state"] = "invalid"
        return entry
    if not isinstance(raw, dict):
        entry["state"] = "invalid"
        return entry
    try:
        value = _validate_intent(raw) if kind == "intent" else _validate_receipt(raw)
    except SettlementError:
        entry["state"] = "invalid"
        return entry
    if kind == "intent":
        expected_name = hashlib.sha256(
            value["invocation_id"].encode("utf-8")
        ).hexdigest() + ".json"
        identity = value["intent_digest"]
    else:
        expected_name = value["intent_digest"].removeprefix("sha256:") + ".json"
        identity = value["intent_digest"]
    entry.update(
        {
            "state": "valid" if path.name == expected_name else "mismatch",
            "value": value,
            "intent_digest": identity,
        }
    )
    return entry


def _published_settlement_intents(
    root: Path | str,
) -> tuple[set[str], dict[str, str]]:
    """Read graph proofs without making host-local metadata authoritative.

    A damaged graph is visible in the inventory as unavailable proof; it is
    never silently reclassified as an empty set of settlements.  That keeps
    cleanup fail-closed while still giving an operator the metadata names that
    need attention.
    """

    try:
        from .model import load_graph
        from .schema import GraphError, LedgerError

        graph = load_graph(root)
    except (GraphError, LedgerError, OSError) as exc:
        return set(), {"state": "unavailable", "reason": str(exc)}
    published: set[str] = set()
    for event in graph.events.values():
        payload = event.get("payload")
        proof = payload.get("pipeline_settlement") if isinstance(payload, dict) else None
        if isinstance(proof, dict) and isinstance(proof.get("intent_digest"), str):
            published.add(proof["intent_digest"])
    return published, {"state": "complete"}


def _receipt_matches_intent(receipt: dict[str, Any], intent: dict[str, Any]) -> bool:
    return (
        receipt["intent_digest"] == intent["intent_digest"]
        and receipt["expected_ref_set"] == intent["expected_ref_set"]
        and receipt["document_bindings"] == intent["document_bindings"]
    )


def _registered_worktree_heads(root: Path | str) -> tuple[str, ...] | None:
    """Read every registered worktree HEAD without trusting its host path.

    Intent and receipt files live in Git's common directory. A cleanup started
    from the primary worktree must therefore never decide that a linked
    worktree's still-finalizable intent is stale merely because the primary
    moved on. ``git worktree list --porcelain`` gives the shared set of heads;
    the path fields are intentionally ignored, because the only proof needed
    here is immutable Git ancestry.
    """

    try:
        output = _git_text(root, "worktree", "list", "--porcelain")
    except SettlementError:
        return None
    heads: list[str] = []
    in_worktree = False
    head: str | None = None
    for line in (*output.splitlines(), ""):
        if not line:
            if in_worktree:
                if head is None:
                    return None
                heads.append(head)
            in_worktree = False
            head = None
            continue
        if line.startswith("worktree "):
            if in_worktree:
                return None
            in_worktree = True
            continue
        if in_worktree and line.startswith("HEAD "):
            candidate = line.removeprefix("HEAD ")
            if head is not None or _GIT_SHA_PATTERN.fullmatch(candidate) is None:
                return None
            head = candidate
    if not heads:
        return None
    return tuple(sorted(set(heads)))


def _head_can_still_settle_intent(
    root: Path | str,
    *,
    expected_head: str,
    candidate_head: str,
    intent: Mapping[str, Any],
) -> bool | None:
    """Tell whether one live worktree HEAD still has the authorized route.

    A direct child alone is insufficient: it can change a forbidden path or
    carry wrong document bytes, both of which the finalizer would reject. Such
    a child is stale *only if no other registered worktree is still at base or
    has a valid finalization*. Git/metadata failures remain ``None`` so cleanup
    fails closed instead of guessing that a route is gone.
    """

    if candidate_head == expected_head:
        return True
    try:
        parents = _git_text(
            root, "rev-list", "--parents", "-n", "1", candidate_head
        ).split()
        if (
            len(parents) != 2
            or parents[0] != candidate_head
            or parents[1] != expected_head
        ):
            return False
        changed_paths = _changed_paths(root, expected_head, candidate_head)
        _require_only_allowed_paths(changed_paths, intent["allowed_paths"])
        _require_document_blobs(
            root,
            candidate_head,
            intent["document_bindings"],
            changed_paths,
        )
    except SettlementError as exc:
        refusal = str(exc)
        if refusal.startswith(
            (
                "PIPELINE_SETTLEMENT_RESTRICTED_PATH:",
                "PIPELINE_SETTLEMENT_DOCUMENT_MISSING:",
                "PIPELINE_SETTLEMENT_DOCUMENT_UNCHANGED:",
                "PIPELINE_SETTLEMENT_DOCUMENT_DIGEST_MISMATCH:",
            )
        ):
            return False
        return None
    return True


def _intent_is_stale(root: Path | str, intent: dict[str, Any]) -> bool | None:
    """Whether every registered checkout lost the one authorized route.

    An intent is common-dir metadata, so the answer must cover every linked
    worktree, not just the checkout that happened to run ``gc``. A base HEAD
    or a semantically valid direct child in *any* registered worktree retains
    the intent. Only a fully resolved set of non-finalizable heads yields a
    cleanup candidate; malformed worktree discovery or Git trouble remains
    ``prepared`` through the ``None`` fail-closed result.
    """

    try:
        expected_heads = {item["head"][4:] for item in intent["expected_ref_set"]}
        if len(expected_heads) != 1:
            return None
        expected_head = next(iter(expected_heads))
        if _GIT_SHA_PATTERN.fullmatch(expected_head) is None:
            return None
    except (KeyError, TypeError):
        return None
    heads = _registered_worktree_heads(root)
    if heads is None:
        return None
    for candidate_head in heads:
        finalizable = _head_can_still_settle_intent(
            root,
            expected_head=expected_head,
            candidate_head=candidate_head,
            intent=intent,
        )
        if finalizable is None:
            return None
        if finalizable:
            return False
    return True


def _settlement_metadata_rows(root: Path | str) -> tuple[
    list[dict[str, Any]], list[dict[str, Any]], set[str], dict[str, str]
]:
    intents = [
        _metadata_entry(path, kind="intent")
        for path in _metadata_json_paths(_intent_directory(root))
    ]
    receipts = [
        _metadata_entry(path, kind="receipt")
        for path in _metadata_json_paths(_receipt_directory(root))
    ]
    published, graph_proof = _published_settlement_intents(root)
    valid_intents = {
        entry["intent_digest"]: entry
        for entry in intents
        if entry["state"] == "valid"
    }
    valid_receipts = {
        entry["intent_digest"]: entry
        for entry in receipts
        if entry["state"] == "valid"
    }
    for entry in intents:
        if entry["state"] != "valid":
            continue
        digest = entry["intent_digest"]
        receipt = valid_receipts.get(digest)
        if receipt is not None and not _receipt_matches_intent(
            receipt["value"], entry["value"]
        ):
            entry["state"] = "mismatch"
        elif digest in published:
            entry["state"] = "published"
        elif receipt is None:
            entry["state"] = (
                "stale_intent"
                if _intent_is_stale(root, entry["value"])
                else "prepared"
            )
        else:
            entry["state"] = "pending_publication"
    for entry in receipts:
        if entry["state"] != "valid":
            continue
        digest = entry["intent_digest"]
        intent = valid_intents.get(digest)
        if intent is None:
            entry["state"] = (
                "retained_receipt" if digest in published else "orphan"
            )
        elif not _receipt_matches_intent(entry["value"], intent["value"]):
            entry["state"] = "mismatch"
        elif digest in published:
            entry["state"] = "published"
        else:
            entry["state"] = "pending_publication"
    return intents, receipts, published, graph_proof


def _public_metadata_row(entry: dict[str, Any], *, now: float) -> dict[str, Any]:
    output = {
        "name": entry["name"],
        "kind": entry["kind"],
        "state": entry["state"],
    }
    digest = entry.get("intent_digest")
    if isinstance(digest, str):
        output["intent_digest"] = digest
    modified_at = entry.get("modified_at_epoch")
    if isinstance(modified_at, float):
        output["modified_at_epoch"] = modified_at
        output["age_seconds"] = max(0, int(now - modified_at))
    return output


def _metadata_target_id(entry: Mapping[str, Any]) -> str:
    """Return the literal operator target for one exact metadata file."""

    kind = entry.get("kind")
    name = entry.get("name")
    digest = entry.get("intent_digest")
    if (
        kind not in {"intent", "receipt"}
        or not isinstance(name, str)
        or not isinstance(digest, str)
    ):
        raise SettlementError("PIPELINE_SETTLEMENT_METADATA_TARGET_INVALID")
    return f"{kind}:{name}:{digest}"


def _metadata_cleanup_candidates(
    entries: Sequence[dict[str, Any]],
    published: set[str],
    *,
    now: float,
    retention_seconds: int | None,
    graph_proof_complete: bool,
) -> list[dict[str, Any]]:
    """Select only graph-proven or conclusively stale metadata without mutating it."""

    candidates: list[dict[str, Any]] = []
    if not graph_proof_complete:
        return candidates
    for entry in entries:
        state = entry["state"]
        digest = entry.get("intent_digest")
        eligible = (
            state == "stale_intent"
            or (
                state in {"published", "retained_receipt"}
                and digest in published
            )
        )
        if not eligible or not isinstance(entry.get("modified_at_epoch"), float):
            continue
        age = max(0, int(now - entry["modified_at_epoch"]))
        if retention_seconds is not None and age < retention_seconds:
            continue
        candidates.append(
            {
                "target_id": _metadata_target_id(entry),
                "name": entry["name"],
                "kind": entry["kind"],
                "intent_digest": entry["intent_digest"],
                "age_seconds": age,
            }
        )
    return candidates


def settlement_metadata_inventory(
    root: Path | str,
    *,
    retention_seconds: int | None = None,
    now: float | None = None,
) -> dict[str, Any]:
    """Return deterministic lifecycle states and the exact cleanup candidates."""

    if retention_seconds is not None and (
        not isinstance(retention_seconds, int)
        or isinstance(retention_seconds, bool)
        or retention_seconds < 0
    ):
        raise SettlementError("PIPELINE_SETTLEMENT_RETENTION_INVALID")
    with _settlement_metadata_lock(root):
        measured_now = time.time() if now is None else now
        intents, receipts, published, graph_proof = _settlement_metadata_rows(root)
        entries = [*intents, *receipts]
        return {
            "graph_proof": graph_proof,
            "intents": [
                _public_metadata_row(entry, now=measured_now) for entry in intents
            ],
            "receipts": [
                _public_metadata_row(entry, now=measured_now) for entry in receipts
            ],
            "cleanup_candidates": _metadata_cleanup_candidates(
                entries,
                published,
                now=measured_now,
                retention_seconds=retention_seconds,
                graph_proof_complete=graph_proof["state"] == "complete",
            ),
            "counts": {
                "intents": len(intents),
                "receipts": len(receipts),
                "published": sum(
                    entry["state"] == "published" for entry in entries
                ),
                "stale_intents": sum(
                    entry["state"] == "stale_intent" for entry in intents
                ),
                "retained_receipts": sum(
                    entry["state"] == "retained_receipt" for entry in receipts
                ),
                "cleanup_candidates": len(
                    _metadata_cleanup_candidates(
                        entries,
                        published,
                        now=measured_now,
                        retention_seconds=retention_seconds,
                        graph_proof_complete=graph_proof["state"] == "complete",
                    )
                ),
            },
        }


def _normalise_prune_targets(value: Any) -> tuple[str, ...]:
    """Require a literal, canonical list of exact host-metadata targets."""

    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)) or not value:
        raise SettlementError("PIPELINE_SETTLEMENT_PRUNE_TARGETS_REQUIRED")
    targets = tuple(value)
    if any(not isinstance(target, str) for target in targets):
        raise SettlementError("PIPELINE_SETTLEMENT_PRUNE_TARGET_INVALID")
    if targets != tuple(sorted(targets)) or len(set(targets)) != len(targets):
        raise SettlementError("PIPELINE_SETTLEMENT_PRUNE_TARGETS_NOT_CANONICAL")
    for target in targets:
        try:
            kind, name, digest = target.split(":", 2)
        except ValueError as exc:
            raise SettlementError("PIPELINE_SETTLEMENT_PRUNE_TARGET_INVALID") from exc
        if (
            kind not in {"intent", "receipt"}
            or not name.endswith(".json")
            or Path(name).name != name
            or "/" in name
            or "\\" in name
        ):
            raise SettlementError("PIPELINE_SETTLEMENT_PRUNE_TARGET_INVALID")
        _require_sha256(digest, "PRUNE_TARGET_DIGEST")
    return targets


def _require_prune_confirmation(targets: tuple[str, ...], confirmation: Any) -> None:
    if not isinstance(confirmation, str) or confirmation != ",".join(targets):
        raise SettlementError("PIPELINE_SETTLEMENT_PRUNE_CONFIRMATION_REQUIRED")


def _preflight_settlement_metadata_cleanup(
    root: Path | str,
    *,
    retention_seconds: int,
    target_ids: Any,
    confirmation: Any,
    now: float | None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Bind a prune request to graph proof, age and exact file identity."""

    if (
        not isinstance(retention_seconds, int)
        or isinstance(retention_seconds, bool)
        or retention_seconds < 0
    ):
        raise SettlementError("PIPELINE_SETTLEMENT_RETENTION_INVALID")
    targets = _normalise_prune_targets(target_ids)
    _require_prune_confirmation(targets, confirmation)
    measured_now = time.time() if now is None else now
    intents, receipts, published, graph_proof = _settlement_metadata_rows(root)
    if graph_proof["state"] != "complete":
        raise SettlementUnavailableError("PIPELINE_SETTLEMENT_GRAPH_UNAVAILABLE")
    entries = [*intents, *receipts]
    candidate_rows = _metadata_cleanup_candidates(
        entries,
        published,
        now=measured_now,
        retention_seconds=retention_seconds,
        graph_proof_complete=True,
    )
    candidates_by_target = {
        row["target_id"]: row for row in candidate_rows
    }
    entries_by_target = {
        _metadata_target_id(entry): entry
        for entry in entries
        if (
            entry["state"] == "stale_intent"
            or (
                entry["state"] in {"published", "retained_receipt"}
                and entry.get("intent_digest") in published
            )
        )
        and isinstance(entry.get("modified_at_epoch"), float)
    }
    known_entries_by_target = {
        _metadata_target_id(entry): entry
        for entry in entries
        if isinstance(entry.get("intent_digest"), str)
    }
    selected: list[dict[str, Any]] = []
    selected_rows: list[dict[str, Any]] = []
    for target in targets:
        entry = entries_by_target.get(target)
        candidate = candidates_by_target.get(target)
        if entry is None and target not in known_entries_by_target:
            # A retry after a completed unlink is a safe no-op. The literal
            # target/confirmation are still checked before this answer, and
            # no wildcard can turn an absent target into a broad selector.
            selected_rows.append({"target_id": target, "state": "already_absent"})
            continue
        if entry is None or candidate is None:
            raise SettlementError("PIPELINE_SETTLEMENT_PRUNE_TARGET_NOT_ELIGIBLE")
        selected.append(entry)
        selected_rows.append(candidate)
    return selected, selected_rows


def preflight_settlement_metadata_cleanup(
    root: Path | str,
    *,
    retention_seconds: int,
    target_ids: Sequence[str],
    confirmation: str,
    now: float | None = None,
) -> dict[str, Any]:
    """Report the exact confirmed metadata files a prune would remove."""

    with _settlement_metadata_lock(root):
        _entries, rows = _preflight_settlement_metadata_cleanup(
            root,
            retention_seconds=retention_seconds,
            target_ids=target_ids,
            confirmation=confirmation,
            now=now,
        )
        return {"targets": rows, "mutation": "not_performed"}


def _metadata_identity_is_current(entry: Mapping[str, Any]) -> tuple[bool, int]:
    path = entry["path"]
    assert isinstance(path, Path)
    try:
        if not path.is_file() or path.is_symlink():
            return False, 0
        stat_result = path.stat()
    except FileNotFoundError:
        return False, 0
    except OSError as exc:
        raise SettlementError("PIPELINE_SETTLEMENT_METADATA_UNWRITABLE") from exc
    identity = (
        stat_result.st_dev,
        stat_result.st_ino,
        stat_result.st_mtime_ns,
        stat_result.st_size,
    )
    return identity == entry.get("_metadata_identity"), stat_result.st_size


def cleanup_settlement_metadata(
    root: Path | str,
    *,
    retention_seconds: int,
    target_ids: Sequence[str],
    confirmation: str,
    now: float | None = None,
) -> dict[str, Any]:
    """Remove only a literally confirmed, graph-proven metadata target list."""

    require_sidecar_write_owner(root)
    with _settlement_metadata_lock(root):
        # A handoff can change while the CLI waits for the metadata lock. Check
        # it again at the last possible boundary before reading or unlinking
        # common-dir state.
        require_sidecar_write_owner(root)
        entries, rows = _preflight_settlement_metadata_cleanup(
            root,
            retention_seconds=retention_seconds,
            target_ids=target_ids,
            confirmation=confirmation,
            now=now,
        )
        sizes: dict[str, int] = {}
        for entry in entries:
            current, size = _metadata_identity_is_current(entry)
            if not current:
                raise SettlementError("PIPELINE_SETTLEMENT_METADATA_TARGET_CHANGED")
            sizes[_metadata_target_id(entry)] = size
        deleted_files = 0
        deleted_bytes = 0
        touched_directories: set[Path] = set()
        for entry in entries:
            # The shared lock serializes all cooperative writers. Re-check the
            # exact inode/mtime/size immediately before unlink as a second
            # fail-closed boundary for a local replacement that bypassed that
            # lock after the initial all-target census.
            current, _size = _metadata_identity_is_current(entry)
            if not current:
                raise SettlementError("PIPELINE_SETTLEMENT_METADATA_TARGET_CHANGED")
            path = entry["path"]
            assert isinstance(path, Path)
            try:
                path.unlink()
            except FileNotFoundError as exc:
                raise SettlementError(
                    "PIPELINE_SETTLEMENT_METADATA_TARGET_CHANGED"
                ) from exc
            except OSError as exc:
                raise SettlementError(
                    "PIPELINE_SETTLEMENT_METADATA_UNWRITABLE"
                ) from exc
            deleted_files += 1
            deleted_bytes += sizes[_metadata_target_id(entry)]
            touched_directories.add(path.parent)
        for directory in sorted(touched_directories):
            _fsync_directory(directory)
        return {
            "deleted_files": deleted_files,
            "deleted_bytes": deleted_bytes,
            "skipped_changed": 0,
            "targets": rows,
        }


def settle_pipeline_invocation(
    root: Path | str,
    event: dict[str, Any],
    expected_heads: Any,
    *,
    invocation_id: str,
) -> SettlementResult:
    """Verify the prepared finalisation and return an event ready to publish.

    No graph event is written here.  The caller must run its usual schema seal,
    frontier CAS and sidecar publication with :attr:`SettlementResult.event`.
    A durable receipt written before that publication makes a process crash in
    this gap deterministic: the exact clean commit can be resumed, while every
    different state is refused.
    """

    require_sidecar_write_owner(root)
    normalized_invocation = _require_invocation_id(invocation_id)
    with _settlement_metadata_lock(root):
        # A linked-worktree handoff is mutable host state. Re-check it after
        # waiting so a former owner cannot turn a stale grant into a receipt.
        require_sidecar_write_owner(root)
        intent = _validate_intent(
            _read_immutable_json(
                _intent_path(root, normalized_invocation),
                missing="PIPELINE_SETTLEMENT_INTENT_MISSING",
            )
        )
        if intent["invocation_id"] != normalized_invocation:
            raise SettlementError("PIPELINE_SETTLEMENT_INTENT_INVOCATION_MISMATCH")
        normalized_heads = _normalise_heads(expected_heads)
        expected_ref_set = intent["expected_ref_set"]
        base_head, _base_tree = _require_one_checkout_ref_set_for_settlement(
            root, expected_ref_set
        )
        _require_clean_tree(root)
        result_ref_set, result_head, _result_tree = _result_ref_set(
            root, expected_ref_set
        )
        _require_direct_child(root, base_head, result_head)
        changed_paths = _changed_paths(root, base_head, result_head)
        _require_only_allowed_paths(changed_paths, intent["allowed_paths"])
        _require_document_blobs(
            root, result_head, intent["document_bindings"], changed_paths
        )
        output_event = _normalise_event(
            event,
            expected_ref_set=expected_ref_set,
            result_ref_set=result_ref_set,
            expected_heads=normalized_heads,
            invocation_id=normalized_invocation,
            intent_digest=intent["intent_digest"],
            document_bindings=intent["document_bindings"],
        )
        body = _receipt_without_digest(
            invocation_id=normalized_invocation,
            intent=intent,
            expected_heads=normalized_heads,
            result_ref_set=result_ref_set,
            changed_paths=changed_paths,
            event=output_event,
        )
        candidate_receipt = {**body, "receipt_digest": _sha256(body)}
        stored = _write_immutable_json(
            _receipt_path(root, intent["intent_digest"]),
            candidate_receipt,
            conflict="PIPELINE_SETTLEMENT_RESUME_MISMATCH",
        )
        receipt = _validate_receipt(stored)
        return SettlementResult(event=output_event, receipt=receipt)


def _require_one_checkout_ref_set_for_settlement(
    root: Path | str, expected_ref_set: list[dict[str, str]]
) -> tuple[str, str]:
    """Validate the pinned base objects without requiring the checkout at base.

    Preparation compares ``HEAD`` to the expected source.  At settlement the
    checkout has intentionally advanced, so only the exact base object shape
    and repository/component scope can be checked here before ancestry does
    the comparison to the current ``HEAD``.
    """

    repo_ids = {item["repo_id"] for item in expected_ref_set}
    if len(repo_ids) != 1:
        raise SettlementError("PIPELINE_SETTLEMENT_MULTI_REPOSITORY_UNSUPPORTED")
    heads = {item["head"][4:] for item in expected_ref_set}
    trees = {item["tree"][9:] for item in expected_ref_set}
    if len(heads) != 1:
        raise SettlementError("PIPELINE_SETTLEMENT_MULTI_HEAD_UNSUPPORTED")
    if len(trees) != 1:
        raise SettlementError("PIPELINE_SETTLEMENT_MULTI_TREE_UNSUPPORTED")
    base_head = next(iter(heads))
    base_tree = next(iter(trees))
    object_check = _git(
        root, "rev-parse", "--verify", f"{base_head}^{{commit}}", check=False
    )
    if object_check.returncode != 0:
        raise SettlementError("PIPELINE_SETTLEMENT_EXPECTED_REF_UNAVAILABLE")
    actual_base_tree = _git_text(root, "rev-parse", f"{base_head}^{{tree}}")
    if actual_base_tree != base_tree:
        raise SettlementError("PIPELINE_SETTLEMENT_EXPECTED_REF_TREE_MISMATCH")
    expected_digest = _ref_content_digest(base_head, base_tree)
    if any(item["content_digest"] != expected_digest for item in expected_ref_set):
        raise SettlementError("PIPELINE_SETTLEMENT_EXPECTED_REF_DIGEST_MISMATCH")
    return base_head, base_tree


__all__ = [
    "SettlementError",
    "SettlementUnavailableError",
    "SettlementResult",
    "cleanup_settlement_metadata",
    "preflight_settlement_metadata_cleanup",
    "prepare_pipeline_settlement",
    "settlement_metadata_inventory",
    "settle_pipeline_invocation",
]
