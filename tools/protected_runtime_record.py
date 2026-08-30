#!/usr/bin/env python3
"""Produce and validate the protected-admission record.

This module is deliberately stateless.  A launch call is admitted only when the
runtime has enumerated every fact needed by the direct protected route.  Native
runtime records are the only source accepted by :func:`produce_record`; a caller
cannot pass a ready-made receipt and have it treated as launch evidence.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol


SCHEMA = "direct-protected-admission-v1"
PRE_ADMISSION_SCHEMA = "pre-admission-blocked-v1"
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


class ProtectedAdmissionError(ValueError):
    """A native record, route, or canonical record failed closed."""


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
        raise ProtectedAdmissionError("direct protected-admission JSON is not an object")
    if payload != f"{canonical_json(value)}\n":
        raise ProtectedAdmissionError(
            "direct protected-admission JSON is not canonical compact form"
        )
    return value


def validate_record(
    record: object,
    *,
    admitted_head: str | None = None,
    full_envelope: Mapping[str, str] | None = None,
    require_envelope: bool = False,
) -> list[str]:
    """Return semantic defects in one direct protected-admission object.

    ``full_envelope`` is the separately parsed report envelope.  It is optional
    for callers validating a freshly produced object, but when supplied every
    identity is bound to it.  No implementation rung or caller-provided receipt
    can fill a missing value.
    """

    if not isinstance(record, Mapping):
        return ["direct protected-admission JSON is not an object"]
    errors: list[str] = []
    if set(record) != RECORD_FIELDS:
        errors.append("direct protected-admission record fields are not exact")
    if record.get("schema") != SCHEMA:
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
            errors.append("direct launch receipt issued at differs from admission start")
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
                errors.append(f"direct launch receipt {field} differs from current envelope")
        candidate = receipt.get("expected_base")
        if not isinstance(candidate, str) or HEAD_RE.fullmatch(candidate) is None:
            errors.append("launch receipt expected base is not a full lowercase HEAD")
        else:
            expected_base = candidate
            if admitted_head is not None and candidate != admitted_head:
                errors.append("launch receipt expected base differs from the report's admitted HEAD")
            if full_envelope is not None and candidate != full_envelope.get("expected_base"):
                errors.append("launch receipt expected base differs from current envelope")
        raw_owners = receipt.get("admitted_writer_owners")
        if not isinstance(raw_owners, list) or any(not _text(owner) for owner in raw_owners):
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
    for row in raw_rows:
        if not isinstance(row, Mapping):
            errors.append("admitted writer row is not an object")
            continue
        if set(row) != WRITER_FIELDS:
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
        elif expected_base is not None and final_head != expected_base:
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
    if owners is not None and isinstance(receipt, Mapping):
        protected = {
            value
            for value in (receipt.get("execution_owner"), receipt.get("verdict_owner"))
            if _text(value)
        }
        if protected & set(owners):
            errors.append("writer owners overlap protected verifier identities")
    return errors


def validate_record_bytes(
    payload: str,
    *,
    admitted_head: str | None = None,
    full_envelope: Mapping[str, str] | None = None,
    require_envelope: bool = False,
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
    )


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


def _explicit_selector(call: Mapping[str, Any], coordinate: str) -> bool:
    """Require a selector accepted by the chosen call, not a runtime default."""

    selector = {
        "accepted_model": "model",
        "accepted_effort": "effort",
    }.get(coordinate)
    if selector is None:
        return True
    raw = call.get(
        "accepted_parameters",
        call.get("parameters", call.get("selectors", {})),
    )
    value: object = raw.get(selector) if isinstance(raw, Mapping) else None
    if value is None:
        value = call.get(f"{selector}_selector")
    if not _text(value):
        return False
    return str(value).casefold() not in {"default", "inherited"}


def preflight_launch(
    inventory: object, *, selected_call: str | None = None
) -> dict[str, Any]:
    """Select one capable call or return one canonical blocked handoff.

    Selection is explicit.  A model default, inherited effort, or generic agent
    API never counts as evidence for a coordinate.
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
    for coordinate in REQUIRED_COORDINATES:
        if not _explicit_selector(chosen, coordinate) or not _proves(chosen, coordinate):
            return blocked_handoff(coordinate, call_text)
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

    result = preflight_launch(inventory, selected_call=selected_call)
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


