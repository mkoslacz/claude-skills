#!/usr/bin/env python3
"""Produce fail-closed, stateless terminal receipts for implementation workers.

The launch manifest and the runtime records are the authority for attribution;
Git's NUL-delimited inventory is only the source of the global changed-path
set.  No receipt is emitted when any owner, record, path, or workspace boundary
is inconsistent.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import OrderedDict
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, cast

# The shipped CLI is invoked both as ``python -m tools.worker_terminal_record``
# and by its file path.  In the latter form Python puts ``tools/`` (not the
# repository root) on ``sys.path``; add the resolved root before importing the
# sibling production module, without relying on the caller's cwd.
if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.launch_preconditions import ownership_errors, ownership_union


SCHEMA = "worker-terminal-receipt-v1"
HARNESS_CONSTRAINT_SCHEMA = "harness-constraint-receipt-v1"
# The integration writer's boundary is the wave's own admitted plan — the union
# of its agent lines' files cells — widened by the same three lifecycle
# directories under either artifact root, the round's own record. Cards never
# grant those paths because no writer produces them.
# Measured on round 2's real integration capture: all 8 of its paths live under
# `docs/cycle-state/` and `docs/impl-guides/`, and none under any agent line.
# The widening is named here so it is reviewable text; it was previously the
# unstated consequence of skipping the ownership check for the unnamed writer.
INTEGRATION_BOUNDARY = (
    "docs/audits/",
    "docs/cycle-state/",
    "docs/impl-guides/",
    "docs/plumbrule/audits/",
    "docs/plumbrule/cycle-state/",
    "docs/plumbrule/impl-guides/",
)
HARNESS_CONSTRAINT_HEADING = "## Harness constraints"
HARNESS_CONSTRAINT_COLUMNS = (
    "Constraint",
    "Exact refusal evidence",
    "Safe route / limit",
    "Revisit condition",
)
COLLECTOR_STATUSES = frozenset({"normal", "bounded-shutdown", "no-op"})
TERMINAL_STATES = frozenset({"complete", "blocked"})
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")
FULL_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")
OWNER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:@/-]*$")
_PROVENANCE_SUCCESS_MAXSIZE = 128
_provenance_successes: OrderedDict[tuple[object, ...], None] = OrderedDict()
_READ_MEMO: dict[tuple[object, ...], Any] | None = None


@contextmanager
def read_scope() -> Iterator[None]:
    """Share full-object-ID Git answers across one read-only operation.

    Only an operation that writes nothing to Git opens one: inside it no object
    a read found can be pruned, so a stored answer is the one Git would give
    again. A scope already open is reused, so a nested reader shares its
    caller's answers; the outermost scope closes it, on an exception too.
    """
    global _READ_MEMO
    if _READ_MEMO is not None:
        yield
        return
    _READ_MEMO = {}
    try:
        yield
    finally:
        _READ_MEMO = None


def scoped_read[T](
    key: tuple[object, ...],
    read: Callable[[], T],
    keep: Callable[[T], bool] = lambda _value: True,
) -> T:
    """Answer ``read`` once per open read scope; outside one, always read.

    The caller passes only a read whose every revision is a full SHA, so its
    answer is fixed by immutable objects. An answer ``keep`` rejects, and a read
    that raises, is never stored: a refusal is re-read and refuses again.
    """
    memo = _READ_MEMO
    if memo is None:
        return read()
    if key in memo:
        return cast(T, memo[key])
    value = read()
    if keep(value):
        memo[key] = value
    return value


def clear_writer_provenance_cache() -> None:
    _provenance_successes.clear()


class WorkerReceiptError(ValueError):
    """One or more worker facts cannot be admitted as terminal evidence."""

    def __init__(self, errors: Iterable[str]) -> None:
        self.errors = tuple(dict.fromkeys(str(error) for error in errors))
        super().__init__("; ".join(self.errors))


class HarnessConstraintError(WorkerReceiptError):
    """A target-owned managed-probe constraint cannot be admitted."""


def _path_error(path: object) -> bool:
    if not isinstance(path, str) or not path or "\\" in path or "\x00" in path:
        return True
    candidate = PurePosixPath(path)
    return (
        candidate.is_absolute()
        or candidate.as_posix() != path
        or any(part in {"", ".", ".."} for part in candidate.parts)
    )


def _path_list(value: object, label: str, errors: list[str]) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        errors.append(f"{label} must be a list of repository-relative paths")
        return []
    paths = list(value)
    errors.extend(
        f"{label} contains a non-canonical path: {path!r}"
        for path in paths
        if _path_error(path)
    )
    if len(paths) != len(set(paths)):
        errors.append(f"{label} contains duplicate paths")
    return paths


def _string_list(value: object, label: str, errors: list[str]) -> list[str]:
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item.strip() for item in value
    ):
        errors.append(f"{label} must be a list of non-empty strings")
        return []
    values = list(value)
    if len(values) != len(set(values)):
        errors.append(f"{label} contains duplicate values")
    return values


def _markdown_row_cells(line: str) -> list[str] | None:
    """Split one pipe table row without treating an escaped pipe as a boundary."""

    stripped = line.strip()
    if not stripped.startswith("|") or not stripped.endswith("|"):
        return None
    cells: list[str] = []
    current: list[str] = []
    escaped = False
    for character in stripped[1:-1]:
        if character == "|" and not escaped:
            cells.append("".join(current).strip())
            current = []
            continue
        if character == "\\" and not escaped:
            escaped = True
            current.append(character)
            continue
        escaped = False
        current.append(character)
    cells.append("".join(current).strip())
    return cells


def _harness_table(text: str) -> list[tuple[str, str, str, str]]:
    """Read the sole strict table in ``## Harness constraints``."""

    lines = text.splitlines()
    headings = [
        index
        for index, line in enumerate(lines)
        if line.strip() == HARNESS_CONSTRAINT_HEADING
    ]
    if len(headings) != 1:
        raise HarnessConstraintError(
            [f"{HARNESS_CONSTRAINT_HEADING} must occur exactly once"]
        )
    start = headings[0] + 1
    end = next(
        (index for index in range(start, len(lines)) if lines[index].startswith("## ")),
        len(lines),
    )
    section = lines[start:end]
    if any(marker in line for line in section for marker in ("<!--", "-->")):
        raise HarnessConstraintError(
            ["Harness constraints cannot be hidden inside an HTML comment"]
        )
    table_lines = [line for line in section if line.strip()]
    if len(table_lines) < 3 or any(
        _markdown_row_cells(line) is None for line in table_lines
    ):
        raise HarnessConstraintError(
            ["Harness constraints must contain one visible Markdown table"]
        )
    header = _markdown_row_cells(table_lines[0])
    separator = _markdown_row_cells(table_lines[1])
    if header != list(HARNESS_CONSTRAINT_COLUMNS):
        raise HarnessConstraintError(
            ["Harness constraints table columns are not the canonical four fields"]
        )
    if (
        separator is None
        or len(separator) != len(HARNESS_CONSTRAINT_COLUMNS)
        or any(re.fullmatch(r":?-{3,}:?", cell) is None for cell in separator)
    ):
        raise HarnessConstraintError(
            ["Harness constraints table separator is malformed"]
        )
    rows: list[tuple[str, str, str, str]] = []
    for line in table_lines[2:]:
        cells = _markdown_row_cells(line)
        if (
            cells is None
            or len(cells) != len(HARNESS_CONSTRAINT_COLUMNS)
            or any(not cell.strip() for cell in cells)
        ):
            raise HarnessConstraintError(
                ["Harness constraints contains a malformed or incomplete row"]
            )
        rows.append(tuple(cells))  # type: ignore[arg-type]
    if not rows:
        raise HarnessConstraintError(["Harness constraints table has no rows"])
    identifiers = [row[0] for row in rows]
    if len(identifiers) != len(set(identifiers)):
        raise HarnessConstraintError(
            ["Harness constraints contains contradictory duplicate constraint rows"]
        )
    return rows


