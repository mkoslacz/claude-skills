#!/usr/bin/env python3
"""Bind one guide header before recording its attempt or dispatching a worker."""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lineage import (  # noqa: E402
    GraphError,
    LedgerError,
    StaleGraphHead,
    append_guide_bound_attempt,
)
from lineage.schema import EVIDENCE_DIGEST_CONTRACT_V1  # noqa: E402
from lineage.attempt_header import (  # noqa: E402
    GuideAttemptHeaderError,
    parse_bound_attempt_header,
)

from execution_contract import (  # noqa: E402
    ContractError,
    canonical_attempt,
    canonical_json,
    compile_worker_brief,
    load_json,
    prepare_external_output,
    write_prepared_json,
)


_REQUEST_FIELDS = {
    "guide_digest",
    "case_ids",
    "expected_graph_heads",
    "event",
    "worker_brief",
}
_EVENT_FIELDS = {"event_id", "project", "scope", "payload"}
_EVENT_OPTIONAL_FIELDS = {"recorded_at"}
_EVENT_PAYLOAD_FIELDS = {
    "guide_artifact_id",
    "base_ref_set",
    "head_ref_set",
    "expected_head_set",
}


def _object(value: object, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping) or not all(isinstance(key, str) for key in value):
        raise ContractError(f"{label} must be an object with string keys")
    return value


def _exact_keys(
    value: object,
    label: str,
    *,
    required: set[str],
    optional: set[str] | None = None,
) -> Mapping[str, Any]:
    mapping = _object(value, label)
    allowed = required | (optional or set())
    missing = sorted(required - set(mapping))
    unknown = sorted(set(mapping) - allowed)
    if missing:
        raise ContractError(f"{label} missing required field(s): {', '.join(missing)}")
    if unknown:
        raise ContractError(f"{label} has unknown field(s): {', '.join(unknown)}")
    return mapping


def _attempt_from_header(
    header: Mapping[str, str], case_ids: object
) -> dict[str, object]:
    attempt: dict[str, object] = {
        "attempt_id": header["attempt_id"],
        "case_ids": case_ids,
        "hypothesis_id": header["hypothesis_id"],
        "hypothesis_digest": header["hypothesis_digest"],
        "hypothesis": header["hypothesis"],
        f"{header['strategy_kind']}_digest": header["strategy_digest"],
        header["strategy_kind"]: header["strategy"],
    }
    return canonical_attempt(attempt)


def _event_from_template(
    value: object, attempt: Mapping[str, object]
) -> dict[str, object]:
    event = _exact_keys(
        value,
        "attempt dispatch event",
        required=_EVENT_FIELDS,
        optional=_EVENT_OPTIONAL_FIELDS,
    )
    payload = _exact_keys(
        event["payload"],
        "attempt dispatch event.payload",
        required=_EVENT_PAYLOAD_FIELDS,
    )
    return {
        **dict(event),
        "event_type": "attempt_started",
        "payload": {
            **dict(payload),
            **dict(attempt),
            "evidence_digest_contract": EVIDENCE_DIGEST_CONTRACT_V1,
        },
    }


def prepare_attempt_dispatch(
    guide_file: Path | str, workstream_id: str, request: object
) -> dict[str, object]:
    """Compile one header-derived event and worker brief without writing a graph."""

    raw = _exact_keys(request, "attempt dispatch request", required=_REQUEST_FIELDS)
    try:
        header = parse_bound_attempt_header(
            guide_file, raw["guide_digest"], workstream_id
        )
    except GuideAttemptHeaderError as error:
        raise ContractError(str(error)) from error
    attempt = _attempt_from_header(header, raw["case_ids"])
    worker_template = _object(raw["worker_brief"], "attempt dispatch worker_brief")
    if (
        "attempt" in worker_template
        or "workstream_id" in worker_template
        or "guide" in worker_template
    ):
        raise ContractError(
            "attempt dispatch worker_brief must not supply guide, attempt or workstream_id"
        )
    event = _event_from_template(raw["event"], attempt)
    event_payload = event["payload"]
    assert isinstance(event_payload, Mapping)
    brief = compile_worker_brief(
        {
            **dict(worker_template),
            "guide": {
                "artifact_id": event_payload["guide_artifact_id"],
                "digest": raw["guide_digest"],
            },
            "workstream_id": header["workstream_id"],
            "attempt": attempt,
        }
    )
    return {
        "header": header,
        "attempt": attempt,
        "event": event,
        "expected_graph_heads": raw["expected_graph_heads"],
        "worker_brief": brief,
    }


def dispatch_attempt(
    root: Path | str,
    guide_file: Path | str,
    workstream_id: str,
    request: object,
    *,
    writer: Callable[..., dict[str, Any]] = append_guide_bound_attempt,
) -> dict[str, object]:
    """Write one attempt only after the byte-bound brief and event both compile."""

    prepared = prepare_attempt_dispatch(guide_file, workstream_id, request)
    event = prepared["event"]
    assert isinstance(event, dict)
    appended = writer(
        root,
        event,
        prepared["expected_graph_heads"],
        guide_file,
        workstream_id,
    )
    return {**prepared, "event": appended}


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--guide-file", type=Path, required=True)
    parser.add_argument("--workstream", required=True)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--output", type=Path, help="external worker-brief output")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Emit the worker brief only after its guide-bound attempt is recorded."""

    args = parse_args(argv or sys.argv[1:])
    try:
        prepared = prepare_attempt_dispatch(
            args.guide_file, args.workstream, load_json(args.request)
        )
        brief = prepared["worker_brief"]
        assert isinstance(brief, dict)
        output = (
            prepare_external_output(Path(args.root), args.output)
            if args.output is not None
            else None
        )
        if output is not None and os.path.lexists(output.path):
            # This early refusal protects an already-present brief from a graph
            # append. `write_prepared_json` still owns the race boundary through
            # O_EXCL and a second no-follow parent validation.
            raise ContractError(
                f"output file already exists and will not be overwritten: {output.path}"
            )
        event = prepared["event"]
        assert isinstance(event, dict)
        append_guide_bound_attempt(
            args.root,
            event,
            prepared["expected_graph_heads"],
            args.guide_file,
            args.workstream,
        )
        if output is not None:
            write_prepared_json(output, brief, canonical=True)
        print(canonical_json(brief))
        return 0
    except (ContractError, GraphError, LedgerError, StaleGraphHead) as error:
        print(canonical_json({"status": "refused", "reason": str(error)}))
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
