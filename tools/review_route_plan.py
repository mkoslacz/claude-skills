#!/usr/bin/env python3
"""Build a fail-closed, stateless code-review route plan on stdout.

The caller supplies an exact current-tree inventory on stdin.  This tool only
checks that inventory against the named checkout and maps sources to C1--C5;
it never launches a reviewer, emits a finding, or decides whether a review is
clean.  Its JSON result is therefore mechanical route-and-byte evidence only.

There is one route.  A plan is valid only when the protected caller binds an
exact HEAD and expected source set and every source is a contained regular file
whose bytes still match the supplied SHA-256; a malformed plan, changed byte,
duplicate, omitted source, unsafe path, symlink, or unknown consumer is
**refused**.  It used to expand every recoverable source to every cluster
instead — a whole-plan fallback that turned one bad row into the widest possible
review and reported it as a route.  A refusal says the inventory was not
trustworthy; expanding a source is now something only its own classification
does.

Usage:

    python3 tools/review_route_plan.py --root <target-repository> < plan.json

Input schema ``review-route-plan-v3``:

    {
      "schema": "review-route-plan-v3",
      "expected_head": "<40 lowercase hex>",
      "expected_paths": ["src/a.py", "src/b.py"],
      "consumer": "extended",
      "sources": [
        {
          "path": "src/a.py",
          "sha256": "<64 lowercase hex>",
          "classification": "covered",
          "assignments": ["C1", "C3"]
        }
      ]
    }

``consumer`` is one of ``extended``, ``redo``, ``latest``.  There is no
``route`` key: it selected between an arm and its control, and supplying it is
refused by name rather than aliased to the surviving behaviour.
``classification`` is one of ``covered``, ``unknown``, ``ambiguous``, or
``sensitive``.  The latter three always expand that source alone to C1--C5;
safe covered sources retain their narrow assignments.  ``FULL`` is an allowed
assignment only by itself and expands losslessly to every cluster.

The planner always emits canonical cluster briefs, each with its ordered path
and digest rows: one brief per cluster, never one per source-cluster pair.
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
_CANONICAL_CONSUMERS = ("extended", "redo", "latest")
# This concrete set remains observable for callers and mutation tests. It is
# never the authority that admits a consumer; the private tuple above is.
CLOSED_CONSUMERS: frozenset[str] = frozenset(_CANONICAL_CONSUMERS)
CONSUMERS = set(CLOSED_CONSUMERS)
RETIRED_ROUTE_KEY = "route"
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


def _live_sources(
    root: Path, paths: Sequence[str]
) -> tuple[list[LiveSource], list[str]]:
    """Read every expected source as a contained regular file, or record why not.

    The looser reader this replaces deliberately accepted a final symlink so a
    whole-plan full fallback could still carry that row. There is no such
    fallback any more, so the containment premise is the only premise: a source
    that is not a contained regular file makes the inventory untrustworthy and
    the plan is refused rather than widened.
    """
    observed: list[LiveSource] = []
    errors: list[str] = []
    for path in paths:
        try:
            source = _contained_regular_file(root, path)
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
            assignments = _assignments(
                data["assignments"], f"sources[{index}].assignments"
            )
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


def _assignments(value: object, label: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not value:
        raise RoutePlanRefused(f"{label} must be a non-empty array")
    assignments = tuple(_string(item, label) for item in value)
    if len(assignments) != len(set(assignments)):
        raise RoutePlanRefused(f"{label} contains a duplicate cluster")
    if any(item not in {*CLUSTERS, FULL} for item in assignments):
        raise RoutePlanRefused(f"{label} is not closed C1-C5/FULL values")
    if FULL in assignments and assignments != (FULL,):
        raise RoutePlanRefused("FULL must be the only source assignment")
    return assignments


def _clusters_from_assignments(assignments: Sequence[str]) -> tuple[str, ...]:
    if tuple(assignments) == (FULL,):
        return CLUSTERS
    return tuple(cluster for cluster in CLUSTERS if cluster in assignments)


def _clusters_for(source: CandidateSource) -> tuple[str, ...]:
    if source.classification in {"unknown", "ambiguous", "sensitive"}:
        return CLUSTERS
    return _clusters_from_assignments(source.assignments)


def _candidate_clusters(consumer: str, source: CandidateSource) -> tuple[str, ...]:
    """Return the closed consumer's candidate clusters for one pinned source."""

    clusters = _clusters_for(source)
    if consumer != "latest" or clusters == CLUSTERS:
        return clusters
    return tuple(cluster for cluster in CLUSTERS if cluster in {*clusters, "C1", "C2"})


def _closed_consumer(consumer: str) -> bool:
    """Admit a consumer only while the entire live set is still closed."""

    canonical = frozenset(_CANONICAL_CONSUMERS)
    if canonical != CLOSED_CONSUMERS or canonical != set(CONSUMERS):
        return False
    return consumer in canonical


def _briefs(
    routes: Sequence[tuple[LiveSource, tuple[str, ...]]],
) -> list[dict[str, object]]:
    """Build the closed per-cluster launch plan from route memberships.

    One semantic worker receives every source in its cluster. A source present
    in three clusters therefore contributes three prompt copies but only those
    three cluster briefs, even when several sources share one cluster.
    """

    ordered = sorted(routes, key=lambda row: row[0].path)
    paths: set[str] = set()
    for source, clusters in ordered:
        if source.path in paths:
            raise RoutePlanRefused("brief plan contains a duplicate source")
        paths.add(source.path)
        if not clusters or tuple(clusters) != tuple(
            cluster for cluster in CLUSTERS if cluster in clusters
        ):
            raise RoutePlanRefused("brief plan has a non-canonical cluster route")
    return [
        {
            "cluster": cluster,
            "sources": [
                {"path": source.path, "sha256": source.sha256}
                for source, clusters in ordered
                if cluster in clusters
            ],
        }
        for cluster in CLUSTERS
        if any(cluster in clusters for _, clusters in ordered)
    ]


