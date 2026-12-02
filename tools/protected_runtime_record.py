#!/usr/bin/env python3
"""Produce and validate the protected-admission record.

This module is deliberately stateless.  A launch call is admitted only when the
runtime has enumerated every fact needed by the direct protected route.  Native
runtime records are the only source accepted by :func:`produce_record`; a caller
cannot pass a ready-made receipt and have it treated as launch evidence.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial
from pathlib import Path, PurePosixPath
from typing import Any, Protocol

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.worker_terminal_record import (  # noqa: E402
    SCHEMA as TERMINAL_RECEIPT_SCHEMA,
    CommittedReport,
    WorkerReceiptError,
    _ancestor,
    _writer_provenance,
    committed_report_errors,
    scoped_read,
)


SCHEMA = "direct-protected-admission-v1"
BOUND_SCHEMA = "direct-protected-admission-v2"
PRE_ADMISSION_SCHEMA = "pre-admission-blocked-v1"
RUNTIME_COST_RECEIPT_SCHEMA = "runtime-cost-receipt-v1"
RECORD_FIELDS = frozenset(
    {
        "admission_started_at",
        "admitted_writer_rows",
        "direct_launch_receipt",
        "schema",
        "verifier_resolved_effort",
        "verifier_resolved_model",
    }
)
BOUND_RECORD_FIELDS = RECORD_FIELDS | {"dispatch_payload_binding"}
DISPATCH_BINDING_FIELDS = frozenset(
    {
        "envelope_sha256",
        "expected_base",
        "instruction_sha256",
        "native_message",
        "payload_bytes",
        "payload_encoding",
        "payload_sha256",
        "protocol_sha256",
        "schema",
        "source_tuple",
        "toolkit_root",
    }
)
DISPATCH_SOURCE_FIELDS = frozenset({"bytes", "path", "sha256"})
RECEIPT_FIELDS = frozenset(
    {
        "accepted_effort",
        "accepted_model",
        "admitted_writer_owners",
        "execution_owner",
        "expected_base",
        "issued_at",
        "no_history_run_id",
        "verdict_owner",
    }
)
WRITER_FIELDS = frozenset(
    {"final_head", "joined_at", "owner", "terminal_state", "workspace_closeout"}
)
ENVELOPE_FIELDS = (
    "resolved_model",
    "resolved_effort",
    "expected_base",
    "no_history_run_id",
    "execution_owner",
    "verdict_owner",
)
RECEIPT_ENVELOPE_FIELDS = (
    "expected_base",
    "no_history_run_id",
    "execution_owner",
    "verdict_owner",
)
HEAD_RE = re.compile(r"[0-9a-f]{40}\Z")
RFC3339_RE = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})\Z"
)

# This order is part of the CLI contract: the first missing coordinate is the
# one an operator can repair and re-run, never a prose diagnosis assembled later.
REQUIRED_COORDINATES = (
    "accepted_model",
    "accepted_effort",
    "no_history_run_id",
    "admitted_writer_owners",
    "writer_terminal_evidence",
)

# The adapter reports the first coordinate its native record does not carry, in
# this order.  It is the CLI contract an operator repairs against and is not the
# preflight order above: a native record proves no owner set of its own.
WRITER_COORDINATE = "writer_terminal_evidence"
VERIFIER_COORDINATES = (
    "accepted_model",
    "accepted_effort",
    "no_history_run_id",
    "issued_at",
)
ADAPTER_COORDINATES = (
    "accepted_model",
    "accepted_effort",
    "no_history_run_id",
    WRITER_COORDINATE,
    "issued_at",
)


class ProtectedAdmissionError(ValueError):
    """A native record, route, or canonical record failed closed."""


class JudgmentRefusal(ProtectedAdmissionError):
    """The judgment floor refuses a well-formed launch call: blocked, not malformed.

    ``coordinate`` is the admission coordinate the refused pair cannot supply;
    ``preflight_launch`` returns the refusal as the canonical blocked handoff.
    """

    def __init__(self, message: str, coordinate: str = "accepted_model") -> None:
        super().__init__(message)
        self.coordinate = coordinate


class RuntimeCostReceiptError(ValueError):
    """A code-owned runtime cost receipt failed closed."""


class _DuplicateKey(ValueError):
    pass


def _duplicate_free(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise _DuplicateKey(key)
        result[key] = value
    return result


def _reject_constant(value: str) -> Any:
    raise ValueError(f"non-JSON constant {value!r}")


def _instant(value: object) -> datetime | None:
    if not isinstance(value, str) or RFC3339_RE.fullmatch(value) is None:
        return None
    try:
        parsed = datetime.fromisoformat(
            f"{value[:-1]}+00:00" if value.endswith("Z") else value
        )
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo is not None else None


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def canonical_json(record: Mapping[str, Any]) -> str:
    """Return the one compact, sorted JSON representation used in reports."""

    return json.dumps(record, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def parse_canonical_json(payload: str) -> Mapping[str, Any]:
    """Parse one canonical payload, rejecting duplicate keys and constants."""

    try:
        value = json.loads(
            payload,
            object_pairs_hook=_duplicate_free,
            parse_constant=_reject_constant,
        )
    except _DuplicateKey as error:
        raise ProtectedAdmissionError(
            f"direct protected-admission JSON repeats key {error.args[0]!r}"
        ) from error
    except (json.JSONDecodeError, ValueError) as error:
        raise ProtectedAdmissionError(
            "direct protected-admission JSON is not strict JSON"
        ) from error
    if not isinstance(value, Mapping):
        raise ProtectedAdmissionError(
            "direct protected-admission JSON is not an object"
        )
    if payload != f"{canonical_json(value)}\n":
        raise ProtectedAdmissionError(
            "direct protected-admission JSON is not canonical compact form"
        )
    return value


def dispatch_binding_status(record: object) -> str:
    """Classify legacy ciphertext separately from a plaintext dispatch binding."""

    if isinstance(record, Mapping) and record.get("schema") == BOUND_SCHEMA:
        return "plaintext-bound"
    return "legacy-native-opaque"


def _dispatch_binding_errors(
    binding: object, *, expected_base: str | None, root: Path | None
) -> list[str]:
    if not isinstance(binding, Mapping):
        return ["dispatch payload binding is not an object"]
    errors: list[str] = []
    if set(binding) != DISPATCH_BINDING_FIELDS:
        errors.append("dispatch payload binding fields are not exact")
    if binding.get("schema") != "protected-payload-binding-v1":
        errors.append("dispatch payload binding schema is not canonical")
    if binding.get("payload_encoding") != "plaintext-utf8":
        errors.append("dispatch payload binding is not identified as plaintext UTF-8")
    if binding.get("native_message") != "opaque":
        errors.append("runtime-native message must remain opaque")
    errors.extend(
        f"dispatch payload binding {field} is not sha256"
        for field in (
            "envelope_sha256",
            "instruction_sha256",
            "payload_sha256",
            "protocol_sha256",
        )
        if not isinstance(binding.get(field), str)
        or re.fullmatch(r"[0-9a-f]{64}", str(binding.get(field))) is None
    )
    if (
        type(binding.get("payload_bytes")) is not int
        or binding.get("payload_bytes", 0) < 1
    ):
        errors.append("dispatch payload byte count is not positive")
    if binding.get("expected_base") != expected_base:
        errors.append("dispatch payload expected base differs from launch receipt")
    toolkit_root = binding.get("toolkit_root")
    if not isinstance(toolkit_root, str) or not Path(toolkit_root).is_absolute():
        errors.append("dispatch payload toolkit root is not absolute")

    rows = binding.get("source_tuple")
    exact_rows: list[Mapping[str, Any]] = []
    if not isinstance(rows, list) or not rows:
        errors.append("dispatch payload source tuple is missing")
    else:
        paths: list[str] = []
        for row in rows:
            if not isinstance(row, Mapping) or set(row) != DISPATCH_SOURCE_FIELDS:
                errors.append("dispatch payload source row fields are not exact")
                continue
            path = row.get("path")
            candidate = PurePosixPath(str(path))
            if (
                not isinstance(path, str)
                or candidate.is_absolute()
                or ".." in candidate.parts
                or candidate.as_posix() != path
                or candidate.suffix != ".md"
            ):
                errors.append("dispatch payload source path is not safe Markdown")
                continue
            if type(row.get("bytes")) is not int or row.get("bytes", -1) < 0:
                errors.append(f"dispatch payload source `{path}` byte count is invalid")
            if (
                not isinstance(row.get("sha256"), str)
                or re.fullmatch(r"[0-9a-f]{64}", str(row.get("sha256"))) is None
            ):
                errors.append(f"dispatch payload source `{path}` digest is invalid")
            paths.append(path)
            exact_rows.append(row)
        if len(paths) != len(set(paths)):
            errors.append("dispatch payload source tuple repeats a path")

    if errors or expected_base is None:
        return errors
    if root is None:
        return errors
    from tools.lifecycle_paths import (
        GitReadFailed,
        LifecyclePathError,
        blob_at,
        committed_physical_path,
    )

    def read(path: str) -> subprocess.CompletedProcess[bytes]:
        args = ["git", "-C", str(root), "show"]
        try:
            physical = committed_physical_path(root, expected_base, path)
            content = blob_at(root, expected_base, physical)
        except (GitReadFailed, LifecyclePathError) as error:
            return subprocess.CompletedProcess(args, 1, b"", str(error).encode())
        return subprocess.CompletedProcess(args, 0, content, b"")

    def shown(result: subprocess.CompletedProcess[bytes]) -> bool:
        return result.returncode == 0

    for row in exact_rows:
        path = str(row["path"])
        # A shown blob fixes both the physical name and its bytes at a full SHA.
        result = (
            scoped_read(
                ("dispatch-source", str(root), expected_base, path),
                partial(read, path),
                shown,
            )
            if re.fullmatch(r"[0-9a-f]{40}", expected_base)
            else read(path)
        )
        if result.returncode:
            errors.append(
                f"dispatch payload source `{path}` is unavailable at expected base"
            )
            continue
        if len(result.stdout) != row["bytes"]:
            errors.append(f"dispatch payload source `{path}` byte count is stale")
        if hashlib.sha256(result.stdout).hexdigest() != row["sha256"]:
            errors.append(f"dispatch payload source `{path}` digest is stale")
    return errors


def _committed_context(
    root: Path, record: Mapping[str, Any], committed: CommittedReport | None
) -> tuple[str | None, str | None]:
    """The commit a committed-report claim is established at, else why it is not."""
    if committed is None:
        return None, None
    try:
        serialised = canonical_json(record).encode("utf-8")
    except (TypeError, ValueError):
        return None, "the record has no canonical JSON form"
    if not isinstance(committed.data, bytes) or serialised not in committed.data:
        return None, f"{committed.path} does not carry this record's canonical JSON"
    commit, reasons = committed_report_errors(root, committed)
    return commit, "; ".join(reasons) or None


def validate_record(
    record: object,
    *,
    admitted_head: str | None = None,
    full_envelope: Mapping[str, str] | None = None,
    require_envelope: bool = False,
    root: Path | None = None,
    committed: CommittedReport | None = None,
) -> list[str]:
    """Return semantic defects in one direct protected-admission object.

    ``full_envelope`` is the separately parsed report envelope.  It is optional
    for callers validating a freshly produced object, but when supplied every
    identity is bound to it.  No implementation rung or caller-provided receipt
    can fill a missing value.

    ``committed`` is only for a reader of committed history: the claim that the
    record was parsed from a report Git proves unchanged since it was added.
    When Git establishes it and the report carries this record's canonical JSON,
    a writer head is re-read when reachable from that commit or when its commit
    object is present; only an absent object is recorded, not re-read
    (``worker_terminal_record._writer_provenance``). Otherwise validation is
    exactly the strict default, and a writer-provenance error names why the
    context was not established. It never makes an admission fresh.
    """

    if not isinstance(record, Mapping):
        return ["direct protected-admission JSON is not an object"]
    errors: list[str] = []
    schema = record.get("schema")
    expected_fields = BOUND_RECORD_FIELDS if schema == BOUND_SCHEMA else RECORD_FIELDS
    if set(record) != expected_fields:
        errors.append("direct protected-admission record fields are not exact")
    if schema not in {SCHEMA, BOUND_SCHEMA}:
        errors.append("direct protected-admission schema is not canonical")

    model = record.get("verifier_resolved_model")
    effort = record.get("verifier_resolved_effort")
    if not _text(model):
        errors.append("verifier resolved model is missing")
    if not _text(effort):
        errors.append("verifier resolved effort is missing")
    started = _instant(record.get("admission_started_at"))
    if started is None:
        errors.append("admission start is not RFC 3339")

    receipt = record.get("direct_launch_receipt")
    expected_base: str | None = None
    owners: tuple[str, ...] | None = None
    if not isinstance(receipt, Mapping):
        errors.append("direct launch receipt is not an object")
    else:
        if set(receipt) != RECEIPT_FIELDS:
            errors.append("direct launch receipt fields are not exact")
        accepted_model = receipt.get("accepted_model")
        accepted_effort = receipt.get("accepted_effort")
        if not _text(accepted_model):
            errors.append("launch receipt accepted model is missing")
        elif accepted_model != model:
            errors.append("launch receipt model differs from verifier model")
        if not _text(accepted_effort):
            errors.append("launch receipt accepted effort is missing")
        elif accepted_effort != effort:
            errors.append("launch receipt effort differs from verifier effort")
        issued_at = receipt.get("issued_at")
        if _instant(issued_at) is None:
            errors.append("direct launch receipt issued at is not RFC 3339")
        elif issued_at != record.get("admission_started_at"):
            errors.append(
                "direct launch receipt issued at differs from admission start"
            )
        if full_envelope is None:
            if require_envelope:
                errors.append(
                    "verification report has no parseable current protected-admission envelope"
                )
        else:
            if model != full_envelope.get("resolved_model"):
                errors.append("verifier model differs from current envelope")
            elif effort != full_envelope.get("resolved_effort"):
                errors.append("verifier effort differs from current envelope")
        for field in RECEIPT_ENVELOPE_FIELDS[1:]:
            value = receipt.get(field)
            if not _text(value):
                errors.append(f"direct launch receipt {field} is missing")
            elif full_envelope is not None and value != full_envelope.get(field):
                errors.append(
                    f"direct launch receipt {field} differs from current envelope"
                )
        candidate = receipt.get("expected_base")
        if not isinstance(candidate, str) or HEAD_RE.fullmatch(candidate) is None:
            errors.append("launch receipt expected base is not a full lowercase HEAD")
        else:
            expected_base = candidate
            if admitted_head is not None and candidate != admitted_head:
                errors.append(
                    "launch receipt expected base differs from the report's admitted HEAD"
                )
            if full_envelope is not None and candidate != full_envelope.get(
                "expected_base"
            ):
                errors.append(
                    "launch receipt expected base differs from current envelope"
                )
        raw_owners = receipt.get("admitted_writer_owners")
        if not isinstance(raw_owners, list) or any(
            not _text(owner) for owner in raw_owners
        ):
            errors.append("launch receipt admitted writer owners are malformed")
        else:
            owners = tuple(raw_owners)
            if not owners:
                errors.append("launch receipt has no admitted writer owners")
            elif owners != tuple(sorted(set(owners))):
                errors.append("launch receipt writer owners are not sorted uniquely")

    raw_rows = record.get("admitted_writer_rows")
    if not isinstance(raw_rows, list):
        return [*errors, "admitted writer rows are not an array"]
    if not raw_rows:
        errors.append("direct protected-admission record has no writer rows")
    row_owners: list[str] = []
    provenance: list[Mapping[str, Any]] = []
    for row in raw_rows:
        if not isinstance(row, Mapping):
            errors.append("admitted writer row is not an object")
            continue
        if set(row) not in (WRITER_FIELDS, WRITER_FIELDS | {"terminal_receipt"}):
            errors.append("admitted writer row fields are not exact")
        owner = row.get("owner")
        if not _text(owner):
            errors.append("admitted writer owner is missing")
        else:
            row_owners.append(str(owner))
        if row.get("terminal_state") not in {"complete", "blocked"}:
            errors.append("admitted writer is not terminal")
        final_head = row.get("final_head")
        if not isinstance(final_head, str) or HEAD_RE.fullmatch(final_head) is None:
            errors.append("writer final HEAD is not a full lowercase HEAD")
        elif "terminal_receipt" in row:
            terminal = row["terminal_receipt"]
            if not isinstance(terminal, Mapping) or any(
                terminal.get(field) != row.get(field)
                for field in (
                    "owner",
                    "final_head",
                    "terminal_state",
                    "workspace_closeout",
                )
            ):
                errors.append(
                    f"writer {owner!r} final HEAD or identity differs from its terminal receipt"
                )
            else:
                provenance.append(terminal)
        elif expected_base is not None and final_head != expected_base:
            try:
                _ancestor(root or Path.cwd(), final_head, expected_base, str(owner))
            except WorkerReceiptError:
                errors.append("writer final HEAD differs from expected/admitted HEAD")
        joined = _instant(row.get("joined_at"))
        if joined is None:
            errors.append("writer join time is not RFC 3339")
        elif started is not None and joined >= started:
            errors.append("writer joins at or after admission start")
        if row.get("workspace_closeout") != "clean":
            errors.append("writer workspace closeout is not clean")
    if tuple(row_owners) != tuple(sorted(set(row_owners))):
        errors.append("writer rows are not sorted uniquely by owner")
    if owners is not None and tuple(row_owners) != owners:
        errors.append("writer rows do not equal admitted writer owners")
    if provenance:
        if len(provenance) != len(raw_rows):
            errors.append(
                "writer provenance requires a terminal receipt for every admitted writer"
            )
        elif expected_base is not None:
            repository = root or Path.cwd()
            recorded_from, unestablished = _committed_context(
                repository, record, committed
            )
            try:
                _writer_provenance(
                    repository,
                    provenance,
                    expected_base,
                    recorded_from=recorded_from,
                )
            except (WorkerReceiptError, UnicodeDecodeError) as error:
                errors.append(
                    f"{error}; committed-report context not established: {unestablished}"
                    if unestablished
                    else str(error)
                )
    if owners is not None and isinstance(receipt, Mapping):
        protected = {
            value
            for value in (receipt.get("execution_owner"), receipt.get("verdict_owner"))
            if _text(value)
        }
        if protected & set(owners):
            errors.append("writer owners overlap protected verifier identities")
    if schema == BOUND_SCHEMA:
        errors.extend(
            _dispatch_binding_errors(
                record.get("dispatch_payload_binding"),
                expected_base=expected_base,
                root=root,
            )
        )
    return errors


def validate_record_bytes(
    payload: str,
    *,
    admitted_head: str | None = None,
    full_envelope: Mapping[str, str] | None = None,
    require_envelope: bool = False,
    root: Path | None = None,
    committed: CommittedReport | None = None,
) -> list[str]:
    """Validate canonical bytes and then their semantic bindings."""

    try:
        record = parse_canonical_json(payload)
    except ProtectedAdmissionError as error:
        return [str(error)]
    return validate_record(
        record,
        admitted_head=admitted_head,
        full_envelope=full_envelope,
        require_envelope=require_envelope,
        root=root,
        committed=committed,
    )


# ``runtime-cost-receipt-v1`` is the narrow producer/consumer boundary for the
# compact projection.  It deliberately lives beside the native admission
# producer: runtime facts enter here once, and the projection never accepts a
# caller-authored cost vector.
RUNTIME_COST_RECEIPT_FIELDS = frozenset(
    {
        "artifact_commit",
        "artifact_path",
        "artifact_sha256",
        "coordination",
        "events",
        "local",
        "native",
        "schema",
    }
)
RUNTIME_COST_EVENT_FIELDS = frozenset({"id", "kind"})
RUNTIME_COST_EVENT_KINDS = frozenset({"launch", "handoff", "wait", "retry", "close"})
RUNTIME_COST_LOCAL_FIELDS = frozenset(
    {"context_bytes", "prompt_bytes", "wall_clock_seconds"}
)
RUNTIME_COST_COORDINATION_FIELDS = frozenset(
    {"handoffs", "launches", "provenance", "retries", "waits"}
)
RUNTIME_COST_VALUE_FIELDS = frozenset({"provenance", "value"})
_SHA256_RE = re.compile(r"(?:sha256:)?[0-9a-f]{64}\Z")


def _cost_value(value: object, *, label: str, integer: bool = False) -> list[str]:
    if not isinstance(value, Mapping) or set(value) != RUNTIME_COST_VALUE_FIELDS:
        return [f"runtime cost {label} is missing value provenance"]
    raw = value.get("value")
    valid_number = type(raw) is int if integer else type(raw) in {int, float}
    if (
        not valid_number
        or (isinstance(raw, (int, float)) and raw < 0)
        or (isinstance(raw, float) and not math.isfinite(raw))
    ):
        return [f"runtime cost {label} value is not a non-negative number"]
    if not _text(value.get("provenance")):
        return [f"runtime cost {label} provenance is missing"]
    return []


def _event_counts(events: Sequence[Mapping[str, Any]]) -> dict[str, int]:
    return {
        "launches": sum(event["kind"] == "launch" for event in events),
        "handoffs": sum(event["kind"] == "handoff" for event in events),
        "waits": sum(event["kind"] == "wait" for event in events),
        "retries": sum(event["kind"] == "retry" for event in events),
    }


def validate_runtime_cost_receipt(
    receipt: object,
    *,
    artifact_commit: str | None = None,
    artifact_sha256: str | None = None,
) -> list[str]:
    """Return defects in a runtime-owned cost receipt.

    Event IDs are the accounting identity.  A retry is a distinct event only
    when it has a distinct ID, so retries, handoffs, waits, and extra launches
    cannot silently disappear or be counted twice.  Local measurements and
    native measurements are envelopes, not bare numbers, which preserves their
    provenance into the compact output.
    """

    if not isinstance(receipt, Mapping):
        return ["runtime cost receipt is not an object"]
    errors: list[str] = []
    if set(receipt) != RUNTIME_COST_RECEIPT_FIELDS:
        errors.append("runtime cost receipt fields are not exact")
    if receipt.get("schema") != RUNTIME_COST_RECEIPT_SCHEMA:
        errors.append("runtime cost receipt schema is not canonical")
    path = receipt.get("artifact_path")
    if not _text(path) or Path(str(path)).is_absolute() or "\\" in str(path):
        errors.append("runtime cost receipt artifact path is not repository-relative")
    commit = receipt.get("artifact_commit")
    if not isinstance(commit, str) or HEAD_RE.fullmatch(commit) is None:
        errors.append(
            "runtime cost receipt artifact commit is not a full lowercase HEAD"
        )
    elif artifact_commit is not None and commit != artifact_commit:
        errors.append(
            "runtime cost receipt artifact commit differs from admitted commit"
        )
    digest = receipt.get("artifact_sha256")
    if not isinstance(digest, str) or _SHA256_RE.fullmatch(digest) is None:
        errors.append("runtime cost receipt artifact digest is not sha256")
    elif artifact_sha256 is not None and digest.removeprefix(
        "sha256:"
    ) != artifact_sha256.removeprefix("sha256:"):
        errors.append(
            "runtime cost receipt artifact digest differs from committed artifact"
        )

    raw_events = receipt.get("events")
    events: list[Mapping[str, Any]] = []
    if not isinstance(raw_events, list):
        errors.append("runtime cost receipt events are not an array")
    else:
        seen: set[str] = set()
        for event in raw_events:
            if (
                not isinstance(event, Mapping)
                or set(event) != RUNTIME_COST_EVENT_FIELDS
            ):
                errors.append("runtime cost receipt event fields are not exact")
                continue
            event_id = event.get("id")
            kind = event.get("kind")
            if not _text(event_id):
                errors.append("runtime cost receipt event ID is missing")
            elif str(event_id) in seen:
                errors.append("runtime cost receipt repeats an event ID")
            else:
                seen.add(str(event_id))
            if kind not in RUNTIME_COST_EVENT_KINDS:
                errors.append("runtime cost receipt event kind is not canonical")
            events.append(event)

    local = receipt.get("local")
    if not isinstance(local, Mapping) or set(local) != RUNTIME_COST_LOCAL_FIELDS:
        errors.append("runtime cost receipt local fields are not exact")
    else:
        errors.extend(
            defect
            for field in sorted(RUNTIME_COST_LOCAL_FIELDS)
            for defect in _cost_value(
                local.get(field), label=field, integer=field.endswith("_bytes")
            )
        )

    native = receipt.get("native")
    if not isinstance(native, Mapping) or any(
        key not in {"money", "tokens"} for key in native
    ):
        errors.append("runtime cost receipt native dimensions are malformed")
    else:
        for dimension, raw_dimension in native.items():
            if dimension == "money":
                errors.extend(_cost_value(raw_dimension, label="money"))
                continue
            if not isinstance(raw_dimension, Mapping) or not raw_dimension:
                errors.append("runtime cost receipt tokens are malformed")
                continue
            for name, value in raw_dimension.items():
                errors.extend(_cost_value(value, label=f"tokens.{name}", integer=True))

    coordination = receipt.get("coordination")
    if (
        not isinstance(coordination, Mapping)
        or set(coordination) != RUNTIME_COST_COORDINATION_FIELDS
    ):
        errors.append("runtime cost receipt coordination fields are not exact")
    else:
        for field in sorted(RUNTIME_COST_COORDINATION_FIELDS - {"provenance"}):
            value = coordination.get(field)
            if type(value) is not int or value < 0:
                errors.append(
                    f"runtime cost receipt coordination {field} is not a count"
                )
        if not _text(coordination.get("provenance")):
            errors.append("runtime cost receipt coordination provenance is missing")
        if not errors and isinstance(raw_events, list):
            expected = _event_counts(events)
            for field, value in expected.items():
                if coordination.get(field) != value:
                    errors.append(
                        f"runtime cost receipt coordination {field} disagrees with event identities"
                    )
    return errors


def produce_runtime_cost_receipt(
    *,
    artifact_path: str,
    artifact_commit: str,
    artifact_sha256: str,
    events: Sequence[Mapping[str, Any]],
    local: Mapping[str, Any],
    native: Mapping[str, Any] | None = None,
) -> str:
    """Produce canonical receipt bytes from runtime/event inputs.

    The coordination counts are calculated here from event identities.  A
    supplied coordination or ``cost_vector`` is rejected rather than trusted.
    """

    if native is None:
        native = {}
    if (
        not isinstance(local, Mapping)
        or "cost_vector" in local
        or "coordination" in local
    ):
        raise RuntimeCostReceiptError(
            "caller-supplied cost vector or coordination is not evidence"
        )
    if "cost_vector" in native or "coordination" in native:
        raise RuntimeCostReceiptError(
            "caller-supplied cost vector or coordination is not evidence"
        )
    normalized_events = [dict(event) for event in events]
    if any(
        not isinstance(event, Mapping)
        or set(event) != RUNTIME_COST_EVENT_FIELDS
        or not _text(event.get("id"))
        or event.get("kind") not in RUNTIME_COST_EVENT_KINDS
        for event in normalized_events
    ):
        raise RuntimeCostReceiptError("runtime cost receipt events are malformed")
    event_ids = [str(event["id"]) for event in normalized_events]
    if len(event_ids) != len(set(event_ids)):
        raise RuntimeCostReceiptError("runtime cost receipt repeats an event ID")
    receipt: dict[str, Any] = {
        "artifact_commit": artifact_commit,
        "artifact_path": artifact_path,
        "artifact_sha256": artifact_sha256,
        "coordination": {
            **_event_counts(
                [event for event in normalized_events if isinstance(event, Mapping)]
            ),
            "provenance": "event-identities",
        },
        "events": normalized_events,
        "local": dict(local),
        "native": dict(native),
        "schema": RUNTIME_COST_RECEIPT_SCHEMA,
    }
    errors = validate_runtime_cost_receipt(receipt)
    if errors:
        raise RuntimeCostReceiptError("; ".join(errors))
    return f"{canonical_json(receipt)}\n"


@dataclass(frozen=True)
class PreflightRoute:
    """The selected launch call after capability admission."""

    call_id: str
    receipt_producing_launch_call: str
    required_coordinates: tuple[str, ...] = REQUIRED_COORDINATES


def _calls(inventory: object) -> list[Mapping[str, Any]]:
    raw = inventory.get("launch_calls") if isinstance(inventory, Mapping) else inventory
    if not isinstance(raw, Sequence) or isinstance(raw, (str, bytes)):
        raise ProtectedAdmissionError("launch inventory must contain launch_calls")
    if any(not isinstance(call, Mapping) for call in raw):
        raise ProtectedAdmissionError("launch inventory contains a malformed call")
    return list(raw)


def _call_text(call: Mapping[str, Any]) -> str:
    value = call.get("receipt_producing_launch_call", call.get("command"))
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        value = " ".join(str(part) for part in value)
    if not _text(value):
        return ""
    return str(value).strip()


def _proves(call: Mapping[str, Any], coordinate: str) -> bool:
    raw = call.get("proves", call.get("receipt_fields", ()))
    if isinstance(raw, Mapping):
        return raw.get(coordinate) is True
    return (
        isinstance(raw, Iterable)
        and not isinstance(raw, (str, bytes))
        and coordinate in raw
    )


def _selector_value(call: Mapping[str, Any], selector: str) -> object:
    """The model or effort a call names: its parameters first, `{name}_selector` second."""

    raw = call.get(
        "accepted_parameters",
        call.get("parameters", call.get("selectors", {})),
    )
    value: object = raw.get(selector) if isinstance(raw, Mapping) else None
    if value is None:
        value = call.get(f"{selector}_selector")
    return value


def _explicit_selector(call: Mapping[str, Any], coordinate: str) -> bool:
    """Require a selector accepted by the chosen call, not a runtime default."""

    selector = {
        "accepted_model": "model",
        "accepted_effort": "effort",
    }.get(coordinate)
    if selector is None:
        return True
    value = _selector_value(call, selector)
    if not _text(value):
        return False
    return str(value).casefold() not in {"default", "inherited"}


def _judgment_floor(
    runtime: str, envelope: Mapping[str, Any], contract: str
) -> tuple[str, str]:
    """The strongest route the envelope's judged tiers and Start profile resolve to.

    The one derivation preflight and a new admission share, so neither can drift
    from the other. It resolves under today's contract, never a retained one.
    """
    from tools.launch_preconditions import (
        judgment_strength,
        judgment_tiers,
        resolve_judgment_route,
    )

    return max(
        (
            resolve_judgment_route(
                runtime, tier, envelope.get("start_profile", "default"), contract
            )
            for tier in judgment_tiers(envelope, "standard")
        ),
        key=judgment_strength,
    )


def floor_efforts(
    runtime: str, model: str, allowed: Sequence[tuple[str, str]]
) -> list[str]:
    """Every effort the judgment floor *allowed* lists for *model*.

    The one membership test preflight, a new admission and the terminal owner
    share. A Codex rung is an exact pair. A Claude pair is a listed family
    minimum: *model* takes the efforts of each listed arm whose minimum it meets
    through `model_at_or_above`, so one arm's effort never admits another family.
    """
    if runtime != "claude-code":
        return [effort for listed, effort in allowed if listed == model]
    from tools.launch_preconditions import model_at_or_above

    return [effort for listed, effort in allowed if model_at_or_above(model, listed)]


def _alias_efforts(alias: str, allowed: Sequence[tuple[str, str]]) -> list[str]:
    """Every effort the floor lists on a Claude arm whose family token is *alias*.

    The token is the listed canonical id's own family (`claude_model`), never a
    typed alias list, so `Opus`, an unknown token or an off-floor family is none.
    """
    from tools.launch_preconditions import claude_model

    return [
        effort
        for listed, effort in allowed
        if (model := claude_model(listed)) is not None and model.family == alias
    ]


def _floor_listing(runtime: str, allowed: Sequence[tuple[str, str]]) -> str:
    """The floor's pairs as a refusal names them; a Claude pair is a family minimum."""
    listed = ", ".join(f"{model}/{effort}" for model, effort in allowed)
    if runtime != "claude-code" or not listed:
        return listed or "none"
    return (
        f"the family minimums {listed}, or a newer release of the same family at "
        "that effort"
    )


