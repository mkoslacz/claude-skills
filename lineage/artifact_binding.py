"""Immutable artifact-document bindings and their governed corrections.

An artifact's identity is deliberately larger than its document locator.  The
artifact ID, producing run, semantic ``ref_set`` and content digest describe
what was produced; ``document_ref`` and ``document_ref_set`` only say where
the already-finalized bytes can be retrieved.  A historical locator can be
wrong without making it safe to rewrite the event that recorded it.

This module therefore keeps the original registration visible and permits an
append-only correction relation.  The relation repeats every immutable
identity field and is accepted only after the replacement locator's raw Git
blob hashes to the artifact's existing digest.  Projection can then expose the
original and effective bindings without pretending the original event changed.
"""

from __future__ import annotations

import copy
import subprocess
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from .digests import sha256_bytes
from .git_head import _isolated_git_environment
from .locator import bind_document_ref, parse_document_ref
from .schema import (
    GraphError,
    LedgerError,
    _error,
    ref_sets_equal,
    require_id,
    validate_digest,
    validate_document_ref,
    validate_ref_set,
)

if TYPE_CHECKING:  # pragma: no cover - import-cycle hygiene only.
    from .model import Graph


ARTIFACT_BINDING_CORRECTION_EVENT = "artifact_bindings_corrected"

_CORRECTION_FIELDS = frozenset(
    {
        "artifact_id",
        "run_id",
        "ref_set",
        "content_digest",
        "previous_document_ref",
        "previous_document_ref_set",
        "document_ref",
        "document_ref_set",
    }
)
_GIT_TIMEOUT_SECONDS = 10


@dataclass(frozen=True)
class BoundDocumentBytes:
    """The only outcomes of resolving one bound locator in a checkout.

    ``missing_at_bound_revision`` is deliberately separate from a missing
    checkout/repository.  The first says the repository and exact revision are
    available but the claimed path is absent there; the second says this host
    cannot establish the repository/revision at all.  Neither is inferred from
    a mutable working-tree path.
    """

    status: str
    raw_bytes: bytes | None = None


def initial_artifact_binding(
    artifact: Mapping[str, Any], *, document_ref_set_explicit: bool
) -> dict[str, Any]:
    """Materialize the immutable original/effective binding for one artifact."""

    original = {
        "document_ref": artifact["document_ref"],
        "document_ref_set": copy.deepcopy(artifact["document_ref_set"]),
    }
    return {
        "original_binding": original,
        "effective_binding": copy.deepcopy(original),
        "original_document_ref_set_explicit": document_ref_set_explicit,
        "correction_event_ids": [],
    }


def binding_uses_bound_revision(binding: Mapping[str, Any]) -> bool:
    """Whether this binding is governed by a committed document revision.

    Pre-cutover events did not carry ``document_ref_set``.  Their immutable
    historical facts remain readable through the former worktree check rather
    than being retroactively called a failed Git binding.  Any explicit modern
    binding, or any later correction, must resolve raw bytes at its exact
    revision.
    """

    return bool(binding.get("original_document_ref_set_explicit")) or bool(
        binding.get("correction_event_ids")
    )


def artifact_binding_projection(graph: Graph, artifact_id: str) -> dict[str, Any]:
    """Return one stable, read-only original/effective binding projection."""

    normalized_id = require_id(artifact_id, "artifact_id")
    artifact = graph._artifact(normalized_id)
    binding = graph.artifact_bindings.get(normalized_id)
    if binding is None:  # Defensive for a projection built from an older object.
        binding = initial_artifact_binding(artifact, document_ref_set_explicit=False)
    return {
        "artifact_id": normalized_id,
        "run_id": artifact["run_id"],
        "ref_set": copy.deepcopy(artifact["ref_set"]),
        "content_digest": artifact["content_digest"],
        "original_binding": copy.deepcopy(binding["original_binding"]),
        "effective_binding": copy.deepcopy(binding["effective_binding"]),
        "correction_event_ids": list(binding["correction_event_ids"]),
    }


def _repository_keys(graph: Graph) -> dict[str, str]:
    return {
        repo_id: repository["repo_key"]
        for repo_id, repository in graph.repositories.items()
    }


def _correction_binding(value: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "document_ref": value["document_ref"],
        "document_ref_set": copy.deepcopy(value["document_ref_set"]),
    }


