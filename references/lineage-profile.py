#!/usr/bin/env python3
"""Run the opt-in V4 lineage profiling harness on disposable fixtures only.

This is deliberately a separate launcher rather than a ``lineage-v4.py``
subcommand.  Normal protocol invocations retain their exact JSON and write
contract; profiling has its own explicit output paths and never targets the
caller-selected repository for writer scenarios.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# The launcher intentionally extends sys.path before importing the harness.
# ruff: noqa: E402
from lineage.profile_harness import (
    DEFAULT_LINEAR_EVENT_COUNT,
    ProfileHarness,
    ROUTINE_OPERATIONS,
    build_profile_observation_receipt,
    profile_census,
    write_profile_observation,
)


def _external_path(
    raw: str, source_root: Path, parser: argparse.ArgumentParser
) -> Path:
    """Refuse a durable diagnostic artifact inside the source checkout."""

    candidate = Path(raw).expanduser().resolve()
    try:
        candidate.relative_to(source_root)
    except ValueError:
        return candidate
    parser.error("PROFILE_OUTPUT_MUST_BE_OUTSIDE_SOURCE_ROOT")
    raise AssertionError("argparse.error exits")  # pragma: no cover


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument(
        "--root",
        type=Path,
        default=None,
        help="source checkout used only for the dispatcher/skill census (default: launcher checkout)",
    )
    command.add_argument(
        "--samples",
        type=int,
        default=5,
        help="timing samples per operation (minimum: 5)",
    )
    command.add_argument(
        "--warmups", type=int, default=1, help="untimed warmups per operation"
    )
    command.add_argument(
        "--linear-events",
        type=int,
        default=DEFAULT_LINEAR_EVENT_COUNT,
        help="exact event count for the scalable linear history (default: 512)",
    )
    command.add_argument(
        "--census-only",
        action="store_true",
        help="print the derived dispatcher/skill census without profiling",
    )
    command.add_argument(
        "--output", help="optional full report JSON path; must be outside --root"
    )
    command.add_argument(
        "--profile-output",
        help="optional cProfile-only JSON path; must be outside --root",
    )
    command.add_argument(
        "--operations",
        help="comma-separated profile operation IDs; unknown IDs fail closed",
    )
    command.add_argument(
        "--observation-output",
        help="optional bounded observation receipt path; must be outside --root",
    )
    command.add_argument(
        "--observed-ref-set",
        help="JSON ref-set identity required with --observation-output",
    )
    command.add_argument(
        "--host-wait-facts",
        help="optional JSON host queue/wait facts for --observation-output",
    )
    return command


def _selected_operations(
    raw: str | None, command: argparse.ArgumentParser
) -> tuple[Any, ...]:
    if raw is None:
        return ROUTINE_OPERATIONS
    requested = [item.strip() for item in raw.split(",") if item.strip()]
    if not requested:
        command.error("PROFILE_OPERATIONS_REQUIRED")
    if len(requested) != len(set(requested)):
        command.error("PROFILE_DUPLICATE_OPERATION")
    known = {operation.operation_id: operation for operation in ROUTINE_OPERATIONS}
    unknown = sorted(set(requested) - set(known))
    if unknown:
        command.error("PROFILE_UNKNOWN_OPERATION:" + ",".join(unknown))
    return tuple(known[operation_id] for operation_id in requested)


def _json_argument(
    raw: str | None, *, label: str, command: argparse.ArgumentParser
) -> Any:
    if raw is None:
        command.error(label)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        command.error(label)
    raise AssertionError("argparse.error exits")  # pragma: no cover


def main(argv: list[str] | None = None) -> int:
    command = parser()
    args = command.parse_args(argv)
    source_root = (args.root if args.root is not None else ROOT).resolve()
    if not source_root.is_dir():
        command.error("PROFILE_SOURCE_ROOT_UNAVAILABLE")
    # An explicit ``--root .`` has historically meant "write in this checkout"
    # to protocol tools.  This launcher does not do that, and rejects the shape
    # outright for a full benchmark so nobody reads it as a safe writer target.
    if (
        not args.census_only
        and args.root is not None
        and source_root == Path.cwd().resolve()
    ):
        command.error("PROFILE_WRITER_ROOT_FORBIDDEN")
    output_path = (
        _external_path(args.output, source_root, command) if args.output else None
    )
    profile_output_path = (
        _external_path(args.profile_output, source_root, command)
        if args.profile_output
        else None
    )
    observation_output_path = (
        _external_path(args.observation_output, source_root, command)
        if args.observation_output
        else None
    )
    if args.census_only and observation_output_path is not None:
        command.error("PROFILE_OBSERVATION_REQUIRES_BENCHMARK")
    observation_ref_identity: Any | None = None
    observation_host_wait_facts: Any | None = None
    if observation_output_path is not None:
        observation_ref_identity = _json_argument(
            args.observed_ref_set,
            label="PROFILE_OBSERVATION_REF_IDENTITY_REQUIRED",
            command=command,
        )
        if args.host_wait_facts is not None:
            observation_host_wait_facts = _json_argument(
                args.host_wait_facts,
                label="PROFILE_OBSERVATION_HOST_FACTS_INVALID",
                command=command,
            )
    selected = _selected_operations(args.operations, command)
    if args.census_only:
        value: dict[str, Any] = {
            "schema": "lineage-profile-census/v1",
            "census": profile_census(source_root),
        }
    else:
        value = ProfileHarness(
            source_root,
            samples=args.samples,
            warmups=args.warmups,
            linear_event_count=args.linear_events,
        ).run(selected)
    if output_path is not None:
        _write_json(output_path, value)
    if profile_output_path is not None:
        if args.census_only:
            command.error("PROFILE_OUTPUT_REQUIRES_BENCHMARK")
        _write_json(
            profile_output_path,
            {
                "schema": "lineage-profile-cprofile/v1",
                "profile_digest": value["profile_digest"],
                "operations": [
                    {
                        "operation_id": operation["operation_id"],
                        "public_api": operation["public_api"],
                        "function_profile": operation["function_profile"],
                    }
                    for operation in value["operations"]
                ],
            },
        )
    if observation_output_path is not None:
        if observation_ref_identity is None:  # Defensive: validated above.
            raise AssertionError("PROFILE_OBSERVATION_REF_IDENTITY_REQUIRED")
        try:
            receipt = build_profile_observation_receipt(
                value,
                command=list(
                    sys.argv if argv is None else ["lineage-profile.py", *argv]
                ),
                ref_identity=observation_ref_identity,
                host_wait_facts=observation_host_wait_facts,
            )
            write_profile_observation(
                observation_output_path, receipt, observed_root=source_root
            )
        except ValueError as exc:
            command.error(str(exc))
    if output_path is None and observation_output_path is None:
        print(json.dumps(value, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
