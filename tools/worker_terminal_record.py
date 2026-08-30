#!/usr/bin/env python3
"""Produce fail-closed, stateless terminal receipts for implementation workers.

The launch manifest and the runtime records are the authority for attribution;
Git's NUL-delimited inventory is only the source of the global changed-path
set.  No receipt is emitted when any owner, record, path, or workspace boundary
is inconsistent.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path, PurePosixPath
from typing import Any

# The shipped CLI is invoked both as ``python -m tools.worker_terminal_record``
# and by its file path.  In the latter form Python puts ``tools/`` (not the
# repository root) on ``sys.path``; add the resolved root before importing the
# sibling production module, without relying on the caller's cwd.
if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.launch_preconditions import ownership_errors, ownership_union


SCHEMA = "worker-terminal-receipt-v1"
COLLECTOR_STATUSES = frozenset({"normal", "bounded-shutdown", "no-op"})
TERMINAL_STATES = frozenset({"complete", "blocked"})
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")
OWNER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:@/-]*$")


class WorkerReceiptError(ValueError):
    """One or more worker facts cannot be admitted as terminal evidence."""

    def __init__(self, errors: Iterable[str]) -> None:
        self.errors = tuple(dict.fromkeys(str(error) for error in errors))
        super().__init__("; ".join(self.errors))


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
    for path in paths:
        if _path_error(path):
            errors.append(f"{label} contains a non-canonical path: {path!r}")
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
        paths = _path_list(raw_paths, f"owned paths for {owner!r}", errors)
        cards = _string_list(raw_cards, f"cards for {owner!r}", errors)
        normalized[owner] = {"cards": cards, "owned_paths": paths}
    simple_ownership = {
        owner: data["owned_paths"] for owner, data in normalized.items()
    }
    errors.extend(ownership_errors(simple_ownership))
    errors.extend(
        f"ownership overlap: {path!r} is claimed by more than one worker: "
        + ", ".join(owners)
        for path, owners in _overlaps(simple_ownership).items()
    )
    return normalized, sorted(set(errors))


def _overlaps(ownership: Mapping[str, Sequence[str]]) -> dict[str, list[str]]:
    claimants: dict[str, list[str]] = {}
    for owner, paths in ownership.items():
        for path in paths:
            claimants.setdefault(path, []).append(owner)
    return {
        path: sorted(owners) for path, owners in claimants.items() if len(owners) > 1
    }


def parse_changed_paths(inventory: bytes | str | Sequence[str]) -> set[str]:
    """Parse a NUL-safe Git inventory, retaining both ends of renames.

    Accepted inputs are ``git status --porcelain=v1 -z``/``git diff
    --name-status -z`` bytes or an already separated path sequence.  Status
    prefixes are inert; pathnames are decoded strictly so malformed inventory
    cannot silently become a different ownership decision.
    """

    if isinstance(inventory, (list, tuple)):
        paths = set(inventory)
        if any(_path_error(path) for path in paths):
            raise WorkerReceiptError(
                ["changed-path inventory contains an invalid path"]
            )
        return paths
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


def collect_receipts(
    manifest: object,
    expected_base: str,
    workspace_mode: str,
    terminal_records: object,
    changed_inventory: bytes | str | Sequence[str],
    *,
    shared_serial: bool = False,
    authoritative_attribution: bool = False,
) -> tuple[dict[str, object], ...]:
    """Validate one complete worker batch and return canonical receipt objects."""

    ownership, errors = normalize_ownership(manifest)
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
        elif final_head != expected_base:
            errors.append(f"worker {owner!r} final HEAD differs from expected base")
        if record.get("workspace_closeout") != "clean":
            errors.append(f"worker {owner!r} workspace closeout is not clean")

    expected_owners = set(ownership)
    actual_owners = set(records_by_owner)
    for owner in sorted(expected_owners - actual_owners):
        errors.append(f"missing terminal worker receipt for {owner!r}")
    for owner in sorted(actual_owners - expected_owners):
        errors.append(
            f"terminal worker receipt has no admitted owner boundary: {owner!r}"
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
        receipts.append(
            {
                "actual_changed_paths": sorted(actual_by_owner[owner]),
                "cards": sorted(ownership[owner]["cards"]),
                "collector_status": record["collector_status"],
                "final_head": record["final_head"],
                "owner": owner,
                "schema": SCHEMA,
                "terminal_state": record["terminal_state"],
                "workspace_closeout": record["workspace_closeout"],
            }
        )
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


def main(argv: list[str] | None = None) -> int:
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
        "--workspace-mode", choices=("isolated", "shared"), required=True
    )
    parser.add_argument("--shared-serial", action="store_true")
    parser.add_argument("--authoritative-attribution", action="store_true")
    args = parser.parse_args(argv)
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
        )
    except (OSError, json.JSONDecodeError, WorkerReceiptError) as error:
        print(f"worker terminal receipt blocked: {error}", file=sys.stderr)
        return 1
    sys.stdout.write(canonical_json(list(receipts)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