def _constraint_gate(errors: Iterable[str]) -> HarnessConstraintError:
    detail = "; ".join(dict.fromkeys(str(error) for error in errors))
    return HarnessConstraintError([f"BLOCKED — unresolved operator gate: {detail}"])


def _card_list(value: object) -> list[object]:
    return list(value) if isinstance(value, list) else []


def _git_bytes(root: Path, *arguments: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", "-C", str(root), *arguments], capture_output=True, check=False
    )


def _memoized_git_bytes(
    root: Path, *arguments: str
) -> subprocess.CompletedProcess[bytes]:
    if _READ_MEMO is None:
        return _git_bytes(root, *arguments)
    key = (root.resolve(), *arguments)
    if key not in _READ_MEMO:
        _READ_MEMO[key] = _git_bytes(root, *arguments)
    result: subprocess.CompletedProcess[bytes] = _READ_MEMO[key]
    return result


REFUSED_PATH_SAMPLE = 10


def _path_sample(paths: Sequence[str]) -> str:
    """The size of a refused path set and its first sorted paths."""
    shown = ", ".join(paths[:REFUSED_PATH_SAMPLE]) or "none"
    rest = len(paths) - REFUSED_PATH_SAMPLE
    return f"({len(paths)}): {shown}" + (f", +{rest} more" if rest > 0 else "")


def lifecycle_record(path: str) -> bool:
    return path.startswith(INTEGRATION_BOUNDARY)


def lifecycle_apart(root: Path, older: str, newer: str) -> bool:
    if not FULL_SHA.fullmatch(older) or not FULL_SHA.fullmatch(newer):
        return False
    if _git_bytes(root, "merge-base", "--is-ancestor", older, newer).returncode:
        return False
    changed = _git_bytes(
        root, "diff", "--name-only", "--no-renames", "-z", older, newer, "--"
    )
    if changed.returncode:
        return False
    try:
        paths = [path.decode("utf-8") for path in changed.stdout.split(b"\0") if path]
    except UnicodeDecodeError:
        return False
    return all(lifecycle_record(path) for path in paths)