def _admit_judgment_pair(call: Mapping[str, Any], context: Mapping[str, Any]) -> None:
    """Apply today's judgment floor only to a new native protected launch.

    A well-formed call the floor refuses raises :class:`JudgmentRefusal`; a
    structurally malformed context or envelope stays a plain admission error.
    """
    from tools import codex_native
    from tools.launch_preconditions import (
        RUNTIME_EXECUTION_CONTRACT,
        codex_preflight,
        judgment_pairs_at_or_above,
    )

    runtime = call.get("runtime", context.get("execution_runtime"))
    if runtime == "claude":
        runtime = "claude-code"
    declared_runtime = context.get("execution_runtime", runtime)
    if declared_runtime == "claude":
        declared_runtime = "claude-code"
    if not _text(runtime):
        raise JudgmentRefusal(
            "JUDGMENT_ROUTE_UNRESOLVED: the selected call names no `runtime` and its "
            "execution_context names no `execution_runtime`"
        )
    if runtime != declared_runtime:
        raise JudgmentRefusal("protected judgment launch runtime differs from context")
    dispatch = context.get("protected_dispatch", {})
    envelope = dispatch.get("envelope", {}) if isinstance(dispatch, Mapping) else {}
    if not isinstance(envelope, Mapping):
        raise ProtectedAdmissionError("protected judgment launch envelope is malformed")
    contract = RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8")
    try:
        floor = _judgment_floor(runtime, envelope, contract)
    except ValueError as error:
        raise JudgmentRefusal(str(error)) from error
    pair = (
        str(_selector_value(call, "model")),
        str(_selector_value(call, "effort")),
    )
    named = (envelope.get("model"), envelope.get("effort"))
    if any(named) and named != pair:
        raise JudgmentRefusal("protected judgment launch differs from envelope pair")
    allowed: list[tuple[str, str]] = []
    transport = "cli"
    catalogue: Mapping[str, Any] | None = None
    if runtime != "claude-code":
        catalogue_path = call.get("catalogue", context.get("catalogue"))
        if not isinstance(catalogue_path, str) or not catalogue_path:
            raise JudgmentRefusal(
                "protected judgment launch requires a live catalogue: name "
                "`catalogue` on the selected call or its execution_context"
            )
        path = Path(catalogue_path)
        try:
            data = json.loads(path.read_text())
        except (OSError, ValueError) as error:
            raise JudgmentRefusal(
                "protected judgment launch catalogue is unreadable"
            ) from error
        if isinstance(data, Mapping) and data.get("schema") == codex_native.SCHEMA:
            try:
                transport, catalogue = "native", codex_native.capabilities(path)
            except ValueError as error:
                raise JudgmentRefusal(
                    f"protected judgment launch catalogue is unreadable: {error}"
                ) from error
        elif isinstance(data, Mapping) and data.get("status") == "ready":
            listing = data.get("catalogue")
            if not isinstance(listing, dict):
                raise JudgmentRefusal(
                    "protected judgment launch catalogue is unreadable"
                )
            transport, catalogue = "cli", listing
            try:
                codex_preflight(str(data.get("version", "")), catalogue, *pair)
            except ValueError as error:
                raise JudgmentRefusal(str(error)) from error
        else:
            raise JudgmentRefusal("protected judgment launch catalogue is unreadable")
    try:
        allowed.extend(
            judgment_pairs_at_or_above(
                runtime, floor, contract, catalogue=catalogue, transport=transport
            )
        )
    except ValueError as error:
        raise JudgmentRefusal(str(error)) from error
    efforts = floor_efforts(runtime, pair[0], allowed)
    if runtime == "claude-code":
        from tools import claude_models

        try:
            claude_models.canonical(pair[0])
        except ValueError as error:
            raise JudgmentRefusal(str(error)) from error
    if pair[1] not in efforts:
        raise JudgmentRefusal(
            "protected judgment launch pair is unavailable or below the required floor "
            f"{floor[0]}/{floor[1]}: {pair[0]}/{pair[1]} is not one of "
            f"{_floor_listing(runtime, allowed)}",
            "accepted_effort" if efforts else "accepted_model",
        )
    if runtime == "claude-code":
        import time

        try:
            claude_models.require_pair(
                pair[0], pair[1], call.get("model_evidence"), at=time.time() * 1000
            )
        except ValueError as error:
            raise JudgmentRefusal(str(error)) from error


