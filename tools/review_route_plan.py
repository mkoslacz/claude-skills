#!/usr/bin/env python3
"""Build a fail-closed, stateless code-review route plan on stdout.

The caller supplies an exact current-tree inventory on stdin.  This tool only
checks that inventory against the named checkout and maps sources to C1--C5;
it never launches a reviewer, emits a finding, or decides whether a review is
clean.  Its JSON result is therefore mechanical route-and-byte evidence only.

The omitted route is the consumer's existing full route.  A V3 candidate is
valid only when the protected caller explicitly asks for its closed route,
binds an exact HEAD and expected source set, and every source is a contained
regular file whose bytes still match the supplied SHA-256.  A malformed plan,
changed byte, duplicate, omitted source, invalid candidate path, symlink, or
unknown consumer returns the complete full route for every recoverable expected
source.  An invalid expected inventory, one that cannot be read completely, or
an unavailable target root is non-actionable rather than a falsely partial full
plan. An unavailable Git identity still returns the complete recoverable full
plan, but cannot select the candidate.

Usage:

    python3 tools/review_route_plan.py --root <target-repository> < plan.json

Input schema ``review-route-plan-v3``:

    {
      "schema": "review-route-plan-v3",
      "expected_head": "<40 lowercase hex>",
      "expected_paths": ["src/a.py", "src/b.py"],
      "consumer": "extended",
      "route": "candidate-extended-review-route-v3",
      "sources": [
        {
          "path": "src/a.py",
          "sha256": "<64 lowercase hex>",
          "classification": "covered",
          "assignments": ["C1", "C3"]
        }
      ]
    }

``route`` is optional: omitting it selects the consumer's full V2 route.
``classification`` is one of ``covered``, ``unknown``, ``ambiguous``, or
``sensitive``.  The latter three always expand that source alone to C1--C5;
safe covered sources retain their narrow assignments.  ``FULL`` is an allowed
assignment only by itself and expands losslessly to every cluster.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
from typing import Any


SCHEMA = "review-route-plan-v3"
CLUSTERS = ("C1", "C2", "C3", "C4", "C5")
FULL = "FULL"
HEAD_RE = re.compile(r"^[0-9a-f]{40}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
CONSUMER_ROUTES: dict[str, tuple[str, str]] = {
    "extended": ("full-extended-review-v2", "candidate-extended-review-route-v3"),
    "redo": ("full-redo-review-v2", "candidate-redo-review-route-v3"),
    "latest": ("full-latest-review-v2", "candidate-latest-review-route-v3"),
}
FULL_FALLBACK_ROUTE = "full-fallback"
CLASSIFICATIONS = frozenset({"covered", "unknown", "ambiguous", "sensitive"})


class RoutePlanRefused(ValueError):
    """The tool cannot safely construct even a full mechanical plan."""


@dataclass(frozen=True)
class LiveSource:
    """One source whose regular-file bytes were observed under the target root."""

    path: str
    sha256: str
    byte_count: int


@dataclass(frozen=True)
class CandidateSource:
    """Protected caller's mechanical classification for one already-observed source."""

    path: str
    sha256: str
    classification: str
    assignments: tuple[str, ...]


def canonical_json_bytes(value: object) -> bytes:
    """Serialize planner data in the one stable form used on stdout."""

    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as error:
        raise RoutePlanRefused(f"value is not canonical JSON: {error}") from error


def _object(value: object, label: str) -> dict[str, object]:
    if not isinstance(value, Mapping):
        raise RoutePlanRefused(f"{label} must be a JSON object")
    result: dict[str, object] = {}
    for key, item in value.items():
        if type(key) is not str:
            raise RoutePlanRefused(f"{label} has a non-string key")
        result[key] = item
    return result


def _string(value: object, label: str) -> str:
    if type(value) is not str or not value:
        raise RoutePlanRefused(f"{label} must be a non-empty string")
    return value


def _head(value: object, label: str) -> str:
    candidate = _string(value, label)
    if not HEAD_RE.fullmatch(candidate):
        raise RoutePlanRefused(f"{label} must be a lowercase 40-character Git SHA")
    return candidate


def _sha256(value: object, label: str) -> str:
    candidate = _string(value, label)
    if not SHA256_RE.fullmatch(candidate):
        raise RoutePlanRefused(f"{label} must be a lowercase SHA-256")
    return candidate


