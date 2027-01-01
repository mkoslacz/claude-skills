#!/usr/bin/env python3
"""Measure and validate review evidence against an exact committed Git diff."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import subprocess
import sys
import tokenize
from difflib import SequenceMatcher
from fractions import Fraction
from pathlib import Path, PurePosixPath
from statistics import median
from typing import Any
from collections.abc import Iterable, Mapping, Sequence

LEGACY_MEASUREMENT_SCHEMA = "review-diff-measurement-v1"
FULL_LIST_SCHEMA = "review-diff-measurement-v2"
MEASUREMENT_SCHEMA = "review-diff-measurement-v3"
SCHEMAS = (LEGACY_MEASUREMENT_SCHEMA, FULL_LIST_SCHEMA, MEASUREMENT_SCHEMA)
RECORD_SCHEMA = "review-evidence-v1"
RULES = (
    "Think Before Coding",
    "Simplicity First",
    "Surgical Changes",
    "Goal-Driven Execution",
)
SOURCE_SUFFIXES = frozenset(
    {
        ".bash",
        ".c",
        ".cc",
        ".cjs",
        ".cpp",
        ".cs",
        ".dart",
        ".ex",
        ".exs",
        ".go",
        ".h",
        ".hpp",
        ".java",
        ".js",
        ".jsx",
        ".kt",
        ".kts",
        ".m",
        ".mjs",
        ".mm",
        ".php",
        ".py",
        ".rb",
        ".rs",
        ".scala",
        ".sh",
        ".swift",
        ".ts",
        ".tsx",
        ".zsh",
    }
)
PYTHON_SUFFIXES = frozenset({".py"})
HASH_COMMENT_SUFFIXES = frozenset({".bash", ".ex", ".exs", ".rb", ".sh", ".zsh"})
FULL_SHA = re.compile(r"[0-9a-f]{40}\Z")
SECTION = re.compile(
    r"(?ms)^## Diff review evidence\s*\n+```json\s*\n(.*?)\n```\s*(?=\n## |\Z)"
)
_DECISIONS = frozenset({"pass", "needs-change", "not-applicable"})
_COMMENT_DECISIONS = frozenset({"legitimate-why", "redundant-what"})


class ReviewEvidenceError(ValueError):
    """The requested diff or review evidence is not reproducible."""


def canonical_json(value: object) -> str:
    return (
        json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        + "\n"
    )


def report_json(record: Mapping[str, Any]) -> str:
    """The record for a report: canonical values, one changed file or answer per line."""

    def lay_out(value: object) -> str:
        if isinstance(value, Mapping):
            members = (
                canonical_json(key).strip() + ":" + lay_out(value[key])
                for key in sorted(value)
            )
            return "{" + ",".join(members) + "}"
        if isinstance(value, list) and value and isinstance(value[0], Mapping):
            return "[\n" + ",\n".join(canonical_json(i).strip() for i in value) + "\n]"
        return canonical_json(value).strip()

    return lay_out(record) + "\n"


def _git_bytes(root: Path, *arguments: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(root), *arguments], capture_output=True, check=False
    )
    if result.returncode:
        stderr = result.stderr.decode("utf-8", "replace").strip()
        raise ReviewEvidenceError(
            f"git {arguments[0]} refused with exit {result.returncode}: {stderr}"
        )
    return result.stdout


def _git_text(root: Path, *arguments: str) -> str:
    return _git_bytes(root, *arguments).decode("utf-8", "surrogateescape")


def _commit(root: Path, value: str, *, label: str) -> str:
    resolved = _git_text(root, "rev-parse", "--verify", f"{value}^{{commit}}").strip()
    if FULL_SHA.fullmatch(resolved) is None:
        raise ReviewEvidenceError(f"{label} does not resolve to one full commit SHA")
    return resolved


def _safe_path(value: str) -> str:
    path = PurePosixPath(value)
    if (
        not value
        or path.is_absolute()
        or ".." in path.parts
        or "\x00" in value
        or value != path.as_posix()
    ):
        raise ReviewEvidenceError(f"unsafe repository path: {value!r}")
    return value


def _blob(root: Path, commit: str, path: str) -> bytes:
    return _git_bytes(root, "show", f"{commit}:{_safe_path(path)}")


def _tree_entries(root: Path, commit: str) -> dict[str, dict[str, str]]:
    raw = _git_bytes(root, "ls-tree", "-r", "-z", commit, "--")
    entries: dict[str, dict[str, str]] = {}
    for item in raw.split(b"\0"):
        if not item:
            continue
        metadata, separator, raw_path = item.partition(b"\t")
        fields = metadata.decode("ascii", "strict").split()
        if not separator or len(fields) != 3:
            raise ReviewEvidenceError("git ls-tree returned a malformed tree entry")
        mode, object_type, oid = fields
        path = _safe_path(raw_path.decode("utf-8", "surrogateescape"))
        entries[path] = {"mode": mode, "type": object_type, "oid": oid}
    return entries


def _cat_file_batch(root: Path, object_ids: Iterable[str]) -> dict[str, bytes]:
    ordered = list(dict.fromkeys(object_ids))
    if not ordered:
        return {}
    request = b"".join(f"{oid}\n".encode("ascii") for oid in ordered)
    result = subprocess.run(
        ["git", "-C", str(root), "cat-file", "--batch"],
        input=request,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        stderr = result.stderr.decode("utf-8", "replace").strip()
        raise ReviewEvidenceError(
            f"git cat-file refused with exit {result.returncode}: {stderr}"
        )

    payloads: dict[str, bytes] = {}
    offset = 0
    for oid in ordered:
        header_end = result.stdout.find(b"\n", offset)
        if header_end < 0:
            raise ReviewEvidenceError("git cat-file refused: malformed batch response")
        header = result.stdout[offset:header_end].split()
        if len(header) == 2 and header == [oid.encode("ascii"), b"missing"]:
            raise ReviewEvidenceError(f"git cat-file refused: object {oid} is missing")
        if len(header) != 3 or header[0] != oid.encode("ascii") or header[1] != b"blob":
            raise ReviewEvidenceError("git cat-file refused: unexpected batch response")
        try:
            size = int(header[2])
        except ValueError as error:
            raise ReviewEvidenceError(
                "git cat-file refused: malformed object size"
            ) from error
        start = header_end + 1
        end = start + size
        if result.stdout[end : end + 1] != b"\n":
            raise ReviewEvidenceError("git cat-file refused: truncated batch response")
        payloads[oid] = result.stdout[start:end]
        offset = end + 1
    return payloads


def _tree_payload(
    root: Path,
    commit: str,
    path: str,
    entry: dict[str, str],
    payloads: Mapping[str, bytes],
) -> bytes:
    if entry["type"] == "commit":
        return _blob(root, commit, path)
    return payloads[entry["oid"]]


def _blob_identity(entry: dict[str, str], payload: bytes) -> dict[str, Any]:
    oid = entry["oid"]
    return {
        "blob_oid": oid,
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }


def _changed_paths(root: Path, base: str, head: str) -> list[dict[str, Any]]:
    raw = _git_bytes(
        root, "diff", "--name-status", "-z", "--find-renames", base, head, "--"
    )
    fields = raw.split(b"\0")
    if fields and fields[-1] == b"":
        fields.pop()
    rows: list[dict[str, Any]] = []
    index = 0
    while index < len(fields):
        status = fields[index].decode("ascii", "strict")
        index += 1
        kind = status[0]
        if kind in {"R", "C"}:
            if index + 1 >= len(fields):
                raise ReviewEvidenceError("malformed rename/copy row from git diff")
            old = _safe_path(fields[index].decode("utf-8", "surrogateescape"))
            new = _safe_path(fields[index + 1].decode("utf-8", "surrogateescape"))
            index += 2
        else:
            if index >= len(fields):
                raise ReviewEvidenceError("malformed path row from git diff")
            new = _safe_path(fields[index].decode("utf-8", "surrogateescape"))
            old = new
            index += 1
        row: dict[str, Any] = {
            "status": status,
            "old_path": old if kind != "A" else None,
            "path": new,
            "base": None,
            "head": None,
        }
        rows.append(row)
    return rows


def _longest_block(lines: Iterable[int]) -> tuple[int, int | None, int | None]:
    ordered = sorted(set(lines))
    if not ordered:
        return 0, None, None
    best_start = run_start = ordered[0]
    best_end = previous = ordered[0]
    for line in ordered[1:]:
        if line != previous + 1:
            if previous - run_start > best_end - best_start:
                best_start, best_end = run_start, previous
            run_start = line
        previous = line
    if previous - run_start > best_end - best_start:
        best_start, best_end = run_start, previous
    return best_end - best_start + 1, best_start, best_end


def _python_metrics(payload: bytes) -> tuple[set[int], set[int]]:
    comments: set[int] = set()
    code: set[int] = set()
    ignored = {
        tokenize.ENCODING,
        tokenize.ENDMARKER,
        tokenize.INDENT,
        tokenize.DEDENT,
        tokenize.NEWLINE,
        tokenize.NL,
    }
    try:
        tokens = tokenize.tokenize(io.BytesIO(payload).readline)
        for token in tokens:
            if token.type == tokenize.COMMENT:
                comments.update(range(token.start[0], token.end[0] + 1))
            elif token.type not in ignored:
                code.update(range(token.start[0], token.end[0] + 1))
    except (IndentationError, SyntaxError, tokenize.TokenError) as error:
        raise ReviewEvidenceError(f"Python tokenization refused: {error}") from error
    return comments, code - comments


def _approximate_metrics(
    payload: bytes, *, hash_comments: bool, php_hash_comments: bool = False
) -> tuple[set[int], set[int]]:
    """Line-prefix approximation, labelled as such by the caller.

    A hash-comment language (shell, Ruby) has no block-comment grammar, so only a
    leading ``#`` counts: reading ``/*`` as an opener there turned every glob such
    as ``"$dir"/*.md`` into the start of a comment that swallowed the rest of the
    file (measured on the round-29 diff: ``brain-memory/setup/setup.sh`` read as
    489 comment lines of 552). A C-family language counts ``//`` lines and
    ``/* … */`` spans; a leading ``*`` is a continuation only inside a span, and
    a preprocessor ``#`` line is code. PHP adds ``#`` line comments while keeping
    ``#[`` attributes as code.

    C-family/PHP comment markers inside single-, double- or backtick-quoted
    strings stay code (with backslash escapes and open strings across lines).
    At SPA head ``612c57f0``, ``ecs.php`` line 8's quoted ``/lib/*/`` led to a
    recorded 14-line span at lines 11–24 containing the executable ECSConfig
    chain; ``MigrationSchemaParityTest.php`` line 294's quoted ``/*`` led to an
    eight-line span at lines 294–301 over the ``removeDirectory`` cleanup loop.
    """

    comments: set[int] = set()
    code: set[int] = set()
    inside_block = False
    quote: str | None = None
    for number, raw in enumerate(payload.decode("utf-8", "replace").splitlines(), 1):
        if not raw.strip():
            continue
        if hash_comments:
            is_comment = raw.strip().startswith("#")
            (comments if is_comment else code).add(number)
            continue

        is_comment = False
        index = 0
        while index < len(raw):
            if inside_block:
                is_comment = True
                if raw.startswith("*/", index):
                    inside_block = False
                    index += 2
                else:
                    index += 1
                continue
            if quote is not None:
                if raw[index] == "\\":
                    index += 2
                    continue
                if raw[index] == quote:
                    quote = None
                index += 1
                continue
            if raw[index] in {"'", '"', "`"}:
                quote = raw[index]
                index += 1
                continue
            if raw.startswith("//", index):
                is_comment = True
                break
            if raw.startswith("/*", index):
                is_comment = True
                inside_block = True
                index += 2
                continue
            if (
                php_hash_comments
                and raw[index] == "#"
                and not raw.startswith("#[", index)
            ):
                is_comment = True
                break
            index += 1
        if is_comment:
            comments.add(number)
        else:
            code.add(number)
    return comments, code


def _comment_block(lines: set[int]) -> dict[str, int | None]:
    size, start, end = _longest_block(lines)
    return {"lines": size, "start": start, "end": end}


def source_metrics(
    payload: bytes, path: str, *, previous: bytes | None = None
) -> dict[str, Any]:
    suffix = PurePosixPath(path).suffix.lower()
    if suffix in PYTHON_SUFFIXES:
        comments, code = _python_metrics(payload)
        parser = "python-tokenize"
    else:
        comments, code = _approximate_metrics(
            payload,
            hash_comments=suffix in HASH_COMMENT_SUFFIXES,
            php_hash_comments=suffix == ".php",
        )
        parser = "line-prefix-approximation"
    reviewed = comments
    if previous is not None and comments:

        def lines(blob: bytes) -> list[str]:
            text = blob.decode("utf-8", "surrogateescape")
            return text.split("\n") if suffix in PYTHON_SUFFIXES else text.splitlines()

        matching = SequenceMatcher(
            None, lines(previous), lines(payload), autojunk=False
        )
        reviewed = comments.difference(
            line
            for _, start, count in matching.get_matching_blocks()
            for line in range(start + 1, start + count + 1)
        )
    metrics = {
        "parser": parser,
        "comment_lines": len(comments),
        "code_lines": len(code),
        "comment_to_code": None if not code else f"{len(comments)}/{len(code)}",
        "longest_comment_block": _comment_block(comments),
    }
    if previous is not None:
        metrics["changed_comment_block"] = _comment_block(reviewed)
    return metrics


#: The block a decision is about: the longest one among the added or edited comment
#: lines, or in a legacy signed report the longest one of the file.
COMMENT_BLOCKS = ("changed_comment_block", "longest_comment_block")


def comment_block(metrics: Mapping[str, Any]) -> dict[str, Any]:
    """The review target, including the original target in a legacy signed report."""
    return dict(metrics[next(name for name in COMMENT_BLOCKS if name in metrics)])


def _fraction(value: str) -> Fraction:
    left, right = value.split("/", 1)
    return Fraction(int(left), int(right))


def _fraction_text(value: Fraction) -> str:
    return f"{value.numerator}/{value.denominator}"


def _quantile(values: Sequence[Any], percentile: float) -> Any:
    if not values:
        return None
    index = max(0, min(len(values) - 1, int(percentile * len(values) + 0.999999) - 1))
    return sorted(values)[index]


def _distribution(metrics: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    ratios = sorted(
        _fraction(str(row["comment_to_code"]))
        for row in metrics
        if row["comment_to_code"] is not None
    )
    blocks = sorted(int(dict(row["longest_comment_block"])["lines"]) for row in metrics)
    return {
        "ratio": {
            "count": len(ratios),
            "median": None if not ratios else _fraction_text(median(ratios)),
            "p90": None if not ratios else _fraction_text(_quantile(ratios, 0.90)),
            "max": None if not ratios else _fraction_text(max(ratios)),
        },
        "longest_comment_block": {
            "count": len(blocks),
            "median": None if not blocks else _fraction_text(Fraction(median(blocks))),
            "p90": None if not blocks else _quantile(blocks, 0.90),
            "max": None if not blocks else max(blocks),
        },
    }


def _tracked_source_metrics(
    entries: Mapping[str, dict[str, str]], payloads: Mapping[str, bytes]
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path, entry in entries.items():
        if entry["type"] != "blob":
            continue
        if PurePosixPath(path).suffix.lower() not in SOURCE_SUFFIXES:
            continue
        rows.append(source_metrics(payloads[entry["oid"]], path))
    return rows


def _speaks_of_code(path: str) -> bool:
    """Whether the record lists this changed path; the rest is a count and a digest.

    Reports and saved measurements under `docs/` once made 2,052 of 2,276 rows.
    """
    pure = PurePosixPath(path)
    return pure.parts[0] != "docs" or pure.suffix.lower() in SOURCE_SUFFIXES


def measure(
    root: Path, base: str, head: str, *, schema: str = MEASUREMENT_SCHEMA
) -> dict[str, Any]:
    """Return a deterministic identity and comment measurement for one Git diff."""

    root = root.resolve()
    base_sha = _commit(root, base, label="base")
    head_sha = _commit(root, head, label="head")
    base_tree = _tree_entries(root, base_sha)
    head_tree = _tree_entries(root, head_sha)
    changed = _changed_paths(root, base_sha, head_sha)
    needed_oids = [
        entry["oid"]
        for path, entry in head_tree.items()
        if entry["type"] == "blob"
        and PurePosixPath(path).suffix.lower() in SOURCE_SUFFIXES
    ]
    for row in changed:
        old_path = row["old_path"]
        if old_path is not None:
            entry = base_tree[str(old_path)]
            if entry["type"] == "blob":
                needed_oids.append(entry["oid"])
        path = str(row["path"])
        if not str(row["status"]).startswith("D"):
            entry = head_tree[path]
            if entry["type"] == "blob":
                needed_oids.append(entry["oid"])
    blob_payloads = _cat_file_batch(root, needed_oids)
    for row in changed:
        old_path = row["old_path"]
        if old_path is not None:
            entry = base_tree[str(old_path)]
            row["base"] = _blob_identity(
                entry,
                _tree_payload(root, base_sha, str(old_path), entry, blob_payloads),
            )
        if not str(row["status"]).startswith("D"):
            path = str(row["path"])
            entry = head_tree[path]
            row["head"] = _blob_identity(
                entry, _tree_payload(root, head_sha, path, entry, blob_payloads)
            )
    sources: list[dict[str, Any]] = []
    for row in changed:
        path = str(row["path"])
        if (
            row["head"] is None
            or PurePosixPath(path).suffix.lower() not in SOURCE_SUFFIXES
        ):
            continue
        entry = head_tree[path]
        if entry["type"] != "blob":
            continue
        sources.append(
            {
                "path": path,
                "status": row["status"],
                "head": row["head"],
                "metrics": source_metrics(
                    blob_payloads[entry["oid"]],
                    path,
                    previous=(
                        blob_payloads.get(row["base"]["blob_oid"], b"")
                        if row["base"] is not None
                        else b""
                    )
                    if schema != LEGACY_MEASUREMENT_SCHEMA
                    else None,
                ),
            }
        )
    unlisted: dict[str, Any] = {}
    if schema == MEASUREMENT_SCHEMA:
        kept_out = [row for row in changed if not _speaks_of_code(str(row["path"]))]
        changed = [row for row in changed if _speaks_of_code(str(row["path"]))]
        digest = hashlib.sha256(
            canonical_json(kept_out).encode("utf-8", "surrogateescape")
        )
        unlisted = {
            "unlisted_paths": {
                "count": len(kept_out),
                "rule": "under docs/, no source suffix",
                "sha256": digest.hexdigest(),
            }
        }
    return {
        "schema": schema,
        "base": base_sha,
        "head": head_sha,
        "changed_paths": changed,
        **unlisted,
        "changed_source": sources,
        "repository_distribution": _distribution(
            _tracked_source_metrics(head_tree, blob_payloads)
        ),
    }


def _exact_keys(value: Mapping[str, Any], expected: set[str], label: str) -> None:
    if set(value) != expected:
        missing = sorted(expected - set(value))
        extra = sorted(set(value) - expected)
        raise ReviewEvidenceError(
            f"{label} fields differ (missing={missing}, extra={extra})"
        )


def _changed_path_names(root: Path, base: str, head: str) -> set[str]:
    """Every changed path, listed or not: a judgment may cite a document too."""
    return {
        str(name)
        for row in _changed_paths(root, base, head)
        for name in (row["path"], row["old_path"])
        if name is not None
    }


def _validate_shape(record: Mapping[str, Any]) -> tuple[str, str]:
    _exact_keys(
        record,
        {"schema", "measurement", "judgments", "comment_decisions"},
        "review record",
    )
    if record["schema"] != RECORD_SCHEMA:
        raise ReviewEvidenceError("review record schema is not review-evidence-v1")
    supplied_measurement = record["measurement"]
    if not isinstance(supplied_measurement, Mapping):
        raise ReviewEvidenceError("review measurement must be an object")
    base = str(supplied_measurement.get("base", ""))
    head = str(supplied_measurement.get("head", ""))
    return base, head


def _validate_against(
    record: Mapping[str, Any], measurement: Mapping[str, Any], root: Path
) -> dict[str, Any]:
    supplied_measurement = record["measurement"]
    if canonical_json(supplied_measurement) != canonical_json(measurement):
        raise ReviewEvidenceError(
            "review measurement differs from the Git-backed base/head recomputation"
        )
    changed_names = _changed_path_names(
        root, str(measurement["base"]), str(measurement["head"])
    )
    judgments = record["judgments"]
    if not isinstance(judgments, list) or len(judgments) != len(RULES):
        raise ReviewEvidenceError("review record needs exactly four ordered judgments")
    observed_rules: list[str] = []
    for position, item in enumerate(judgments):
        if not isinstance(item, Mapping):
            raise ReviewEvidenceError(f"judgment {position + 1} must be an object")
        _exact_keys(item, {"rule", "subject", "decision", "evidence"}, "judgment")
        rule = str(item["rule"])
        observed_rules.append(rule)
        decision = str(item["decision"])
        subject = str(item["subject"]).strip()
        evidence = str(item["evidence"]).strip()
        if decision not in _DECISIONS:
            raise ReviewEvidenceError(f"{rule} has an unknown decision {decision!r}")
        if len(subject) < 5 or len(evidence.split()) < 5:
            raise ReviewEvidenceError(
                f"{rule} needs a specific changed function/path and grounded evidence"
            )
        if evidence.lower() in {"ok", "pass", "not applicable", "n/a"}:
            raise ReviewEvidenceError(f"{rule} carries a generic judgment")
        if changed_names and not any(
            path in f"{subject} {evidence}" for path in changed_names
        ):
            raise ReviewEvidenceError(f"{rule} cites no path from the reviewed diff")
        if not changed_names and decision != "not-applicable":
            raise ReviewEvidenceError(
                f"{rule} must be grounded non-applicability for an empty diff"
            )
    if tuple(observed_rules) != RULES:
        raise ReviewEvidenceError(
            f"judgment rules/order differ: expected {RULES}, got {tuple(observed_rules)}"
        )
    decisions = record["comment_decisions"]
    if not isinstance(decisions, list):
        raise ReviewEvidenceError("comment_decisions must be an array")
    changed_sources = {
        str(dict(item)["path"]): dict(dict(item)["metrics"])
        for item in measurement["changed_source"]
    }
    seen: set[tuple[str, int]] = set()
    for item in decisions:
        if not isinstance(item, Mapping):
            raise ReviewEvidenceError("comment decision must be an object")
        _exact_keys(
            item, {"path", "start", "lines", "judgment", "decision"}, "comment decision"
        )
        path = str(item["path"])
        metrics = changed_sources.get(path)
        if metrics is None:
            raise ReviewEvidenceError(
                f"comment decision path {path!r} is not changed source"
            )
        block = comment_block(metrics)
        start = item["start"]
        lines = item["lines"]
        if start != block["start"] or lines != block["lines"]:
            field = next(name for name in COMMENT_BLOCKS if name in metrics)
            raise ReviewEvidenceError(
                f"comment decision for {path} names start {start}, lines {lines}; "
                f"its `{field}` is "
                + (
                    f"start {block['start']}, lines {block['lines']}"
                    if block["lines"]
                    else "empty, so it takes no decision"
                )
            )
        key = (path, int(lines))
        if key in seen:
            raise ReviewEvidenceError(f"duplicate comment decision for {path}")
        seen.add(key)
        if item["judgment"] not in _COMMENT_DECISIONS:
            raise ReviewEvidenceError(f"unknown comment judgment for {path}")
        if len(str(item["decision"]).split()) < 4:
            raise ReviewEvidenceError(f"comment decision for {path} is not concrete")
    return dict(record)


def validate_record(record: Mapping[str, Any], root: Path) -> dict[str, Any]:
    """Recompute the diff and validate the evidence record's completeness."""

    base, head = _validate_shape(record)
    schema = record["measurement"].get("schema")
    if schema not in SCHEMAS:
        raise ReviewEvidenceError(
            "review measurement differs from the Git-backed base/head recomputation"
        )
    return _validate_against(record, measure(root, base, head, schema=schema), root)


