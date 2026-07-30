#!/usr/bin/env python3
"""Validate one bounded worker handoff before the existing merge coordination."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from execution_contract import (
    ContractError,
    canonical_json,
    load_json,
    validate_workstream_handoff,
)


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse only explicit, out-of-repository handoff inputs."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--handoff", type=Path, required=True)
    parser.add_argument(
        "--changed-files",
        type=Path,
        required=True,
        help="JSON array derived from the agent commit's actual file list",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Fail closed without writing lineage, Git state, or a merge result."""

    args = parse_args(argv or sys.argv[1:])
    try:
        result = validate_workstream_handoff(
            load_json(args.policy),
            load_json(args.handoff),
            load_json(args.changed_files),
        )
        print(canonical_json(result))
        return 0
    except ContractError as error:
        print(json.dumps({"status": "refused", "reason": str(error)}))
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