def preflight_launch(
    inventory: object, *, selected_call: str | None = None, reserve_hunt: bool = False
) -> dict[str, Any]:
    """Select one capable call or return one canonical blocked handoff.

    Selection is explicit.  A model default, inherited effort, or generic agent
    API never counts as evidence for a coordinate.  A well-formed call the
    judgment floor refuses is blocked too, its handoff beside a ``reason``;
    only a malformed inventory raises.
    """

    calls = _calls(inventory)
    if not calls:
        return blocked_handoff(
            "accepted_model", "preflight: enumerate a receipt-producing launch call"
        )
    chosen: Mapping[str, Any] | None = None
    if selected_call is not None:
        matches = [call for call in calls if call.get("id") == selected_call]
        if len(matches) != 1:
            return blocked_handoff(
                "accepted_model", "preflight: select one enumerated launch call"
            )
        chosen = matches[0]
    else:
        selected = [call for call in calls if call.get("selected") is True]
        if len(selected) == 1:
            chosen = selected[0]
        else:
            return blocked_handoff(
                "accepted_model", "preflight: select exactly one enumerated launch call"
            )
    assert chosen is not None
    call_id = chosen.get("id")
    if not _text(call_id):
        return blocked_handoff(
            "accepted_model", "preflight: selected launch call must have an id"
        )
    call_text = _call_text(chosen)
    if not call_text:
        return blocked_handoff(
            "accepted_model", "preflight: selected call must expose its launch command"
        )
    from tools import agy_models

    declared = (
        inventory.get("execution_context") if isinstance(inventory, Mapping) else None
    )
    declared = declared if isinstance(declared, Mapping) else {}
    agy_refusal = agy_models.protected_step_refusal(
        "launch-verify",
        chosen.get("runtime"),
        declared.get("execution_runtime"),
        declared.get("orchestrator_runtime"),
    )
    if agy_refusal is not None:
        return {**blocked_handoff("accepted_model", call_text), "reason": agy_refusal}
    for coordinate in REQUIRED_COORDINATES:
        if not _explicit_selector(chosen, coordinate) or not _proves(
            chosen, coordinate
        ):
            return blocked_handoff(coordinate, call_text)
    context = (
        inventory.get("execution_context", {}) if isinstance(inventory, Mapping) else {}
    )
    if not isinstance(context, Mapping):
        raise ProtectedAdmissionError("protected launch execution_context is malformed")
    try:
        _admit_judgment_pair(chosen, context)
    except JudgmentRefusal as refusal:
        return {
            **blocked_handoff(refusal.coordinate, call_text),
            "reason": str(refusal),
        }
    if context:
        from tools.launch_preconditions import assert_verifier_readiness

        assert_verifier_readiness(context, reserve_hunt=reserve_hunt)
    route = PreflightRoute(str(call_id), call_text)
    return {
        "status": "ready",
        "route": {
            "call_id": route.call_id,
            "receipt_producing_launch_call": route.receipt_producing_launch_call,
            "required_coordinates": list(route.required_coordinates),
        },
    }