def extract_record(report_text: str) -> dict[str, Any]:
    matches = SECTION.findall(report_text)
    if len(matches) != 1:
        raise ReviewEvidenceError(
            "report needs exactly one `## Diff review evidence` JSON record"
        )
    try:
        value = json.loads(matches[0])
    except json.JSONDecodeError as error:
        raise ReviewEvidenceError(
            f"review evidence JSON is malformed: {error}"
        ) from error
    if not isinstance(value, dict):
        raise ReviewEvidenceError("review evidence JSON must be an object")
    return value


def validate_report(report_text: str, root: Path) -> dict[str, Any]:
    return validate_record(extract_record(report_text), root)


def _load_object(path: Path, *, label: str) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ReviewEvidenceError(f"{label} JSON is malformed: {error}") from error
    if not isinstance(value, dict):
        raise ReviewEvidenceError(f"{label} JSON must be an object")
    return value


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    measurement = commands.add_parser("measure")
    measurement.add_argument("--root", type=Path, default=Path.cwd())
    measurement.add_argument("--base", required=True)
    measurement.add_argument("--head", required=True)
    build = commands.add_parser("build")
    build.add_argument("--root", type=Path, default=Path.cwd())
    build.add_argument("--base", required=True)
    build.add_argument("--head", required=True)
    build.add_argument("--decisions", type=Path, required=True)
    validation = commands.add_parser("validate")
    validation.add_argument("--root", type=Path, default=Path.cwd())
    validation.add_argument("--record", type=Path, required=True)
    report = commands.add_parser("validate-report")
    report.add_argument("--root", type=Path, default=Path.cwd())
    report.add_argument("--report", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "measure":
            value = measure(args.root, args.base, args.head)
        elif args.command == "build":
            decisions = _load_object(args.decisions, label="decisions")
            _exact_keys(decisions, {"judgments", "comment_decisions"}, "decisions")
            measurement = measure(args.root, args.base, args.head)
            value = {"schema": RECORD_SCHEMA, "measurement": measurement, **decisions}
            _validate_shape(value)
            _validate_against(value, measurement, args.root)
            print(report_json(value), end="")
            return 0
        elif args.command == "validate":
            value = validate_record(
                _load_object(args.record, label="record"), args.root
            )
        else:
            value = validate_report(args.report.read_text(encoding="utf-8"), args.root)
    except (OSError, ReviewEvidenceError, KeyError, TypeError, ValueError) as error:
        print(f"review evidence blocked: {error}", file=sys.stderr)
        return 1
    print(canonical_json(value), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