def validate_harness_constraint(
    root: Path,
    carrier_path: str,
    expected_commit: str,
    constraint: str = "managed-probe",
    *,
    expected_digest: str,
) -> dict[str, str]:
    """Validate one explicit, committed target-owned harness constraint.

    The validator is deliberately read-only.  It proves the current checkout is
    the admitted commit, reads the committed blob rather than trusting a prompt
    or a report, compares the working file and index to that blob, and returns a
    compact receipt for the caller's mechanical envelope.
    """

    errors: list[str] = []
    if _path_error(carrier_path):
        errors.append("carrier path must be a canonical repository-relative path")
    if not FULL_SHA.fullmatch(expected_commit):
        errors.append("carrier commit must be a full lowercase 40-character commit")
    if not isinstance(constraint, str) or not constraint.strip():
        errors.append("constraint identifier must be non-empty")
    if FULL_DIGEST.fullmatch(expected_digest) is None:
        errors.append("expected carrier digest must be sha256:<64 lowercase hex>")
    if errors:
        raise _constraint_gate(errors)

    commit_exists = _git_bytes(root, "cat-file", "-e", f"{expected_commit}^{{commit}}")
    if commit_exists.returncode != 0:
        raise _constraint_gate(
            [f"carrier commit does not resolve to a commit: {expected_commit}"]
        )
    head = _git_bytes(root, "rev-parse", "HEAD")
    actual_head = head.stdout.decode("ascii", errors="replace").strip()
    if head.returncode != 0 or actual_head != expected_commit:
        raise _constraint_gate(
            [f"target HEAD does not equal admitted carrier commit {expected_commit}"]
        )

    revision = f"{expected_commit}:{carrier_path}"
    object_type = _git_bytes(root, "cat-file", "-t", revision)
    if object_type.returncode != 0 or object_type.stdout.strip() != b"blob":
        raise _constraint_gate(
            [f"target-owned carrier is missing or not a tracked file at {carrier_path}"]
        )
    committed = _git_bytes(root, "cat-file", "blob", revision)
    if committed.returncode != 0:
        raise _constraint_gate(
            [f"cannot read committed carrier blob at {carrier_path}"]
        )

    path = root / Path(carrier_path)
    if path.is_symlink() or not path.is_file():
        raise _constraint_gate([f"target-owned carrier is missing at {carrier_path}"])
    try:
        current = path.read_bytes()
    except OSError as error:
        raise _constraint_gate(
            [f"cannot read target-owned carrier at {carrier_path}: {error}"]
        ) from None
    if current != committed.stdout:
        raise _constraint_gate(
            [f"target-owned carrier changed from admitted commit at {carrier_path}"]
        )
    staged = _git_bytes(
        root, "diff", "--cached", "--quiet", expected_commit, "--", carrier_path
    )
    if staged.returncode != 0:
        raise _constraint_gate(
            [f"target-owned carrier is changed in the index at {carrier_path}"]
        )

    digest = f"sha256:{hashlib.sha256(committed.stdout).hexdigest()}"
    if expected_digest != digest:
        raise _constraint_gate(
            [
                f"carrier digest mismatch for {carrier_path}: expected {expected_digest}, "
                f"admitted {digest}"
            ]
        )
    try:
        text = committed.stdout.decode("utf-8")
    except UnicodeDecodeError:
        raise _constraint_gate(
            [f"target-owned carrier is not valid UTF-8 at {carrier_path}"]
        ) from None
    try:
        rows = _harness_table(text)
    except HarnessConstraintError as error:
        raise _constraint_gate(error.errors) from None
    matches = [row for row in rows if row[0] == constraint]
    if len(matches) != 1:
        raise _constraint_gate(
            [f"Harness constraints has no unique row for {constraint!r}"]
        )
    row = matches[0]
    refusal, safe_route, revisit = row[1:]
    semantic_errors: list[str] = []
    if "refus" not in refusal.casefold():
        semantic_errors.append("constraint row does not name exact refusal evidence")
    safe_lower = safe_route.casefold()
    if not any(
        marker in safe_lower
        for marker in ("run-probes", "stop before probe allocation")
    ):
        semantic_errors.append("constraint row does not name the safe route or limit")
    if any(
        marker in safe_lower
        for marker in ("execute in source", "source execution", "another checkout")
    ):
        semantic_errors.append("constraint row contradicts the no-fallback safe route")
    if revisit.casefold().strip() in {"never", "none", "n/a", "no revisit"}:
        semantic_errors.append("constraint row has no checkable revisit condition")
    if semantic_errors:
        raise _constraint_gate(semantic_errors)
    return {
        "schema": HARNESS_CONSTRAINT_SCHEMA,
        "constraint": constraint,
        "path": carrier_path,
        "commit": expected_commit,
        "digest": digest,
        "refusal": refusal,
        "safe_route": safe_route,
        "revisit": revisit,
    }


# Keep the name discoverable to callers that describe the operation rather than
# the target document's heading.
validate_constraint_carrier = validate_harness_constraint


def _worker_entries(manifest: object) -> list[object]:
    if isinstance(manifest, Mapping) and isinstance(manifest.get("workers"), list):
        return list(manifest["workers"])
    if isinstance(manifest, Mapping):
        return [
            {"owner": owner, "owned_paths": paths, "cards": []}
            for owner, paths in manifest.items()
        ]
    if isinstance(manifest, list):
        return list(manifest)
    return []


def normalize_ownership(
    manifest: object,
) -> tuple[dict[str, dict[str, list[str]]], list[str]]:
    """Normalize a manifest to owner → cards/owned_paths and report all defects."""

    entries = _worker_entries(manifest)
    errors: list[str] = []
    if not entries:
        errors.append("ownership manifest has no worker entries")
    normalized: dict[str, dict[str, list[str]]] = {}
    for entry in entries:
        if not isinstance(entry, Mapping):
            errors.append("ownership manifest contains a malformed worker entry")
            continue
        owner = entry.get("owner")
        if not isinstance(owner, str) or not OWNER.fullmatch(owner):
            errors.append(f"invalid worker owner: {owner!r}")
            continue
        if owner in normalized:
            errors.append(f"duplicate worker owner: {owner!r}")
            continue
        raw_paths = entry.get("owned_paths", entry.get("paths"))
        raw_cards = entry.get("cards", [])
        agent = entry.get("agent")
        if agent is not None and (not isinstance(agent, str) or not agent.strip()):
            errors.append(f"invalid worker agent for {owner!r}: {agent!r}")
        paths = _path_list(raw_paths, f"owned paths for {owner!r}", errors)
        cards = _string_list(raw_cards, f"cards for {owner!r}", errors)
        normalized[owner] = {"cards": cards, "owned_paths": paths}
    simple_ownership = {
        owner: data["owned_paths"] for owner, data in normalized.items()
    }
    errors.extend(ownership_errors(simple_ownership))
    return normalized, sorted(set(errors))


