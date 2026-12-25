"""Count first-found-by origins in toolkit defect reports, under both names they carry."""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Iterator, Sequence
from pathlib import Path
import re
import sys
from typing import cast

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.lifecycle_paths import physical_path, read_artifact
from tools.report_preflight import CLASS_ROW_PREFIXES

WORDS = ("consumer", "matrix", "review", "differential")
REPORT_NAME = r"(?:pragmatic-review|toolkit-defect)-report"
REPORT_PATTERN = re.compile(REPORT_NAME + r"-v(?P<number>\d+)\.md\Z")
RELEASE_PATTERN = re.compile(r"^## \[(?P<release>\d+(?:\.\d+)*)\]")
CLAUSE_PATTERN: re.Pattern[str] = re.compile(r"First found by: ([a-z]+)")

SEED: dict[str, tuple[str, str, str]] = {
    "docs/audits/pragmatic-review-report-v130.md#CR-01": (
        "consumer",
        "consumer",
        'The consumer session "Software factory workflow" reported it on 16.12.37',
    ),
    "docs/audits/pragmatic-review-report-v131.md#CR-01": (
        "review",
        "own-cycle",
        "The coordinator's own cycle.",
    ),
    "docs/audits/pragmatic-review-report-v131.md#CR-02": (
        "review",
        "own-cycle",
        "The coordinator's own cycle.",
    ),
    "docs/audits/pragmatic-review-report-v132.md#CR-01": (
        "consumer",
        "consumer",
        "The consumer's token cycle has a first guide",
    ),
    "docs/audits/pragmatic-review-report-v132.md#CR-02": (
        "consumer",
        "consumer",
        "The consumer's token cycle has a first guide",
    ),
    "docs/audits/pragmatic-review-report-v133.md#CR-01": (
        "consumer",
        "consumer",
        'The consumer session "Software factory workflow" reported it on 16.12.38',
    ),
    "docs/audits/pragmatic-review-report-v134.md#CR-01": (
        "consumer",
        "consumer",
        "On 16.12.39 the consumer cycle's terminal passed the v132 gap derivation",
    ),
    "docs/audits/pragmatic-review-report-v135.md#CR-01": (
        "consumer",
        "consumer",
        "The consumer cycle `szallas-cr-v5-cycle` ran the token terminal on 16.12.40",
    ),
    "docs/audits/pragmatic-review-report-v136.md#CR-01": (
        "consumer",
        "consumer",
        "The consumer cycle `szallas-cr-v5-cycle` ran round 2 of its NOP v5 delivery on 16.12.41",
    ),
    "docs/audits/pragmatic-review-report-v137.md#CR-01": (
        "review",
        "reviewer",
        "The v136 reviewer's note",
    ),
    "docs/audits/pragmatic-review-report-v138.md#CR-01": (
        "consumer",
        "consumer",
        "The consumer cycle `szallas-cr-v5-cycle` ran round 2 of its NOP v5 delivery on 16.12.43",
    ),
    "docs/audits/pragmatic-review-report-v139.md#CR-01": (
        "review",
        "reviewer",
        "Found by the v138 reviewer",
    ),
    "docs/audits/pragmatic-review-report-v141.md#CR-01": (
        "consumer",
        "consumer",
        "Reported by `szallas-cr-v5-cycle` on 16.12.45",
    ),
    "docs/audits/pragmatic-review-report-v142.md#CR-01": (
        "consumer",
        "consumer",
        "Reported by the consumer session `abdiag-readout-fixes` on 16.12.46",
    ),
    "docs/audits/pragmatic-review-report-v143.md#CR-01": (
        "review",
        "release-gate",
        "The 16.12.46 release gate",
    ),
    "docs/audits/pragmatic-review-report-v144.md#CR-01": (
        "consumer",
        "consumer",
        "A consumer target-IV replan guide written by `impl-guide`",
    ),
    "docs/audits/pragmatic-review-report-v145.md#CR-01": (
        "consumer",
        "consumer",
        "Subject (consumer data, not read from the consumer repository)",
    ),
    "docs/audits/pragmatic-review-report-v146.md#CR-01": (
        "review",
        "verifier",
        "The 16.12.48 finding-class verifier's draft",
    ),
    "docs/audits/pragmatic-review-report-v146.md#CR-02": (
        "review",
        "reviewer",
        "Shipped template rows whose cell count differs from their header",
    ),
    "docs/audits/pragmatic-review-report-v147.md#CR-01": (
        "review",
        "reviewer",
        "Every route that tells a report producer to run `round_close.py preflight` before publication",
    ),
    "docs/audits/pragmatic-review-report-v148.md#CR-01": (
        "review",
        "release-gate",
        "the 16.12.49 release gate at `0e37804e` then failed",
    ),
    "docs/audits/pragmatic-review-report-v149.md#CR-01": (
        "consumer",
        "consumer",
        "A consumer session reported the 16.12.50 staged gate refusing every new guide",
    ),
    "docs/audits/pragmatic-review-report-v150.md#CR-01": (
        "matrix",
        "matrix",
        "the four D8-A chain-matrix cells that exit 1",
    ),
    "docs/audits/pragmatic-review-report-v150.md#CR-02": (
        "matrix",
        "matrix",
        "the four D8-A chain-matrix cells that exit 1",
    ),
    "docs/audits/pragmatic-review-report-v150.md#CR-03": (
        "matrix",
        "matrix",
        "the four D8-A chain-matrix cells that exit 1",
    ),
    "docs/audits/pragmatic-review-report-v151.md#CR-01": (
        "consumer",
        "consumer",
        "Subject A (consumer report, data).",
    ),
    "docs/audits/pragmatic-review-report-v151.md#CR-02": (
        "consumer",
        "consumer",
        "With `fix-CR-02.patch` alone it also exits 0",
    ),
    "docs/audits/pragmatic-review-report-v151.md#CR-03": (
        "consumer",
        "consumer",
        "That is what sent the consumer to `prepare … 4` (A3)",
    ),
    "docs/audits/pragmatic-review-report-v152.md#CR-01": (
        "consumer",
        "consumer",
        "A consumer report (szallas-cr-v5-cycle, toolkit 16.12.52)",
    ),
    "docs/audits/pragmatic-review-report-v153.md#CR-01": (
        "consumer",
        "consumer",
        "A consumer cycle (toolkit 16.12.53, layout `new`)",
    ),
    "docs/audits/pragmatic-review-report-v154.md#CR-01": (
        "review",
        "reviewer",
        "one operator-requested class sweep (G-413)",
    ),
    "docs/audits/pragmatic-review-report-v155.md#CR-01": (
        "consumer",
        "consumer",
        "A consumer cycle (travelio-creative cycle 3, toolkit 16.12.54, layout `new`",
    ),
    "docs/audits/pragmatic-review-report-v156.md#CR-01": (
        "consumer",
        "consumer",
        "one consumer-reported limit",
    ),
    "docs/audits/pragmatic-review-report-v156.md#CR-02": (
        "consumer",
        "consumer",
        "one consumer-reported limit",
    ),
    "docs/audits/pragmatic-review-report-v157.md#CR-01": (
        "review",
        "own-cycle",
        "The toolkit's own cycle for G-408 item 1",
    ),
}