def _safe_path(value: object, label: str) -> str:
    raw = _string(value, label)
    if "\\" in raw or any(
        ord(character) < 32 or ord(character) == 127 for character in raw
    ):
        raise RoutePlanRefused(f"{label} is not a safe repository-relative path")
    path = PurePosixPath(raw)
    if path.is_absolute() or not path.parts:
        raise RoutePlanRefused(f"{label} is not a safe repository-relative path")
    if any(part in {"", ".", ".."} for part in path.parts) or path.parts[0] == ".git":
        raise RoutePlanRefused(f"{label} is not a safe repository-relative path")
    normalized = "/".join(path.parts)
    if raw != normalized:
        raise RoutePlanRefused(f"{label} is not a canonical repository-relative path")
    return normalized


def _expected_paths(value: object) -> tuple[list[str], list[str]]:
    if not isinstance(value, list) or not value:
        raise RoutePlanRefused("expected_paths must be a non-empty JSON array")
    paths: list[str] = []
    errors: list[str] = []
    for index, raw in enumerate(value):
        try:
            path = _safe_path(raw, f"expected_paths[{index}]")
        except RoutePlanRefused as error:
            raise RoutePlanRefused(
                "expected_paths contains an unsafe source"
            ) from error
        if path in paths:
            errors.append("expected_paths contains a duplicate source")
        else:
            paths.append(path)
    if not paths:
        raise RoutePlanRefused("expected_paths has no recoverable source")
    return sorted(paths), errors


def _root(root: Path) -> Path:
    try:
        resolved = root.resolve(strict=True)
    except OSError as error:
        raise RoutePlanRefused(f"target root is unavailable: {error}") from error
    if not resolved.is_dir():
        raise RoutePlanRefused("target root is not a directory")
    return resolved


def _git_environment() -> dict[str, str]:
    """Return a Git environment that cannot redirect the named checkout."""

    environment = os.environ.copy()
    for name in (
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_COMMON_DIR",
        "GIT_DIR",
        "GIT_INDEX_FILE",
        "GIT_NAMESPACE",
        "GIT_OBJECT_DIRECTORY",
        "GIT_WORK_TREE",
    ):
        environment.pop(name, None)
    environment.update(
        {
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_OPTIONAL_LOCKS": "0",
        }
    )
    return environment