def _normalise_correction(graph: Graph, value: Any, *, index: int) -> dict[str, Any]:
    """Validate one relation against the currently effective artifact state."""

    label = f"artifact_binding_corrections[{index}]"
    if not isinstance(value, dict) or set(value) != _CORRECTION_FIELDS:
        raise _error("ARTIFACT_BINDING_CORRECTION_INVALID")
    artifact_id = require_id(value.get("artifact_id"), f"{label}.artifact_id")
    artifact = graph._artifact(artifact_id)
    if value.get("run_id") != artifact["run_id"]:
        raise _error("ARTIFACT_BINDING_CORRECTION_RUN_MISMATCH")
    semantic_ref_set = validate_ref_set(value.get("ref_set"), f"{label}.ref_set")
    if not ref_sets_equal(semantic_ref_set, artifact["ref_set"]):
        raise _error("ARTIFACT_BINDING_CORRECTION_SEMANTIC_REF_MISMATCH")
    content_digest = validate_digest(
        value.get("content_digest"), f"{label}.content_digest"
    )
    if content_digest != artifact["content_digest"]:
        raise _error("ARTIFACT_BINDING_CORRECTION_DIGEST_IDENTITY_MISMATCH")

    prior_document_ref = validate_document_ref(
        value.get("previous_document_ref"), f"{label}.previous_document_ref"
    )
    prior_document_ref_set = validate_ref_set(
        value.get("previous_document_ref_set"),
        f"{label}.previous_document_ref_set",
    )
    binding = graph.artifact_bindings.get(artifact_id)
    if binding is None:
        raise _error(f"MISSING_REF:artifact_binding:{artifact_id}")
    effective = binding["effective_binding"]
    if prior_document_ref != effective["document_ref"]:
        raise _error("ARTIFACT_BINDING_CORRECTION_PREVIOUS_DOCUMENT_REF_MISMATCH")
    if not ref_sets_equal(prior_document_ref_set, effective["document_ref_set"]):
        raise _error("ARTIFACT_BINDING_CORRECTION_PREVIOUS_DOCUMENT_REF_SET_MISMATCH")

    document_ref = validate_document_ref(
        value.get("document_ref"), f"{label}.document_ref"
    )
    document_ref_set = validate_ref_set(
        value.get("document_ref_set"), f"{label}.document_ref_set"
    )
    graph._require_registered_ref_set(document_ref_set, f"{label}.document_ref_set")
    bind_document_ref(
        document_ref,
        f"{label}.document_ref",
        ref_set=document_ref_set,
        repo_keys_by_repo_id=_repository_keys(graph),
    )
    if document_ref == prior_document_ref and ref_sets_equal(
        document_ref_set, prior_document_ref_set
    ):
        raise _error("ARTIFACT_BINDING_CORRECTION_NO_CHANGE")
    return {
        "artifact_id": artifact_id,
        "run_id": artifact["run_id"],
        "ref_set": semantic_ref_set,
        "content_digest": content_digest,
        "previous_document_ref": prior_document_ref,
        "previous_document_ref_set": prior_document_ref_set,
        "document_ref": document_ref,
        "document_ref_set": document_ref_set,
    }


def normalise_artifact_binding_corrections(
    graph: Graph,
    payload: Any,
    *,
    require_scope: bool,
) -> list[dict[str, Any]]:
    """Validate a non-empty, duplicate-free correction batch before applying it."""

    if not isinstance(payload, dict) or set(payload) != {"corrections"}:
        raise _error("ARTIFACT_BINDING_CORRECTIONS_REQUIRED")
    raw_corrections = payload.get("corrections")
    if not isinstance(raw_corrections, list) or not raw_corrections:
        raise _error("ARTIFACT_BINDING_CORRECTIONS_REQUIRED")
    normalized: list[dict[str, Any]] = []
    seen: set[str] = set()
    expected_scope: set[tuple[str, str]] = set()
    for index, raw in enumerate(raw_corrections):
        correction = _normalise_correction(graph, raw, index=index)
        artifact_id = correction["artifact_id"]
        if artifact_id in seen:
            raise _error(f"DUPLICATE_ARTIFACT_BINDING_CORRECTION:{artifact_id}")
        seen.add(artifact_id)
        expected_scope.update(
            (ref["repo_id"], ref["component"]) for ref in correction["document_ref_set"]
        )
        normalized.append(correction)
    if require_scope:
        actual_scope = {
            (item["repo_id"], item["component"])
            for item in getattr(graph, "_active_scope", ())
        }
        if actual_scope != expected_scope:
            raise _error("ARTIFACT_BINDING_CORRECTION_SCOPE_MISMATCH")
    return normalized


def apply_artifact_binding_corrections(graph: Graph, payload: Any) -> None:
    """Apply one replayed relation after all of its members validated together."""

    corrections = normalise_artifact_binding_corrections(
        graph, payload, require_scope=True
    )
    event_id = graph.active_event_id
    if not isinstance(event_id, str):  # The dispatcher always supplies it.
        raise _error("ARTIFACT_BINDING_CORRECTION_EVENT_ID_REQUIRED")
    for correction in corrections:
        binding = graph.artifact_bindings[correction["artifact_id"]]
        binding["effective_binding"] = _correction_binding(correction)
        binding["correction_event_ids"].append(event_id)


def _locator_is_bound_to_ref_set(
    *,
    locator_repo_key: str,
    locator_revision: str,
    document_ref_set: Sequence[Mapping[str, Any]],
    repo_keys_by_repo_id: Mapping[str, str],
) -> bool:
    for ref in document_ref_set:
        repo_id = ref.get("repo_id")
        if not isinstance(repo_id, str):
            continue
        if (
            repo_keys_by_repo_id.get(repo_id) == locator_repo_key
            and ref.get("head") == locator_revision
        ):
            return True
    return False


