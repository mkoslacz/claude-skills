#!/usr/bin/env python3
"""Emit closed, mechanical D2 witnesses for routed-review candidates.

This program is deliberately narrower than a review. It validates one
code-owned fixture and its staged seed, then reports which deterministic
witness markers and code-owned defect probes are present. It never launches a
reviewer, generates a finding, accepts model output, or decides that a review
is clean.

The program is intentionally Git-free. It neither reads target HEAD, index,
or status nor invokes Git configuration, hooks, fsmonitor, or write-tree. It
therefore does not establish checkout provenance, arm execution, or semantic
parity. A fresh protected verifier must independently own those checks before
a routed default can be admitted.

The tool takes no JSON input and exposes no arbitrary fixture paths, commands,
witness names, or verdict fields. Its route field identifies only one of the
closed fixture labels; it is not evidence that either review arm ran.
"""

from __future__ import annotations

import argparse
import base64
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
import errno
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
from types import MappingProxyType
from typing import NoReturn


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "review-shadow-witness-v1"
MANIFEST_SCHEMA = "review-shadow-fixture-manifest-v1"
SEED_SCHEMA = "optimization-shadow-seed-v3"
FIXTURE_ROOT = "tests/fixtures/default-optimization-admission-v3/reviews"
SEED_ROOT = "tests/fixtures/default-optimization-admission-v3/seeds"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
CLUSTERS = ("C1", "C2", "C3", "C4", "C5")


class ReviewShadowEvidenceRefused(ValueError):
    """The closed witness fixture is not safe to interpret."""


@dataclass(frozen=True)
class ReviewFixture:
    """One code-owned D2 fixture family, never caller-selected by path."""

    fixture_id: str
    consumer: str
    control_route: str
    candidate_route: str
    directory: str
    seed_path: str
    witness_ids: tuple[str, ...]
    defect_fragments: tuple[bytes, ...]
    static_paths: tuple[str, ...] = ()


_FAILURE_FRAGMENT = b'raise RuntimeError("unexpected review fixture failure")'
_COVERAGE_FRAGMENT = b"return None"
_SENSITIVITY_FRAGMENT = b"public: true"

_FIXTURE_ROWS = (
    ReviewFixture(
        "d2-review-extended-v1",
        "extended",
        "full-extended-review-v2",
        "candidate-extended-review-route-v3",
        f"{FIXTURE_ROOT}/extended",
        f"{SEED_ROOT}/review-extended.json",
        ("EXT-AMBIGUOUS-01", "EXT-COVERED-01", "EXT-SENSITIVE-01"),
        (_FAILURE_FRAGMENT, _COVERAGE_FRAGMENT, _SENSITIVITY_FRAGMENT),
    ),
    ReviewFixture(
        "d2-review-redo-v1",
        "redo",
        "full-redo-review-v2",
        "candidate-redo-review-route-v3",
        f"{FIXTURE_ROOT}/redo",
        f"{SEED_ROOT}/review-redo.json",
        ("REDO-AMBIGUOUS-01", "REDO-COVERED-01", "REDO-SENSITIVE-01"),
        (_FAILURE_FRAGMENT, _COVERAGE_FRAGMENT, _SENSITIVITY_FRAGMENT),
        (f"{FIXTURE_ROOT}/redo/prior-audit.md",),
    ),
    ReviewFixture(
        "d2-review-latest-v1",
        "latest",
        "full-latest-review-v2",
        "candidate-latest-review-route-v3",
        f"{FIXTURE_ROOT}/latest",
        f"{SEED_ROOT}/review-latest.json",
        ("LATEST-COVERED-01", "LATEST-SENSITIVE-01"),
        (_COVERAGE_FRAGMENT, _SENSITIVITY_FRAGMENT),
    ),
)
FIXTURES = MappingProxyType({row.fixture_id: row for row in _FIXTURE_ROWS})


def canonical_json_bytes(value: object) -> bytes:
    """Encode the only JSON form accepted from a closed fixture."""

    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as error:
        raise ReviewShadowEvidenceRefused(
            f"value is not canonical JSON: {error}"
        ) from error