def _observed_head(root: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel", "HEAD"],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
            env=_git_environment(),
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RoutePlanRefused(f"target Git HEAD is unavailable: {error}") from error
    output = result.stdout.splitlines()
    if result.returncode != 0 or len(output) != 2:
        raise RoutePlanRefused("target Git HEAD is unavailable")
    try:
        top_level = Path(output[0]).resolve(strict=True)
    except OSError as error:
        raise RoutePlanRefused(f"target Git root is unavailable: {error}") from error
    if top_level != root:
        raise RoutePlanRefused("target root is not the Git worktree top level")
    head = output[1].strip()
    if not HEAD_RE.fullmatch(head):
        raise RoutePlanRefused("target Git HEAD is unavailable")
    return head


def _contained_regular_file(root: Path, path: str) -> Path:
    trusted_root = _root(root)
    candidate = trusted_root.joinpath(*PurePosixPath(path).parts)
    current = trusted_root
    try:
        for part in PurePosixPath(path).parts:
            current = current / part
            if stat.S_ISLNK(os.lstat(current).st_mode):
                raise RoutePlanRefused(f"source {path!r} is a symlink")
        resolved = candidate.resolve(strict=True)
        if not resolved.is_relative_to(trusted_root):
            raise RoutePlanRefused(f"source {path!r} escapes the target root")
        if not stat.S_ISREG(os.lstat(candidate).st_mode):
            raise RoutePlanRefused(f"source {path!r} is not a regular file")
    except FileNotFoundError as error:
        raise RoutePlanRefused(f"source {path!r} is unavailable") from error
    except OSError as error:
        raise RoutePlanRefused(f"source {path!r} is unreadable: {error}") from error
    return candidate


def _fallback_file(root: Path, path: str) -> Path:
    """Read a full-route source only when it remains inside the target root.

    A final symlink is deliberately permitted here: it invalidates the candidate
    regular-file premise below, but a full fallback must retain the caller's
    whole known source inventory rather than turn one bad candidate row into an
    omitted review input.
    """
    trusted_root = _root(root)
    candidate = trusted_root.joinpath(*PurePosixPath(path).parts)
    try:
        resolved = candidate.resolve(strict=True)
        if not resolved.is_relative_to(trusted_root):
            raise RoutePlanRefused(f"source {path!r} escapes the target root")
        if not stat.S_ISREG(os.stat(candidate).st_mode):
            raise RoutePlanRefused(f"source {path!r} is not readable as a file")
    except FileNotFoundError as error:
        raise RoutePlanRefused(f"source {path!r} is unavailable") from error
    except OSError as error:
        raise RoutePlanRefused(f"source {path!r} is unreadable: {error}") from error
    return candidate


def _fallback_sources(
    root: Path, paths: Sequence[str]
) -> tuple[list[LiveSource], list[str]]:
    observed: list[LiveSource] = []
    errors: list[str] = []
    for path in paths:
        try:
            source = _fallback_file(root, path)
            data = source.read_bytes()
        except RoutePlanRefused as error:
            errors.append(str(error))
            continue
        except OSError as error:
            errors.append(f"source {path!r} is unreadable: {error}")
            continue
        observed.append(
            LiveSource(
                path=path,
                sha256=hashlib.sha256(data).hexdigest(),
                byte_count=len(data),
            )
        )
    return observed, errors


def _candidate_sources(
    value: object, expected_paths: Sequence[str]
) -> tuple[dict[str, CandidateSource], list[str]]:
    if not isinstance(value, list):
        return {}, ["sources must be a JSON array"]
    expected = set(expected_paths)
    result: dict[str, CandidateSource] = {}
    errors: list[str] = []
    allowed = {"path", "sha256", "classification", "assignments"}
    for index, raw in enumerate(value):
        try:
            data = _object(raw, f"sources[{index}]")
            if set(data) != allowed:
                errors.append("source record has missing or unknown fields")
                continue
            path = _safe_path(data["path"], f"sources[{index}].path")
            digest = _sha256(data["sha256"], f"sources[{index}].sha256")
            classification = _string(
                data["classification"], f"sources[{index}].classification"
            )
            if classification not in CLASSIFICATIONS:
                errors.append("source classification is not closed")
                continue
            assignments_raw = data["assignments"]
            if not isinstance(assignments_raw, list) or not assignments_raw:
                errors.append("source assignments must be a non-empty array")
                continue
            assignments = tuple(
                _string(item, f"sources[{index}].assignments")
                for item in assignments_raw
            )
            if len(assignments) != len(set(assignments)):
                errors.append("source assignments contain a duplicate cluster")
                continue
            if any(item not in {*CLUSTERS, FULL} for item in assignments):
                errors.append("source assignments are not closed C1-C5/FULL values")
                continue
            if FULL in assignments and assignments != (FULL,):
                errors.append("FULL must be the only source assignment")
                continue
        except RoutePlanRefused as error:
            errors.append(str(error))
            continue
        if path not in expected:
            errors.append("sources contains a path outside expected_paths")
            continue
        if path in result:
            errors.append("sources contains a duplicate source")
            continue
        result[path] = CandidateSource(path, digest, classification, assignments)
    if set(result) != expected:
        errors.append("sources do not cover expected_paths exactly once")
    return result, errors


def _clusters_for(source: CandidateSource) -> tuple[str, ...]:
    if source.classification in {"unknown", "ambiguous", "sensitive"}:
        return CLUSTERS
    if source.assignments == (FULL,):
        return CLUSTERS
    return tuple(cluster for cluster in CLUSTERS if cluster in source.assignments)


def _payload(
    *,
    consumer: str,
    expected_head: str,
    observed_head: str,
    requested_route: str,
    selected_route: str,
    decision: str,
    reasons: Sequence[str],
    routes: Sequence[tuple[LiveSource, tuple[str, ...]]],
) -> dict[str, Any]:
    serialized_routes = [
        {
            "byte_count": source.byte_count,
            "clusters": list(clusters),
            "path": source.path,
            "sha256": source.sha256,
        }
        for source, clusters in routes
    ]
    route_bytes = {
        cluster: sum(
            source.byte_count for source, clusters in routes if cluster in clusters
        )
        for cluster in CLUSTERS
    }
    return {
        "consumer": consumer,
        "decision": decision,
        "expected_head": expected_head,
        "observed_head": observed_head,
        "protected_reopen": {
            "bytes": sum(source.byte_count for source, _ in routes),
            "paths": [source.path for source, _ in routes],
        },
        "reasons": sorted(set(reasons)),
        "requested_route": requested_route,
        "route_bytes": route_bytes,
        "routes": serialized_routes,
        "schema": SCHEMA,
        "selected_route": selected_route,
    }


def _refused(reason: str) -> dict[str, Any]:
    """Return a non-actionable response without any untrusted path data."""

    return {
        "consumer": "refused",
        "decision": "refused",
        "expected_head": "",
        "observed_head": "",
        "protected_reopen": {"bytes": 0, "paths": []},
        "reasons": [reason],
        "requested_route": "refused",
        "route_bytes": dict.fromkeys(CLUSTERS, 0),
        "routes": [],
        "schema": SCHEMA,
        "selected_route": "refused",
    }


def build_route_plan(root: Path, incoming: object) -> dict[str, Any]:
    """Return a candidate route or the complete mechanical full fallback.

    A response with ``decision == 'refused'`` contains no trusted source path
    because the protected expected inventory itself could not be recovered.
    Every other non-candidate response expands all recoverable expected sources
    to every review cluster before any worker is launched.
    """

    try:
        data = _object(incoming, "input")
        expected_paths, input_errors = _expected_paths(data.get("expected_paths"))
        target_root = _root(root)
        live_sources, source_errors = _fallback_sources(target_root, expected_paths)
    except RoutePlanRefused as error:
        return _refused(str(error))
    if source_errors or len(live_sources) != len(expected_paths):
        return _refused(
            "; ".join(
                sorted(
                    {
                        *source_errors,
                        "expected source inventory could not be read completely",
                    }
                )
            )
        )

    structural_errors = list(input_errors)
    try:
        expected_head = _head(data.get("expected_head"), "expected_head")
    except RoutePlanRefused as error:
        expected_head = ""
        structural_errors.append(str(error))
    try:
        observed_head = _observed_head(target_root)
    except RoutePlanRefused as error:
        observed_head = ""
        structural_errors.append(str(error))

    raw_consumer = data.get("consumer")
    consumer = raw_consumer if type(raw_consumer) is str and raw_consumer else "unknown"
    consumer_routes = CONSUMER_ROUTES.get(consumer)
    control_route = (
        consumer_routes[0] if consumer_routes is not None else FULL_FALLBACK_ROUTE
    )
    candidate_route = consumer_routes[1] if consumer_routes is not None else None
    requested_route = control_route
    if consumer_routes is None:
        structural_errors.append("consumer is not one of extended/redo/latest")
    if set(data) - {
        "schema",
        "expected_head",
        "expected_paths",
        "consumer",
        "route",
        "sources",
    }:
        structural_errors.append("input has unknown fields")
    if data.get("schema") != SCHEMA:
        structural_errors.append("input schema is not review-route-plan-v3")
    if expected_head and observed_head and observed_head != expected_head:
        structural_errors.append("expected_head does not match the target Git HEAD")

    raw_route = data.get("route")
    candidate_requested = False
    if raw_route is None:
        pass
    elif type(raw_route) is not str:
        structural_errors.append("route must be a string when supplied")
    elif raw_route == control_route:
        requested_route = control_route
    elif candidate_route is not None and raw_route == candidate_route:
        requested_route = candidate_route
        candidate_requested = True
    else:
        structural_errors.append("route is not the closed route for its consumer")

    full_routes = [(source, CLUSTERS) for source in live_sources]
    if not candidate_requested:
        return _payload(
            consumer=consumer,
            expected_head=expected_head,
            observed_head=observed_head,
            requested_route=requested_route,
            selected_route=control_route,
            decision="full" if not structural_errors else "full-fallback",
            reasons=structural_errors,
            routes=full_routes,
        )

    if candidate_route is None:
        return _payload(
            consumer=consumer,
            expected_head=expected_head,
            observed_head=observed_head,
            requested_route=requested_route,
            selected_route=control_route,
            decision="full-fallback",
            reasons=(*structural_errors, "candidate route is unavailable for consumer"),
            routes=full_routes,
        )

    sources, candidate_errors = _candidate_sources(data.get("sources"), expected_paths)
    structural_errors.extend(candidate_errors)
    if len(live_sources) != len(expected_paths):
        structural_errors.append("one or more expected sources are unavailable")
    for path in expected_paths:
        try:
            _contained_regular_file(target_root, path)
        except RoutePlanRefused as error:
            structural_errors.append(str(error))
    for source in live_sources:
        declared = sources.get(source.path)
        if declared is not None and declared.sha256 != source.sha256:
            structural_errors.append("source digest does not match its current bytes")
    if structural_errors:
        return _payload(
            consumer=consumer,
            expected_head=expected_head,
            observed_head=observed_head,
            requested_route=requested_route,
            selected_route=control_route,
            decision="full-fallback",
            reasons=structural_errors,
            routes=full_routes,
        )

    routes = [(source, _clusters_for(sources[source.path])) for source in live_sources]
    return _payload(
        consumer=consumer,
        expected_head=expected_head,
        observed_head=observed_head,
        requested_route=requested_route,
        selected_route=candidate_route,
        decision="routed",
        reasons=(),
        routes=routes,
    )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    return parser


def _emit(payload: Mapping[str, object]) -> None:
    sys.stdout.buffer.write(canonical_json_bytes(payload))
    sys.stdout.buffer.write(b"\n")


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    try:
        incoming = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError) as error:
        payload = _refused(f"stdin is not valid JSON: {error}")
    else:
        payload = build_route_plan(arguments.root, incoming)
    _emit(payload)
    return 2 if payload["decision"] == "refused" else 0


if __name__ == "__main__":
    raise SystemExit(main())
