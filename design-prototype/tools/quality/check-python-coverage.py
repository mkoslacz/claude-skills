#!/usr/bin/env python3
"""Ratchet a narrowly scoped terminal Python coverage run from its JSON report."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


class ExecutableQualityError(ValueError):
    """A stable refusal for malformed coverage evidence or a regressing floor."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code


def _object(value: object, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ExecutableQualityError("BASELINE_INVALID", f"{label} must be an object")
    return value


def _percent(numerator: object, denominator: object, label: str) -> float:
    if (
        not isinstance(numerator, int)
        or not isinstance(denominator, int)
        or denominator <= 0
    ):
        raise ExecutableQualityError("COVERAGE_REPORT_INVALID", label)
    return 100.0 * numerator / denominator


def _test_count(output: str) -> int:
    match = re.search(r"Ran (\d+) tests?", output)
    if match is None:
        raise ExecutableQualityError(
            "COVERAGE_REPORT_INVALID", "missing unittest count"
        )
    return int(match.group(1))


def _coverage_row(files: dict[str, Any], required: str) -> dict[str, Any]:
    matches = [
        row for name, row in files.items() if name.replace("\\", "/").endswith(required)
    ]
    if len(matches) != 1:
        raise ExecutableQualityError("COVERAGE_SCOPE_MISSING", required)
    return _object(matches[0], required)


def assert_python_coverage(
    coverage: object, output: str, baseline: object
) -> dict[str, object]:
    report = _object(coverage, "coverage")
    files = _object(report.get("files"), "coverage.files")
    baseline_object = _object(baseline, "baseline")
    if (
        baseline_object.get("schema")
        != "design-prototype/executable-quality-baseline/v1"
    ):
        raise ExecutableQualityError("BASELINE_INVALID", "baseline.schema")
    terminal = _object(
        baseline_object.get("terminal_python"), "baseline.terminal_python"
    )
    minimum_tests = terminal.get("minimum_tests")
    if not isinstance(minimum_tests, int) or minimum_tests < 1:
        raise ExecutableQualityError(
            "BASELINE_INVALID", "baseline.terminal_python.minimum_tests"
        )
    tests = _test_count(output)
    if tests < minimum_tests:
        raise ExecutableQualityError(
            "TEST_COUNT_REGRESSION", f"{tests} < {minimum_tests}"
        )
    required_files = _object(
        terminal.get("required_files"), "baseline.terminal_python.required_files"
    )
    measurements: dict[str, dict[str, float]] = {}
    for required, minimums_raw in required_files.items():
        minimums = _object(
            minimums_raw, f"baseline.terminal_python.required_files.{required}"
        )
        summary = _object(
            _coverage_row(files, required).get("summary"),
            f"coverage.{required}.summary",
        )
        actual = {
            "branches": _percent(
                summary.get("covered_branches"),
                summary.get("num_branches"),
                f"{required}.branches",
            ),
            "lines": _percent(
                summary.get("covered_lines"),
                summary.get("num_statements"),
                f"{required}.lines",
            ),
        }
        for metric, value in actual.items():
            minimum = minimums.get(metric)
            if not isinstance(minimum, (int, float)) or not 0 <= minimum <= 100:
                raise ExecutableQualityError("BASELINE_INVALID", f"{required}.{metric}")
            if value < float(minimum):
                raise ExecutableQualityError(
                    "COVERAGE_REGRESSION",
                    f"{required} {metric} {value:.2f}% < {minimum:.2f}%",
                )
        measurements[required] = actual
    return {"tests": tests, "files": measurements}


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if len(arguments) not in {2, 3}:
        raise ExecutableQualityError(
            "USAGE",
            "check-python-coverage.py <coverage-json> <unittest-output> [baseline]",
        )
    coverage_path = Path(arguments[0])
    output_path = Path(arguments[1])
    baseline_path = (
        Path(arguments[2])
        if len(arguments) == 3
        else Path(__file__).with_name("executable-quality-baseline.json")
    )
    result = assert_python_coverage(
        json.loads(coverage_path.read_text(encoding="utf-8")),
        output_path.read_text(encoding="utf-8"),
        json.loads(baseline_path.read_text(encoding="utf-8")),
    )
    print(
        f"Terminal executable-quality ratchet: {result['tests']} tests, {len(result['files'])} measured files."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ExecutableQualityError, OSError, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1) from error