def _read_report(root: Path, report: str) -> str:
    return read_artifact(root, physical_path(root, report), encoding="utf-8")


def _class_rows(text: str) -> Iterator[tuple[str, str]]:
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        identifier = line[1:].partition("|")[0].strip()
        if identifier.startswith(CLASS_ROW_PREFIXES):
            yield identifier, line


def _reports(root: Path) -> list[tuple[int, str]]:
    reports = []
    for path in (root / "docs/audits").glob("*-report-v*.md"):
        match = REPORT_PATTERN.fullmatch(path.name)
        if match is not None and (number := int(match["number"])) >= 130:
            reports.append((number, path.relative_to(root).as_posix()))
    return sorted(reports)


def _version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def _release_map(root: Path, reports: Sequence[tuple[int, str]]) -> dict[str, str]:
    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    sections = re.split(r"(?m)^(?=## \[)", changelog)
    release_sections = [
        (match["release"], section)
        for section in sections
        if (match := RELEASE_PATTERN.match(section)) is not None
    ]

    releases = {}
    for number, report in reports:
        version = f"v{number}"
        citation = re.compile(rf"{REPORT_NAME}-{version}\.md|\b{version}\b")
        cited = [
            release for release, section in release_sections if citation.search(section)
        ]
        releases[report] = min(cited, key=_version_key) if cited else "uncited"
    return releases


def _origin(line: str, key: str) -> str:
    clause_count = line.count("First found by:")
    if clause_count == 0:
        seeded = SEED.get(key)
        if seeded is None:
            raise ValueError(f"{key}: no First found by clause or seed")
        return seeded[0]
    if clause_count != 1:
        raise ValueError(f"{key}: declares {clause_count} First found by clauses")

    matches = cast(list[str], CLAUSE_PATTERN.findall(line))
    if len(matches) != 1:
        raise ValueError(f"{key}: malformed First found by clause")
    word = matches[0]
    if word not in WORDS:
        raise ValueError(f"{key}: unknown First found by word {word!r}")
    return word


def census(root: Path) -> dict[str, Counter[str]]:
    reports = _reports(root)
    releases = _release_map(root, reports)
    counts: dict[str, Counter[str]] = {}
    for _, report in reports:
        text = _read_report(root, report)
        for identifier, line in _class_rows(text):
            key = f"{report}#{identifier}"
            word = _origin(line, key)
            counts.setdefault(releases[report], Counter())[word] += 1
    return dict(
        sorted(
            counts.items(),
            key=lambda row: (
                row[0] == "uncited",
                _version_key(row[0]) if row[0] != "uncited" else (),
            ),
        )
    )


def _format_counts(release: str, counts: Counter[str]) -> str:
    words = " ".join(f"{word}={counts[word]}" for word in WORDS)
    return f"{release}\t{words}"


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    counts = census(arguments.root)
    total: Counter[str] = Counter()
    for release, per_release in counts.items():
        print(_format_counts(release, per_release))
        total.update(per_release)
    print(_format_counts("TOTAL", total))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