def parse_changed_paths(inventory: bytes | str | Sequence[str]) -> set[str]:
    """Parse a NUL-safe Git inventory, retaining both ends of renames.

    Accepted inputs are ``git status --porcelain=v1 -z``/``git diff
    --name-status -z`` bytes or an already separated path sequence.  Status
    prefixes are inert; pathnames are decoded strictly so malformed inventory
    cannot silently become a different ownership decision.
    """

    if isinstance(inventory, (list, tuple)):
        separated_paths = set(inventory)
        if any(_path_error(path) for path in separated_paths):
            raise WorkerReceiptError(
                ["changed-path inventory contains an invalid path"]
            )
        return separated_paths
    raw = inventory.encode("utf-8") if isinstance(inventory, str) else inventory
    if not isinstance(raw, bytes):
        raise WorkerReceiptError(["changed-path inventory is not bytes or text"])
    tokens = raw.split(b"\0")
    paths: set[str] = set()
    index = 0
    while index < len(tokens):
        token = tokens[index]
        index += 1
        if not token:
            continue
        path_tokens: list[bytes]
        if len(token) >= 3 and token[2:3] in {b" ", b"\t"}:
            status = token[:2].decode("ascii", errors="replace")
            path_tokens = [token[3:]]
            if "R" in status or "C" in status:
                if index >= len(tokens) or not tokens[index]:
                    raise WorkerReceiptError(
                        ["rename inventory is missing its destination"]
                    )
                path_tokens.append(tokens[index])
                index += 1
        elif re.fullmatch(rb"[ACDMRTUX?!][0-9]{3}", token):
            if index + 1 >= len(tokens) or not tokens[index] or not tokens[index + 1]:
                raise WorkerReceiptError(["rename inventory is missing both endpoints"])
            path_tokens = [tokens[index], tokens[index + 1]]
            index += 2
        elif token in {b"A", b"C", b"D", b"M", b"R", b"T", b"U", b"X", b"?"}:
            if index >= len(tokens) or not tokens[index]:
                raise WorkerReceiptError(["name-status inventory is missing its path"])
            path_tokens = [tokens[index]]
            index += 1
        elif len(token) >= 2 and token[1:2] == b"\t":
            path_tokens = [token[2:]]
        else:
            path_tokens = [token]
        for path_bytes in path_tokens:
            try:
                path = path_bytes.decode("utf-8")
            except UnicodeDecodeError as error:
                raise WorkerReceiptError(
                    ["changed-path inventory is not valid UTF-8"]
                ) from error
            if _path_error(path):
                raise WorkerReceiptError(
                    [f"changed-path inventory contains invalid path: {path!r}"]
                )
            paths.add(path)
    return paths


def git_changed_paths(root: Path, expected_base: str) -> set[str]:
    """Collect tracked/deleted/renamed and untracked paths without shell parsing."""

    commands = (
        (
            "git",
            "-C",
            str(root),
            "diff",
            "--name-status",
            "--no-renames",
            "-z",
            expected_base,
            "--",
        ),
        (
            "git",
            "-C",
            str(root),
            "status",
            "--porcelain=v1",
            "-z",
            "--untracked-files=all",
        ),
    )
    outputs: list[bytes] = []
    for command in commands:
        result = subprocess.run(command, capture_output=True, check=False)
        if result.returncode:
            detail = result.stderr.decode("utf-8", errors="replace").strip()
            raise WorkerReceiptError([f"Git changed-path inventory failed: {detail}"])
        outputs.append(result.stdout)
    paths: set[str] = set()
    for output in outputs:
        paths.update(parse_changed_paths(output))
    return paths


def _record_entries(records: object) -> list[object]:
    if isinstance(records, Mapping) and isinstance(records.get("workers"), list):
        return list(records["workers"])
    if isinstance(records, Mapping) and isinstance(records.get("records"), list):
        return list(records["records"])
    if isinstance(records, Mapping):
        return [
            dict(record, owner=owner)
            for owner, record in records.items()
            if isinstance(record, Mapping)
        ]
    if isinstance(records, list):
        return list(records)
    return []


def _record_paths(
    record: Mapping[str, object], owner: str, errors: list[str]
) -> list[str]:
    value = record.get("actual_changed_paths", record.get("changed_paths"))
    return _path_list(value, f"changed paths for {owner!r}", errors)


def _commit_tree(root: Path, commit: str, owner: str) -> dict[str, bytes]:
    if not isinstance(commit, str) or FULL_SHA.fullmatch(commit) is None:
        raise WorkerReceiptError([f"writer {owner!r} provenance commit is malformed"])
    result = _memoized_git_bytes(
        root, "ls-tree", "-rz", "--full-tree", f"{commit}^{{commit}}"
    )
    if result.returncode:
        raise WorkerReceiptError([f"writer {owner!r} provenance commit is unreadable"])
    return {
        path.decode("utf-8"): entry
        for token in result.stdout.split(b"\0")
        if token
        for entry, path in [token.split(b"\t", 1)]
    }


def _ancestor(root: Path, base: str, head: str, owner: str) -> None:
    git_bytes = (
        _memoized_git_bytes
        if isinstance(base, str)
        and isinstance(head, str)
        and FULL_SHA.fullmatch(base)
        and FULL_SHA.fullmatch(head)
        else _git_bytes
    )
    if git_bytes(root, "merge-base", "--is-ancestor", base, head).returncode:
        raise WorkerReceiptError(
            [f"writer {owner!r} provenance HEAD is unreachable from expected base"]
        )


def _tree_paths(before: Mapping[str, bytes], after: Mapping[str, bytes]) -> set[str]:
    return {
        path
        for path in before.keys() | after.keys()
        if before.get(path) != after.get(path)
    }


@dataclass(frozen=True)
class CommittedReport:
    """A reader's claim that ``data`` is the unchanged report committed at ``path``."""

    path: str  # repository-relative POSIX path
    data: bytes  # the exact bytes the reader parsed
    at: str = "HEAD"  # the commit the reader read it at


def _identity_git(root: Path, *arguments: str) -> subprocess.CompletedProcess[bytes]:
    # Replacement objects are local configuration no clone carries, and a report
    # path is a literal path, never a pattern. Every fact here is an object ID,
    # so a missing object fails the call instead of downloading it.
    return subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "--no-replace-objects",
            "--literal-pathspecs",
            *arguments,
        ],
        capture_output=True,
        check=False,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
    )


def _memoized_identity_git(
    root: Path, *arguments: str
) -> subprocess.CompletedProcess[bytes]:
    if _READ_MEMO is None:
        return _identity_git(root, *arguments)
    key = ("identity", root.resolve(), *arguments)
    if key not in _READ_MEMO:
        _READ_MEMO[key] = _identity_git(root, *arguments)
    result: subprocess.CompletedProcess[bytes] = _READ_MEMO[key]
    return result


def _regular_blob(root: Path, commit: str, path: str) -> str | None:
    """The object ID of ``path`` at ``commit`` when it is exactly one 100644 blob."""
    result = _identity_git(root, "ls-tree", "-z", commit, "--", path)
    entries = [token for token in result.stdout.split(b"\0") if token]
    if result.returncode or len(entries) != 1:
        return None
    meta, _, name = entries[0].partition(b"\t")
    fields = meta.split(b" ")
    if name != path.encode("utf-8") or fields[:2] != [b"100644", b"blob"]:
        return None
    return fields[2].decode("ascii") if len(fields) == 3 else None


