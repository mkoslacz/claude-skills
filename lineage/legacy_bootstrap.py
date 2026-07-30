"""Fail-closed cutover for a recognized pre-hardening V4 ledger.

The first V4 rollout tightened the payload required for integration receipts and
attempt progress.  A repository that wrote the earlier shape cannot be repaired
by appending a later proof: an immutable descendant cannot make a malformed
ancestor true.  This module therefore implements a *cutover*, not a repair.

It validates and archives the old event bytes, creates a fresh two-event V4
root from a current snapshot, and requires a new real root review afterwards.
No historical run, artifact, case, attempt, proof, verification, or release
state is imported into the new graph.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
from pathlib import Path
from typing import Any

from .model import (
    LOCK_FILE,
    GraphError,
    LedgerError,
    _acquire_local_lock,
    _expected_initialization_events,
    _matches_event_filename,
    _release_local_lock,
    _topological_order,
    _write_event_file,
    build_graph,
    canonical_json,
    events_path,
    legacy_bootstrap_lock_path,
    legacy_bootstrap_transaction_path,
    load_graph,
    ref_sets_equal,
    require_id,
    require_string,
    seal_event,
    sha256,
    validate_document_ref,
    validate_digest,
    validate_envelope,
    validate_ref_set,
)
from .snapshot import SnapshotError, canonical_exclusions, verify_snapshot


LEGACY_PROFILE = "v4-pre-hardening-2026-07"
LEGACY_BOOTSTRAP_SCHEMA = "review-lineage/v4-legacy-bootstrap"
LEGACY_RECEIPT_SCHEMA = "review-lineage/v4-legacy-bootstrap-receipt"
LEGACY_DIRECTORY_NAME = "legacy"
LEGACY_STAGE_PREFIX = ".legacy-bootstrap-stage-"
LEGACY_DETACHED_VERIFY_MODE = "detached-legacy-verification"

# A detached assessment is deliberately narrower than a V4 continuation.  The
# receipt must prove that all of these kinds of continuity were abandoned at
# cutover before an old guide may even be read as historical input.
_ARCHIVE_ONLY_NOT_RECONSTRUCTED = frozenset(
    {
        "integration_proof",
        "attempt_continuity",
        "guide_continuity",
        "verification",
        "deployment",
        "live_verification",
        "verified_resolved",
    }
)
_DETACHED_VERIFY_NOT_RECONSTRUCTED = frozenset(
    {
        "guide_continuity",
        "attempt_continuity",
        "verification",
        "verified_resolved",
    }
)


def _contains_required_boundary(raw: Any, required: frozenset[str]) -> bool:
    """Accept only a string list; malformed receipts must not escape as TypeError."""

    return (
        isinstance(raw, list)
        and all(isinstance(item, str) for item in raw)
        and required.issubset(set(raw))
    )


def _ref_scope(ref_set: list[dict[str, Any]]) -> set[tuple[str, str]]:
    """Compare identity/component scope without treating an old head as current."""

    return {(ref["repo_id"], ref["component"]) for ref in ref_set}


_PROOF_FIELDS = (
    "integration_proof_run_id",
    "integration_proof_artifact_id",
    "integration_proof_digest",
)
_PROGRESS_FIELDS = ("case_ids", "evidence_state", "evidence_digest", "result_ref_set")
_KNOWN_LEGACY_EVENT_TYPES = frozenset(
    {
        "project_registered",
        "repository_registered",
        "repository_component_registered",
        "run_recorded",
        "artifact_registered",
        "review_ingested",
        "review_merged",
        "case_opened",
        "case_related",
        "observation_recorded",
        "attempt_started",
        "attempt_progressed",
        "integration_recorded",
        "reconciliation_recorded",
        "verification_recorded",
        "case_outcome_recorded",
        "release_recorded",
    }
)


def lineage_directory(root: Path | str) -> Path:
    return events_path(root).parent.parent


def _legacy_root(root: Path | str) -> Path:
    return lineage_directory(root) / LEGACY_DIRECTORY_NAME


def _archive_id(ledger_digest: str) -> str:
    return "legacy_v4_" + ledger_digest.removeprefix("sha256:")[:24]


def _archive_directory(root: Path | str, archive_id: str) -> Path:
    return _legacy_root(root) / archive_id


def _archive_v4_directory(root: Path | str, archive_id: str) -> Path:
    return _archive_directory(root, archive_id) / "v4"


def _stage_v4_directory(root: Path | str, migration_id: str) -> Path:
    return lineage_directory(root) / f"{LEGACY_STAGE_PREFIX}{migration_id}"


def _raw_digest(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def _json_bytes(value: dict[str, Any]) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")


def _events_equal(left: list[dict[str, Any]], right: list[dict[str, Any]]) -> bool:
    """Compare a batch by immutable event identity, never directory order."""

    if len(left) != len(right):
        return False
    left_by_id = {event.get("event_id"): event for event in left}
    right_by_id = {event.get("event_id"): event for event in right}
    return (
        len(left_by_id) == len(left)
        and len(right_by_id) == len(right)
        and set(left_by_id) == set(right_by_id)
        and all(
            canonical_json(left_by_id[event_id])
            == canonical_json(right_by_id[event_id])
            for event_id in left_by_id
        )
    )


def _fsync_directory(path: Path) -> None:
    try:
        descriptor = os.open(path, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    except OSError as exc:
        raise LedgerError("LEGACY_BOOTSTRAP_DIRECTORY_SYNC_FAILED") from exc


def _write_new_bytes(path: Path, body: bytes, *, label: str) -> None:
    """Create one durable sidecar without overwriting an existing receipt."""

    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        try:
            existing = path.read_bytes()
        except OSError as exc:
            raise LedgerError(f"{label}_UNREADABLE") from exc
        if existing != body:
            # The FileExistsError that led here is the expected path, not the
            # cause: the real error is that the bytes already on disk disagree.
            raise LedgerError(f"{label}_CONFLICT") from None
        return
    except OSError as exc:
        raise LedgerError(f"{label}_UNWRITABLE") from exc
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(body)
            handle.flush()
            os.fsync(handle.fileno())
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    _fsync_directory(path.parent)


def _replace_journal(root: Path | str, journal: dict[str, Any]) -> None:
    path = legacy_bootstrap_transaction_path(root)
    body = _json_bytes(journal)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = (
        path.parent
        / f".{path.name}.{os.getpid()}.{hashlib.sha256(body).hexdigest()[:12]}.tmp"
    )
    try:
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(body)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        _fsync_directory(path.parent)
    except OSError as exc:
        temporary.unlink(missing_ok=True)
        raise LedgerError("LEGACY_BOOTSTRAP_JOURNAL_UNWRITABLE") from exc


def _delete_journal(root: Path | str) -> None:
    path = legacy_bootstrap_transaction_path(root)
    try:
        path.unlink()
        _fsync_directory(path.parent)
    except FileNotFoundError:
        return
    except OSError as exc:
        raise LedgerError("LEGACY_BOOTSTRAP_JOURNAL_CLEANUP_FAILED") from exc


def _read_event_records(
    events_directory: Path,
) -> tuple[list[dict[str, Any]], list[dict[str, str]], str]:
    if not events_directory.exists():
        raise LedgerError("LEGACY_LEDGER_UNAVAILABLE")
    files = sorted(path for path in events_directory.glob("*.json") if path.is_file())
    if not files:
        raise LedgerError("LEGACY_LEDGER_UNAVAILABLE")
    records: list[dict[str, Any]] = []
    indexed: dict[str, dict[str, Any]] = {}
    for path in files:
        try:
            raw_bytes = path.read_bytes()
            raw = json.loads(raw_bytes.decode("utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise LedgerError(f"UNREADABLE_EVENT:{path.name}") from exc
        event = validate_envelope(raw)
        if not _matches_event_filename(path, event["event_digest"]):
            raise LedgerError(f"EVENT_FILENAME_DIGEST_MISMATCH:{path.name}")
        if event["event_id"] in indexed:
            raise GraphError(f"DUPLICATE_ID:event:{event['event_id']}")
        indexed[event["event_id"]] = event
        records.append(
            {
                "event": event,
                "filename": path.name,
                "file_digest": _raw_digest(raw_bytes),
            }
        )
    _topological_order(indexed)
    roots = [record["event"] for record in records if not record["event"]["parents"]]
    if len(roots) != 1 or roots[0]["event_type"] != "project_registered":
        raise GraphError("LEGACY_EVENT_ROOT_INVALID")
    inventory = sorted(
        [
            {
                "event_id": record["event"]["event_id"],
                "event_digest": record["event"]["event_digest"],
                "file_digest": record["file_digest"],
            }
            for record in records
        ],
        key=lambda item: item["event_id"],
    )
    ledger_digest = sha256(
        {
            "schema": "review-lineage/v4-legacy-event-inventory",
            "events": inventory,
        }
    )
    return records, inventory, ledger_digest


def _require_list(value: Any, label: str) -> list[Any]:
    if not isinstance(value, list):
        raise GraphError(f"MISSING_REF:{label}")
    return value


def _classify_legacy_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    proofless_integrations: list[dict[str, str]] = []
    minimal_progresses: list[dict[str, str]] = []
    for record in records:
        event = record["event"]
        event_type = event["event_type"]
        if event_type not in _KNOWN_LEGACY_EVENT_TYPES:
            raise GraphError(f"UNKNOWN_LEGACY_EVENT_TYPE:{event_type}")
        payload = event["payload"]
        if event_type == "integration_recorded":
            present = [field for field in _PROOF_FIELDS if field in payload]
            if present and len(present) != len(_PROOF_FIELDS):
                raise GraphError("PARTIAL_LEGACY_INTEGRATION_PROOF")
            if not present:
                # This is the exact older shape.  Validate its remaining
                # immutable fields so a random proofless object cannot be
                # treated as a recognized historic profile.
                require_string(payload.get("operation"), "legacy.integration.operation")
                validate_ref_set(
                    payload.get("expected_head_set"),
                    "legacy.integration.expected_head_set",
                )
                validate_ref_set(
                    payload.get("result_ref_set"), "legacy.integration.result_ref_set"
                )
                _require_list(
                    payload.get("attempt_ids"), "legacy.integration.attempt_ids"
                )
                _require_list(payload.get("case_ids"), "legacy.integration.case_ids")
                _require_list(
                    payload.get("attempt_source_ref_sets"),
                    "legacy.integration.attempt_source_ref_sets",
                )
                proofless_integrations.append(
                    {
                        "event_id": event["event_id"],
                        "event_digest": event["event_digest"],
                        "reason": "LEGACY_PROOFLESS_INTEGRATION",
                    }
                )
        elif event_type == "attempt_progressed":
            present = [field for field in _PROGRESS_FIELDS if field in payload]
            if present and len(present) != len(_PROGRESS_FIELDS):
                raise GraphError("PARTIAL_LEGACY_ATTEMPT_PROGRESS")
            if not present:
                if set(payload) != {"attempt_id", "work_state"}:
                    raise GraphError("UNKNOWN_LEGACY_ATTEMPT_PROGRESS_SHAPE")
                require_id(
                    payload.get("attempt_id"), "legacy.attempt_progressed.attempt_id"
                )
                require_string(
                    payload.get("work_state"), "legacy.attempt_progressed.work_state"
                )
                minimal_progresses.append(
                    {
                        "event_id": event["event_id"],
                        "event_digest": event["event_digest"],
                        "reason": "LEGACY_MINIMAL_ATTEMPT_PROGRESS",
                    }
                )
    # The old writer emitted both omissions.  Requiring the pair avoids
    # treating a newly hand-crafted proofless integration as a legacy profile.
    if not proofless_integrations or not minimal_progresses:
        raise GraphError("LEGACY_PROFILE_NOT_RECOGNIZED")
    return {
        "legacy_profile": LEGACY_PROFILE,
        "recognized_gaps": [*proofless_integrations, *minimal_progresses],
    }


def _compatibility_identifier(prefix: str, event_id: str) -> str:
    """Make a deterministic ID for an in-memory compatibility projection."""

    return (
        prefix
        + hashlib.sha256((prefix + ":" + event_id).encode("utf-8")).hexdigest()[:24]
    )


def _legacy_attempt_inputs(
    records: list[dict[str, Any]],
) -> dict[str, tuple[list[Any], list[dict[str, Any]]]]:
    attempts: dict[str, tuple[list[Any], list[dict[str, Any]]]] = {}
    for record in records:
        event = record["event"]
        if event["event_type"] != "attempt_started":
            continue
        payload = event["payload"]
        attempt_id = require_id(
            payload.get("attempt_id"), "legacy.attempt_started.attempt_id"
        )
        if attempt_id in attempts:
            raise GraphError("DUPLICATE_ID:legacy_attempt")
        case_ids = payload.get("case_ids")
        if not isinstance(case_ids, list) or not case_ids:
            raise GraphError("MISSING_REF:legacy.attempt_started.case_ids")
        expected_head_set = validate_ref_set(
            payload.get("expected_head_set"), "legacy.attempt_started.expected_head_set"
        )
        attempts[attempt_id] = (copy.deepcopy(case_ids), expected_head_set)
    return attempts


def _legacy_repository_keys(records: list[dict[str, Any]]) -> dict[str, str]:
    repositories: dict[str, str] = {}
    for record in records:
        event = record["event"]
        if event["event_type"] != "repository_registered":
            continue
        payload = event["payload"]
        repo_id = require_id(payload.get("repo_id"), "legacy.repository.repo_id")
        repo_key = require_string(payload.get("repo_key"), "legacy.repository.repo_key")
        if repo_id in repositories and repositories[repo_id] != repo_key:
            raise GraphError("LEGACY_REPOSITORY_IDENTITY_CONFLICT")
        repositories[repo_id] = repo_key
    return repositories


def _legacy_compatibility_events(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Validate every non-legacy rule using an ephemeral, never-written graph.

    Only the two recognized omissions are filled in, solely in memory, so the
    current graph validator can expose any *additional* schema/semantic defect.
    These compatibility records are not V4 events, are never returned to a
    caller, and are never written into the ledger or archive.
    """

    raw_event_ids = {record["event"]["event_id"] for record in records}
    attempts = _legacy_attempt_inputs(records)
    repository_keys = _legacy_repository_keys(records)
    projected: list[dict[str, Any]] = []
    reserved_ids = set(raw_event_ids)

    for record in records:
        original = record["event"]
        event = copy.deepcopy(original)
        payload = event["payload"]
        if event["event_type"] == "integration_recorded" and not any(
            field in payload for field in _PROOF_FIELDS
        ):
            result_ref_set = validate_ref_set(
                payload.get("result_ref_set"), "legacy.integration.result_ref_set"
            )
            first_ref = result_ref_set[0]
            repo_key = repository_keys.get(first_ref["repo_id"])
            if repo_key is None:
                raise GraphError("MISSING_REF:legacy.integration.registered_repo")
            run_id = _compatibility_identifier("run_legacycompat_", event["event_id"])
            artifact_id = _compatibility_identifier(
                "artifact_legacycompat_", event["event_id"]
            )
            run_event_id = _compatibility_identifier(
                "evt_legacycompat_run_", event["event_id"]
            )
            artifact_event_id = _compatibility_identifier(
                "evt_legacycompat_artifact_", event["event_id"]
            )
            generated_ids = {run_id, artifact_id, run_event_id, artifact_event_id}
            if len(generated_ids) != 4 or generated_ids & reserved_ids:
                raise GraphError("LEGACY_COMPATIBILITY_ID_CONFLICT")
            reserved_ids.update(generated_ids)
            proof_digest = sha256({"legacy_compatibility_proof_for": event["event_id"]})
            run_event = seal_event(
                {
                    "event_id": run_event_id,
                    "event_type": "run_recorded",
                    "recorded_at": event["recorded_at"],
                    "project": event["project"],
                    "scope": event["scope"],
                    "payload": {
                        "run_id": run_id,
                        "run_type": "integration",
                        "ref_set": result_ref_set,
                        "input_artifact_ids": [],
                        "status": "completed",
                    },
                },
                event["parents"],
            )
            artifact_event = seal_event(
                {
                    "event_id": artifact_event_id,
                    "event_type": "artifact_registered",
                    "recorded_at": event["recorded_at"],
                    "project": event["project"],
                    "scope": event["scope"],
                    "payload": {
                        "artifact_id": artifact_id,
                        "artifact_type": "integration_receipt",
                        "document_ref": f"repo:{repo_key}@{first_ref['head']}:receipts/legacy-compatibility.md",
                        "content_digest": proof_digest,
                        "ref_set": result_ref_set,
                        "run_id": run_id,
                        "based_on": [],
                    },
                },
                [run_event_id],
            )
            payload.update(
                {
                    "integration_proof_run_id": run_id,
                    "integration_proof_artifact_id": artifact_id,
                    "integration_proof_digest": proof_digest,
                }
            )
            event = seal_event(event, [artifact_event_id])
            projected.extend([run_event, artifact_event, event])
            continue
        if event["event_type"] == "attempt_progressed" and not any(
            field in payload for field in _PROGRESS_FIELDS
        ):
            attempt_id = require_id(
                payload.get("attempt_id"), "legacy.attempt_progressed.attempt_id"
            )
            if attempt_id not in attempts:
                raise GraphError("MISSING_REF:legacy.attempt_progressed.attempt")
            case_ids, expected_head_set = attempts[attempt_id]
            payload.update(
                {
                    "case_ids": case_ids,
                    "result_ref_set": expected_head_set,
                    "evidence_state": "unverified",
                    "evidence_digest": sha256(
                        {"legacy_compatibility_progress_for": event["event_id"]}
                    ),
                }
            )
            projected.append(seal_event(event, event["parents"]))
            continue
        projected.append(event)
    return projected