def preflight_and_launch(
    inventory: object,
    launch: Any,
    *,
    selected_call: str | None = None,
) -> dict[str, Any]:
    """Run preflight exactly once and invoke ``launch`` only after admission."""

    result = preflight_launch(inventory, selected_call=selected_call, reserve_hunt=True)
    if result["status"] != "ready":
        return result
    result["launch_result"] = launch(result["route"])
    return result


def blocked_handoff(missing_coordinate: str, launch_call: str) -> dict[str, Any]:
    """Return the canonical pre-admission handoff shape."""

    if missing_coordinate not in REQUIRED_COORDINATES:
        raise ProtectedAdmissionError("unknown pre-admission coordinate")
    if not _text(launch_call):
        raise ProtectedAdmissionError("blocked handoff requires a launch call")
    return {
        "status": "blocked",
        "handoff": {
            "schema": PRE_ADMISSION_SCHEMA,
            "missing_admission_coordinate": missing_coordinate,
            "receipt_producing_launch_call": launch_call,
            "launch_performed": False,
            "state": "blocked",
        },
    }


@dataclass(frozen=True, eq=False)
class LaunchCalibrationRequest:
    """One tier-honouring row whose launch evidence a runtime adapter re-derives.

    ``entry`` is the declaration's own entry for the row, exactly as written;
    ``tier``, ``profile`` and ``cards`` come from the guide's plan (narrowed to a
    repair's card subset), never from the declaration; ``guide`` is the guide the
    reader was asked to check.
    """

    record: Path
    entry: Mapping[str, Any]
    declaration: Path
    declared_at: datetime
    declared_guide: str | None
    guide: Path | None
    tier: str
    profile: str
    cards: tuple[str, ...]


#: A verified tier/profile, or ``None``, and the one line saying why.
LaunchCalibration = tuple[tuple[str, str] | None, str | None]


class NativeAdapter(Protocol):
    """Adapter for one runtime's native launch/writer record format."""

    runtime: str
    operator_pair_launches: bool

    def read(self, path: Path) -> Mapping[str, Any]: ...

    def read_verifier(self, path: Path) -> Mapping[str, Any]: ...

    def read_writers(self, path: Path) -> Mapping[str, Any]: ...

    def launch_coordinates(self, path: Path) -> dict[str, str | None]: ...

    def calibrated_tier(self, path: Path) -> tuple[str, str] | None: ...

    def launch_calibration(
        self, request: LaunchCalibrationRequest, toolkit_root: Path | None = None
    ) -> LaunchCalibration: ...


def _records(path: Path) -> list[Mapping[str, Any]]:
    if not isinstance(path, Path):
        raise ProtectedAdmissionError("native evidence must be read from a Path")
    from tools import codex_native

    try:
        # A JSONL record ends only at "\n": JSON keeps U+2028 and U+2029 raw inside
        # strings, and str.splitlines() would split a transcript line on them.
        lines = codex_native.read_rollout_bytes(path).decode("utf-8").split("\n")
    except codex_native.RolloutReadError as error:
        raise ProtectedAdmissionError(
            f"cannot read native evidence: {error}"
        ) from error
    except OSError as error:
        raise ProtectedAdmissionError(f"cannot read native evidence: {path}") from error
    result: list[Mapping[str, Any]] = []
    for line in lines:
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except (json.JSONDecodeError, RecursionError) as error:
            raise ProtectedAdmissionError(
                "native evidence contains malformed JSON"
            ) from error
        if not isinstance(value, Mapping):
            raise ProtectedAdmissionError("native evidence record is not an object")
        result.append(value)
    if not result:
        raise ProtectedAdmissionError("native evidence is empty")
    return result


def _record_value(record: Mapping[str, Any], *keys: str) -> object:
    """Return one record's value for the first of ``keys`` it carries.

    A top-level key wins over the envelopes a runtime may wrap it in, so
    widening the nested set can never shadow a coordinate a record states
    outright.
    """

    for key in keys:
        if _text(record.get(key)):
            return record[key]
    for nested_key in ("message", "session_meta", "turn_context"):
        nested = record.get(nested_key)
        if isinstance(nested, Mapping):
            for key in keys:
                if _text(nested.get(key)):
                    return nested[key]
    return None


def _first_text(records: Sequence[Mapping[str, Any]], *keys: str) -> str | None:
    for record in records:
        value = _record_value(record, *keys)
        if _text(value):
            return str(value)
    return None


def _nested(value: object, *path: str) -> object:
    """Descend an exact key path, stopping at the first non-object."""

    for key in path:
        if not isinstance(value, Mapping):
            return None
        value = value.get(key)
    return value


def _issued(
    records: Sequence[Mapping[str, Any]],
    resolve: Callable[[Mapping[str, Any]], object],
) -> tuple[str | None, str | None]:
    """Return the first accepted coordinate and the instant it was issued.

    The issue instant is the timestamp of the record that actually carried the
    coordinate, never the transcript's first line.  A runtime states its
    accepted model only once it has answered, which is strictly after any writer
    it launched joined -- so a single-file read stays admissible against the
    ``joined_at`` < ``admission_started_at`` rule.
    """

    for record in records:
        value = resolve(record)
        if _text(value):
            timestamp = _record_value(record, "timestamp", "issued_at")
            return str(value), (str(timestamp) if _text(timestamp) else None)
    return None, None


def _merge_writers(
    explicit: Sequence[Mapping[str, str]], derived: Sequence[Mapping[str, str]]
) -> list[dict[str, str]]:
    """Union two writer readings; an explicit terminal marker wins."""

    rows: dict[str, dict[str, str]] = {row["owner"]: dict(row) for row in derived}
    rows.update({row["owner"]: dict(row) for row in explicit})
    return sorted(rows.values(), key=lambda item: item["owner"])