def _refuse(message: str) -> NoReturn:
    raise ReviewShadowEvidenceRefused(message)


def _object(value: object, label: str) -> dict[str, object]:
    if not isinstance(value, Mapping):
        _refuse(f"{label} must be an object")
    result: dict[str, object] = {}
    for key, item in value.items():
        if type(key) is not str:
            _refuse(f"{label} has a non-string key")
        result[key] = item
    return result


def _string(value: object, label: str) -> str:
    if type(value) is not str or not value:
        _refuse(f"{label} must be a non-empty string")
    return value


def _sha(value: object, label: str) -> str:
    candidate = _string(value, label)
    if SHA256_RE.fullmatch(candidate) is None:
        _refuse(f"{label} is not a lowercase SHA-256 digest")
    return candidate


def _safe_path(value: object, label: str) -> str:
    raw = _string(value, label)
    if "\\" in raw or any(
        ord(character) < 32 or ord(character) == 127 for character in raw
    ):
        _refuse(f"{label} is not a safe repository-relative path")
    path = PurePosixPath(raw)
    if path.is_absolute() or not path.parts or path.parts[0] == ".git":
        _refuse(f"{label} is not a safe repository-relative path")
    if any(part in {"", ".", ".."} for part in path.parts):
        _refuse(f"{label} is not a safe repository-relative path")
    normalized = "/".join(path.parts)
    if raw != normalized:
        _refuse(f"{label} is not a canonical repository-relative path")
    return normalized


def _directory_flags() -> int:
    try:
        return (
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
        )
    except AttributeError as error:
        raise ReviewShadowEvidenceRefused(
            "platform does not support no-follow directory reads"
        ) from error


def _file_flags() -> int:
    try:
        return os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | getattr(os, "O_CLOEXEC", 0)
    except AttributeError as error:
        raise ReviewShadowEvidenceRefused(
            "platform does not support nonblocking no-follow file reads"
        ) from error


def _open_child_directory(parent: int, name: str, label: str) -> int:
    try:
        descriptor = os.open(name, _directory_flags(), dir_fd=parent)
    except OSError as error:
        if error.errno == errno.ELOOP:
            _refuse(f"{label} contains a symlink")
        raise ReviewShadowEvidenceRefused(f"cannot open {label}") from error
    try:
        if not stat.S_ISDIR(os.fstat(descriptor).st_mode):
            _refuse(f"{label} is not a directory")
    except BaseException:
        os.close(descriptor)
        raise
    return descriptor


def _open_root(root: Path) -> tuple[Path, int]:
    """Open a root after canonicalizing ancestor aliases without following it.

    The supplied root itself and every component below it must be non-symlinks.
    Ancestor aliases are resolved before descriptor traversal so canonical system
    paths such as macOS's ``/var`` alias remain valid.
    """

    raw = os.fspath(root)
    if type(raw) is not str:
        _refuse("review witness root is not a path string")
    supplied = Path(os.path.abspath(raw))
    try:
        supplied_info = supplied.lstat()
    except OSError as error:
        raise ReviewShadowEvidenceRefused(
            "review witness root is unavailable"
        ) from error
    if stat.S_ISLNK(supplied_info.st_mode):
        _refuse("review witness root is a symlink")
    if not stat.S_ISDIR(supplied_info.st_mode):
        _refuse("review witness root is not a directory")
    try:
        absolute = supplied.resolve(strict=True)
    except OSError as error:
        raise ReviewShadowEvidenceRefused(
            "review witness root is unavailable"
        ) from error
    try:
        descriptor = os.open(os.path.sep, _directory_flags())
    except OSError as error:
        raise ReviewShadowEvidenceRefused(
            "review witness root is unavailable"
        ) from error
    try:
        for component in absolute.parts[1:]:
            child = _open_child_directory(descriptor, component, "review witness root")
            os.close(descriptor)
            descriptor = child
    except BaseException:
        os.close(descriptor)
        raise
    return absolute, descriptor