def _validate_only_recognized_legacy_gaps(records: list[dict[str, Any]]) -> None:
    try:
        build_graph(_legacy_compatibility_events(records))
    except (GraphError, LedgerError) as exc:
        raise GraphError(f"LEGACY_PROFILE_EXTRA_INVALIDITY:{exc}") from exc


def _legacy_identities(
    records: list[dict[str, Any]],
) -> tuple[dict[str, str], list[dict[str, str]]]:
    root = next(record["event"] for record in records if not record["event"]["parents"])
    project = {
        "project_id": require_id(
            root["project"].get("project_id"), "legacy.project_id"
        ),
        "project_key": require_string(
            root["project"].get("project_key"), "legacy.project_key"
        ),
    }
    repositories: list[dict[str, str]] = []
    for record in records:
        event = record["event"]
        if event["event_type"] != "repository_registered":
            continue
        payload = event["payload"]
        repositories.append(
            {
                "repo_id": require_id(
                    payload.get("repo_id"), "legacy.repository.repo_id"
                ),
                "repo_key": require_string(
                    payload.get("repo_key"), "legacy.repository.repo_key"
                ),
            }
        )
    if not repositories:
        raise GraphError("MISSING_REF:legacy.repository_registered")
    return project, repositories


def inspect_legacy_ledger(root: Path | str) -> dict[str, Any]:
    """Classify only the known pre-hardening shape without mutating it.

    ``complete`` here means *safe to archive*, never that the old graph is
    valid or continuable.  Public callers use :func:`legacy_bootstrap_preflight`
    which deliberately exposes this as an unavailable continuation state.
    """

    from .model import load_graph

    if legacy_bootstrap_transaction_path(root).exists():
        return {
            "status": "unavailable",
            "reasons": ["LEGACY_BOOTSTRAP_RECOVERY_REQUIRED"],
            "warnings": [],
        }
    try:
        load_graph(root)
    except GraphError:
        pass
    except LedgerError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    else:
        return {
            "status": "invalid",
            "reasons": ["LEGACY_BOOTSTRAP_NOT_REQUIRED"],
            "warnings": [],
        }
    try:
        records, inventory, ledger_digest = _read_event_records(events_path(root))
        classification = _classify_legacy_records(records)
        _validate_only_recognized_legacy_gaps(records)
        legacy_project, legacy_repositories = _legacy_identities(records)
    except LedgerError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    except GraphError as exc:
        return {"status": "invalid", "reasons": [str(exc)], "warnings": []}
    archive_id = _archive_id(ledger_digest)
    return {
        "status": "complete",
        "reasons": [],
        "warnings": ["LEGACY_HISTORY_ARCHIVE_ONLY", "FRESH_ROOT_REVIEW_REQUIRED"],
        "legacy_profile": classification["legacy_profile"],
        "recognized_gaps": classification["recognized_gaps"],
        "legacy_project": legacy_project,
        "legacy_repositories": legacy_repositories,
        "legacy_event_count": len(inventory),
        "legacy_event_inventory": inventory,
        "legacy_ledger_digest": ledger_digest,
        "legacy_archive_id": archive_id,
        "legacy_archive_path": f".review-lineage/legacy/{archive_id}/v4",
    }