def _native_writers(records: Sequence[Mapping[str, Any]]) -> list[dict[str, str]]:
    writers: dict[str, dict[str, str]] = {}
    for record in records:
        owner = record.get("agentId", record.get("owner"))
        if not _text(owner):
            continue
        timestamp = record.get("timestamp", record.get("joined_at"))
        if not _text(timestamp):
            continue
        entry = writers.setdefault(
            str(owner), {"owner": str(owner), "joined_at": str(timestamp)}
        )
        terminal = record.get("terminal_state")
        if terminal in {"complete", "blocked"}:
            entry["terminal_state"] = str(terminal)
        kind = record.get("type", record.get("event"))
        event_msg = record.get("event_msg")
        if isinstance(event_msg, Mapping):
            kind = event_msg.get("type", kind)
        if kind in {"result", "task_complete", "terminal"}:
            entry["terminal_state"] = "complete"
        if record.get("turn_aborted") is True or kind == "turn_aborted":
            entry["terminal_state"] = "blocked"
    return sorted(
        (entry for entry in writers.values() if "terminal_state" in entry),
        key=lambda item: item["owner"],
    )


def _claude_returned(record: Mapping[str, Any]) -> bool:
    """Report whether one record is a sub-agent's returned final message."""

    if record.get("type") != "assistant":
        return False
    message = record.get("message")
    if not isinstance(message, Mapping) or message.get("stop_reason") == "tool_use":
        return False
    content = message.get("content")
    return isinstance(content, list) and any(
        isinstance(block, Mapping) and block.get("type") == "text" for block in content
    )


def _claude_transcript_writers(
    records: Sequence[Mapping[str, Any]],
) -> list[dict[str, str]]:
    """Derive writer terminal evidence from a live sub-agent transcript.

    Such a transcript carries no ``result`` record: it holds only ``user``,
    ``assistant`` and ``attachment`` lines. Its final reply is the last
    ``assistant`` or ``user`` record selected by ``wave_driver._workflow_final_reply``;
    trailing attachments do not replace it. An assistant reply holding a
    ``text`` block and a ``stop_reason`` other than ``tool_use`` returned;
    anything else reads ``blocked``. A still-running transcript is
    indistinguishable from an interrupted one, so ``blocked`` is the
    conservative reading of both.
    """

    last = records[-1]
    owner = last.get("agentId")
    if not _text(owner):
        return []
    joined_at = next(
        (
            str(record["timestamp"])
            for record in records
            if record.get("agentId") == owner and _text(record.get("timestamp"))
        ),
        None,
    )
    if joined_at is None:
        return []
    from tools.wave_driver import _workflow_final_reply

    final_reply = _workflow_final_reply(records)
    terminal_state = (
        "complete"
        if final_reply is not None and _claude_returned(final_reply)
        else "blocked"
    )
    return [
        {
            "joined_at": joined_at,
            "owner": str(owner),
            "terminal_state": terminal_state,
        }
    ]


def _codex_model(record: Mapping[str, Any]) -> object:
    """Read the accepted model from a rollout record, then from legacy shapes."""

    payload = record.get("payload")
    settings = _nested(payload, "collaboration_mode", "settings", "model")
    if _text(settings):
        return settings
    if isinstance(payload, Mapping) and _text(payload.get("model")):
        return payload["model"]
    return _record_value(record, "model")


def _codex_effort(record: Mapping[str, Any]) -> object:
    """Read the accepted effort from a rollout record, then from legacy shapes."""

    payload = record.get("payload")
    if isinstance(payload, Mapping):
        if _text(payload.get("effort")):
            return payload["effort"]
        settings = _nested(
            payload, "collaboration_mode", "settings", "reasoning_effort"
        )
        if _text(settings):
            return settings
    return _record_value(record, "effort")


def _codex_session(
    records: Sequence[Mapping[str, Any]],
) -> tuple[str | None, str | None]:
    """Return a rollout's session identity and the instant its file opened."""

    for record in records:
        if record.get("type") != "session_meta":
            continue
        payload = record.get("payload")
        owner: str | None = None
        if isinstance(payload, Mapping):
            # A child rollout's ``session_id`` names the root while ``id`` is
            # the child thread whose bytes this file records.
            for key in ("id", "session_id"):
                if _text(payload.get(key)):
                    owner = str(payload[key])
                    break
        opened = record.get("timestamp")
        return owner, (str(opened) if _text(opened) else None)
    return None, None


def _codex_rollout_writers(
    records: Sequence[Mapping[str, Any]],
) -> list[dict[str, str]]:
    """Derive a rollout's own writer row from its terminal ``event_msg``.

    A rollout is one session, so its session identity is the writer identity and
    its terminal event is whichever ``task_complete`` or ``turn_aborted`` came
    last -- the terminal type sits under ``payload``, not at the top level.
    """

    owner, joined_at = _codex_session(records)
    if owner is None or joined_at is None:
        return []
    terminal: str | None = None
    active_turn: object = None
    for record in records:
        payload = record.get("payload")
        kind = _nested(payload, "type")
        if kind == "task_started":
            terminal = None
            active_turn = _nested(payload, "turn_id")
        elif kind in {"task_complete", "turn_aborted"}:
            event_turn = _nested(payload, "turn_id")
            if active_turn and event_turn and active_turn != event_turn:
                continue
            terminal = "complete" if kind == "task_complete" else "blocked"
    if terminal is None:
        return []
    return [{"joined_at": joined_at, "owner": owner, "terminal_state": terminal}]


_CODEX_CHILD_SOURCE_KINDS = frozenset(
    {
        "subAgent",
        "subAgentReview",
        "subAgentCompact",
        "subAgentThreadSpawn",
        "subAgentOther",
    }
)


def _delegated_children_unreadable(reason: str) -> ProtectedAdmissionError:
    return ProtectedAdmissionError(f"DELEGATED_CHILDREN_UNREADABLE: {reason}")


def _codex_spawned_agents(
    records: Sequence[Mapping[str, Any]],
) -> tuple[bool, tuple[str, ...], tuple[str, ...]]:
    """Read native spawn events, including current namespace call/output pairs."""
    found = False
    children: list[str] = []
    tasks: list[str] = []
    calls: set[str] = set()
    for record in records:
        payload = record.get("payload")
        if not isinstance(payload, Mapping):
            continue
        if (
            record.get("type") == "response_item"
            and payload.get("type") == "function_call"
        ):
            if not (
                (
                    payload.get("namespace") == "collaboration"
                    and payload.get("name") == "spawn_agent"
                )
                or payload.get("name")
                in {"collaboration.spawn_agent", "multi_agent_v1__spawn_agent"}
            ):
                continue
            call_id = payload.get("call_id")
            if not _text(call_id) or call_id in calls:
                raise _delegated_children_unreadable(
                    "spawn_agent call identity is absent or repeated"
                )
            calls.add(str(call_id))
            found = True
        if record.get("type") != "event_msg" or payload.get("type") != "item_completed":
            continue
        item = payload.get("item")
        if (
            not isinstance(item, Mapping)
            or str(item.get("type", "")).casefold() != "collabagenttoolcall"
            or item.get("tool") != "spawn_agent"
        ):
            continue
        found = True
        receiver_ids = item.get("receiver_thread_ids")
        if (
            not isinstance(receiver_ids, list)
            or not receiver_ids
            or any(not _text(value) for value in receiver_ids)
        ):
            raise _delegated_children_unreadable(
                "spawn_agent event has no readable child thread ids"
            )
        children.extend(str(value) for value in receiver_ids)
    for call_id in calls:
        outputs = [
            r.get("payload", {})
            for r in records
            if r.get("type") == "response_item"
            and isinstance(r.get("payload"), Mapping)
            and r["payload"].get("type") == "function_call_output"
            and r["payload"].get("call_id") == call_id
        ]
        if len(outputs) != 1:
            raise _delegated_children_unreadable(
                "spawn_agent call has no unique completed output"
            )
        try:
            output = json.loads(outputs[0].get("output", ""))
        except (TypeError, ValueError) as error:
            raise _delegated_children_unreadable(
                "spawn_agent output is unreadable"
            ) from error
        if not isinstance(output, Mapping):
            raise _delegated_children_unreadable("spawn_agent output is unreadable")
        task = output.get("task_name")
        child = output.get("agent_id")
        if _text(task):
            tasks.append(str(task))
        elif _text(child):
            children.append(str(child))
        else:
            raise _delegated_children_unreadable(
                "spawn_agent output has no native child identity"
            )
    if len(children) != len(set(children)) or len(tasks) != len(set(tasks)):
        raise _delegated_children_unreadable(
            "spawn_agent events repeat a child identity"
        )
    return found, tuple(children), tuple(tasks)


def _codex_spawned_thread_ids(
    records: Sequence[Mapping[str, Any]],
) -> tuple[bool, tuple[str, ...]]:
    found, children, _ = _codex_spawned_agents(records)
    return found, children


def codex_spawned_thread_ids(path: Path) -> tuple[str, ...]:
    """Expose root spawn identities to the daemon client without a second parser."""

    _, children = _codex_spawned_thread_ids(_records(path))
    return children


def _codex_child_lineage(
    records: Sequence[Mapping[str, Any]],
) -> tuple[str | None, str | None]:
    """Read the parent and sub-agent source from a child's session metadata."""

    for record in records:
        if record.get("type") != "session_meta":
            continue
        payload = record.get("payload")
        if not isinstance(payload, Mapping):
            return None, None
        parent = payload.get("parentThreadId", payload.get("parent_thread_id"))
        source_kind = payload.get("sourceKind")
        source = payload.get("source")
        if isinstance(source, Mapping):
            nested = next(
                (
                    child
                    for key, child in source.items()
                    if str(key).casefold() == "subagent" and isinstance(child, Mapping)
                ),
                None,
            )
            if isinstance(nested, Mapping):
                spawn = nested.get("thread_spawn", nested.get("threadSpawn"))
                if isinstance(spawn, Mapping):
                    parent = spawn.get(
                        "parent_thread_id", spawn.get("parentThreadId", parent)
                    )
                if not _text(source_kind):
                    source_kind = "subAgent"
        return (
            str(parent) if _text(parent) else None,
            str(source_kind) if _text(source_kind) else None,
        )
    return None, None


def _codex_child_task_name(records: Sequence[Mapping[str, Any]]) -> str | None:
    for record in records:
        if record.get("type") == "session_meta":
            value = _nested(
                record.get("payload"),
                "source",
                "subagent",
                "thread_spawn",
                "agent_path",
            )
            return str(value) if _text(value) else None
    return None


def _codex_owned_child_records(
    records: list[Mapping[str, Any]], parent: Sequence[Mapping[str, Any]]
) -> list[Mapping[str, Any]]:
    """Exclude forked parent turns before reading a child's accepted coordinates."""
    if sum(record.get("type") == "session_meta" for record in records) < 2:
        return records
    inherited = {
        str(record["payload"]["turn_id"])
        for record in parent
        if isinstance(record.get("payload"), Mapping)
        and _text(record["payload"].get("turn_id"))
    }
    owned = [records[0]]
    active = False
    for record in records[1:]:
        payload = record.get("payload")
        if (
            record.get("type") == "event_msg"
            and isinstance(payload, Mapping)
            and payload.get("type") == "task_started"
        ):
            turn = payload.get("turn_id")
            active = _text(turn) and turn not in inherited
        if active:
            owned.append(record)
    if len(owned) == 1:
        raise _delegated_children_unreadable("forked child has no own native turn")
    return owned


