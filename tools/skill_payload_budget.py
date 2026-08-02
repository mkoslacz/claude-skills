#!/usr/bin/env python3
"""Measure the instruction bytes paid when a SKILL.md is invoked."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path

TARGET_BYTES = 30_000
HARD_CAP_BYTES = 50_000


@dataclass(frozen=True)
class Measurement:
    skill: str
    bytes: int
    status: str


def discover(root: Path) -> list[Path]:
    return sorted(
        path
        for path in root.glob("*/SKILL.md")
        if path.parent.name not in {"node_modules", ".git"}
    )


def measure(path: Path) -> Measurement:
    size = len(path.read_bytes())
    status = (
        "over-cap"
        if size > HARD_CAP_BYTES
        else "over-target"
        if size > TARGET_BYTES
        else "ok"
    )
    return Measurement(path.parent.name, size, status)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    measurements = [measure(path) for path in discover(args.root.resolve())]
    if args.json:
        print(json.dumps([asdict(item) for item in measurements], indent=2))
    else:
        for item in measurements:
            print(f"{item.skill:24} {item.bytes:7} B  {item.status}")
        total = sum(item.bytes for item in measurements)
        largest = max(measurements, key=lambda item: item.bytes, default=None)
        print(f"total: {total} B")
        if largest:
            print(f"largest: {largest.skill} ({largest.bytes} B)")
        print(f"target: {TARGET_BYTES} B | hard cap: {HARD_CAP_BYTES} B")

    return 1 if any(item.status == "over-cap" for item in measurements) else 0


if __name__ == "__main__":
    raise SystemExit(main())