def _brief_metrics(
    routes: Sequence[tuple[LiveSource, tuple[str, ...]]],
) -> tuple[list[dict[str, object]], int]:
    """Return the canonical launch plan and source bytes delivered to its briefs."""

    briefs = _briefs(routes)
    prompt_bytes = sum(source.byte_count * len(clusters) for source, clusters in routes)
    return briefs, prompt_bytes


def _payload(
    *,
    consumer: str,
    expected_head: str,
    observed_head: str,
    decision: str,
    reasons: Sequence[str],
    routes: Sequence[tuple[LiveSource, tuple[str, ...]]],
) -> dict[str, Any]:
    briefs = _briefs(routes)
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
        "briefs": briefs,
        "consumer": consumer,
        "decision": decision,
        "expected_head": expected_head,
        "observed_head": observed_head,
        "protected_reopen": {
            "bytes": sum(source.byte_count for source, _ in routes),
            "paths": [source.path for source, _ in routes],
        },
        "reasons": sorted(set(reasons)),
        "route_bytes": route_bytes,
        "routes": serialized_routes,
        "schema": SCHEMA,
    }


def _refused(
    reasons: Sequence[str],
    *,
    consumer: str = "refused",
    expected_head: str = "",
    observed_head: str = "",
) -> dict[str, Any]:
    """Return a non-actionable response that launches no worker.

    No trusted source path appears in a refusal: the expected inventory is
    exactly what could not be established, so echoing part of it would present
    caller-supplied strings as planner-verified ones.
    """

    return {
        "briefs": [],
        "consumer": consumer,
        "decision": "refused",
        "expected_head": expected_head,
        "observed_head": observed_head,
        "protected_reopen": {"bytes": 0, "paths": []},
        "reasons": sorted(set(reasons)) or ["route plan refused"],
        "route_bytes": dict.fromkeys(CLUSTERS, 0),
        "routes": [],
        "schema": SCHEMA,
    }


def build_route_plan(root: Path, incoming: object) -> dict[str, Any]:
    """Return the one mechanical route plan, or refuse.

    A response with ``decision == 'refused'`` contains no trusted source path,
    because whatever the caller declared is exactly what could not be
    established. There is no second decision: a plan whose inventory checks out
    is ``routed``, and one whose inventory does not is refused rather than
    widened to every cluster.
    """

    try:
        data = _object(incoming, "input")
        expected_paths, input_errors = _expected_paths(data.get("expected_paths"))
        target_root = _root(root)
        live_sources, source_errors = _live_sources(target_root, expected_paths)
    except RoutePlanRefused as error:
        return _refused([str(error)])
    if source_errors or len(live_sources) != len(expected_paths):
        return _refused(
            [*source_errors, "expected source inventory could not be read completely"]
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
    if not _closed_consumer(consumer):
        structural_errors.append("consumer is not one of extended/redo/latest")
    if RETIRED_ROUTE_KEY in data:
        # Named, not aliased: a caller still asking for an arm wrote its plan
        # against a world with two of them, and quietly running the survivor
        # would hide that from the only reader who can fix it.
        structural_errors.append(
            f"route is retired; {data[RETIRED_ROUTE_KEY]!r} names no route and "
            "the plan derived from each source's own classification is the only one"
        )
    allowed_fields = {
        "schema",
        "expected_head",
        "expected_paths",
        "consumer",
        "sources",
    }
    if set(data) - allowed_fields - {RETIRED_ROUTE_KEY}:
        structural_errors.append("input has unknown fields")
    if data.get("schema") != SCHEMA:
        structural_errors.append("input schema is not review-route-plan-v3")
    if expected_head and observed_head and observed_head != expected_head:
        structural_errors.append("expected_head does not match the target Git HEAD")

    sources, source_record_errors = _candidate_sources(
        data.get("sources"), expected_paths
    )
    structural_errors.extend(source_record_errors)
    for source in live_sources:
        declared = sources.get(source.path)
        if declared is not None and declared.sha256 != source.sha256:
            structural_errors.append("source digest does not match its current bytes")
    if consumer == "latest" and len(expected_paths) < 2:
        structural_errors.append("latest plans require at least two changed sources")

    if structural_errors:
        return _refused(
            structural_errors,
            consumer=consumer,
            expected_head=expected_head,
            observed_head=observed_head,
        )

    routes = [
        (source, _candidate_clusters(consumer, sources[source.path]))
        for source in live_sources
    ]
    try:
        return _payload(
            consumer=consumer,
            expected_head=expected_head,
            observed_head=observed_head,
            decision="routed",
            reasons=(),
            routes=routes,
        )
    except RoutePlanRefused as error:
        return _refused(
            [str(error)],
            consumer=consumer,
            expected_head=expected_head,
            observed_head=observed_head,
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
        payload = _refused([f"stdin is not valid JSON: {error}"])
    else:
        payload = build_route_plan(arguments.root, incoming)
    _emit(payload)
    return 2 if payload["decision"] == "refused" else 0


if __name__ == "__main__":
    raise SystemExit(main())