def _codex_result_manifest(
    records: Sequence[Mapping[str, Any]],
) -> Mapping[str, Any] | None:
    manifests = [
        record for record in records if "threadId" in record and "children" in record
    ]
    if len(manifests) > 1:
        raise _delegated_children_unreadable(
            "native result contains more than one child manifest"
        )
    return manifests[0] if manifests else None


def _codex_bound_rollouts(
    records: Sequence[Mapping[str, Any]],
) -> list[list[Mapping[str, Any]]]:
    """Follow a daemon result to root and child rollout bytes, validating lineage."""

    from tools import codex_native

    if len(records) == 1 and records[0].get("schema") == codex_native.BINDING:
        try:
            return [list(codex_native.binding_records(records[0]))]
        except ValueError as error:
            raise ProtectedAdmissionError(str(error)) from error
    manifest = _codex_result_manifest(records)
    if manifest is None:
        spawned, _ = _codex_spawned_thread_ids(records)
        if spawned:
            raise _delegated_children_unreadable(
                "root rollout has spawn_agent events but no bound child manifest"
            )
        return [list(records)]

    root_id, root_path = manifest.get("threadId"), manifest.get("path")
    children = manifest.get("children")
    if not _text(root_id) or not _text(root_path) or not isinstance(children, list):
        raise _delegated_children_unreadable(
            "root result is missing threadId, path or children"
        )
    if any(not isinstance(child, Mapping) for child in children):
        raise _delegated_children_unreadable("child manifest row is unreadable")

    try:
        root_records = _records(Path(str(root_path)))
    except ProtectedAdmissionError as error:
        raise _delegated_children_unreadable(
            f"root rollout file is unreadable: {error}"
        ) from error
    actual_root, _ = _codex_session(root_records)
    if actual_root != root_id:
        raise _delegated_children_unreadable(
            "root rollout identity differs from the result manifest"
        )

    child_ids: list[str] = []
    child_tasks: list[str] = []
    child_groups: list[list[Mapping[str, Any]]] = []
    for child in children:
        child_id = child.get("threadId")
        parent = child.get("parentThreadId")
        source_kind = child.get("sourceKind")
        path = child.get("path")
        if not all(_text(value) for value in (child_id, parent, source_kind, path)):
            raise _delegated_children_unreadable(
                "child manifest is missing threadId, parentThreadId, sourceKind or path"
            )
        if parent != root_id or source_kind not in _CODEX_CHILD_SOURCE_KINDS:
            raise _delegated_children_unreadable(
                f"child {child_id} is not bound to the root as a subAgent"
            )
        child_ids.append(str(child_id))
        try:
            child_records = _records(Path(str(path)))
        except ProtectedAdmissionError as error:
            raise _delegated_children_unreadable(
                f"child {child_id} rollout file is unreadable: {error}"
            ) from error
        actual_child, _ = _codex_session(child_records)
        actual_parent, actual_source = _codex_child_lineage(child_records)
        if (
            actual_child != child_id
            or actual_parent != root_id
            or actual_source not in _CODEX_CHILD_SOURCE_KINDS
        ):
            raise _delegated_children_unreadable(
                f"child {child_id} rollout does not prove its parentThreadId and sourceKind"
            )
        task_name = _codex_child_task_name(child_records)
        if task_name is not None:
            child_tasks.append(task_name)
        child_records = _codex_owned_child_records(child_records, root_records)
        nested_spawn, _ = _codex_spawned_thread_ids(child_records)
        if nested_spawn:
            raise _delegated_children_unreadable(
                f"child {child_id} spawned descendants absent from the root manifest"
            )
        child_groups.append(child_records)

    if len(child_ids) != len(set(child_ids)) or str(root_id) in child_ids:
        raise _delegated_children_unreadable(
            "child manifest repeats a root or child thread id"
        )
    _, spawned_ids, spawned_tasks = _codex_spawned_agents(root_records)
    if len(child_tasks) != len(set(child_tasks)):
        raise _delegated_children_unreadable(
            "child manifest repeats a native agent_path"
        )
    missing = sorted(
        (set(spawned_ids) - set(child_ids)) | (set(spawned_tasks) - set(child_tasks))
    )
    if missing:
        raise _delegated_children_unreadable(
            "spawn_agent child is absent from the bound manifest: " + ", ".join(missing)
        )
    return [root_records, *child_groups]


class _NativeRecordAdapter:
    """Shared strictness for one runtime's native record reader.

    ``read`` is the single-file route and demands every coordinate, in the CLI's
    documented order.  ``read_verifier`` and ``read_writers`` are the two halves
    a cross-session, cross-runtime handover needs, and each computes and returns
    only its own half: in writer mode the launch coordinates are never resolved
    at all, so a writer's model or effort cannot reach ``verifier_resolved_*``.
    """

    runtime = ""
    label = ""
    #: Whether this runtime's launcher can carry a whole-wave operator pair.
    operator_pair_launches = False

    def calibrated_tier(self, path: Path) -> tuple[str, str] | None:
        return None

    def launch_calibration(
        self, request: LaunchCalibrationRequest, toolkit_root: Path | None = None
    ) -> LaunchCalibration:
        """No launch-calibration route: the row stays uncalibrated, silently."""

        return None, None

    def _launch(self, records: Sequence[Mapping[str, Any]]) -> dict[str, str | None]:
        raise NotImplementedError

    def _writers(self, records: Sequence[Mapping[str, Any]]) -> list[dict[str, str]]:
        raise NotImplementedError

    def _record_groups(self, path: Path) -> list[list[Mapping[str, Any]]]:
        return [_records(path)]

    def _writers_for_groups(
        self, groups: Sequence[Sequence[Mapping[str, Any]]]
    ) -> list[dict[str, str]]:
        writers: list[dict[str, str]] = []
        for records in groups:
            writers = _merge_writers(writers, self._writers(records))
        return writers

    def _validate_groups(
        self,
        groups: Sequence[Sequence[Mapping[str, Any]]],
        coordinates: frozenset[str],
    ) -> None:
        pass

    def _read(
        self, path: Path, coordinates: frozenset[str]
    ) -> tuple[dict[str, str | None], list[dict[str, str]]]:
        groups = self._record_groups(path)
        records = groups[0]
        self._validate_groups(groups, coordinates)
        launch = (
            self._launch(records)
            if coordinates & frozenset(VERIFIER_COORDINATES)
            else dict.fromkeys(VERIFIER_COORDINATES)
        )
        writers = (
            self._writers_for_groups(groups) if WRITER_COORDINATE in coordinates else []
        )
        available: dict[str, object] = {**launch, WRITER_COORDINATE: writers}
        missing = [
            name
            for name in ADAPTER_COORDINATES
            if name in coordinates and not available.get(name)
        ]
        if missing:
            raise ProtectedAdmissionError(
                f"{self.label} native record is missing {missing[0]}"
            )
        return launch, writers

    def read(self, path: Path) -> Mapping[str, Any]:
        launch, writers = self._read(path, frozenset(ADAPTER_COORDINATES))
        return {**launch, "writers": writers}

    def read_verifier(self, path: Path) -> Mapping[str, Any]:
        launch, _ = self._read(path, frozenset(VERIFIER_COORDINATES))
        return dict(launch)

    def read_writers(self, path: Path) -> Mapping[str, Any]:
        _, writers = self._read(path, frozenset({WRITER_COORDINATE}))
        return {"writers": writers}

    def launch_coordinates(self, path: Path) -> dict[str, str | None]:
        """Return the launch half, leaving a coordinate the record omits ``None``.

        ``read_verifier`` refuses the whole record on the first missing
        coordinate, which is what admission needs and the opposite of what a
        reading needs: a reader has to be able to say *this record carries a
        model and no effort* rather than decline to say anything.  Both routes
        descend through this class and through :func:`_records`, so exposing
        this adds no second reader of the native format.
        """

        return self._launch(self._record_groups(path)[0])


class ClaudeNativeRecordAdapter(_NativeRecordAdapter):
    runtime = "claude"
    label = "Claude"
    # `wave_driver.py prepare --operator-pair` launches a Claude wave at one pair.
    operator_pair_launches = True

    def _launch(self, records: Sequence[Mapping[str, Any]]) -> dict[str, str | None]:
        model, issued_at = _issued(
            records, lambda record: _record_value(record, "model")
        )
        return {
            "accepted_model": model,
            "accepted_effort": _first_text(records, "effort"),
            # ``agentId`` is the fresh per-launch identity.  ``sessionId`` names
            # the parent conversation a no-history run exists to exclude, so it
            # can only ever be the last resort.
            "no_history_run_id": (
                _first_text(records, "runId", "run_id")
                or _first_text(records, "agentId")
                or _first_text(records, "sessionId", "session_id")
            ),
            "issued_at": issued_at or _first_text(records, "timestamp", "issued_at"),
        }

    def _writers(self, records: Sequence[Mapping[str, Any]]) -> list[dict[str, str]]:
        return _merge_writers(
            _native_writers(records), _claude_transcript_writers(records)
        )