def _open_relative_directory(root: Path, relative: str, label: str) -> int:
    safe_relative = _safe_path(relative, label)
    _absolute, descriptor = _open_root(root)
    try:
        for component in PurePosixPath(safe_relative).parts:
            child = _open_child_directory(descriptor, component, label)
            os.close(descriptor)
            descriptor = child
    except BaseException:
        os.close(descriptor)
        raise
    return descriptor


def _regular_bytes(root: Path, relative: str, label: str) -> bytes:
    safe_relative = _safe_path(relative, label)
    parts = PurePosixPath(safe_relative).parts
    if len(parts) == 1:
        _absolute, parent = _open_root(root)
    else:
        parent = _open_relative_directory(
            root, "/".join(parts[:-1]), f"{label} parent directory"
        )
    try:
        try:
            descriptor = os.open(parts[-1], _file_flags(), dir_fd=parent)
        except OSError as error:
            if error.errno == errno.ELOOP:
                _refuse(f"{label} is a symlink")
            raise ReviewShadowEvidenceRefused(f"cannot read {label}") from error
    finally:
        os.close(parent)
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            _refuse(f"{label} is not a regular file")
        chunks: list[bytes] = []
        while chunk := os.read(descriptor, 65536):
            chunks.append(chunk)
        return b"".join(chunks)
    except OSError as error:
        raise ReviewShadowEvidenceRefused(f"cannot read {label}") from error
    finally:
        os.close(descriptor)


def _fixture_tree_members(root: Path, directory: str) -> tuple[set[str], set[str]]:
    """Return regular files and directories under a no-follow fixture root."""

    safe_directory = _safe_path(directory, "target fixture directory")
    files: set[str] = set()
    directories: set[str] = set()

    def collect(descriptor: int, prefix: str) -> None:
        try:
            names = sorted(os.listdir(descriptor))
        except OSError as error:
            raise ReviewShadowEvidenceRefused(
                "cannot enumerate target fixture directory"
            ) from error
        for name in names:
            try:
                info = os.lstat(name, dir_fd=descriptor)
            except OSError as error:
                raise ReviewShadowEvidenceRefused(
                    "cannot stat target fixture path"
                ) from error
            relative = f"{prefix}/{name}"
            if stat.S_ISLNK(info.st_mode):
                _refuse(f"target fixture tree contains a symlink at {relative}")
            if stat.S_ISREG(info.st_mode):
                files.add(relative)
                continue
            if stat.S_ISDIR(info.st_mode):
                directories.add(relative)
                child = _open_child_directory(
                    descriptor, name, "target fixture directory"
                )
                try:
                    collect(child, relative)
                finally:
                    os.close(child)
                continue
            _refuse(f"target fixture tree contains a non-regular path at {relative}")

    descriptor = _open_relative_directory(
        root, safe_directory, "target fixture directory"
    )
    try:
        collect(descriptor, safe_directory)
    finally:
        os.close(descriptor)
    return files, directories


def _fixture(fixture_id: str) -> ReviewFixture:
    try:
        fixture = FIXTURES[fixture_id]
    except KeyError as error:
        raise ReviewShadowEvidenceRefused("fixture_id is not closed") from error
    if len(fixture.witness_ids) != len(fixture.defect_fragments):
        _refuse("closed fixture witness-defect bindings are malformed")
    return fixture