def _validate_snapshot_request(
    root: Path | str, snapshot_manifest: Any, request: Any
) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    if not isinstance(request, dict):
        raise GraphError("INVALID_LEGACY_BOOTSTRAP_REQUEST")
    if request.get("source_available") is False:
        raise LedgerError("SOURCE_UNAVAILABLE")
    if request.get("mode") != "fresh_root":
        raise GraphError("LEGACY_BOOTSTRAP_REQUIRES_FRESH_ROOT_MODE")
    for forbidden in (
        "guide_artifact_id",
        "guide_run_id",
        "attempt_id",
        "attempt_ids",
        "integration_proof_run_id",
    ):
        if forbidden in request:
            raise GraphError(f"LEGACY_BOOTSTRAP_FORBIDS_CONTINUITY:{forbidden}")
    project_id = require_id(request.get("project_id"), "project_id")
    project_key = require_string(request.get("project_key"), "project_key")
    repo_id = require_id(request.get("repo_id"), "repo_id")
    repo_key = require_string(request.get("repo_key"), "repo_key")
    profile = require_string(request.get("legacy_profile"), "legacy_profile")
    if profile != LEGACY_PROFILE:
        raise GraphError("UNSUPPORTED_LEGACY_PROFILE")
    if not isinstance(snapshot_manifest, dict):
        raise GraphError("INVALID_SNAPSHOT_MANIFEST")
    try:
        verification = verify_snapshot(root, snapshot_manifest)
    except SnapshotError as exc:
        raise GraphError(str(exc)) from exc
    if verification["status"] != "complete":
        raise GraphError(
            verification["reasons"][0]
            if verification.get("reasons")
            else "SOURCE_SNAPSHOT_STALE"
        )
    repository = snapshot_manifest.get("repository")
    if (
        not isinstance(repository, dict)
        or repository.get("repo_id") != repo_id
        or repository.get("repo_key") != repo_key
    ):
        raise GraphError("SOURCE_SNAPSHOT_REPOSITORY_MISMATCH")
    ref_set = validate_ref_set(snapshot_manifest.get("ref_set"), "snapshot.ref_set")
    if snapshot_manifest.get("ref_set_digest") != sha256(ref_set):
        raise GraphError("SOURCE_SNAPSHOT_REF_SET_DIGEST_MISMATCH")
    if any(ref["repo_id"] != repo_id for ref in ref_set):
        raise GraphError("REPO_SCOPE_MISMATCH")
    return (
        {"project_id": project_id, "project_key": project_key},
        {"repo_id": repo_id, "repo_key": repo_key},
        ref_set,
    )