class CodexNativeRecordAdapter(_NativeRecordAdapter):
    runtime = "codex"
    label = "Codex"

    def calibrated_tier(self, path: Path) -> tuple[str, str] | None:
        from tools import codex_native

        records = _records(path)
        if len(records) != 1 or records[0].get("schema") != codex_native.BINDING:
            return None
        self._record_groups(path)  # Re-prove native call, child and live resolution.
        binding = records[0]
        declaration = json.loads(Path(binding["declaration"]).read_text())
        entry = next(a for a in declaration["agents"] if a["agent"] == binding["agent"])
        return str(entry["assigned_tier"]), str(entry["start_profile"])

    def launch_calibration(
        self, request: LaunchCalibrationRequest, toolkit_root: Path | None = None
    ) -> LaunchCalibration:
        """Re-derive a CLI/app-server launch's tier; the native binding is not this.

        A ``codex-native-binding-v1`` record proves itself through
        :meth:`calibrated_tier`, so it takes no second route here.
        """

        from tools import codex_native
        from tools.launch_preconditions import verify_codex_launch_calibration

        try:
            records = _records(request.record)
        except ProtectedAdmissionError as error:
            return None, f"calibration refused: {error}"
        if len(records) == 1 and records[0].get("schema") == codex_native.BINDING:
            return None, None
        return verify_codex_launch_calibration(request, toolkit_root=toolkit_root)

    def _record_groups(self, path: Path) -> list[list[Mapping[str, Any]]]:
        return _codex_bound_rollouts(_records(path))

    @staticmethod
    def _require_fresh_turns(groups: Sequence[Sequence[Mapping[str, Any]]]) -> None:
        for records in groups:
            turns = {
                str(record["payload"]["turn_id"])
                for record in records
                if record.get("type") == "event_msg"
                and isinstance(record.get("payload"), Mapping)
                and record["payload"].get("type") == "task_started"
                and _text(record["payload"].get("turn_id"))
            }
            contexts = [
                record for record in records if record.get("type") == "turn_context"
            ]
            pairs = {
                (_codex_model(record), _codex_effort(record)) for record in contexts
            }
            if len(turns) > 1 or len(pairs) > 1:
                raise _delegated_children_unreadable(
                    "protected owner continued beyond its original native turn/pair"
                )

    def read_verifier(self, path: Path) -> Mapping[str, Any]:
        # Retained historical root transcripts remain readable; a generated
        # launch wrapper attests one fresh protected turn, never a resumed one.
        if _codex_result_manifest(_records(path)) is not None:
            self._require_fresh_turns(self._record_groups(path))
        return super().read_verifier(path)

    def _validate_groups(
        self,
        groups: Sequence[Sequence[Mapping[str, Any]]],
        coordinates: frozenset[str],
    ) -> None:
        if WRITER_COORDINATE not in coordinates:
            self._require_fresh_turns(groups[1:])
        if len(groups) == 1:
            return
        checked = groups if WRITER_COORDINATE in coordinates else groups[1:]
        for records in checked:
            if WRITER_COORDINATE not in coordinates:
                contexts = [
                    record.get("payload", {})
                    for record in records
                    if record.get("type") == "turn_context"
                ]
                if not contexts or any(
                    context.get("approval_policy") != "never"
                    or _nested(context, "sandbox_policy", "type") != "read-only"
                    for context in contexts
                ):
                    raise _delegated_children_unreadable(
                        "protected helper does not prove read-only sandbox and never approval"
                    )
            launch = self._launch(records)
            if not all(
                launch.get(key)
                for key in ("accepted_model", "accepted_effort", "no_history_run_id")
            ):
                raise _delegated_children_unreadable(
                    "child has no accepted model/effort pair"
                )
            if not _codex_rollout_writers(records):
                owner, _ = _codex_session(records)
                raise _delegated_children_unreadable(
                    f"thread {owner or '<unknown>'} has no terminal rollout event"
                )

    def _launch(self, records: Sequence[Mapping[str, Any]]) -> dict[str, str | None]:
        model, issued_at = _issued(records, _codex_model)
        effort, _ = _issued(records, _codex_effort)
        session_id, _ = _codex_session(records)
        return {
            "accepted_model": model,
            "accepted_effort": effort,
            "no_history_run_id": session_id
            or _first_text(records, "id", "run_id", "session_id"),
            "issued_at": issued_at or _first_text(records, "timestamp", "issued_at"),
        }

    def _writers(self, records: Sequence[Mapping[str, Any]]) -> list[dict[str, str]]:
        return _merge_writers(_native_writers(records), _codex_rollout_writers(records))

    def _writers_for_groups(
        self, groups: Sequence[Sequence[Mapping[str, Any]]]
    ) -> list[dict[str, str]]:
        writers = super()._writers_for_groups(groups)
        if len(groups) == 1:
            return writers
        pairs: dict[str, tuple[str, str]] = {}
        for records in groups:
            owner, _ = _codex_session(records)
            model, _ = _issued(records, _codex_model)
            effort, _ = _issued(records, _codex_effort)
            if owner is None or model is None or effort is None:
                raise _delegated_children_unreadable(
                    f"thread {owner or '<unknown>'} has no accepted model/effort pair"
                )
            pairs[owner] = (model, effort)
        return [
            {
                **row,
                "accepted_model": pairs[row["owner"]][0],
                "accepted_effort": pairs[row["owner"]][1],
            }
            for row in writers
        ]


ADAPTERS: Mapping[str, NativeAdapter] = {
    "claude": ClaudeNativeRecordAdapter(),
    "claude-code": ClaudeNativeRecordAdapter(),
    "codex": CodexNativeRecordAdapter(),
}


def _adapter(runtime: str) -> NativeAdapter:
    adapter = ADAPTERS.get(runtime)
    if adapter is None:
        raise ProtectedAdmissionError(f"unsupported native runtime: {runtime}")
    return adapter


def native_runtimes() -> tuple[str, ...]:
    """Return the registered native runtime names, read at call time.

    A caller that offers these as a choice enumerates them here rather than
    carrying its own list, so a runtime added to :data:`ADAPTERS` is offered
    without a second edit and a removed one stops being offered at once.
    """

    return tuple(sorted(ADAPTERS))


def read_launch_coordinates(runtime: str, native_path: Path) -> dict[str, str | None]:
    """Read one native record's launch coordinates without demanding them all.

    This is the reading route beside the admission route: it returns whatever
    the record states and leaves the rest ``None`` for the caller to name.  It
    reuses the runtime's own adapter, so there is still exactly one parser of
    each native format in this repository.
    """

    return _adapter(runtime).launch_coordinates(native_path)


def read_launch_calibration(runtime: str, native_path: Path) -> tuple[str, str] | None:
    """A tier/profile proven by the runtime adapter, never a typed declaration."""
    return _adapter(runtime).calibrated_tier(native_path)


def verify_launch_calibration(
    runtime: str,
    request: LaunchCalibrationRequest,
    toolkit_root: Path | None = None,
) -> LaunchCalibration:
    """Re-derive one row's tier from its launch evidence, or say why not.

    ``(None, None)`` means the runtime has no such route at all; a refusal is
    ``(None, reason)``. No text field of the declaration grants anything here.
    """

    return _adapter(runtime).launch_calibration(request, toolkit_root)


def operator_pair_route(runtime: str) -> bool:
    """Whether *runtime*'s launcher can carry a whole-wave operator pair."""

    adapter = ADAPTERS.get(runtime)
    return bool(adapter is not None and adapter.operator_pair_launches)


def _captured_writer(row: object) -> dict[str, Any] | None:
    """Read the collection's capture instant beside its code-owned receipt.

    This supplies terminal facts for an orchestrator with no launched runtime.
    The full receipt identity, commit and union are still validated below.
    """
    if not isinstance(row, Mapping) or _instant(row.get("joined_at")) is None:
        return None
    terminal = row.get("terminal_receipt")
    if (
        not isinstance(terminal, Mapping)
        or terminal.get("schema") != TERMINAL_RECEIPT_SCHEMA
    ):
        return None
    return {
        "owner": terminal.get("owner"),
        "terminal_state": terminal.get("terminal_state"),
        "joined_at": row["joined_at"],
    }


def _judgment_catalogue(path: str) -> tuple[str, Mapping[str, Any]]:
    """Read a Codex catalogue in any shape a launch records, with its transport.

    A native capabilities file, the `status: ready` wrapper `codex-preflight` prints
    and the raw `model/list` listing protected dispatch writes each name the one
    transport their reader needs; preflight's own loader accepts the first two only.
    """
    from tools import codex_native

    file = Path(path)
    data = json.loads(file.read_text(encoding="utf-8"))
    if not isinstance(data, Mapping):
        raise ValueError("catalogue is not an object")
    if data.get("schema") == codex_native.SCHEMA:
        return "native", codex_native.capabilities(file)
    if data.get("status") == "ready":
        listing = data.get("catalogue")
        if not isinstance(listing, Mapping):
            raise ValueError("catalogue names no listing")
        return "cli", listing
    return "cli", data


def _require_judgment_floor(
    runtime: str,
    model: str,
    effort: str,
    context: Mapping[str, Any],
    calls_catalogue: object = None,
) -> None:
    """Refuse a new admission whose native pair is below the judgment floor.

    The floor is the one `_admit_judgment_pair` derives from the dispatch envelope
    in *context*, never below the runtime's own; an empty context is the runtime
    floor. A Codex pair is judged against the live catalogue its launch recorded:
    the context's, else the one on the launch's call row. Only a `claude-*`
    identifier is judged on Claude: it is what a Claude transcript records for a
    launched model. A floor family's alias is therefore no launched model and is
    refused; any other string names no ladder rung. Retained owners are read at
    their original floor by the terminal owner, never by this check.
    """
    from tools.launch_preconditions import (
        RUNTIME_EXECUTION_CONTRACT,
        judgment_pairs_at_or_above,
    )

    runtime = "claude-code" if runtime == "claude" else runtime
    declared = context.get("execution_runtime")
    if declared == "claude":
        declared = "claude-code"
    if declared is not None and declared != runtime:
        raise ProtectedAdmissionError(
            "new admission runtime differs from its launch context"
        )
    dispatch = context.get("protected_dispatch", {})
    envelope = dispatch.get("envelope", {}) if isinstance(dispatch, Mapping) else {}
    if not isinstance(envelope, Mapping):
        raise ProtectedAdmissionError("protected judgment launch envelope is malformed")
    named = (envelope.get("model"), envelope.get("effort"))
    if any(named) and named != (model, effort):
        raise ProtectedAdmissionError(
            "native verifier pair differs from its launch envelope pair"
        )
    catalogue_path: str | None = None
    if runtime == "codex":
        recorded = context.get("catalogue") or calls_catalogue
        if not isinstance(recorded, str) or not recorded:
            raise ProtectedAdmissionError(
                "new Codex admission names no catalogue: "
                "pass --launch-context or --dispatch-calls"
            )
        catalogue_path = recorded
    try:
        contract = RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8")
        floor = _judgment_floor(runtime, envelope, contract)
        transport, catalogue = (
            ("cli", None)
            if catalogue_path is None
            else _judgment_catalogue(catalogue_path)
        )
        allowed = judgment_pairs_at_or_above(
            runtime, floor, contract, catalogue=catalogue, transport=transport
        )
    except (OSError, ValueError) as error:
        raise ProtectedAdmissionError(
            f"protected judgment floor is unreadable: {error}"
        ) from error
    if runtime == "claude-code" and not model.startswith("claude-"):
        if _alias_efforts(model, allowed):
            raise ProtectedAdmissionError(
                f"native verifier model {model} is a floor family's alias, not the "
                "canonical identifier a Claude transcript records"
            )
        return
    if effort not in floor_efforts(runtime, model, allowed):
        raise ProtectedAdmissionError(
            f"native verifier pair {model}/{effort} is below the protected judgment "
            f"floor {floor[0]}/{floor[1]}: expected one of "
            f"{_floor_listing(runtime, allowed)}"
        )


def _require_claude_judgment_floor(model: str, effort: str) -> None:
    """The bare Claude reproduction check: the runtime's own floor, no launch context.

    A `produce_record` call that names no `judgment_context` is the reproduction
    path, so it applies no envelope and no Codex check; every new admission names
    its context and goes through `_require_judgment_floor` itself.
    """
    _require_judgment_floor("claude-code", model, effort, {})