def _commit_list(root: Path, *arguments: str) -> list[str] | None:
    # ``--root`` shows the root commit's diff whatever ``log.showRoot`` says, so
    # a path or blob the root commit adds is never hidden by host configuration.
    result = _identity_git(
        root, "log", "--root", "--no-show-signature", "--format=%H", *arguments
    )
    if result.returncode:
        return None
    return result.stdout.decode("ascii", errors="replace").split()


def _blob_commits(root: Path, commit: str, blob: str) -> list[str] | None:
    """List commits whose raw object-ID changes include ``blob``."""
    read = (
        _identity_git if FULL_SHA.fullmatch(commit) is None else _memoized_identity_git
    )
    result = read(
        root,
        "log",
        "--root",
        "--no-show-signature",
        "--no-color",
        "--no-renames",
        "--diff-merges=combined",
        "--raw",
        "--no-abbrev",
        "-z",
        "--format=%x01%H",
        commit,
    )
    if result.returncode:
        return None
    target = blob.encode("ascii")
    commits = []
    seen = set()
    current: str | None = None
    tokens = result.stdout.split(b"\0")
    index = 0
    while index < len(tokens):
        token = tokens[index]
        index += 1
        if token.startswith(b"\n"):
            token = token[1:]
        if not token:
            continue
        if token.startswith(b"\x01"):
            current = token[1:].decode("ascii", errors="replace")
            if not FULL_SHA.fullmatch(current):
                return None
        elif token.startswith(b":"):
            parents = len(token) - len(token.lstrip(b":"))
            fields = token[parents:].split()
            if current is None or len(fields) != 2 * parents + 3:
                return None
            if index >= len(tokens):
                return None
            path = tokens[index]
            index += 1
            if path.startswith(b"\n"):
                path = path[1:]
            if not path:
                return None
            object_ids = fields[parents + 1 : 2 * parents + 2]
            if parents == 1:
                carries = target in object_ids
            else:
                carries = object_ids[-1] == target or all(
                    parent == target for parent in object_ids[:-1]
                )
            if carries and current not in seen:
                commits.append(current)
                seen.add(current)
        else:
            return None
    return commits


def _local_history_state(root: Path) -> str | None:
    """Name the local, history-shaping state in ``root`` that no clone carries.

    A shallow boundary or a graft cuts a commit's parents in this repository
    only, so a commit that rewrote a path reads as the one that added it.
    Replacement objects are the same class and are ignored by
    :func:`_identity_git` instead; these two cannot be switched off per call.
    """
    shallow = _identity_git(root, "rev-parse", "--is-shallow-repository")
    if shallow.returncode or shallow.stdout.strip() != b"false":
        return "a shallow boundary"
    # ``--git-path`` honours GIT_GRAFT_FILE and a linked worktree's common dir,
    # and prints a path relative to ``root`` unless it is absolute.
    grafts = _identity_git(root, "rev-parse", "--git-path", "info/grafts")
    location = grafts.stdout.rstrip(b"\n").decode("utf-8", errors="surrogateescape")
    graft_file = root / location
    if grafts.returncode or not location or graft_file.is_symlink():
        return "a grafts file"
    return "a grafts file" if graft_file.exists() else None


def committed_report_errors(
    root: Path, report: CommittedReport
) -> tuple[str | None, list[str]]:
    """Return (resolved commit, []) when Git proves the claim, else (None, reasons).

    The claim holds only when ``report.data`` is, byte for byte, the one regular
    blob at ``report.path`` in commit ``C`` that ``report.at`` resolves to; that
    path was added exactly once in ``C``'s full history, merged branches
    included, with those bytes, which have not changed since; and the blob first
    appears in that adding commit and nowhere else in the history of ``C`` — no
    rewrite, copy or move. Every fact is derived from Git in ``root``; no caller
    flag, filename or path presence can stand in for one, and a repository whose
    history local state reshapes (a shallow boundary, grafts) proves nothing.
    """
    path, at = report.path, report.at
    if _path_error(path):
        return None, [f"{path!r} is not a normalised repository-relative POSIX path"]
    if not isinstance(at, str) or not at or at.startswith("-") or "\0" in at:
        return None, [f"{at!r} is not a revision"]
    if not isinstance(report.data, bytes):
        return None, [f"{path}: the parsed report is not bytes"]
    resolved = _identity_git(
        root, "rev-parse", "--verify", "--quiet", f"{at}^{{commit}}"
    )
    commit = resolved.stdout.decode("ascii", errors="replace").strip()
    if resolved.returncode or not commit:
        return None, [f"{at!r} does not resolve to a commit"]
    blob = _regular_blob(root, commit, path)
    if blob is None:
        return None, [f"{path} is not one regular blob at {commit}"]
    hashed = subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "hash-object",
            "-t",
            "blob",
            "--no-filters",
            "--stdin",
        ],
        input=report.data,
        capture_output=True,
        check=False,
    )
    if hashed.returncode or hashed.stdout.decode("ascii", "replace").strip() != blob:
        return None, [
            f"{path}: the parsed bytes are not the blob committed at {commit}"
        ]
    state = _local_history_state(root)
    if state is not None:
        return None, [
            f"{path}: the history of {commit} is shaped here by {state}, "
            "local state no clone of it carries"
        ]
    # Every addition on every merged branch: default simplification would follow
    # only a merge's TREESAME side and hide an earlier addition of the same path.
    added = _commit_list(
        root, "--full-history", "--no-renames", "--diff-filter=A", commit, "--", path
    )
    if added is None or len(added) != 1:
        return None, [f"{path} was not added exactly once in the history of {commit}"]
    if _regular_blob(root, added[0], path) != blob:
        return None, [f"{path} changed after the commit that added it"]
    # A blob a merge commit itself created is seen here too.
    carrying = _blob_commits(root, commit, blob)
    if carrying is None:
        return None, [
            f"{path}: the history of {commit} is not readable here without fetching"
        ]
    if carrying != added:
        return None, [
            f"{path}: its blob occurs outside the commit that added it "
            "(a rewrite, copy or move)"
        ]
    return commit, []