def _git(root: Path | str, *args: str) -> subprocess.CompletedProcess[bytes] | None:
    """Run a bounded local Git read without inherited repository redirection."""

    try:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=_GIT_TIMEOUT_SECONDS,
            env=_isolated_git_environment(),
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def read_bound_document_bytes(
    root: Path | str,
    *,
    document_ref: str,
    document_ref_set: Sequence[Mapping[str, Any]],
    repo_keys_by_repo_id: Mapping[str, str],
    checkout_repository_keys: Iterable[str],
) -> BoundDocumentBytes:
    """Read raw artifact bytes from the locator's immutable Git revision.

    The read refuses to fall back to the worktree.  A path can be present and
    even have matching bytes there while being absent from the revision the
    artifact claims; calling that verified would erase the very failure this
    relation exists to make visible.
    """

    locator = parse_document_ref(document_ref, "document_ref")
    if locator.repo_key not in set(checkout_repository_keys):
        return BoundDocumentBytes("unavailable_repository")
    if not _locator_is_bound_to_ref_set(
        locator_repo_key=locator.repo_key,
        locator_revision=locator.revision,
        document_ref_set=document_ref_set,
        repo_keys_by_repo_id=repo_keys_by_repo_id,
    ):
        return BoundDocumentBytes("unavailable_repository")
    if not locator.revision.startswith("git:"):
        return BoundDocumentBytes("unavailable_repository")
    revision = locator.revision.removeprefix("git:")
    inside = _git(root, "rev-parse", "--is-inside-work-tree")
    if inside is None or inside.returncode != 0 or inside.stdout.strip() != b"true":
        return BoundDocumentBytes("unavailable_repository")
    commit = _git(root, "cat-file", "-e", f"{revision}^{{commit}}")
    if commit is None or commit.returncode != 0:
        return BoundDocumentBytes("unavailable_repository")
    shown = _git(root, "show", f"{revision}:{locator.path}")
    if shown is None:
        return BoundDocumentBytes("unavailable_repository")
    if shown.returncode != 0:
        return BoundDocumentBytes("missing_at_bound_revision")
    return BoundDocumentBytes("bytes", shown.stdout)


def verify_artifact_binding_corrections_at_revision(
    root: Path | str, graph: Graph, payload: Any
) -> list[dict[str, Any]]:
    """Run the dedicated writer's external raw-byte proof under its CAS lock."""

    corrections = normalise_artifact_binding_corrections(
        graph, payload, require_scope=False
    )
    checkout_keys = (
        frozenset(repository["repo_key"] for repository in graph.repositories.values())
        if len(graph.repositories) == 1
        else frozenset()
    )
    repository_keys = _repository_keys(graph)
    for correction in corrections:
        resolved = read_bound_document_bytes(
            root,
            document_ref=correction["document_ref"],
            document_ref_set=correction["document_ref_set"],
            repo_keys_by_repo_id=repository_keys,
            checkout_repository_keys=checkout_keys,
        )
        artifact_id = correction["artifact_id"]
        if resolved.status == "unavailable_repository":
            raise LedgerError(
                f"ARTIFACT_BINDING_CORRECTION_REPOSITORY_UNAVAILABLE:{artifact_id}"
            )
        if resolved.status == "missing_at_bound_revision":
            raise GraphError(
                "ARTIFACT_BINDING_CORRECTION_DOCUMENT_MISSING_AT_BOUND_REVISION:"
                + artifact_id
            )
        assert resolved.raw_bytes is not None
        if sha256_bytes(resolved.raw_bytes) != correction["content_digest"]:
            raise GraphError(
                f"ARTIFACT_BINDING_CORRECTION_DIGEST_MISMATCH:{artifact_id}"
            )
    return corrections


def append_artifact_binding_correction_batch(
    root: Path | str,
    event: dict[str, Any],
    expected_heads: Iterable[str] | str | None,
) -> dict[str, Any]:
    """Use the model-owned CAS writer for a byte-verified correction batch."""

    # Kept as a public route in this focused module, while the model retains the
    # only direct access to its private append primitive.
    from .model import append_artifact_binding_correction_batch as append

    return append(root, event, expected_heads)


def append_artifact_binding_corrections(
    root: Path | str,
    event: dict[str, Any],
    expected_heads: Iterable[str] | str | None,
) -> dict[str, Any]:
    """Compatibility spelling for the one bounded correction-batch route."""

    return append_artifact_binding_correction_batch(root, event, expected_heads)


__all__ = [
    "ARTIFACT_BINDING_CORRECTION_EVENT",
    "BoundDocumentBytes",
    "append_artifact_binding_correction_batch",
    "append_artifact_binding_corrections",
    "apply_artifact_binding_corrections",
    "artifact_binding_projection",
    "binding_uses_bound_revision",
    "initial_artifact_binding",
    "normalise_artifact_binding_corrections",
    "read_bound_document_bytes",
    "verify_artifact_binding_corrections_at_revision",
]