def produce_record(
    runtime: str,
    native_path: Path,
    admitted_state: Mapping[str, Any],
    *,
    writer_runtime: str | Sequence[str] | None = None,
    writer_native_path: Path | Sequence[Path] | None = None,
    dispatch_calls_path: Path | None = None,
    judgment_context: Mapping[str, Any] | None = None,
    retained_toolkit: Path | None = None,
) -> str:
    """Produce canonical record bytes from native evidence and repo state.

    ``admitted_state`` supplies only current checkout facts and the verifier's
    envelope.  It may not contain ``direct_launch_receipt``; accepting one would
    turn a pasted lookalike into evidence.

    ``native_path`` is the verifier's own launch receipt.  A handover whose
    writers ran in an earlier session -- or in another runtime entirely -- passes
    their terminal evidence as ``writer_native_path``, read by its own adapter.
    Both arguments accept parallel sequences for mixed-runtime writers. Without
    native writer files, captured terminal receipts can supply the writer half;
    any remaining owner still needs the verifier file's native terminal evidence.

    ``judgment_context`` marks a **new** admission: the protected launch context
    (dispatch envelope, catalogue, execution runtime) the native pair is floored
    against, before any record is built. Without it this is the reproduction of an
    admission a launch already made, so it adds no envelope or Codex check and a
    Claude pair meets only the runtime floor; a retained admission is read at its
    original floor and must stay reproducible.
    """

    if "direct_launch_receipt" in admitted_state or "record" in admitted_state:
        raise ProtectedAdmissionError(
            "caller-supplied direct receipt objects are not launch evidence"
        )
    adapter = _adapter(runtime)
    paths = (
        []
        if writer_native_path is None
        else [writer_native_path]
        if isinstance(writer_native_path, Path)
        else list(writer_native_path)
    )
    runtimes = (
        [runtime] * len(paths)
        if writer_runtime is None
        else [writer_runtime]
        if isinstance(writer_runtime, str)
        else list(writer_runtime)
    )
    if not paths:
        if writer_runtime is not None:
            raise ProtectedAdmissionError(
                "writer runtime needs its own writer native record"
            )
        state_writers = admitted_state.get("writers", [])
        if state_writers and all(
            _captured_writer(row) is not None for row in state_writers
        ):
            native = adapter.read_verifier(native_path)
            writer_rows = []
        else:
            native = adapter.read(native_path)
            writer_rows = native["writers"]
    else:
        if len(paths) != len(runtimes):
            raise ProtectedAdmissionError(
                "writer runtimes and native records must pair exactly"
            )
        native = adapter.read_verifier(native_path)
        writer_rows = []
        for writer_kind, path in zip(runtimes, paths, strict=True):
            incoming = _adapter(writer_kind).read_writers(path)["writers"]
            duplicates = {row["owner"] for row in writer_rows} & {
                row["owner"] for row in incoming
            }
            if duplicates:
                raise ProtectedAdmissionError(
                    "duplicate native writer owner: " + ", ".join(sorted(duplicates))
                )
            writer_rows = _merge_writers(writer_rows, incoming)
    required = (
        "admission_started_at",
        "expected_base",
        "execution_owner",
        "verdict_owner",
        "verifier_resolved_model",
        "verifier_resolved_effort",
        "no_history_run_id",
        "writers",
    )
    missing = [key for key in required if key not in admitted_state]
    if missing:
        raise ProtectedAdmissionError(
            f"admitted repository state is missing {missing[0]}"
        )
    if native["issued_at"] != admitted_state["admission_started_at"]:
        raise ProtectedAdmissionError("native issue time differs from admission start")
    if native["no_history_run_id"] != admitted_state.get("no_history_run_id"):
        raise ProtectedAdmissionError("native run ID differs from admitted run ID")
    if native["accepted_model"] != admitted_state["verifier_resolved_model"]:
        raise ProtectedAdmissionError(
            "native model differs from admitted verifier model"
        )
    if native["accepted_effort"] != admitted_state["verifier_resolved_effort"]:
        raise ProtectedAdmissionError(
            "native effort differs from admitted verifier effort"
        )
    if judgment_context is None and adapter.runtime == "claude":
        _require_claude_judgment_floor(
            native["accepted_model"], native["accepted_effort"]
        )
    native_writers = {row["owner"]: row for row in writer_rows}
    rows: list[dict[str, Any]] = []
    for state_row in admitted_state["writers"]:
        if not isinstance(state_row, Mapping):
            raise ProtectedAdmissionError("admitted writer state is malformed")
        owner = state_row.get("owner")
        captured = _captured_writer(state_row)
        native_row = native_writers.get(owner)
        if not _text(owner) or (native_row is None and captured is None):
            raise ProtectedAdmissionError(
                "admitted writer is absent from native terminal record"
            )
        writer_row = native_row if native_row is not None else captured
        assert writer_row is not None
        rows.append(
            {
                "final_head": state_row.get("final_head"),
                "joined_at": captured["joined_at"]
                if captured is not None
                else writer_row["joined_at"],
                "owner": owner,
                "terminal_state": writer_row["terminal_state"],
                "workspace_closeout": state_row.get("workspace_closeout"),
            }
        )
        if "terminal_receipt" in state_row:
            rows[-1]["terminal_receipt"] = state_row["terminal_receipt"]
    owners = sorted(row["owner"] for row in rows)
    dispatch_binding = admitted_state.get("dispatch_payload_binding")
    calls_catalogue: object = None
    if dispatch_calls_path is not None:
        from tools.round_evidence import read_calls

        calls = read_calls(dispatch_calls_path, retained_toolkit=retained_toolkit)
        protected_calls = [
            call for call in calls if call.get("provenance") == "verification"
        ]
        if len(protected_calls) != 1:
            raise ProtectedAdmissionError(
                "dispatch calls must contain exactly one protected verification"
            )
        recorded_binding = protected_calls[0].get("dispatch_payload_binding")
        if recorded_binding is None:
            raise ProtectedAdmissionError(
                "protected verification launch has no dispatch payload binding"
            )
        if dispatch_binding is not None and dispatch_binding != recorded_binding:
            raise ProtectedAdmissionError(
                "admitted-state and launch-record payload bindings differ"
            )
        dispatch_binding = recorded_binding
        calls_catalogue = protected_calls[0].get("catalogue")
    if judgment_context is not None:
        _require_judgment_floor(
            adapter.runtime,
            native["accepted_model"],
            native["accepted_effort"],
            judgment_context,
            calls_catalogue,
        )
    record: dict[str, Any] = {
        "admission_started_at": admitted_state["admission_started_at"],
        "admitted_writer_rows": rows,
        "direct_launch_receipt": {
            "accepted_effort": native["accepted_effort"],
            "accepted_model": native["accepted_model"],
            "admitted_writer_owners": owners,
            "execution_owner": admitted_state["execution_owner"],
            "expected_base": admitted_state["expected_base"],
            "issued_at": native["issued_at"],
            "no_history_run_id": native["no_history_run_id"],
            "verdict_owner": admitted_state["verdict_owner"],
        },
        "schema": SCHEMA,
        "verifier_resolved_effort": admitted_state["verifier_resolved_effort"],
        "verifier_resolved_model": admitted_state["verifier_resolved_model"],
    }
    if dispatch_binding is not None:
        if "canonical_cwd" not in admitted_state:
            raise ProtectedAdmissionError(
                "dispatch payload binding requires canonical_cwd for recomputation"
            )
        record["schema"] = BOUND_SCHEMA
        record["dispatch_payload_binding"] = dispatch_binding
    errors = validate_record(
        record,
        root=Path(admitted_state["canonical_cwd"])
        if "canonical_cwd" in admitted_state
        else None,
        admitted_head=admitted_state["expected_base"],
        full_envelope={
            "resolved_model": admitted_state["verifier_resolved_model"],
            "resolved_effort": admitted_state["verifier_resolved_effort"],
            "expected_base": admitted_state["expected_base"],
            "no_history_run_id": admitted_state["no_history_run_id"],
            "execution_owner": admitted_state["execution_owner"],
            "verdict_owner": admitted_state["verdict_owner"],
        },
    )
    if errors:
        raise ProtectedAdmissionError("; ".join(errors))
    return f"{canonical_json(record)}\n"


def preflight(inventory: object, *, selected_call: str | None = None) -> dict[str, Any]:
    """Compatibility name for the code-owned preflight entry point."""

    return preflight_launch(inventory, selected_call=selected_call)


def emit_record(
    runtime: str,
    native_path: Path,
    admitted_state: Mapping[str, Any],
    *,
    writer_runtime: str | Sequence[str] | None = None,
    writer_native_path: Path | Sequence[Path] | None = None,
    dispatch_calls_path: Path | None = None,
    judgment_context: Mapping[str, Any] | None = None,
) -> str:
    """Compatibility name for the native producer entry point."""

    return produce_record(
        runtime,
        native_path,
        admitted_state,
        writer_runtime=writer_runtime,
        writer_native_path=writer_native_path,
        dispatch_calls_path=dispatch_calls_path,
        judgment_context=judgment_context,
    )


def validate_direct_record(
    record: object,
    *,
    admitted_head: str | None = None,
    full_envelope: Mapping[str, str] | None = None,
    require_envelope: bool = False,
    root: Path | None = None,
) -> list[str]:
    """Compatibility name for the production semantic validator."""

    return validate_record(
        record,
        admitted_head=admitted_head,
        full_envelope=full_envelope,
        require_envelope=require_envelope,
        root=root,
    )


def _cli(argv: list[str] | None = None) -> int:
    from tools.inner_redispatch import InnerRedispatchError

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--preflight", type=Path, help="normalized launch-call inventory JSON file"
    )
    parser.add_argument(
        "--selected-call", help="explicit launch-call id for --preflight"
    )
    parser.add_argument("--validate", type=Path, help="canonical JSON payload file")
    parser.add_argument(
        "--root",
        type=Path,
        help="target root used to recompute a bound dispatch during --validate",
    )
    parser.add_argument(
        "--runtime",
        choices=sorted((*ADAPTERS, "antigravity")),
        help="native runtime; antigravity refuses by name",
    )
    parser.add_argument(
        "--native", type=Path, help="the verifier's own native JSONL launch receipt"
    )
    parser.add_argument(
        "--writer-runtime",
        choices=sorted(ADAPTERS),
        action="append",
        help="runtime of --writer-native; defaults to --runtime",
    )
    parser.add_argument(
        "--writer-native",
        type=Path,
        action="append",
        help="separate native JSONL carrying writer terminal evidence",
    )
    parser.add_argument("--state", type=Path, help="current admitted-state JSON")
    parser.add_argument(
        "--dispatch-calls",
        type=Path,
        help="code-owned launch-call inventory carrying the sent payload binding",
    )
    parser.add_argument(
        "--launch-context",
        type=Path,
        help="protected launch context JSON (protected_dispatch.envelope, catalogue, "
        "execution_runtime) the new admission is floored against; a historical "
        "re-check uses --validate instead",
    )
    args = parser.parse_args(argv)
    try:
        if args.preflight is not None:
            inventory = json.loads(args.preflight.read_text(encoding="utf-8"))
            result = preflight_launch(inventory, selected_call=args.selected_call)
            print(
                json.dumps(
                    result, ensure_ascii=False, separators=(",", ":"), sort_keys=True
                )
            )
            return 0
        if args.validate is not None:
            errors = validate_record_bytes(
                args.validate.read_text(encoding="utf-8"), root=args.root
            )
            if errors:
                raise ProtectedAdmissionError("; ".join(errors))
            print("valid")
            return 0
        if args.runtime is None or args.native is None or args.state is None:
            parser.error("provide --validate or --runtime, --native, and --state")
        from tools import agy_models

        refusal = agy_models.protected_step_refusal("launch-verify", args.runtime)
        if refusal is not None:
            raise ProtectedAdmissionError(refusal)
        state = json.loads(args.state.read_text(encoding="utf-8"))
        if not isinstance(state, Mapping):
            raise ProtectedAdmissionError("admitted state is not an object")
        context: Mapping[str, Any] = {}
        if args.launch_context is not None:
            loaded = json.loads(args.launch_context.read_text(encoding="utf-8"))
            if not isinstance(loaded, Mapping):
                raise ProtectedAdmissionError("launch context is not an object")
            context = loaded
        envelope = context.get("protected_dispatch", {}).get("envelope", {})
        calls = args.dispatch_calls or envelope.get("dispatch_calls")
        print(
            produce_record(
                args.runtime,
                args.native,
                state,
                writer_runtime=args.writer_runtime,
                writer_native_path=args.writer_native,
                dispatch_calls_path=Path(calls) if calls else None,
                judgment_context=context,
            ),
            end="",
        )
        return 0
    except (OSError, ProtectedAdmissionError, InnerRedispatchError) as error:
        print(f"BLOCKED: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(_cli())