def legacy_bootstrap_preflight(
    root: Path | str, *, snapshot_manifest: Any, request: Any
) -> dict[str, Any]:
    """Return an explicit, read-only migration blocker for a known old ledger."""

    try:
        project, repository, ref_set = _validate_snapshot_request(
            root, snapshot_manifest, request
        )
    except LedgerError as exc:
        return {
            "status": "unavailable",
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    except GraphError as exc:
        return {
            "status": "invalid",
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    inspection = inspect_legacy_ledger(root)
    if inspection["status"] != "complete":
        return {**inspection, "appended": False}
    legacy_project = inspection["legacy_project"]
    if legacy_project != project:
        return {
            "status": "invalid",
            "reasons": ["LEGACY_PROJECT_IDENTITY_MISMATCH"],
            "warnings": [],
            "appended": False,
        }
    if repository not in inspection["legacy_repositories"]:
        return {
            "status": "invalid",
            "reasons": ["LEGACY_REPOSITORY_IDENTITY_MISMATCH"],
            "warnings": [],
            "appended": False,
        }
    snapshot_digest = validate_digest(
        snapshot_manifest.get("snapshot_digest"), "snapshot.snapshot_digest"
    )
    return {
        "status": "unavailable",
        "reasons": [
            "LEGACY_LEDGER_BOOTSTRAP_REQUIRED",
            *(
                gap["reason"] + ":" + gap["event_id"]
                for gap in inspection["recognized_gaps"]
            ),
            "NO_IN_PLACE_EVENT_REPAIR",
            "LEGACY_GUIDE_AND_ATTEMPT_CANNOT_CONTINUE",
            "FRESH_ROOT_REVIEW_REQUIRED",
        ],
        "warnings": inspection["warnings"],
        "appended": False,
        "project": project,
        "repository": repository,
        "source_snapshot_digest": snapshot_digest,
        "source_ref_set": ref_set,
        **{
            key: value
            for key, value in inspection.items()
            if key not in {"status", "reasons", "warnings"}
        },
    }


def _normalise_expected_inventory(value: Any) -> list[dict[str, str]]:
    if not isinstance(value, list) or not value:
        raise GraphError("MISSING_REF:expected_legacy_event_inventory")
    normalized: list[dict[str, str]] = []
    for raw in value:
        if not isinstance(raw, dict):
            raise GraphError("INVALID_LEGACY_EVENT_INVENTORY")
        normalized.append(
            {
                "event_id": require_id(
                    raw.get("event_id"), "expected_legacy_event_inventory.event_id"
                ),
                "event_digest": validate_digest(
                    raw.get("event_digest"),
                    "expected_legacy_event_inventory.event_digest",
                ),
                "file_digest": validate_digest(
                    raw.get("file_digest"),
                    "expected_legacy_event_inventory.file_digest",
                ),
            }
        )
    if len({item["event_id"] for item in normalized}) != len(normalized):
        raise GraphError("DUPLICATE_LEGACY_EVENT_INVENTORY")
    return sorted(normalized, key=lambda item: item["event_id"])


def _validate_action_binding(
    preflight: dict[str, Any], request: dict[str, Any]
) -> tuple[str, list[dict[str, str]]]:
    expected_digest = validate_digest(
        request.get("expected_legacy_ledger_digest"), "expected_legacy_ledger_digest"
    )
    expected_inventory = _normalise_expected_inventory(
        request.get("expected_legacy_event_inventory")
    )
    if expected_digest != preflight["legacy_ledger_digest"]:
        raise StaleLegacyBootstrap("STALE_LEGACY_LEDGER_DIGEST")
    if expected_inventory != preflight["legacy_event_inventory"]:
        raise StaleLegacyBootstrap("STALE_LEGACY_EVENT_INVENTORY")
    expected_snapshot_digest = validate_digest(
        request.get("expected_source_snapshot_digest"),
        "expected_source_snapshot_digest",
    )
    expected_source_ref_set = validate_ref_set(
        request.get("expected_source_ref_set"), "expected_source_ref_set"
    )
    if expected_snapshot_digest != preflight["source_snapshot_digest"]:
        raise StaleLegacyBootstrap("STALE_LEGACY_SOURCE_SNAPSHOT")
    if not ref_sets_equal(expected_source_ref_set, preflight["source_ref_set"]):
        raise StaleLegacyBootstrap("STALE_LEGACY_SOURCE_REF_SET")
    migration_id = require_id(request.get("migration_id"), "migration_id")
    return migration_id, expected_inventory


class StaleLegacyBootstrap(GraphError):
    """A read-only migration receipt no longer names the archived bytes."""


def _replacement_events(
    project: dict[str, str], repository: dict[str, str], ref_set: list[dict[str, Any]]
) -> tuple[dict[str, Any], dict[str, Any]]:
    return _expected_initialization_events(
        project_id=project["project_id"],
        project_key=project["project_key"],
        repo_id=repository["repo_id"],
        repo_key=repository["repo_key"],
        initial_ref_set=ref_set,
        initiative_id=None,
    )


def _receipt_from_journal(journal: dict[str, Any]) -> dict[str, Any]:
    replacement = journal["replacement_events"]
    receipt: dict[str, Any] = {
        "schema": LEGACY_RECEIPT_SCHEMA,
        "migration_id": journal["migration_id"],
        "legacy_profile": journal["legacy_profile"],
        "authority": "archive-only",
        "legacy_archive": {
            "path": journal["archive_path"],
            "ledger_digest": journal["legacy_ledger_digest"],
            "event_inventory": journal["legacy_event_inventory"],
            "recognized_gaps": journal["recognized_gaps"],
        },
        "fresh_root": {
            "project": journal["project"],
            "repository": journal["repository"],
            "source_ref_set": journal["source_ref_set"],
            "snapshot_digest": journal["snapshot_digest"],
            "events": [
                {"event_id": event["event_id"], "event_digest": event["event_digest"]}
                for event in replacement
            ],
        },
        "not_reconstructed": [
            "integration_proof",
            "attempt_continuity",
            "guide_continuity",
            "verification",
            "deployment",
            "live_verification",
            "verified_resolved",
        ],
        "next_required_action": "fresh_snapshot_verified_root_review",
    }
    receipt["receipt_digest"] = sha256(receipt)
    return receipt


def _journal_digest(journal: dict[str, Any]) -> str:
    return sha256(
        {key: value for key, value in journal.items() if key != "journal_digest"}
    )


def _write_journal(root: Path | str, journal: dict[str, Any]) -> None:
    raw = copy.deepcopy(journal)
    raw["journal_digest"] = _journal_digest(raw)
    _replace_journal(root, raw)


def _read_journal(root: Path | str) -> dict[str, Any] | None:
    path = legacy_bootstrap_transaction_path(root)
    if not path.exists():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise LedgerError("LEGACY_BOOTSTRAP_JOURNAL_UNREADABLE") from exc
    if not isinstance(raw, dict) or raw.get("schema") != LEGACY_BOOTSTRAP_SCHEMA:
        raise LedgerError("LEGACY_BOOTSTRAP_JOURNAL_INVALID")
    if raw.get("journal_digest") != _journal_digest(raw):
        raise LedgerError("LEGACY_BOOTSTRAP_JOURNAL_DIGEST_MISMATCH")
    stage = raw.get("stage")
    if stage not in {"prepared", "archived", "activated"}:
        raise LedgerError("LEGACY_BOOTSTRAP_JOURNAL_INVALID")
    try:
        require_id(raw.get("migration_id"), "migration_id")
        require_string(raw.get("legacy_profile"), "legacy_profile")
        if raw["legacy_profile"] != LEGACY_PROFILE:
            raise GraphError("UNSUPPORTED_LEGACY_PROFILE")
        validate_digest(raw.get("legacy_ledger_digest"), "legacy_ledger_digest")
        _normalise_expected_inventory(raw.get("legacy_event_inventory"))
        project = raw.get("project")
        repository = raw.get("repository")
        if not isinstance(project, dict) or not isinstance(repository, dict):
            raise GraphError("LEGACY_BOOTSTRAP_JOURNAL_INVALID")
        require_id(project.get("project_id"), "project_id")
        require_string(project.get("project_key"), "project_key")
        require_id(repository.get("repo_id"), "repo_id")
        require_string(repository.get("repo_key"), "repo_key")
        ref_set = validate_ref_set(raw.get("source_ref_set"), "source_ref_set")
        snapshot_manifest = raw.get("snapshot_manifest")
        if not isinstance(snapshot_manifest, dict):
            raise GraphError("LEGACY_BOOTSTRAP_JOURNAL_INVALID")
        snapshot_digest = validate_digest(raw.get("snapshot_digest"), "snapshot_digest")
        if snapshot_manifest.get("snapshot_digest") != snapshot_digest:
            raise GraphError("LEGACY_BOOTSTRAP_JOURNAL_INVALID")
        snapshot_ref_set = validate_ref_set(
            snapshot_manifest.get("ref_set"), "snapshot.ref_set"
        )
        if not ref_sets_equal(snapshot_ref_set, ref_set):
            raise GraphError("LEGACY_BOOTSTRAP_JOURNAL_INVALID")
        if snapshot_manifest.get("ref_set_digest") != sha256(snapshot_ref_set):
            raise GraphError("LEGACY_BOOTSTRAP_JOURNAL_INVALID")
        replacement = raw.get("replacement_events")
        if not isinstance(replacement, list) or len(replacement) != 2:
            raise GraphError("LEGACY_BOOTSTRAP_JOURNAL_INVALID")
        events = [validate_envelope(event) for event in replacement]
        if [event["event_type"] for event in events] != [
            "project_registered",
            "repository_registered",
        ]:
            raise GraphError("LEGACY_BOOTSTRAP_JOURNAL_INVALID")
        if events[0]["parents"] or events[1]["parents"] != [events[0]["event_id"]]:
            raise GraphError("LEGACY_BOOTSTRAP_JOURNAL_INVALID")
        build_graph(events)
        if not isinstance(raw.get("archive_id"), str) or not isinstance(
            raw.get("archive_path"), str
        ):
            raise GraphError("LEGACY_BOOTSTRAP_JOURNAL_INVALID")
        if snapshot_digest != ref_set[0]["content_digest"]:
            raise GraphError("LEGACY_BOOTSTRAP_JOURNAL_INVALID")
    except GraphError as exc:
        raise LedgerError(f"LEGACY_BOOTSTRAP_JOURNAL_INVALID:{exc}") from exc
    return raw


def _verify_journal_snapshot(root: Path | str, journal: dict[str, Any]) -> None:
    """Do not activate a root for source bytes that drifted during recovery."""

    try:
        verification = verify_snapshot(root, journal["snapshot_manifest"])
    except SnapshotError as exc:
        raise LedgerError(f"LEGACY_BOOTSTRAP_JOURNAL_INVALID:{exc}") from exc
    if verification["status"] != "complete":
        reason = verification.get("reasons", ["SOURCE_SNAPSHOT_STALE"])[0]
        raise StaleLegacyBootstrap("STALE_LEGACY_SOURCE_SNAPSHOT:" + reason)
    if verification.get("snapshot_digest") != journal["snapshot_digest"]:
        raise StaleLegacyBootstrap("STALE_LEGACY_SOURCE_SNAPSHOT")
    if not ref_sets_equal(verification.get("ref_set", []), journal["source_ref_set"]):
        raise StaleLegacyBootstrap("STALE_LEGACY_SOURCE_REF_SET")


def _write_stage(root: Path | str, journal: dict[str, Any]) -> Path:
    stage = _stage_v4_directory(root, journal["migration_id"])
    events_directory = stage / "events"
    if stage.exists():
        try:
            existing, _, _ = _read_event_records(events_directory)
            existing_events = [record["event"] for record in existing]
        except (LedgerError, GraphError) as exc:
            raise LedgerError("LEGACY_BOOTSTRAP_STAGE_CONFLICT") from exc
        if not _events_equal(existing_events, journal["replacement_events"]):
            raise LedgerError("LEGACY_BOOTSTRAP_STAGE_CONFLICT")
        return stage
    for event in journal["replacement_events"]:
        _write_event_file(events_directory, event)
    try:
        build_graph(journal["replacement_events"])
        staged, _, _ = _read_event_records(events_directory)
    except (LedgerError, GraphError) as exc:
        raise LedgerError("LEGACY_BOOTSTRAP_STAGE_INVALID") from exc
    if not _events_equal(
        [record["event"] for record in staged], journal["replacement_events"]
    ):
        raise LedgerError("LEGACY_BOOTSTRAP_STAGE_INVALID")
    _fsync_directory(events_directory)
    _fsync_directory(stage)
    _fsync_directory(stage.parent)
    return stage


def _archive_matches(root: Path | str, journal: dict[str, Any]) -> bool:
    archive_v4 = _archive_v4_directory(root, journal["archive_id"])
    try:
        _, inventory, digest = _read_event_records(archive_v4 / "events")
    except (LedgerError, GraphError):
        return False
    return (
        digest == journal["legacy_ledger_digest"]
        and inventory == journal["legacy_event_inventory"]
    )


def _active_matches_replacement(root: Path | str, journal: dict[str, Any]) -> bool:
    try:
        records, _, _ = _read_event_records(events_path(root))
        return _events_equal(
            [record["event"] for record in records], journal["replacement_events"]
        )
    except (LedgerError, GraphError):
        return False


def _ensure_receipt(root: Path | str, journal: dict[str, Any]) -> tuple[Path, str]:
    if not _archive_matches(root, journal):
        raise LedgerError("LEGACY_BOOTSTRAP_ARCHIVE_MISMATCH")
    archive = _archive_directory(root, journal["archive_id"])
    receipt_path = archive / "bootstrap-receipt.json"
    receipt = _receipt_from_journal(journal)
    body = _json_bytes(receipt)
    _write_new_bytes(receipt_path, body, label="LEGACY_BOOTSTRAP_RECEIPT")
    digest = _raw_digest(body)
    if _raw_digest(receipt_path.read_bytes()) != digest:
        raise LedgerError("LEGACY_BOOTSTRAP_RECEIPT_MISMATCH")
    return receipt_path, digest


def _advance_journal(
    root: Path | str, journal: dict[str, Any], stage: str
) -> dict[str, Any]:
    advanced = copy.deepcopy(journal)
    advanced["stage"] = stage
    _write_journal(root, advanced)
    return _read_journal(root) or advanced


def _archive_active_v4(root: Path | str, journal: dict[str, Any]) -> dict[str, Any]:
    active_v4 = events_path(root).parent
    archive_v4 = _archive_v4_directory(root, journal["archive_id"])
    if archive_v4.exists():
        if not _archive_matches(root, journal):
            raise LedgerError("LEGACY_BOOTSTRAP_ARCHIVE_CONFLICT")
        return _advance_journal(root, journal, "archived")
    if not active_v4.exists():
        raise LedgerError("LEGACY_BOOTSTRAP_SOURCE_MISSING")
    try:
        _, inventory, digest = _read_event_records(active_v4 / "events")
    except (LedgerError, GraphError) as exc:
        raise LedgerError("LEGACY_BOOTSTRAP_SOURCE_MISMATCH") from exc
    if (
        digest != journal["legacy_ledger_digest"]
        or inventory != journal["legacy_event_inventory"]
    ):
        raise StaleLegacyBootstrap("STALE_LEGACY_EVENT_INVENTORY")
    archive_v4.parent.mkdir(parents=True, exist_ok=True)
    if archive_v4.parent.exists() and any(archive_v4.parent.iterdir()):
        raise LedgerError("LEGACY_BOOTSTRAP_ARCHIVE_CONFLICT")
    try:
        os.replace(active_v4, archive_v4)
        _fsync_directory(archive_v4.parent)
        _fsync_directory(lineage_directory(root))
    except OSError as exc:
        raise LedgerError("LEGACY_BOOTSTRAP_ARCHIVE_MOVE_FAILED") from exc
    if not _archive_matches(root, journal):
        raise LedgerError("LEGACY_BOOTSTRAP_ARCHIVE_MISMATCH")
    return _advance_journal(root, journal, "archived")


def _activate_stage(root: Path | str, journal: dict[str, Any]) -> dict[str, Any]:
    active_v4 = events_path(root).parent
    if active_v4.exists():
        if not _active_matches_replacement(root, journal):
            raise LedgerError("LEGACY_BOOTSTRAP_ACTIVE_CONFLICT")
        return _advance_journal(root, journal, "activated")
    stage = _write_stage(root, journal)
    try:
        os.replace(stage, active_v4)
        _fsync_directory(lineage_directory(root))
    except OSError as exc:
        raise LedgerError("LEGACY_BOOTSTRAP_ACTIVATION_FAILED") from exc
    if not _active_matches_replacement(root, journal):
        raise LedgerError("LEGACY_BOOTSTRAP_ACTIVE_MISMATCH")
    return _advance_journal(root, journal, "activated")


def _finish_journal(root: Path | str, journal: dict[str, Any]) -> dict[str, Any]:
    if not _archive_matches(root, journal):
        raise LedgerError("LEGACY_BOOTSTRAP_ARCHIVE_MISMATCH")
    if not _active_matches_replacement(root, journal):
        raise LedgerError("LEGACY_BOOTSTRAP_ACTIVE_MISMATCH")
    receipt_path, receipt_digest = _ensure_receipt(root, journal)
    _delete_journal(root)
    return {
        "status": "complete",
        "reasons": [],
        "warnings": [
            "FRESH_ROOT_REVIEW_REQUIRED",
            "LEGACY_GUIDE_AND_ATTEMPT_CANNOT_CONTINUE",
        ],
        "migration_id": journal["migration_id"],
        "legacy_profile": journal["legacy_profile"],
        "legacy_archive_id": journal["archive_id"],
        "legacy_archive_path": journal["archive_path"],
        "legacy_ledger_digest": journal["legacy_ledger_digest"],
        "legacy_event_count": len(journal["legacy_event_inventory"]),
        "bootstrap_receipt_path": str(receipt_path),
        "bootstrap_receipt_digest": receipt_digest,
        "new_project_event": journal["replacement_events"][0],
        "new_repository_event": journal["replacement_events"][1],
        "graph_heads": [journal["replacement_events"][1]["event_id"]],
        "next_required_action": "fresh_snapshot_verified_root_review",
    }


def _recover_locked(root: Path | str, journal: dict[str, Any]) -> dict[str, Any]:
    _verify_journal_snapshot(root, journal)
    stage = journal["stage"]
    if stage == "prepared":
        journal = _archive_active_v4(root, journal)
    if journal["stage"] == "archived":
        journal = _activate_stage(root, journal)
    if journal["stage"] != "activated":
        raise LedgerError("LEGACY_BOOTSTRAP_RECOVERY_CONFLICT")
    return _finish_journal(root, journal)


def _with_parent_lock(root: Path | str):
    path = legacy_bootstrap_lock_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(exist_ok=True)
    return path.open("a+")


def _open_existing_append_lock(active_v4: Path):
    """Use an existing old writer lock without adding a file to its archive."""

    path = active_v4 / LOCK_FILE
    if not path.exists():
        return None
    if not path.is_file():
        raise LedgerError("LEGACY_BOOTSTRAP_APPEND_LOCK_INVALID")
    try:
        return path.open("a+")
    except OSError as exc:
        raise LedgerError("LEGACY_BOOTSTRAP_APPEND_LOCK_UNREADABLE") from exc


def recover_legacy_bootstrap(root: Path | str) -> dict[str, Any]:
    """Resume only the exact cutover described by a durable journal."""

    with _with_parent_lock(root) as lock:
        _acquire_local_lock(lock)
        try:
            journal = _read_journal(root)
            if journal is None:
                return {
                    "status": "invalid",
                    "reasons": ["LEGACY_BOOTSTRAP_RECOVERY_NOT_REQUIRED"],
                    "warnings": [],
                }
            active_v4 = events_path(root).parent
            if active_v4.exists() and journal["stage"] == "prepared":
                append_lock = _open_existing_append_lock(active_v4)
                if append_lock is None:
                    return _recover_locked(root, journal)
                with append_lock:
                    _acquire_local_lock(append_lock)
                    try:
                        return _recover_locked(root, journal)
                    finally:
                        _release_local_lock(append_lock)
            return _recover_locked(root, journal)
        except StaleLegacyBootstrap as exc:
            return {"status": "stale", "reasons": [str(exc)], "warnings": []}
        except LedgerError as exc:
            return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
        except GraphError as exc:
            return {"status": "invalid", "reasons": [str(exc)], "warnings": []}
        finally:
            _release_local_lock(lock)


def _bootstrap_under_writer_lock(
    root: Path | str,
    *,
    snapshot_manifest: Any,
    request: dict[str, Any],
    migration_id: str,
) -> dict[str, Any]:
    """Create one journaled cutover while parent/old-writer locks are held."""

    current = legacy_bootstrap_preflight(
        root, snapshot_manifest=snapshot_manifest, request=request
    )
    if (
        current["status"] != "unavailable"
        or "LEGACY_LEDGER_BOOTSTRAP_REQUIRED" not in current["reasons"]
    ):
        return current
    _validate_action_binding(current, request)
    project = current["project"]
    repository = current["repository"]
    ref_set = current["source_ref_set"]
    replacement = _replacement_events(project, repository, ref_set)
    journal = {
        "schema": LEGACY_BOOTSTRAP_SCHEMA,
        "stage": "prepared",
        "migration_id": migration_id,
        "legacy_profile": current["legacy_profile"],
        "recognized_gaps": current["recognized_gaps"],
        "legacy_ledger_digest": current["legacy_ledger_digest"],
        "legacy_event_inventory": current["legacy_event_inventory"],
        "archive_id": current["legacy_archive_id"],
        "archive_path": current["legacy_archive_path"],
        "project": project,
        "repository": repository,
        "source_ref_set": ref_set,
        "snapshot_digest": current["source_snapshot_digest"],
        "snapshot_manifest": copy.deepcopy(snapshot_manifest),
        "replacement_events": list(replacement),
    }
    _write_journal(root, journal)
    stored = _read_journal(root)
    assert stored is not None
    _verify_journal_snapshot(root, stored)
    _write_stage(root, stored)
    return _recover_locked(root, stored)


def bootstrap_legacy_ledger(
    root: Path | str,
    *,
    snapshot_manifest: Any,
    request: Any,
    confirmed_fresh_root: bool = False,
) -> dict[str, Any]:
    """Archive a recognized invalid predecessor and activate a fresh root.

    The confirmation is intentionally separate from request JSON: it makes the
    irreversible *authority cutover* explicit in the CLI invocation while the
    JSON continues to pin only immutable identities and the old byte inventory.
    """

    if not confirmed_fresh_root:
        return {
            "status": "invalid",
            "reasons": ["FRESH_ROOT_CONFIRMATION_REQUIRED"],
            "warnings": [],
        }
    if not isinstance(request, dict):
        return {
            "status": "invalid",
            "reasons": ["INVALID_LEGACY_BOOTSTRAP_REQUEST"],
            "warnings": [],
        }
    # Fail fast before taking or creating either migration lock.  The first
    # read-only receipt is intentionally allowed to reject a stale inventory
    # with literally no filesystem side effect.
    preflight = legacy_bootstrap_preflight(
        root, snapshot_manifest=snapshot_manifest, request=request
    )
    if (
        preflight["status"] != "unavailable"
        or "LEGACY_LEDGER_BOOTSTRAP_REQUIRED" not in preflight["reasons"]
    ):
        return preflight
    try:
        migration_id, _ = _validate_action_binding(preflight, request)
    except StaleLegacyBootstrap as exc:
        return {"status": "stale", "reasons": [str(exc)], "warnings": []}
    except GraphError as exc:
        return {"status": "invalid", "reasons": [str(exc)], "warnings": []}
    with _with_parent_lock(root) as lock:
        _acquire_local_lock(lock)
        try:
            if _read_journal(root) is not None:
                return {
                    "status": "unavailable",
                    "reasons": ["LEGACY_BOOTSTRAP_RECOVERY_REQUIRED"],
                    "warnings": [],
                }
            active_v4 = events_path(root).parent
            append_lock = _open_existing_append_lock(active_v4)
            if append_lock is None:
                return _bootstrap_under_writer_lock(
                    root,
                    snapshot_manifest=snapshot_manifest,
                    request=request,
                    migration_id=migration_id,
                )
            with append_lock:
                _acquire_local_lock(append_lock)
                try:
                    return _bootstrap_under_writer_lock(
                        root,
                        snapshot_manifest=snapshot_manifest,
                        request=request,
                        migration_id=migration_id,
                    )
                finally:
                    _release_local_lock(append_lock)
        except StaleLegacyBootstrap as exc:
            return {"status": "stale", "reasons": [str(exc)], "warnings": []}
        except LedgerError as exc:
            return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
        except GraphError as exc:
            return {"status": "invalid", "reasons": [str(exc)], "warnings": []}
        finally:
            _release_local_lock(lock)


def _read_verified_legacy_archive(
    root: Path | str, archive_id: str
) -> tuple[Path, dict[str, Any], list[dict[str, Any]], list[dict[str, str]], str, str]:
    """Read one archive only after checking its immutable receipt and bytes."""

    archive_id = require_id(archive_id, "archive_id")
    root_path = Path(root).resolve()
    archive = _archive_directory(root_path, archive_id)
    receipt_path = archive / "bootstrap-receipt.json"
    try:
        resolved_archive = archive.resolve(strict=True)
    except OSError as exc:
        raise LedgerError("LEGACY_ARCHIVE_UNAVAILABLE") from exc
    if resolved_archive != archive or any(
        path.is_symlink()
        for path in (
            root_path / ".review-lineage",
            _legacy_root(root_path),
            archive,
            archive / "v4",
            archive / "v4" / "events",
            receipt_path,
        )
    ):
        raise GraphError("LEGACY_BOOTSTRAP_ARCHIVE_PATH_INVALID")
    try:
        receipt_bytes = receipt_path.read_bytes()
        receipt = json.loads(receipt_bytes.decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise LedgerError("LEGACY_BOOTSTRAP_RECEIPT_UNREADABLE") from exc
    if not isinstance(receipt, dict) or receipt.get("schema") != LEGACY_RECEIPT_SCHEMA:
        raise GraphError("LEGACY_BOOTSTRAP_RECEIPT_INVALID")
    declared = receipt.get("receipt_digest")
    unsigned = {key: value for key, value in receipt.items() if key != "receipt_digest"}
    if declared != sha256(unsigned):
        raise GraphError("LEGACY_BOOTSTRAP_RECEIPT_DIGEST_MISMATCH")
    if receipt.get("authority") != "archive-only":
        raise GraphError("LEGACY_BOOTSTRAP_RECEIPT_AUTHORITY_INVALID")
    if receipt.get("legacy_profile") != LEGACY_PROFILE:
        raise GraphError("LEGACY_BOOTSTRAP_RECEIPT_PROFILE_INVALID")
    not_reconstructed = receipt.get("not_reconstructed")
    if not _contains_required_boundary(
        not_reconstructed, _ARCHIVE_ONLY_NOT_RECONSTRUCTED
    ):
        raise GraphError("LEGACY_BOOTSTRAP_RECEIPT_BOUNDARY_INVALID")
    if receipt.get("next_required_action") != "fresh_snapshot_verified_root_review":
        raise GraphError("LEGACY_BOOTSTRAP_RECEIPT_NEXT_ACTION_INVALID")
    records, inventory, ledger_digest = _read_event_records(archive / "v4" / "events")
    legacy = receipt.get("legacy_archive")
    if (
        not isinstance(legacy, dict)
        or legacy.get("ledger_digest") != ledger_digest
        or legacy.get("event_inventory") != inventory
    ):
        raise GraphError("LEGACY_BOOTSTRAP_ARCHIVE_MISMATCH")
    if archive_id != _archive_id(ledger_digest):
        raise GraphError("LEGACY_BOOTSTRAP_ARCHIVE_ID_MISMATCH")
    if legacy.get("path") != f".review-lineage/legacy/{archive_id}/v4":
        raise GraphError("LEGACY_BOOTSTRAP_ARCHIVE_PATH_INVALID")
    return (
        archive,
        receipt,
        records,
        inventory,
        ledger_digest,
        _raw_digest(receipt_bytes),
    )


def _detached_boundary_from_receipt(
    receipt: dict[str, Any],
) -> tuple[
    dict[str, str], dict[str, str], list[dict[str, str]], list[dict[str, Any]], str
]:
    """Validate the cutover facts a detached assessment is allowed to rely on."""

    if receipt.get("authority") != "archive-only":
        raise GraphError("LEGACY_DETACHED_VERIFY_REQUIRES_ARCHIVE_ONLY_RECEIPT")
    not_reconstructed = receipt.get("not_reconstructed")
    if not _contains_required_boundary(
        not_reconstructed, _DETACHED_VERIFY_NOT_RECONSTRUCTED
    ):
        raise GraphError("LEGACY_DETACHED_VERIFY_BOUNDARY_UNPROVEN")
    fresh_root = receipt.get("fresh_root")
    if not isinstance(fresh_root, dict):
        raise GraphError("LEGACY_DETACHED_VERIFY_FRESH_ROOT_MISSING")
    project = fresh_root.get("project")
    repository = fresh_root.get("repository")
    raw_events = fresh_root.get("events")
    if (
        not isinstance(project, dict)
        or not isinstance(repository, dict)
        or not isinstance(raw_events, list)
        or not raw_events
    ):
        raise GraphError("LEGACY_DETACHED_VERIFY_FRESH_ROOT_MISSING")
    normalized_project = {
        "project_id": require_id(
            project.get("project_id"), "legacy_detached.project_id"
        ),
        "project_key": require_string(
            project.get("project_key"), "legacy_detached.project_key"
        ),
    }
    normalized_repository = {
        "repo_id": require_id(repository.get("repo_id"), "legacy_detached.repo_id"),
        "repo_key": require_string(
            repository.get("repo_key"), "legacy_detached.repo_key"
        ),
    }
    source_ref_set = validate_ref_set(
        fresh_root.get("source_ref_set"), "legacy_detached.fresh_root.source_ref_set"
    )
    snapshot_digest = validate_digest(
        fresh_root.get("snapshot_digest"), "legacy_detached.fresh_root.snapshot_digest"
    )
    if (
        len(source_ref_set) != 1
        or snapshot_digest != source_ref_set[0]["content_digest"]
    ):
        raise GraphError("LEGACY_DETACHED_VERIFY_FRESH_ROOT_REF_MISMATCH")
    events: list[dict[str, str]] = []
    for raw in raw_events:
        if not isinstance(raw, dict):
            raise GraphError("LEGACY_DETACHED_VERIFY_FRESH_ROOT_MISSING")
        events.append(
            {
                "event_id": require_id(
                    raw.get("event_id"), "legacy_detached.fresh_root.event_id"
                ),
                "event_digest": validate_digest(
                    raw.get("event_digest"), "legacy_detached.fresh_root.event_digest"
                ),
            }
        )
    if len(events) != 2 or len({event["event_id"] for event in events}) != len(events):
        raise GraphError("LEGACY_DETACHED_VERIFY_FRESH_ROOT_DUPLICATE_EVENT")
    return (
        normalized_project,
        normalized_repository,
        events,
        source_ref_set,
        snapshot_digest,
    )


def _active_graph_matches_detached_cutover(
    root: Path | str,
    *,
    project: dict[str, str],
    repository: dict[str, str],
    fresh_root_events: list[dict[str, str]],
) -> Any:
    """Prove that the archive belongs to this still-active fresh root."""

    graph = load_graph(root)
    if graph.project != project:
        raise GraphError("LEGACY_DETACHED_VERIFY_PROJECT_IDENTITY_MISMATCH")
    current_repository = graph.repositories.get(repository["repo_id"])
    if (
        current_repository is None
        or current_repository.get("repo_key") != repository["repo_key"]
    ):
        raise GraphError("LEGACY_DETACHED_VERIFY_REPOSITORY_IDENTITY_MISMATCH")
    expected_types = ("project_registered", "repository_registered")
    for expected, expected_type in zip(fresh_root_events, expected_types, strict=True):
        actual = graph.events.get(expected["event_id"])
        if (
            actual is None
            or actual.get("event_digest") != expected["event_digest"]
            or actual.get("event_type") != expected_type
        ):
            raise GraphError("LEGACY_DETACHED_VERIFY_FRESH_ROOT_NOT_ACTIVE")
    if graph.events[fresh_root_events[0]["event_id"]]["project"] != project:
        raise GraphError("LEGACY_DETACHED_VERIFY_PROJECT_IDENTITY_MISMATCH")
    root_repository = graph.events[fresh_root_events[1]["event_id"]]["payload"]
    if (
        root_repository.get("repo_id") != repository["repo_id"]
        or root_repository.get("repo_key") != repository["repo_key"]
    ):
        raise GraphError("LEGACY_DETACHED_VERIFY_REPOSITORY_IDENTITY_MISMATCH")
    return graph


def _read_explicit_guide_bytes(
    root: Path | str, guide_file: Path | str
) -> tuple[str, bytes]:
    root_path = Path(root).resolve()
    supplied = Path(guide_file)
    if not supplied.is_absolute():
        supplied = root_path / supplied
    try:
        if supplied.is_symlink() or not supplied.is_file():
            raise LedgerError("LEGACY_GUIDE_FILE_UNREADABLE")
        resolved = supplied.resolve(strict=True)
        relative = resolved.relative_to(root_path).as_posix()
        return relative, resolved.read_bytes()
    except ValueError as exc:
        raise GraphError("LEGACY_GUIDE_PATH_OUTSIDE_ROOT") from exc
    except OSError as exc:
        raise LedgerError("LEGACY_GUIDE_FILE_UNREADABLE") from exc


def _document_ref_parts(document_ref: Any) -> tuple[str, str, str]:
    """Return the repository key, immutable revision and normalized path."""

    normalized = validate_document_ref(document_ref, "legacy_detached.document_ref")
    locator, relative_path = normalized.removeprefix("repo:").rsplit(":", 1)
    repository_key, revision = locator.rsplit("@", 1)
    return repository_key, revision, relative_path


def _read_git_blob(root: Path | str, revision: str, relative_path: str) -> bytes:
    """Read the exact historic guide bytes without trusting the worktree."""

    if not revision.startswith("git:"):
        raise GraphError("LEGACY_GUIDE_GIT_BLOB_REQUIRED")
    try:
        result = subprocess.run(
            [
                "git",
                "-C",
                str(Path(root).resolve()),
                "show",
                f"{revision.removeprefix('git:')}:{relative_path}",
            ],
            check=False,
            capture_output=True,
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise LedgerError("LEGACY_GUIDE_GIT_BLOB_UNAVAILABLE") from exc
    if result.returncode != 0:
        raise LedgerError("LEGACY_GUIDE_GIT_BLOB_UNAVAILABLE")
    return result.stdout


def _legacy_archive_ids(root: Path | str, archive_id: str | None) -> list[str]:
    if archive_id is not None:
        return [require_id(archive_id, "archive_id")]
    directory = _legacy_root(root)
    try:
        candidates = sorted(path.name for path in directory.iterdir() if path.is_dir())
    except OSError as exc:
        raise LedgerError("LEGACY_ARCHIVE_UNAVAILABLE") from exc
    if not candidates:
        raise LedgerError("LEGACY_ARCHIVE_UNAVAILABLE")
    return [require_id(candidate, "archive_id") for candidate in candidates]


def _historical_guide_for_path(
    records: list[dict[str, Any]],
    *,
    relative_path: str,
    repository: dict[str, str],
    guide_bytes: bytes,
    root: Path | str,
) -> list[dict[str, Any]]:
    """Find only byte-proven guide records at the explicitly supplied path."""

    matches: list[dict[str, Any]] = []
    for record in records:
        event = record["event"]
        if event["event_type"] != "artifact_registered":
            continue
        payload = event["payload"]
        if payload.get("artifact_type") != "guide":
            continue
        document_repo_key, revision, document_path = _document_ref_parts(
            payload.get("document_ref")
        )
        if document_path != relative_path:
            continue
        if document_repo_key != repository["repo_key"]:
            raise GraphError("LEGACY_GUIDE_DOCUMENT_REPOSITORY_MISMATCH")
        declared_digest = validate_digest(
            payload.get("content_digest"), "legacy_detached.guide_digest"
        )
        if _raw_digest(guide_bytes) != declared_digest:
            raise LedgerError("LEGACY_GUIDE_DIGEST_MISMATCH")
        guide_refs = validate_ref_set(
            payload.get("ref_set"), "legacy_detached.guide_ref_set"
        )
        if not any(
            ref["repo_id"] == repository["repo_id"] and ref["head"] == revision
            for ref in guide_refs
        ):
            raise GraphError("LEGACY_GUIDE_DOCUMENT_REF_MISMATCH")
        git_blob = _read_git_blob(root, revision, document_path)
        if _raw_digest(git_blob) != declared_digest or git_blob != guide_bytes:
            raise LedgerError("LEGACY_GUIDE_GIT_BLOB_DIGEST_MISMATCH")
        run_id = require_id(payload.get("run_id"), "legacy_detached.guide_run_id")
        matching_runs = [
            candidate["event"]["payload"]
            for candidate in records
            if candidate["event"]["event_type"] == "run_recorded"
            and candidate["event"]["payload"].get("run_id") == run_id
        ]
        if len(matching_runs) != 1:
            raise GraphError("LEGACY_GUIDE_PLANNING_RUN_AMBIGUOUS")
        run = matching_runs[0]
        if run.get("run_type") != "planning":
            raise GraphError("LEGACY_GUIDE_RUN_TYPE_MISMATCH")
        if not ref_sets_equal(
            validate_ref_set(run.get("ref_set"), "legacy_detached.guide_run_ref_set"),
            guide_refs,
        ):
            raise GraphError("LEGACY_GUIDE_RUN_REF_MISMATCH")
        matches.append(
            {
                "archive_event_id": event["event_id"],
                "document_ref": payload["document_ref"],
                "content_digest": declared_digest,
                "historical_ref_set": guide_refs,
            }
        )
    return matches


def legacy_detached_verify_preflight(
    root: Path | str,
    *,
    snapshot_manifest: Any,
    guide_file: Path | str,
    archive_id: str | None = None,
) -> dict[str, Any]:
    """Deliberately left whole: authorize one byte-pinned archived-guide assessment.

    Its checks establish one archive-to-fresh-root proof; splitting the sequence
    would require carrying partially validated historical authority between
    helpers, which is less auditable than this explicit read-only boundary.

    This is intentionally separate from :func:`resolve`: it neither resumes a
    guide nor produces an event.  It proves just enough historical provenance
    to let ``impl-verify`` inspect code and tests for an explicitly selected
    legacy guide after an archive → fresh-root cutover.
    """

    try:
        relative_path, guide_bytes = _read_explicit_guide_bytes(root, guide_file)
        if not isinstance(snapshot_manifest, dict):
            raise GraphError("INVALID_SNAPSHOT_MANIFEST")
        try:
            snapshot_verification = verify_snapshot(root, snapshot_manifest)
        except SnapshotError as exc:
            raise GraphError(str(exc)) from exc
        if snapshot_verification["status"] != "complete":
            return {
                "status": "invalid",
                "reasons": list(snapshot_verification.get("reasons", [])),
                "warnings": [],
                "appended": False,
            }
        # The canonical set, not the bare defaults: a repository that has
        # recorded a snapshot convention produces manifests carrying it, and
        # rejecting those would leave this path reachable only through a
        # hand-made invocation — the exact thing the check exists to refuse.
        try:
            canonical = canonical_exclusions(root)
        except SnapshotError as exc:
            raise GraphError(str(exc)) from exc
        if snapshot_manifest.get("exclusions") != canonical:
            raise GraphError("LEGACY_DETACHED_VERIFY_NONCANONICAL_SNAPSHOT_EXCLUSIONS")
        from .linter import lint

        active_lint = lint(root)
        if active_lint["status"] != "complete":
            return {**active_lint, "appended": False}
        matches: list[dict[str, Any]] = []
        for candidate_archive_id in _legacy_archive_ids(root, archive_id):
            archive, receipt, records, _inventory, ledger_digest, receipt_digest = (
                _read_verified_legacy_archive(root, candidate_archive_id)
            )
            (
                project,
                repository,
                fresh_root_events,
                fresh_root_ref_set,
                fresh_root_snapshot_digest,
            ) = _detached_boundary_from_receipt(receipt)
            graph = _active_graph_matches_detached_cutover(
                root,
                project=project,
                repository=repository,
                fresh_root_events=fresh_root_events,
            )
            snapshot_repository = snapshot_manifest.get("repository")
            if (
                not isinstance(snapshot_repository, dict)
                or snapshot_repository != repository
            ):
                raise GraphError("LEGACY_DETACHED_VERIFY_SNAPSHOT_REPOSITORY_MISMATCH")
            if _ref_scope(snapshot_verification["ref_set"]) != _ref_scope(
                fresh_root_ref_set
            ):
                raise GraphError("LEGACY_DETACHED_VERIFY_SNAPSHOT_SCOPE_MISMATCH")
            for guide in _historical_guide_for_path(
                records,
                relative_path=relative_path,
                repository=repository,
                guide_bytes=guide_bytes,
                root=root,
            ):
                if _ref_scope(guide["historical_ref_set"]) != _ref_scope(
                    fresh_root_ref_set
                ):
                    raise GraphError("LEGACY_DETACHED_VERIFY_GUIDE_SCOPE_MISMATCH")
                matches.append(
                    {
                        "archive_id": candidate_archive_id,
                        "archive_path": archive.resolve()
                        .relative_to(Path(root).resolve())
                        .as_posix(),
                        "archive_receipt_digest": receipt_digest,
                        "legacy_ledger_digest": ledger_digest,
                        "project": project,
                        "repository": repository,
                        "fresh_root_snapshot_digest": fresh_root_snapshot_digest,
                        "fresh_root_ref_set": fresh_root_ref_set,
                        "active_graph_heads": list(graph.heads),
                        "active_graph_event_count": len(graph.events),
                        "historical_guide": guide,
                    }
                )
        if not matches:
            return {
                "status": "unavailable",
                "reasons": ["LEGACY_GUIDE_NOT_IN_VERIFIED_ARCHIVE"],
                "warnings": ["ARCHIVE_ONLY_NOT_V4_AUTHORITY"],
                "appended": False,
            }
        if len(matches) != 1:
            return {
                "status": "ambiguous",
                "reasons": ["AMBIGUOUS_LEGACY_GUIDE_ARCHIVE"],
                "warnings": ["ARCHIVE_ONLY_NOT_V4_AUTHORITY"],
                "appended": False,
            }
        selected = matches[0]
        return {
            "status": "complete",
            "reasons": [],
            "warnings": [
                "ARCHIVE_ONLY_NOT_V4_AUTHORITY",
                "DETACHED_LEGACY_VERIFICATION_ONLY",
                "NO_V4_EVENTS_APPENDED",
                "NO_VERIFIED_RESOLVED",
                "FRESH_ROOT_REVIEW_REQUIRED",
            ],
            "appended": False,
            "lineage_mode": LEGACY_DETACHED_VERIFY_MODE,
            "v4_authority": "none",
            "allowed_v4_writes": [],
            "may_set_verified_resolved": False,
            "requires_fresh_root_review": True,
            "verification_snapshot_digest": snapshot_verification["snapshot_digest"],
            "verification_ref_set": snapshot_verification["ref_set"],
            **selected,
        }
    except LedgerError as exc:
        return {
            "status": "unavailable",
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    except GraphError as exc:
        return {
            "status": "invalid",
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }


def verify_legacy_archive(root: Path | str, archive_id: str) -> dict[str, Any]:
    """Verify the archived event bytes and the non-authoritative receipt."""

    try:
        _archive, _receipt, _records, inventory, ledger_digest, receipt_digest = (
            _read_verified_legacy_archive(root, archive_id)
        )
        return {
            "status": "complete",
            "reasons": [],
            "warnings": ["ARCHIVE_ONLY_NOT_V4_AUTHORITY"],
            "archive_id": archive_id,
            "legacy_ledger_digest": ledger_digest,
            "legacy_event_count": len(inventory),
            "receipt_digest": receipt_digest,
        }
    except LedgerError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    except GraphError as exc:
        return {"status": "invalid", "reasons": [str(exc)], "warnings": []}
