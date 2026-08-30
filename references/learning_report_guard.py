#!/usr/bin/env python3
"""Validate session-learning candidate tables and derive canonical fingerprints."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

SCHEMA = "learning-report-guard-v1"
MAX_REPORT_BYTES = 1_000_000
REPORT_NAME = re.compile(r"session-learnings-\d{8}-\d{4}-[a-z0-9][a-z0-9-]*\.md\Z")
CANDIDATE_HEADING = "## Candidate learning entries"
NO_REPETITIONS = "No admissible repetitions"
HEADER = (
    "| Entry | Subject key | Affected surface | Evidence command | Measured value | "
    "Verdict | Candidate change | Observable | Read how | Value now |"
)
SEPARATOR = "|---|---|---|---|---|---|---|---|---|---|"
FINGERPRINT_PREFIX = b"session-learning-entry-v1\0"


@dataclass(frozen=True)
class Candidate:
    learning: str
    entry: str
    line: int
    fingerprint: str


@dataclass(frozen=True)
class Defect:
    learning: str
    line: int
    code: str
    detail: str


@dataclass(frozen=True)
class Result:
    learning: str
    candidates: tuple[Candidate, ...]
    defects: tuple[Defect, ...]


def canonical_fingerprint(row: str) -> str:
    """Return the one fingerprint defined by ingest-learnings."""

    digest = hashlib.sha256(FINGERPRINT_PREFIX + row.encode("utf-8")).hexdigest()
    return f"sha256:v1:{digest}"


def _escaped(text: str, index: int) -> bool:
    backslashes = 0
    cursor = index - 1
    while cursor >= 0 and text[cursor] == "\\":
        backslashes += 1
        cursor -= 1
    return backslashes % 2 == 1


def gfm_cells(row: str) -> tuple[str, ...] | None:
    """Split a physical GFM table row, honoring backslash-escaped pipes."""

    if not row.startswith("|") or not row.endswith("|") or _escaped(row, len(row) - 1):
        return None
    delimiters = [
        index
        for index, char in enumerate(row)
        if char == "|" and not _escaped(row, index)
    ]
    if not delimiters or delimiters[0] != 0 or delimiters[-1] != len(row) - 1:
        return None
    return tuple(
        row[start + 1 : end]
        for start, end in zip(delimiters, delimiters[1:], strict=False)
    )


def _defect(learning: str, line: int, code: str, detail: str) -> Defect:
    return Defect(learning=learning, line=line, code=code, detail=detail)


def validate_document(
    learning: str, data: bytes, *, strict_emission: bool = False
) -> Result:
    """Validate one report without executing or interpreting any evidence cell."""

    defects: list[Defect] = []
    candidates: list[Candidate] = []
    if len(data) > MAX_REPORT_BYTES:
        defects.append(
            _defect(
                learning,
                0,
                "report-too-large",
                f"{len(data)} bytes exceeds {MAX_REPORT_BYTES}",
            )
        )
        return Result(learning, (), tuple(defects))
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        defects.append(_defect(learning, 0, "invalid-utf8", str(error)))
        return Result(learning, (), tuple(defects))
    if not data.endswith(b"\n"):
        defects.append(
            _defect(learning, 0, "missing-final-lf", "report must end in LF")
        )

    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")
    heading_indexes = [
        index for index, line in enumerate(lines) if line == CANDIDATE_HEADING
    ]
    if len(heading_indexes) != 1:
        defects.append(
            _defect(
                learning,
                0,
                "candidate-heading-count",
                f"expected 1 exact heading, found {len(heading_indexes)}",
            )
        )
        return Result(learning, (), tuple(defects))

    start = heading_indexes[0] + 1
    end = next(
        (index for index in range(start, len(lines)) if lines[index].startswith("## ")),
        len(lines),
    )
    section = lines[start:end]
    sentinel_indexes = [
        start + index for index, line in enumerate(section) if line == NO_REPETITIONS
    ]
    header_indexes = [
        start + index for index, line in enumerate(section) if line == HEADER
    ]
    if sentinel_indexes:
        if len(sentinel_indexes) != 1 or header_indexes:
            defects.append(
                _defect(
                    learning,
                    sentinel_indexes[0] + 1,
                    "empty-candidate-shape",
                    "use exactly the empty sentinel or exactly one candidate table",
                )
            )
        return Result(learning, (), tuple(defects))
    if len(header_indexes) != 1:
        defects.append(
            _defect(
                learning,
                start + 1,
                "candidate-header-count",
                f"expected 1 byte-exact header, found {len(header_indexes)}",
            )
        )
        return Result(learning, (), tuple(defects))

    header_index = header_indexes[0]
    separator_index = header_index + 1
    if separator_index >= end or lines[separator_index] != SEPARATOR:
        found = "EOF" if separator_index >= len(lines) else lines[separator_index]
        defects.append(
            _defect(
                learning,
                separator_index + 1,
                "candidate-separator",
                f"expected {SEPARATOR!r}, found {found!r}",
            )
        )

    labels: set[str] = set()
    row_count = 0
    for index in range(separator_index + 1, end):
        row = lines[index]
        if not row.strip():
            continue
        if not row.startswith("|"):
            continue
        row_count += 1
        cells = gfm_cells(row)
        if cells is None:
            defects.append(
                _defect(
                    learning,
                    index + 1,
                    "candidate-row-shape",
                    "row must occupy one physical line and begin and end with an unescaped pipe",
                )
            )
            continue
        if strict_emission and row.count("|") != 11:
            defects.append(
                _defect(
                    learning,
                    index + 1,
                    "literal-pipe",
                    "producer rows may contain only 11 delimiter pipes; encode cell pipes as &#124;",
                )
            )
        if len(cells) != 10:
            defects.append(
                _defect(
                    learning,
                    index + 1,
                    "candidate-cell-count",
                    f"expected 10 GFM cells, found {len(cells)}",
                )
            )
            continue
        empty = [
            position + 1 for position, cell in enumerate(cells) if not cell.strip()
        ]
        if empty:
            defects.append(
                _defect(
                    learning,
                    index + 1,
                    "empty-candidate-cell",
                    f"empty cell positions: {empty}",
                )
            )
        first = cells[0]
        if not first.startswith(" ") or not first.endswith(" "):
            defects.append(
                _defect(
                    learning,
                    index + 1,
                    "entry-spacing",
                    "Entry cell needs exactly one removable ASCII space at each delimiter",
                )
            )
            continue
        label = first[1:-1]
        if not re.fullmatch(r"Entry [1-9][0-9]*", label):
            defects.append(
                _defect(
                    learning,
                    index + 1,
                    "entry-label",
                    f"unsupported label {label!r}",
                )
            )
            continue
        if label in labels:
            defects.append(
                _defect(
                    learning,
                    index + 1,
                    "duplicate-entry-label",
                    f"duplicate {label}",
                )
            )
            continue
        labels.add(label)
        candidates.append(
            Candidate(
                learning=learning,
                entry=label,
                line=index + 1,
                fingerprint=canonical_fingerprint(row),
            )
        )
    if row_count == 0:
        defects.append(
            _defect(
                learning,
                separator_index + 2,
                "missing-candidate-row",
                f"write {NO_REPETITIONS!r} instead of an empty table",
            )
        )
    return Result(learning, tuple(candidates), tuple(defects))


def _root(path: Path) -> Path:
    root = path.resolve(strict=True)
    markers = (root / "version.txt", root / "references" / "finding_guard.py")
    learning_dir = root / "docs" / "learnings"
    if not all(marker.is_file() for marker in markers) or not learning_dir.is_dir():
        raise ValueError(f"not a toolkit root: {root}")
    return root


def _relative_learning(
    root: Path, path: Path, *, require_file: bool
) -> tuple[str, Path]:
    candidate = path if path.is_absolute() else root / path
    parent = candidate.parent.resolve(strict=True)
    expected_parent = (root / "docs" / "learnings").resolve(strict=True)
    if parent != expected_parent or not REPORT_NAME.fullmatch(candidate.name):
        raise ValueError(f"not a canonical learning report path: {path}")
    if require_file and not candidate.is_file():
        raise ValueError(f"learning report does not exist: {candidate}")
    return f"docs/learnings/{candidate.name}", candidate


def check_path(root: Path, path: Path, *, strict_emission: bool = False) -> Result:
    learning, candidate = _relative_learning(root, path, require_file=True)
    data = candidate.read_bytes()
    return validate_document(learning, data, strict_emission=strict_emission)


def check_corpus(root: Path, *, strict_emission: bool = False) -> tuple[Result, ...]:
    learning_dir = root / "docs" / "learnings"
    return tuple(
        check_path(root, path, strict_emission=strict_emission)
        for path in sorted(learning_dir.glob("session-learnings-*.md"))
    )


def _payload(results: Sequence[Result]) -> dict[str, object]:
    candidates = [
        asdict(candidate) for result in results for candidate in result.candidates
    ]
    defects = [asdict(defect) for result in results for defect in result.defects]
    return {
        "schema": SCHEMA,
        "files": len(results),
        "entries": len(candidates),
        "defects": defects,
        "candidates": candidates,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("check",))
    parser.add_argument("--root", type=Path, default=Path.cwd())
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--path", type=Path)
    source.add_argument("--stdin-path", type=Path)
    source.add_argument("--corpus", action="store_true")
    parser.add_argument("--strict-emission", action="store_true")
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        root = _root(args.root)
        results: tuple[Result, ...]
        if args.path is not None:
            results = (
                check_path(root, args.path, strict_emission=args.strict_emission),
            )
        elif args.stdin_path is not None:
            learning, _ = _relative_learning(root, args.stdin_path, require_file=False)
            data = sys.stdin.buffer.read(MAX_REPORT_BYTES + 1)
            results = (
                validate_document(learning, data, strict_emission=args.strict_emission),
            )
        else:
            results = check_corpus(root, strict_emission=args.strict_emission)
    except (OSError, ValueError) as error:
        print(f"learning report guard: refused: {error}", file=sys.stderr)
        return 2

    payload = _payload(results)
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
    defects = [defect for result in results for defect in result.defects]
    if defects:
        for defect in defects:
            print(
                f"{defect.learning}:{defect.line}: {defect.code}: {defect.detail}",
                file=sys.stderr,
            )
        return 1
    if not args.json:
        print(
            "learning report guard: ok "
            f"({payload['files']} files, {payload['entries']} entries)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