def _recorded_only(root: Path, head: object, recorded_from: str, owner: str) -> bool:
    """Whether a persisted writer head is recorded but not re-readable from ``C``."""
    if not isinstance(head, str) or FULL_SHA.fullmatch(head) is None:
        raise WorkerReceiptError([f"writer {owner!r} provenance commit is malformed"])
    return bool(
        _git_bytes(root, "merge-base", "--is-ancestor", head, recorded_from).returncode
    )


def validate_writer_provenance(
    root: Path,
    receipts: Sequence[Mapping[str, object]],
    admitted_head: str | None = None,
    *,
    manifest: object | None = None,
    required_cards: Sequence[str] | None = None,
) -> None:
    """Bind terminal commits to exact path changes, then account for integration.

    Compare mode/type/object IDs as well as paths: a cherry-pick may change the
    commit identity, never the bytes attributed to its writer. Report commits
    need their own terminal writer receipt; documentation is no exception.
    """
    _writer_provenance(
        root,
        receipts,
        admitted_head,
        recorded_from=None,
        manifest=manifest,
        required_cards=required_cards,
    )


def _writer_provenance(
    root: Path,
    receipts: Sequence[Mapping[str, object]],
    admitted_head: str | None,
    *,
    recorded_from: str | None,
    manifest: object | None = None,
    required_cards: Sequence[str] | None = None,
) -> None:
    """The writer provenance check, optionally read in a committed-report context.

    ``recorded_from=None`` is the strict check every live admission, collection
    and readiness path runs. ``recorded_from=C`` is only for a reader of an
    admission persisted in a report Git proved unchanged at commit ``C``
    (:func:`committed_report_errors`). It verifies the persisted admission's
    integrity and its binding to history reachable from ``C``; it is not a fresh
    measurement and never makes the admission fresh. Every per-receipt check,
    each base tree, base→admitted ancestry, the common origin and the exact
    base→admitted union stay. A writer head is re-read — its tree, base→head
    ancestry, exact paths and produced blobs — when it is reachable from ``C``
    or its commit object is still present. The former holds for every clone of
    ``C``; the latter lets replay validate a cherry-picked writer whose original
    commit survived. An unreachable head whose object is absent is recorded,
    not re-read: its paths join the union with an unknown blob, and blob
    attribution is checked only for paths whose every producer was re-read.
    """
    cache_key = None
    try:
        receipt_rows = list(receipts)
        receipt_digest = hashlib.sha256(
            canonical_json(receipt_rows).encode()
        ).hexdigest()
        commit_pairs = tuple(
            (
                row.get("expected_base")
                if isinstance(row.get("expected_base"), str)
                else "",
                row.get("final_head") if isinstance(row.get("final_head"), str) else "",
            )
            for row in receipt_rows
            if isinstance(row, Mapping)
        )
        manifest_digest = hashlib.sha256(
            canonical_json(manifest if manifest is not None else {}).encode()
        ).hexdigest()
        if required_cards is None:
            cards = tuple(
                sorted(
                    {
                        card
                        for row in receipt_rows
                        if isinstance(row, Mapping)
                        for card in _card_list(row.get("cards"))
                        if isinstance(card, str)
                    }
                )
            )
        else:
            cards = tuple(sorted(required_cards))
        cache_key = (
            str(root.resolve()),
            commit_pairs,
            receipt_digest,
            manifest_digest,
            cards,
            admitted_head if isinstance(admitted_head, str) else None,
            recorded_from if isinstance(recorded_from, str) else None,
        )
    except (TypeError, ValueError):
        pass
    if cache_key is not None and cache_key in _provenance_successes:
        _provenance_successes.move_to_end(cache_key)
        return
    produced: dict[str, set[bytes | None]] = {}
    unread: set[str] = set()
    bases: list[str] = []
    card_bases: list[str] = []
    for receipt in receipts:
        owner = str(receipt.get("owner"))
        errors: list[str] = []
        paths = _path_list(
            receipt.get("actual_changed_paths"), f"writer {owner!r}", errors
        )
        if receipt.get("schema") != SCHEMA:
            errors.append(f"writer {owner!r} terminal receipt schema is missing")
        if (
            receipt.get("terminal_state") not in TERMINAL_STATES
            or receipt.get("workspace_closeout") != "clean"
        ):
            errors.append(f"writer {owner!r} terminal receipt is not closed cleanly")
        status = receipt.get("collector_status")
        state = receipt.get("terminal_state")
        if (
            status not in COLLECTOR_STATUSES
            or (status == "normal" and state != "complete")
            or (status == "bounded-shutdown" and state != "blocked")
            or (status == "no-op" and (state != "complete" or paths))
        ):
            errors.append(
                f"writer {owner!r} terminal receipt collector status is inconsistent"
            )
        receipt_cards = _string_list(
            receipt.get("cards"), f"writer {owner!r} cards", errors
        )
        if errors:
            raise WorkerReceiptError(errors)
        base = receipt.get("expected_base")
        head = receipt.get("final_head")
        before = _commit_tree(root, base, owner)  # type: ignore[arg-type]
        if (
            recorded_from is not None
            and _recorded_only(root, head, recorded_from, owner)
            and _git_bytes(root, "cat-file", "-e", f"{head}^{{commit}}").returncode != 0
        ):
            assert isinstance(base, str)
            bases.append(base)
            if receipt_cards:
                card_bases.append(base)
            unread.update(paths)
            for path in paths:
                produced.setdefault(path, set())
            if admitted_head is not None:
                _ancestor(root, base, admitted_head, owner)
            continue
        after = _commit_tree(root, head, owner)  # type: ignore[arg-type]
        assert isinstance(base, str) and isinstance(head, str)
        _ancestor(root, base, head, owner)
        if _tree_paths(before, after) != set(paths):
            raise WorkerReceiptError(
                [
                    f"writer {owner!r} provenance changed paths differ from terminal commit"
                ]
            )
        bases.append(base)
        if receipt_cards:
            card_bases.append(base)
        for path in paths:
            produced.setdefault(path, set()).add(after.get(path))
        if admitted_head is not None:
            _ancestor(root, base, admitted_head, owner)
    if admitted_head is None:
        if cache_key is not None:
            _provenance_successes[cache_key] = None
            _provenance_successes.move_to_end(cache_key)
            if len(_provenance_successes) > _PROVENANCE_SUCCESS_MAXSIZE:
                _provenance_successes.popitem(last=False)
        return
    if not bases:
        raise WorkerReceiptError(["writer provenance has no terminal receipts"])
    base = next(
        (
            candidate
            for candidate in bases
            if all(
                _memoized_git_bytes(
                    root, "merge-base", "--is-ancestor", candidate, other
                ).returncode
                == 0
                for other in bases
            )
        ),
        None,
    )
    if base is None:
        raise WorkerReceiptError(
            ["writer provenance bases have no common admitted origin"]
        )
    oldest_card_base = next(
        (
            candidate
            for candidate in card_bases
            if all(
                _memoized_git_bytes(
                    root, "merge-base", "--is-ancestor", candidate, other
                ).returncode
                == 0
                for other in card_bases
            )
        ),
        None,
    )
    newest_card_base = next(
        (
            candidate
            for candidate in card_bases
            if all(
                _memoized_git_bytes(
                    root, "merge-base", "--is-ancestor", other, candidate
                ).returncode
                == 0
                for other in card_bases
            )
        ),
        None,
    )
    if (
        oldest_card_base is not None
        and newest_card_base is not None
        and oldest_card_base != newest_card_base
        and lifecycle_apart(root, oldest_card_base, newest_card_base)
    ):
        base = newest_card_base
    before = _commit_tree(root, base, "integration")
    after = _commit_tree(root, admitted_head, "integration")
    changed = _tree_paths(before, after)
    union = set(produced)
    tree_only = sorted(changed - union)
    union_only = sorted(
        path for path in union - changed if after.get(path) not in produced[path]
    )
    if tree_only or union_only:
        raise WorkerReceiptError(
            [
                "admitted tree changed paths differ from terminal writer union: "
                f"only in the admitted tree {_path_sample(tree_only)}; "
                f"only in the writer union {_path_sample(union_only)}"
            ]
        )
    for path, entries in produced.items():
        if path not in unread and after.get(path) not in entries:
            raise WorkerReceiptError(
                [f"admitted tree at {path!r} was not produced by any admitted writer"]
            )
    if cache_key is not None:
        _provenance_successes[cache_key] = None
        _provenance_successes.move_to_end(cache_key)
        if len(_provenance_successes) > _PROVENANCE_SUCCESS_MAXSIZE:
            _provenance_successes.popitem(last=False)