class NativeAdapter(Protocol):
    """Adapter for one runtime's native launch/writer record format."""

    runtime: str

    def read(self, path: Path) -> Mapping[str, Any]: ...


def _records(path: Path) -> list[Mapping[str, Any]]:
    if not isinstance(path, Path):
        raise ProtectedAdmissionError("native evidence must be read from a Path")
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise ProtectedAdmissionError(f"cannot read native evidence: {path}") from error
    result: list[Mapping[str, Any]] = []
    for line in lines:
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as error:
            raise ProtectedAdmissionError("native evidence contains malformed JSON") from error
        if not isinstance(value, Mapping):
            raise ProtectedAdmissionError("native evidence record is not an object")
        result.append(value)
    if not result:
        raise ProtectedAdmissionError("native evidence is empty")
    return result


def _first_text(records: Sequence[Mapping[str, Any]], *keys: str) -> str | None:
    for record in records:
        candidates: list[object] = [record.get(key) for key in keys]
        for nested_key in ("message", "session_meta", "turn_context"):
            nested = record.get(nested_key)
            if isinstance(nested, Mapping):
                candidates.extend(nested.get(key) for key in keys)
        for value in candidates:
            if _text(value):
                return str(value)
    return None


def _native_writers(records: Sequence[Mapping[str, Any]]) -> list[dict[str, str]]:
    writers: dict[str, dict[str, str]] = {}
    for record in records:
        owner = record.get("agentId", record.get("owner"))
        if not _text(owner):
            continue
        timestamp = record.get("timestamp", record.get("joined_at"))
        if not _text(timestamp):
            continue
        entry = writers.setdefault(str(owner), {"owner": str(owner), "joined_at": str(timestamp)})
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


class ClaudeNativeRecordAdapter:
    runtime = "claude"

    def read(self, path: Path) -> Mapping[str, Any]:
        records = _records(path)
        model = _first_text(records, "model")
        effort = _first_text(records, "effort")
        run_id = _first_text(records, "runId", "run_id", "sessionId", "session_id")
        issued_at = _first_text(records, "timestamp", "issued_at")
        writers = _native_writers(records)
        missing = [
            key
            for key, value in (
                ("accepted_model", model),
                ("accepted_effort", effort),
                ("no_history_run_id", run_id),
                ("writer_terminal_evidence", writers),
                ("issued_at", issued_at),
            )
            if not value
        ]
        if missing:
            raise ProtectedAdmissionError(
                f"Claude native record is missing {missing[0]}"
            )
        return {
            "accepted_model": model,
            "accepted_effort": effort,
            "no_history_run_id": run_id,
            "issued_at": issued_at,
            "writers": writers,
        }


class CodexNativeRecordAdapter:
    runtime = "codex"

    def read(self, path: Path) -> Mapping[str, Any]:
        records = _records(path)
        model = _first_text(records, "model")
        effort = _first_text(records, "effort")
        run_id = _first_text(records, "id", "run_id", "session_id")
        issued_at = _first_text(records, "timestamp", "issued_at")
        writers = _native_writers(records)
        missing = [
            key
            for key, value in (
                ("accepted_model", model),
                ("accepted_effort", effort),
                ("no_history_run_id", run_id),
                ("writer_terminal_evidence", writers),
                ("issued_at", issued_at),
            )
            if not value
        ]
        if missing:
            raise ProtectedAdmissionError(f"Codex native record is missing {missing[0]}")
        return {
            "accepted_model": model,
            "accepted_effort": effort,
            "no_history_run_id": run_id,
            "issued_at": issued_at,
            "writers": writers,
        }


ADAPTERS: Mapping[str, NativeAdapter] = {
    "claude": ClaudeNativeRecordAdapter(),
    "claude-code": ClaudeNativeRecordAdapter(),
    "codex": CodexNativeRecordAdapter(),
}


