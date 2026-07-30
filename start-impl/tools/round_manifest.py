#!/usr/bin/env python3
"""Compile a repository-only workstream DAG and ready layer."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from execution_contract import (
    ContractError,
    compile_round_manifest,
    load_json,
    prepare_external_output,
    write_prepared_json,
)


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse one manifest compile request."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Compile planned readiness without dispatching or touching lineage."""

    args = parse_args(argv or sys.argv[1:])
    try:
        manifest = compile_round_manifest(load_json(args.request))
        if args.output is None:
            print(json.dumps(manifest, ensure_ascii=False, sort_keys=True))
        else:
            output = prepare_external_output(Path(args.root), args.output)
            write_prepared_json(output, manifest)
            print(json.dumps({"status": "compiled", "manifest": str(output.path)}))
        return 0
    except ContractError as error:
        print(json.dumps({"status": "refused", "reason": str(error)}))
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
