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
    profile_census,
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
    return command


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
        ).run()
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
    if output_path is None:
        print(json.dumps(value, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