def produce_record(
    runtime: str,
    native_path: Path,
    admitted_state: Mapping[str, Any],
) -> str:
    """Produce canonical record bytes from native evidence and repo state.

    ``admitted_state`` supplies only current checkout facts and the verifier's
    envelope.  It may not contain ``direct_launch_receipt``; accepting one would
    turn a pasted lookalike into evidence.
    """

    if "direct_launch_receipt" in admitted_state or "record" in admitted_state:
        raise ProtectedAdmissionError(
            "caller-supplied direct receipt objects are not launch evidence"
        )
    adapter = ADAPTERS.get(runtime)
    if adapter is None:
        raise ProtectedAdmissionError(f"unsupported native runtime: {runtime}")
    native = adapter.read(native_path)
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
        raise ProtectedAdmissionError(f"admitted repository state is missing {missing[0]}")
    if native["issued_at"] != admitted_state["admission_started_at"]:
        raise ProtectedAdmissionError("native issue time differs from admission start")
    if native["no_history_run_id"] != admitted_state.get("no_history_run_id"):
        raise ProtectedAdmissionError("native run ID differs from admitted run ID")
    if native["accepted_model"] != admitted_state["verifier_resolved_model"]:
        raise ProtectedAdmissionError("native model differs from admitted verifier model")
    if native["accepted_effort"] != admitted_state["verifier_resolved_effort"]:
        raise ProtectedAdmissionError("native effort differs from admitted verifier effort")
    native_writers = {row["owner"]: row for row in native["writers"]}
    rows: list[dict[str, Any]] = []
    for state_row in admitted_state["writers"]:
        if not isinstance(state_row, Mapping):
            raise ProtectedAdmissionError("admitted writer state is malformed")
        owner = state_row.get("owner")
        if not _text(owner) or owner not in native_writers:
            raise ProtectedAdmissionError("admitted writer is absent from native terminal record")
        native_row = native_writers[owner]
        rows.append(
            {
                "final_head": state_row.get("final_head"),
                "joined_at": native_row["joined_at"],
                "owner": owner,
                "terminal_state": native_row["terminal_state"],
                "workspace_closeout": state_row.get("workspace_closeout"),
            }
        )
    owners = sorted(row["owner"] for row in rows)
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
    errors = validate_record(
        record,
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


def emit_record(runtime: str, native_path: Path, admitted_state: Mapping[str, Any]) -> str:
    """Compatibility name for the native producer entry point."""

    return produce_record(runtime, native_path, admitted_state)


def validate_direct_record(
    record: object,
    *,
    admitted_head: str | None = None,
    full_envelope: Mapping[str, str] | None = None,
    require_envelope: bool = False,
) -> list[str]:
    """Compatibility name for the production semantic validator."""

    return validate_record(
        record,
        admitted_head=admitted_head,
        full_envelope=full_envelope,
        require_envelope=require_envelope,
    )


def _cli(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--preflight", type=Path, help="normalized launch-call inventory JSON file"
    )
    parser.add_argument(
        "--selected-call", help="explicit launch-call id for --preflight"
    )
    parser.add_argument("--validate", type=Path, help="canonical JSON payload file")
    parser.add_argument("--runtime", choices=sorted(ADAPTERS), help="native runtime")
    parser.add_argument("--native", type=Path, help="native JSONL evidence")
    parser.add_argument("--state", type=Path, help="current admitted-state JSON")
    args = parser.parse_args(argv)
    try:
        if args.preflight is not None:
            inventory = json.loads(args.preflight.read_text(encoding="utf-8"))
            result = preflight_launch(inventory, selected_call=args.selected_call)
            print(json.dumps(result, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
            return 0
        if args.validate is not None:
            errors = validate_record_bytes(args.validate.read_text(encoding="utf-8"))
            if errors:
                raise ProtectedAdmissionError("; ".join(errors))
            print("valid")
            return 0
        if args.runtime is None or args.native is None or args.state is None:
            parser.error("provide --validate or --runtime, --native, and --state")
        state = json.loads(args.state.read_text(encoding="utf-8"))
        if not isinstance(state, Mapping):
            raise ProtectedAdmissionError("admitted state is not an object")
        print(produce_record(args.runtime, args.native, state), end="")
        return 0
    except (OSError, ProtectedAdmissionError) as error:
        print(f"BLOCKED: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(_cli())