def absent_writer_heads(
    root: Path, admissions: Mapping[str, str]
) -> dict[str, list[tuple[str, str]]]:
    """Each report's writer heads with no commit object, as `(owner, head)` pairs.

    ``admissions`` maps a report path to the admission JSON that has just passed,
    so a head it could not read is one `_writer_provenance` passed over. A record
    without terminal receipts names none here. One Git process answers for all.
    """
    written = {
        path: [
            (str(row["owner"]), str(row["final_head"]))
            for row in json.loads(payload).get("admitted_writer_rows", ())
            if "terminal_receipt" in row
        ]
        for path, payload in admissions.items()
    }
    named = sorted({head for pairs in written.values() for _, head in pairs})
    if not named:
        return {}
    listed = _git_bytes(root, "rev-list", "--no-walk", "--ignore-missing", *named)
    held = set(listed.stdout.decode("ascii").split())
    return {
        path: absent
        for path, pairs in written.items()
        if (absent := [pair for pair in pairs if pair[1] not in held])
    }


def collect_receipts(
    manifest: object,
    expected_base: str,
    workspace_mode: str,
    terminal_records: object,
    changed_inventory: bytes | str | Sequence[str],
    *,
    shared_serial: bool = False,
    authoritative_attribution: bool = False,
    root: Path | None = None,
) -> tuple[dict[str, object], ...]:
    """Validate one complete worker batch and return canonical receipt objects."""

    errors: list[str] = []
    if not FULL_SHA.fullmatch(expected_base):
        errors.append("expected base must be a full lowercase 40-character commit")
    if workspace_mode not in {"isolated", "shared"}:
        errors.append("workspace mode must be isolated or shared")
    try:
        global_paths = parse_changed_paths(changed_inventory)
    except WorkerReceiptError as error:
        errors.extend(error.errors)
        global_paths = set()

    entries = _record_entries(terminal_records)
    records_by_owner: dict[str, Mapping[str, object]] = {}
    actual_by_owner: dict[str, set[str]] = {}
    for record in entries:
        if not isinstance(record, Mapping):
            errors.append("terminal worker records contain a malformed entry")
            continue
        owner = record.get("owner")
        if not isinstance(owner, str) or not owner:
            errors.append("terminal worker record has no owner")
            continue
        if owner in records_by_owner:
            errors.append(f"duplicate terminal worker receipt for {owner!r}")
            continue
        records_by_owner[owner] = record
        actual = _record_paths(record, owner, errors)
        actual_by_owner[owner] = set(actual)
        state = record.get("terminal_state")
        status = record.get("collector_status")
        if state not in TERMINAL_STATES:
            errors.append(
                f"worker {owner!r} is still-live or has malformed terminal state"
            )
        if status not in COLLECTOR_STATUSES:
            errors.append(f"worker {owner!r} has malformed collector status")
        if status == "normal" and state != "complete":
            errors.append(f"worker {owner!r} normal completion is not complete")
        if status == "bounded-shutdown" and state != "blocked":
            errors.append(f"worker {owner!r} bounded shutdown is not blocked")
        if status == "no-op" and (state != "complete" or actual):
            errors.append(
                f"worker {owner!r} no-op receipt must be complete with no changed paths"
            )
        final_head = record.get("final_head")
        if not isinstance(final_head, str) or not FULL_SHA.fullmatch(final_head):
            errors.append(f"worker {owner!r} final HEAD is malformed")
        elif final_head != expected_base and root is None:
            errors.append(
                f"worker {owner!r} final HEAD differs: provenance requires repository root"
            )
        if record.get("workspace_closeout") != "clean":
            errors.append(f"worker {owner!r} workspace closeout is not clean")

    ownership, ownership_errors_found = normalize_ownership(manifest)
    errors.extend(ownership_errors_found)
    expected_owners = set(ownership)
    actual_owners = set(records_by_owner)
    errors.extend(
        f"missing terminal worker receipt for {owner!r}"
        for owner in sorted(expected_owners - actual_owners)
    )
    errors.extend(
        f"terminal worker receipt has no admitted owner boundary: {owner!r}"
        for owner in sorted(actual_owners - expected_owners)
    )

    if workspace_mode == "shared" and not (shared_serial or authoritative_attribution):
        errors.append(
            "parallel shared-directory execution refused before launch: "
            "per-worker attribution is unavailable"
        )

    admitted_union = ownership_union(
        {owner: data["owned_paths"] for owner, data in ownership.items()}
    )
    for owner, paths in actual_by_owner.items():
        if owner not in ownership:
            continue
        outside = sorted(paths - set(ownership[owner]["owned_paths"]))
        if outside:
            errors.append(
                f"worker {owner!r} changed paths outside its ownership boundary: {', '.join(outside)}"
            )
    outside_union = sorted(global_paths - admitted_union)
    if outside_union:
        errors.append(
            "changed paths outside ownership union: " + ", ".join(outside_union)
        )
    attributed_union = (
        set().union(*actual_by_owner.values()) if actual_by_owner else set()
    )
    if global_paths != attributed_union:
        errors.append(
            "global changed-path set differs from the union of validated worker sets: "
            f"global-only={sorted(global_paths - attributed_union)!r}, "
            f"worker-only={sorted(attributed_union - global_paths)!r}"
        )
    if errors:
        raise WorkerReceiptError(sorted(set(errors)))

    receipts: list[dict[str, object]] = []
    for owner in sorted(ownership):
        record = records_by_owner[owner]
        writer_base = record.get("expected_base", expected_base)
        if writer_base != expected_base:
            if (
                root is None
                or not isinstance(writer_base, str)
                or not FULL_SHA.fullmatch(writer_base)
            ):
                raise WorkerReceiptError(
                    [f"worker {owner!r} base requires repository provenance"]
                )
            _ancestor(root, expected_base, writer_base, owner)
        receipts.append(
            {
                "actual_changed_paths": sorted(actual_by_owner[owner]),
                "cards": sorted(ownership[owner]["cards"]),
                "collector_status": record["collector_status"],
                "expected_base": writer_base,
                "final_head": record["final_head"],
                "owner": owner,
                "schema": SCHEMA,
                "terminal_state": record["terminal_state"],
                "workspace_closeout": record["workspace_closeout"],
            }
        )
    if root is not None:
        validate_writer_provenance(root, receipts, manifest=manifest)
    return tuple(receipts)


