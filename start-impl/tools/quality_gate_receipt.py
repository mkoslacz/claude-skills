#!/usr/bin/env python3
"""Create or compare out-of-repository quality-gate receipts."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from execution_contract import (
    ContractError,
    compare_quality_receipts,
    compile_quality_receipt,
    load_json,
    prepare_external_output,
    write_prepared_json,
)


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse the two explicit, side-effect-bounded receipt operations."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository root")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--request", type=Path, help="receipt request JSON")
    group.add_argument("--expected", type=Path, help="existing receipt JSON")
    parser.add_argument("--output", type=Path, help="absolute output outside --root")
    parser.add_argument("--candidate", type=Path, help="candidate receipt for reuse")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run one pure receipt operation and emit only JSON facts."""

    args = parse_args(argv or sys.argv[1:])
    try:
        if args.request is not None:
            if args.candidate is not None:
                raise ContractError("--candidate is valid only with --expected")
            if args.output is None:
                raise ContractError("--request requires --output")
            receipt = compile_quality_receipt(load_json(args.request))
            output = prepare_external_output(Path(args.root), args.output)
            write_prepared_json(output, receipt)
            print(json.dumps({"status": "recorded", "receipt": str(output.path)}))
            return 0
        if args.candidate is None:
            raise ContractError("--expected requires --candidate")
        if args.output is not None:
            raise ContractError("--output is valid only with --request")
        decision = compare_quality_receipts(
            load_json(args.expected), load_json(args.candidate)
        )
        print(json.dumps(decision, sort_keys=True))
        return 0 if decision["reuse"] == "accepted" else 2
    except ContractError as error:
        print(json.dumps({"status": "refused", "reason": str(error)}))
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