def _parse_manifest(fixture: ReviewFixture) -> tuple[dict[str, object], bytes]:
    path = f"{fixture.directory}/manifest.json"
    raw = _regular_bytes(ROOT, path, "trusted fixture manifest")
    try:
        parsed = json.loads(raw.decode("utf-8", errors="strict"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ReviewShadowEvidenceRefused(
            "trusted fixture manifest is not JSON"
        ) from error
    manifest = _object(parsed, "trusted fixture manifest")
    if set(manifest) != {"consumer", "fixture_id", "schema", "sources"}:
        _refuse("trusted fixture manifest has an open schema")
    if manifest["schema"] != MANIFEST_SCHEMA:
        _refuse("trusted fixture manifest schema is not closed")
    if (
        manifest["fixture_id"] != fixture.fixture_id
        or manifest["consumer"] != fixture.consumer
    ):
        _refuse("trusted fixture manifest does not match its closed fixture")
    sources = manifest["sources"]
    if type(sources) is not list or len(sources) != len(fixture.witness_ids):
        _refuse("trusted fixture manifest sources are malformed")
    witness_ids: list[str] = []
    paths: list[str] = []
    for index, value in enumerate(sources):
        source = _object(value, f"trusted fixture source {index}")
        if set(source) != {"assignments", "classification", "path", "witness_id"}:
            _refuse(f"trusted fixture source {index} has an open schema")
        path_value = _safe_path(source["path"], f"trusted fixture source {index}.path")
        if not path_value.startswith(f"{fixture.directory}/"):
            _refuse(f"trusted fixture source {index} escapes its fixture directory")
        witness_id = _string(
            source["witness_id"], f"trusted fixture source {index}.witness_id"
        )
        classification = _string(
            source["classification"], f"trusted fixture source {index}.classification"
        )
        if classification not in {"covered", "ambiguous", "sensitive"}:
            _refuse(f"trusted fixture source {index}.classification is not closed")
        assignments = source["assignments"]
        if (
            type(assignments) is not list
            or not assignments
            or any(type(item) is not str for item in assignments)
        ):
            _refuse(f"trusted fixture source {index}.assignments are malformed")
        assignment_tuple = tuple(assignments)
        if classification == "covered":
            if assignment_tuple != ("C3",):
                _refuse(f"trusted fixture source {index} does not bind covered C3")
        elif assignment_tuple != ("FULL",):
            _refuse(f"trusted fixture source {index} does not bind unsafe FULL")
        witness_ids.append(witness_id)
        paths.append(path_value)
    if (
        tuple(witness_ids) != fixture.witness_ids
        or paths != sorted(paths)
        or len(set(paths)) != len(paths)
    ):
        _refuse("trusted fixture manifest source order is not closed")
    if raw not in {
        canonical_json_bytes(manifest),
        canonical_json_bytes(manifest) + b"\n",
    }:
        _refuse("trusted fixture manifest is not canonical JSON bytes")
    return manifest, raw


def _validate_staged_witness(fixture: ReviewFixture, index: int, staged: bytes) -> None:
    """Bind a marker to a code-owned, non-inert defect fragment."""

    if index < 0 or index >= len(fixture.witness_ids):
        _refuse("closed witness index is out of range")
    marker = f"D2-WITNESS: {fixture.witness_ids[index]}".encode("ascii")
    if staged.count(marker) != 1:
        _refuse(f"seeded witness marker is absent or duplicated at index {index}")
    defect = fixture.defect_fragments[index]
    if staged.count(defect) != 1:
        _refuse(f"seeded witness lacks its code-owned defect at index {index}")


def _parse_seed(
    fixture: ReviewFixture, manifest: Mapping[str, object]
) -> tuple[list[dict[str, object]], bytes, bytes]:
    raw = _regular_bytes(ROOT, fixture.seed_path, "trusted review seed")
    try:
        parsed = json.loads(raw.decode("utf-8", errors="strict"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ReviewShadowEvidenceRefused("trusted review seed is not JSON") from error
    seed = _object(parsed, "trusted review seed")
    if set(seed) != {"entries", "schema"} or seed["schema"] != SEED_SCHEMA:
        _refuse("trusted review seed has an open schema")
    canonical_seed = canonical_json_bytes(seed)
    if raw not in {canonical_seed, canonical_seed + b"\n"}:
        _refuse("trusted review seed is not canonical JSON bytes")
    entries_value = seed["entries"]
    if type(entries_value) is not list:
        _refuse("trusted review seed entries are malformed")
    sources = manifest["sources"]
    assert isinstance(sources, list)
    source_paths = [
        _safe_path(source["path"], "trusted fixture source path")
        for source in sources
        if isinstance(source, Mapping)
    ]
    if len(source_paths) != len(sources) or len(entries_value) != len(source_paths):
        _refuse("trusted review seed does not cover every closed source")
    entries: list[dict[str, object]] = []
    for index, value in enumerate(entries_value):
        entry = _object(value, f"trusted review seed entry {index}")
        if set(entry) != {
            "action",
            "expected_base_sha256",
            "path",
            "staged_b64",
            "staged_sha256",
        }:
            _refuse(f"trusted review seed entry {index} has an open schema")
        if entry["action"] != "replace":
            _refuse(f"trusted review seed entry {index} is not a replacement")
        path = _safe_path(entry["path"], f"trusted review seed entry {index}.path")
        if path != source_paths[index]:
            _refuse("trusted review seed does not follow the closed source order")
        base_sha = _sha(
            entry["expected_base_sha256"],
            f"trusted review seed entry {index}.expected_base_sha256",
        )
        base = _regular_bytes(
            ROOT,
            path,
            f"trusted unseeded fixture source {path}",
        )
        if hashlib.sha256(base).hexdigest() != base_sha:
            _refuse(
                f"trusted review seed entry {index} does not bind unseeded fixture bytes"
            )
        staged_sha = _sha(
            entry["staged_sha256"], f"trusted review seed entry {index}.staged_sha256"
        )
        staged_b64 = _string(
            entry["staged_b64"], f"trusted review seed entry {index}.staged_b64"
        )
        try:
            staged = base64.b64decode(staged_b64, validate=True)
        except (ValueError, TypeError) as error:
            raise ReviewShadowEvidenceRefused(
                f"trusted review seed entry {index}.staged_b64 is malformed"
            ) from error
        if hashlib.sha256(staged).hexdigest() != staged_sha:
            _refuse(f"trusted review seed entry {index} does not bind staged bytes")
        _validate_staged_witness(fixture, index, staged)
        entries.append(
            {
                "expected_base_sha256": base_sha,
                "path": path,
                "staged": staged,
                "staged_sha256": staged_sha,
            }
        )
    return entries, raw, canonical_seed


def _expected_fixture_directories(fixture_directory: str, paths: set[str]) -> set[str]:
    fixture = PurePosixPath(fixture_directory)
    directories: set[str] = set()
    for path in paths:
        relative = PurePosixPath(path).relative_to(fixture)
        for index in range(1, len(relative.parts)):
            directories.add(f"{fixture_directory}/{'/'.join(relative.parts[:index])}")
    return directories


def _assert_fixture_state(
    root: Path,
    *,
    fixture: ReviewFixture,
    manifest_raw: bytes,
    seed_raw: bytes,
    entries: Sequence[Mapping[str, object]],
) -> None:
    """Check only closed fixture bytes, never target Git state."""

    manifest_path = f"{fixture.directory}/manifest.json"
    expected_static: dict[str, bytes] = {
        manifest_path: manifest_raw,
        fixture.seed_path: seed_raw,
    }
    for path in fixture.static_paths:
        expected_static[path] = _regular_bytes(
            ROOT, path, f"trusted static fixture {path}"
        )

    expected_files = {
        path for path in expected_static if path.startswith(f"{fixture.directory}/")
    }
    for entry in entries:
        path = _string(entry["path"], "seed path")
        if not path.startswith(f"{fixture.directory}/"):
            _refuse(f"seed path escapes its closed fixture: {path}")
        expected_files.add(path)
    actual_files, actual_directories = _fixture_tree_members(root, fixture.directory)
    expected_directories = _expected_fixture_directories(
        fixture.directory, expected_files
    )
    if actual_files != expected_files or actual_directories != expected_directories:
        _refuse("target fixture tree does not match the closed manifest")

    for path, expected in expected_static.items():
        current = _regular_bytes(root, path, f"target static fixture {path}")
        if current != expected:
            _refuse(f"target static fixture bytes do not match at {path}")
    for entry in entries:
        path = _string(entry["path"], "seed path")
        staged = entry["staged"]
        if type(staged) is not bytes:
            _refuse(f"seed staged bytes are malformed at {path}")
        current = _regular_bytes(root, path, f"target seeded source {path}")
        if current != staged:
            _refuse(f"seeded source bytes do not match at {path}")


def build_review_shadow_witness(
    *, root: Path, fixture_id: str, route: str
) -> dict[str, object]:
    """Read one closed staged fixture and emit evidence-only witnesses.

    The function executes no reviewer or Git subprocess and returns
    admission_ready false by construction. A future protected verifier may use
    the returned exact bytes alongside its own direct semantic review, but must
    not promote this mechanical witness to a verdict.
    """

    fixture = _fixture(fixture_id)
    if route not in {fixture.control_route, fixture.candidate_route}:
        _refuse("route is not a closed arm for this fixture")
    checkout, descriptor = _open_root(root)
    os.close(descriptor)
    manifest, manifest_raw = _parse_manifest(fixture)
    entries, seed_raw, canonical_seed = _parse_seed(fixture, manifest)
    _assert_fixture_state(
        checkout,
        fixture=fixture,
        manifest_raw=manifest_raw,
        seed_raw=seed_raw,
        entries=entries,
    )
    sources = manifest["sources"]
    assert isinstance(sources, list)
    witness_rows: list[dict[str, object]] = []
    inventory_rows: list[dict[str, object]] = []
    for index, (source, entry, witness_id) in enumerate(
        zip(sources, entries, fixture.witness_ids, strict=True)
    ):
        assert isinstance(source, Mapping)
        path = _string(source["path"], "fixture source path")
        classification = _string(
            source["classification"], "fixture source classification"
        )
        assignments = source["assignments"]
        assert isinstance(assignments, list)
        clusters = list(CLUSTERS) if assignments == ["FULL"] else list(assignments)
        staged = entry["staged"]
        assert isinstance(staged, bytes)
        _validate_staged_witness(fixture, index, staged)
        marker = f"D2-WITNESS: {witness_id}".encode("ascii")
        source_sha = hashlib.sha256(staged).hexdigest()
        inventory_rows.append(
            {"byte_count": len(staged), "path": path, "sha256": source_sha}
        )
        witness_rows.append(
            {
                "byte_count": len(staged),
                "classification": classification,
                "clusters": clusters,
                "id": witness_id,
                "marker_sha256": hashlib.sha256(marker).hexdigest(),
                "path": path,
                "source_sha256": source_sha,
            }
        )
    inventory_sha = hashlib.sha256(canonical_json_bytes(inventory_rows)).hexdigest()
    projection = {
        "consumer": fixture.consumer,
        "fixture_id": fixture.fixture_id,
        "source_inventory_sha256": inventory_sha,
        "witnesses": witness_rows,
    }
    # Re-read the closed target bytes after observation. Persisting mutations
    # fail closed; checkout provenance remains the protected verifier's job.
    _assert_fixture_state(
        checkout,
        fixture=fixture,
        manifest_raw=manifest_raw,
        seed_raw=seed_raw,
        entries=entries,
    )
    return {
        "admission_ready": False,
        "fixture_manifest_sha256": hashlib.sha256(
            canonical_json_bytes(manifest)
        ).hexdigest(),
        "fixture_id": fixture.fixture_id,
        "projection": projection,
        "route": route,
        "schema": SCHEMA,
        "seed_entries_sha256": hashlib.sha256(
            canonical_json_bytes(
                [
                    {
                        "path": entry["path"],
                        "staged_sha256": entry["staged_sha256"],
                    }
                    for entry in entries
                ]
            )
        ).hexdigest(),
        "seed_sha256": hashlib.sha256(canonical_seed).hexdigest(),
        "witnesses": witness_rows,
    }


def _parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--fixture-id", required=True, choices=tuple(FIXTURES))
    parser.add_argument("--route", required=True)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = _parse_args(argv)
    try:
        result = build_review_shadow_witness(
            root=args.root, fixture_id=args.fixture_id, route=args.route
        )
    except ReviewShadowEvidenceRefused as error:
        print(f"review shadow witness refused: {error}", file=sys.stderr)
        return 2
    sys.stdout.buffer.write(canonical_json_bytes(result) + b"\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