def canonical_json(value: object) -> str:
    return (
        json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        + "\n"
    )


def _read_input(path: str, *, binary: bool) -> bytes | str:
    if path == "-":
        return sys.stdin.buffer.read() if binary else sys.stdin.read()
    return Path(path).read_bytes() if binary else Path(path).read_text(encoding="utf-8")


def _validate_constraints_main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="worker_terminal_record.py validate-constraints",
        description="Validate one committed target-owned Harness constraints row",
    )
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--carrier-path", required=True)
    parser.add_argument(
        "--commit",
        "--ref",
        dest="expected_commit",
        required=True,
        help="the admitted target commit (a full 40-character SHA)",
    )
    parser.add_argument("--constraint", default="managed-probe")
    parser.add_argument(
        "--digest",
        dest="expected_digest",
        required=True,
        help="the digest carried by an existing mechanical envelope",
    )
    parser.add_argument("--json", action="store_true", help="emit canonical JSON")
    args = parser.parse_args(argv)
    try:
        receipt = validate_harness_constraint(
            args.root,
            args.carrier_path,
            args.expected_commit,
            args.constraint,
            expected_digest=args.expected_digest,
        )
    except (OSError, HarnessConstraintError) as error:
        print(f"harness constraint validation blocked: {error}", file=sys.stderr)
        return 1
    sys.stdout.write(canonical_json(receipt))
    return 0


def main(argv: list[str] | None = None) -> int:
    command_argv = sys.argv[1:] if argv is None else argv
    if command_argv and command_argv[0] in {
        "validate-constraints",
        "validate-harness-constraints",
        "validate-constraint",
    }:
        return _validate_constraints_main(command_argv[1:])
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--manifest", required=True, help="JSON ownership manifest")
    parser.add_argument(
        "--terminal-records", required=True, help="JSON terminal records"
    )
    parser.add_argument(
        "--changed-inventory", required=True, help="NUL-safe Git inventory, or -"
    )
    parser.add_argument("--expected-base", required=True)
    parser.add_argument(
        "--root", type=Path, help="target repository for committed writer provenance"
    )
    parser.add_argument(
        "--workspace-mode", choices=("isolated", "shared"), required=True
    )
    parser.add_argument("--shared-serial", action="store_true")
    parser.add_argument("--authoritative-attribution", action="store_true")
    args = parser.parse_args(command_argv)
    try:
        manifest = json.loads(_read_input(args.manifest, binary=False))
        records = json.loads(_read_input(args.terminal_records, binary=False))
        inventory = _read_input(args.changed_inventory, binary=True)
        receipts = collect_receipts(
            manifest,
            args.expected_base,
            args.workspace_mode,
            records,
            inventory,
            shared_serial=args.shared_serial,
            authoritative_attribution=args.authoritative_attribution,
            root=args.root,
        )
    except (OSError, json.JSONDecodeError, WorkerReceiptError) as error:
        print(f"worker terminal receipt blocked: {error}", file=sys.stderr)
        return 1
    sys.stdout.write(canonical_json(list(receipts)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
