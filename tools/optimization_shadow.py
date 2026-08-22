#!/usr/bin/env python3
"""Seal one closed V3 optimization-shadow observation without running it.

This is deliberately a data boundary, not a runner.  It accepts one JSON
envelope on stdin, validates its prospective declaration and the two observed
arms, and emits canonical JSON on stdout.  It has no subprocess import, takes
no command argument, and holds neither an observation registry nor a cache.
Every observed result is written once as new, atomic, mode-0600 JSON in a fresh
mode-0700 directory *outside* the repository for a fresh verifier to read.

The fixed schema is ``optimization-shadow-v3``. Its top-level keys are
``schema``, ``scenario``, ``declaration``, and ``observation``. A declaration
is sealed before either arm with its SHA-256, but deliberately contains no
execution ``head`` or tree: the B0 report's own commit cannot prospectively
name itself. After that report commits, the observation records the objective
execution head and both seeded trees; a fresh verifier proves that provenance
from the report commit and declared seed. The stateless tool still rejects a
missing or post-hoc substituted declaration binding. Cross-report duplicate
detection belongs to the fresh verifier's immutable report; this module can
only reject a duplicate arm or a run number other than one without inventing
persistent state.

Usage:

    python3 tools/optimization_shadow.py validate \\
      --declaration-sha256 <committed-B0-declaration-sha256> \\
      --result-target /private/result.json \\
      < observation.json

The command requires the declaration digest from the already committed B0
report.  It writes the same canonical envelope to ``result-target`` only when
that digest and the mandatory external handoff agree.  Run it from the resolved
Git worktree root: the tool derives that root itself, rejects every target
inside it or inside any nested checkout, and never overwrites an existing path.
"""

from __future__ import annotations

import argparse
import base64
from collections.abc import Callable, Mapping, Sequence
import contextlib
from enum import StrEnum
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tempfile
from types import MappingProxyType, ModuleType
from typing import Protocol, TextIO, cast


def _load_project_module(relative_path: str, module_name: str) -> ModuleType:
    """Load one adjacent code-owned module without relying on ``sys.path``.

    The shadow helper is intentionally runnable as ``python3 tools/...``.  In
    that form Python adds ``tools/`` rather than the worktree root to its import
    path, so an ordinary package import would make an extractor depend on the
    invocation spelling.  Every raw-evidence parser below therefore reaches the
    same checked-in producer module by its resolved source file.
    """

    source = Path(__file__).resolve().parents[1] / relative_path
    spec = importlib.util.spec_from_file_location(module_name, source)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load code-owned shadow extractor {relative_path}")
    module: ModuleType = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _load_guard_splitter() -> Callable[[str], tuple[str, int]]:
    """Load the one code-owned memo observer splitter from the project root."""

    module = _load_project_module(
        "references/finding_guard.py", "_optimization_shadow_finding_guard"
    )
    splitter = getattr(module, "split_optimization_observer_output", None)
    if not callable(splitter):
        raise RuntimeError("canonical optimization observer splitter is unavailable")
    return cast(Callable[[str], tuple[str, int]], splitter)


class _ExecutedGateTranscript(Protocol):
    """The narrow dispatcher transcript surface used by the role extractor."""

    gate_ids: tuple[object, ...]
    argv_sha256: tuple[str, ...]
    launched: int
    exit_codes: tuple[int, ...]


def _load_dispatch_splitter() -> Callable[[str], tuple[str, _ExecutedGateTranscript]]:
    """Load the strict observer splitter emitted by actual gate dispatch."""

    module = _load_project_module(
        "tools/lifecycle_gate_dispatch.py", "_optimization_shadow_gate_dispatch"
    )
    splitter = getattr(module, "split_executed_gate_observer_output", None)
    if not callable(splitter):
        raise RuntimeError("canonical executed-gate observer splitter is unavailable")
    return cast(Callable[[str], tuple[str, _ExecutedGateTranscript]], splitter)


def _load_node_shadow_extractor() -> Callable[..., Mapping[str, object]]:
    """Load the fixed Node producer's raw-receipt parser without running Node."""

    module = _load_project_module(
        "tools/node_gate_evidence.py", "_optimization_shadow_node_gate_evidence"
    )
    extractor = getattr(module, "extract_shadow_evidence", None)
    if not callable(extractor):
        raise RuntimeError("canonical Node shadow extractor is unavailable")
    return cast(Callable[..., Mapping[str, object]], extractor)


split_optimization_observer_output = _load_guard_splitter()
split_executed_gate_observer_output = _load_dispatch_splitter()
extract_node_shadow_evidence = _load_node_shadow_extractor()


SCHEMA = "optimization-shadow-v3"
MAX_OUTPUT_BYTES = 4 * 1024 * 1024


class ShadowScenario(StrEnum):
    """The only mechanisms whose observation this envelope can describe."""

    MEMOIZED_READER = "memoized-reader-v3"
    EXECUTED_ROLE_GATE = "executed-role-gate-v3"
    COMPACT_TRANSPORT = "compact-transport-v3"
    GROUPED_PROBES = "grouped-probes-v3"
    EXTENDED_REVIEW_ROUTE = "extended-review-route-v3"
    REDO_REVIEW_ROUTE = "redo-review-route-v3"
    LATEST_REVIEW_ROUTE = "latest-review-route-v3"
    DETERMINISTIC_NODE_REUSE = "deterministic-node-reuse-v3"


SCENARIO_IDS = tuple(scenario.value for scenario in ShadowScenario)
SCENARIO_ROUTES = MappingProxyType(
    {
        ShadowScenario.MEMOIZED_READER: (
            "full-no-cache-v2",
            "candidate-memoized-v3",
        ),
        ShadowScenario.EXECUTED_ROLE_GATE: (
            "full-staged-v2",
            "candidate-role-aware-v3",
        ),
        ShadowScenario.COMPACT_TRANSPORT: (
            "full-prefix",
            "candidate-compact-transport-v3",
        ),
        ShadowScenario.GROUPED_PROBES: (
            "full-singleton",
            "candidate-grouped-v3",
        ),
        ShadowScenario.EXTENDED_REVIEW_ROUTE: (
            "full-extended-review-v2",
            "candidate-extended-review-route-v3",
        ),
        ShadowScenario.REDO_REVIEW_ROUTE: (
            "full-redo-review-v2",
            "candidate-redo-review-route-v3",
        ),
        ShadowScenario.LATEST_REVIEW_ROUTE: (
            "full-latest-review-v2",
            "candidate-latest-review-route-v3",
        ),
        ShadowScenario.DETERMINISTIC_NODE_REUSE: (
            "full-node-execution-v2",
            "candidate-node-reuse-v3",
        ),
    }
)
# The primary economics signal is not one of the four cost budgets. Each
# scenario has one closed measurement and code-owned extractor name, so a
# report cannot relabel a generic counter as (for example) parser calls after a
# shadow has run. The protected verifier independently recomputes the named
# evidence; this transport boundary only freezes and carries it.
PRIMARY_METRIC_SPECS = MappingProxyType(
    {
        ShadowScenario.MEMOIZED_READER: (
            "parser_calls",
            "finding-guard-parser-observer-v3",
        ),
        ShadowScenario.EXECUTED_ROLE_GATE: (
            "executed_gate_actions",
            "lifecycle-gate-dispatch-observer-v3",
        ),
        ShadowScenario.COMPACT_TRANSPORT: (
            "transport_bytes",
            "context-packet-transport-bytes-v3",
        ),
        ShadowScenario.GROUPED_PROBES: (
            "command_actions",
            "probe-runner-command-actions-v3",
        ),
        ShadowScenario.EXTENDED_REVIEW_ROUTE: (
            "review_route_bytes",
            "extended-review-route-bytes-v3",
        ),
        ShadowScenario.REDO_REVIEW_ROUTE: (
            "review_route_bytes",
            "redo-review-route-bytes-v3",
        ),
        ShadowScenario.LATEST_REVIEW_ROUTE: (
            "review_route_bytes",
            "latest-review-route-bytes-v3",
        ),
        ShadowScenario.DETERMINISTIC_NODE_REUSE: (
            "node_actions",
            "deterministic-node-actions-v3",
        ),
    }
)
COST_DIMENSIONS = ("tokens", "money", "wall_clock_ns", "coordination")
SEED_SCHEMA = "optimization-shadow-seed-v3"
SEED_ACTIONS = frozenset({"replace"})
TRANSPORT_SCHEMA_VERSION = 1
TRANSPORT_SOURCE_KIND = "target-markdown"
TRANSPORT_PROTOCOL_PATH = "references/worker-execution-protocol.md"
TRANSPORT_RECOVERY_CONTRACT = (
    "a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge "
    "--ff-only <base> and PROCEEDS; only a divergent or dirty tree stops."
)
REVIEW_ROUTE_SCHEMA = "review-route-plan-v3"
REVIEW_CLUSTERS = ("C1", "C2", "C3", "C4", "C5")
REVIEW_DELIVERY_INPUT_KEYS = (
    "full_prefix_bytes_per_brief",
    "control_routes",
)
REVIEW_FULL_RECEIPT_KEYS = (
    "control",
    "control_brief_count",
    "control_prefix",
    "control_prompt",
    "full_prefix_bytes_per_brief",
)
REVIEW_CANDIDATE_RECEIPT_KEYS = (
    "candidate",
    "candidate_brief_count",
    "candidate_prefix",
    "candidate_prompt",
    "full_prefix_bytes_per_brief",
    "planner_stdout",
)
REVIEW_CONSUMERS = MappingProxyType(
    {
        ShadowScenario.EXTENDED_REVIEW_ROUTE: "extended",
        ShadowScenario.REDO_REVIEW_ROUTE: "redo",
        ShadowScenario.LATEST_REVIEW_ROUTE: "latest",
    }
)
GROUPING_SELECTION_SCHEMA_VERSION = 1
COUNTER_KEYS = (
    "installs",
    "builds",
    "suites",
    "baselines",
    "mutations",
    "retries",
    "readers",
    "aborted_actions",
    "processes",
    "commands",
    "actions",
    "reads",
    "prompt_context_bytes",
    "cleanup_actions",
)
GATE_IDS = frozenset(
    {
        "lossless",
        "markdown-finding-reader",
        "markdown-falsifiability-reader",
        "markdown-goal-reader",
        "markdown-lightweight-reader",
        "markdown-report-reader",
        "markdown-review-cycle-reader",
        "markdown-runtime-reader",
        "python-integration",
        "shell-integration",
        "node-integration",
    }
)

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_GIT_OBJECT = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")
_SAFE_IDENTIFIER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,127}$")


class ShadowRefused(ValueError):
    """The envelope is incomplete or cannot be safely bound to one shadow."""


def canonical_json_bytes(value: object) -> bytes:
    """Return the one JSON serialization used by every digest and handoff."""

    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as error:
        raise ShadowRefused(f"value is not canonical JSON: {error}") from error


def sha256_json(value: object) -> str:
    """Hash canonical JSON without giving any value execution semantics."""

    return hashlib.sha256(canonical_json_bytes(value)).hexdigest()


def route_sha256(control: str, candidate: str) -> str:
    """Return the binding digest for the two code-owned route labels."""

    return sha256_json({"candidate": candidate, "control": control})


def gate_ids_sha256(gate_ids: Sequence[str]) -> str:
    """Return the binding digest for an ordered closed GateId tuple."""

    return sha256_json(list(gate_ids))


def declaration_sha256(scenario: str, declaration: Mapping[str, object]) -> str:
    """Hash a declaration without its self-referential digest field."""

    data = _mapping_copy(declaration, "declaration")
    data.pop("declaration_sha256", None)
    return sha256_json({"declaration": data, "scenario": scenario})


def result_sha256(result: Mapping[str, object]) -> str:
    """Hash one arm result without its self-referential digest field."""

    data = _mapping_copy(result, "result")
    data.pop("result_sha256", None)
    return sha256_json(data)


def normalize_output(raw: bytes) -> bytes:
    """Normalize only line endings; meaningful output bytes otherwise remain raw."""

    return raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def _mapping_copy(value: object, label: str) -> dict[str, object]:
    if not isinstance(value, Mapping):
        raise ShadowRefused(f"{label} must be a JSON object")
    copied: dict[str, object] = {}
    for key, item in value.items():
        if type(key) is not str:
            raise ShadowRefused(f"{label} has a non-string key")
        copied[key] = item
    return copied


def _object(value: object, label: str, required: Sequence[str]) -> dict[str, object]:
    data = _mapping_copy(value, label)
    expected = set(required)
    present = set(data)
    missing = sorted(expected - present)
    unknown = sorted(present - expected)
    if missing:
        raise ShadowRefused(f"{label} missing field(s): {', '.join(missing)}")
    if unknown:
        raise ShadowRefused(f"{label} has unknown field(s): {', '.join(unknown)}")
    return data


def _string(value: object, label: str) -> str:
    if type(value) is not str or not value:
        raise ShadowRefused(f"{label} must be a non-empty string")
    return value


def _identifier(value: object, label: str) -> str:
    candidate = _string(value, label)
    if not _SAFE_IDENTIFIER.fullmatch(candidate):
        raise ShadowRefused(f"{label} is not a safe identifier")
    return candidate


def _sha(value: object, label: str, *, git_object: bool = False) -> str:
    candidate = _string(value, label)
    pattern = _GIT_OBJECT if git_object else _SHA256
    if not pattern.fullmatch(candidate):
        kind = "Git object digest" if git_object else "SHA-256"
        raise ShadowRefused(f"{label} must be a lowercase {kind}")
    return candidate


def _integer(value: object, label: str) -> int:
    if type(value) is not int or value < 0:
        raise ShadowRefused(f"{label} must be a non-negative integer")
    return value


def _strict_boolean(value: object, label: str) -> bool:
    if type(value) is not bool:
        raise ShadowRefused(f"{label} must be a boolean")
    return value


def _base64_bytes(value: object, label: str) -> bytes:
    if type(value) is not str:
        raise ShadowRefused(f"{label} must be base64 text")
    encoded = value
    try:
        decoded = base64.b64decode(encoded, validate=True)
    except (ValueError, TypeError) as error:
        raise ShadowRefused(f"{label} is not strict base64") from error
    if base64.b64encode(decoded).decode("ascii") != encoded:
        raise ShadowRefused(f"{label} is not canonical base64")
    if len(decoded) > MAX_OUTPUT_BYTES:
        raise ShadowRefused(f"{label} exceeds {MAX_OUTPUT_BYTES} bytes")
    return decoded


def _validate_frozen_bytes(
    encoded_value: object, digest_value: object, label: str
) -> tuple[str, str, bytes]:
    """Bind one non-empty prospective byte value to its SHA-256 digest."""

    encoded = _string(encoded_value, f"{label}_b64")
    raw = _base64_bytes(encoded, f"{label}_b64")
    if not raw:
        raise ShadowRefused(f"{label}_b64 must not be empty")
    digest = _sha(digest_value, f"{label}_sha256")
    if digest != hashlib.sha256(raw).hexdigest():
        raise ShadowRefused(f"{label}_sha256 does not bind {label}_b64")
    return encoded, digest, raw


def _canonical_json_object(raw: bytes, label: str) -> dict[str, object]:
    """Decode exactly one canonical JSON object carried as inert evidence."""

    try:
        text = raw.decode("utf-8", errors="strict")
        parsed = load_json_strict(io.StringIO(text))
    except (ShadowRefused, UnicodeError) as error:
        raise ShadowRefused(f"{label} is not canonical JSON") from error
    if not isinstance(parsed, Mapping):
        raise ShadowRefused(f"{label} must encode a JSON object")
    canonical = _mapping_copy(parsed, label)
    if canonical_json_bytes(canonical) != raw:
        raise ShadowRefused(f"{label} does not encode canonical JSON")
    return canonical


def _safe_repository_path(value: object, label: str) -> str:
    """Accept one canonical, non-Git, repository-relative seed path."""

    raw = _string(value, label)
    if (
        "\\" in raw
        or ":" in raw
        or any(ord(character) < 32 or ord(character) == 127 for character in raw)
    ):
        raise ShadowRefused(f"{label} is not a safe repository-relative path")
    candidate = PurePosixPath(raw)
    if (
        candidate.is_absolute()
        or not candidate.parts
        or any(part in {"", ".", "..", ".git"} for part in candidate.parts)
    ):
        raise ShadowRefused(f"{label} is not a safe repository-relative path")
    canonical = candidate.as_posix()
    if canonical != raw:
        raise ShadowRefused(f"{label} is not a canonical repository-relative path")
    return canonical


def _validate_seed_manifest(raw: bytes) -> dict[str, object]:
    """Parse the deterministic, replayable staged-index seed grammar.

    A bare byte blob cannot tell a fresh verifier which HEAD blob it is meant
    to replace.  This manifest is intentionally small and inert: each ordered
    entry names a safe existing path, the SHA-256 of the exact HEAD bytes it
    expects, and the exact replacement bytes.  The protected verifier reads
    those HEAD blobs, calls :func:`apply_seed_manifest`, stages the returned
    bytes, and recomputes the index tree.  This helper never writes a file or
    consults a repository, so it cannot launder a post-result tree.
    """

    manifest = _canonical_json_object(raw, "declaration.seed_b64")
    data = _object(manifest, "declaration.seed_manifest", ("schema", "entries"))
    if data["schema"] != SEED_SCHEMA:
        raise ShadowRefused(f"declaration.seed_manifest.schema must be {SEED_SCHEMA!r}")
    entries_value = data["entries"]
    if type(entries_value) is not list or not entries_value:
        raise ShadowRefused(
            "declaration.seed_manifest.entries must be a non-empty list"
        )
    entries: list[dict[str, object]] = []
    previous_path: str | None = None
    for index, raw_entry in enumerate(entries_value):
        entry = _object(
            raw_entry,
            f"declaration.seed_manifest.entries[{index}]",
            ("path", "action", "expected_base_sha256", "staged_b64", "staged_sha256"),
        )
        path = _safe_repository_path(
            entry["path"], f"declaration.seed_manifest.entries[{index}].path"
        )
        if previous_path is not None and path <= previous_path:
            raise ShadowRefused(
                "declaration.seed_manifest.entries must be strictly ordered by path"
            )
        previous_path = path
        action = _string(
            entry["action"], f"declaration.seed_manifest.entries[{index}].action"
        )
        if action not in SEED_ACTIONS:
            raise ShadowRefused(
                f"declaration.seed_manifest.entries[{index}].action is not closed"
            )
        expected_base = _sha(
            entry["expected_base_sha256"],
            f"declaration.seed_manifest.entries[{index}].expected_base_sha256",
        )
        staged_b64 = _string(
            entry["staged_b64"],
            f"declaration.seed_manifest.entries[{index}].staged_b64",
        )
        staged = _base64_bytes(
            staged_b64, f"declaration.seed_manifest.entries[{index}].staged_b64"
        )
        staged_sha = _sha(
            entry["staged_sha256"],
            f"declaration.seed_manifest.entries[{index}].staged_sha256",
        )
        if staged_sha != hashlib.sha256(staged).hexdigest():
            raise ShadowRefused(
                f"declaration.seed_manifest.entries[{index}].staged_sha256 does not bind staged_b64"
            )
        if expected_base == staged_sha:
            raise ShadowRefused(
                f"declaration.seed_manifest.entries[{index}] does not describe a staged change"
            )
        entries.append(
            {
                "path": path,
                "action": action,
                "expected_base_sha256": expected_base,
                "staged_b64": staged_b64,
                "staged_sha256": staged_sha,
            }
        )
    return {"schema": SEED_SCHEMA, "entries": entries}


def apply_seed_manifest(
    seed_raw: bytes, head_files: Mapping[str, bytes]
) -> dict[str, bytes]:
    """Apply a validated seed to supplied report-HEAD bytes without I/O.

    The fresh protected verifier owns the Git reader and index writer.  It
    passes the report-HEAD blobs here; a missing path or wrong expected base is
    a hard refusal, not a best-effort patch.  Returning a new mapping makes the
    replay rule unit-testable without inventing a repository state store.
    """

    manifest = _validate_seed_manifest(seed_raw)
    entries = manifest["entries"]
    if type(entries) is not list:
        raise ShadowRefused("seed manifest entries are malformed")
    applied: dict[str, bytes] = {}
    for index, entry_value in enumerate(entries):
        if not isinstance(entry_value, Mapping):
            raise ShadowRefused("seed manifest entry is malformed")
        path = entry_value.get("path")
        expected_base = entry_value.get("expected_base_sha256")
        staged_b64 = entry_value.get("staged_b64")
        if (
            type(path) is not str
            or type(expected_base) is not str
            or type(staged_b64) is not str
        ):
            raise ShadowRefused("seed manifest entry is malformed")
        base = head_files.get(path)
        if type(base) is not bytes:
            raise ShadowRefused(
                f"seed manifest entry {index} cannot read its expected report-HEAD path"
            )
        if hashlib.sha256(base).hexdigest() != expected_base:
            raise ShadowRefused(
                f"seed manifest entry {index} expected_base_sha256 does not bind supplied HEAD bytes"
            )
        applied[path] = _base64_bytes(
            staged_b64, f"seed manifest entry {index}.staged_b64"
        )
    return applied


def _validate_route(value: object, scenario: ShadowScenario) -> dict[str, object]:
    route = _object(value, "declaration.route", ("control", "candidate", "sha256"))
    control = _identifier(route["control"], "declaration.route.control")
    candidate = _identifier(route["candidate"], "declaration.route.candidate")
    expected_control, expected_candidate = SCENARIO_ROUTES[scenario]
    if (control, candidate) != (expected_control, expected_candidate):
        raise ShadowRefused(
            "declaration.route is not the closed pair for its V3 scenario"
        )
    digest = _sha(route["sha256"], "declaration.route.sha256")
    expected = route_sha256(control, candidate)
    if digest != expected:
        raise ShadowRefused("declaration.route.sha256 does not bind its route labels")
    return {"control": control, "candidate": candidate, "sha256": digest}


def _validate_arm_argv_sha256(value: object) -> dict[str, str]:
    """Require both frozen arm hashes before either arm can produce a result."""

    hashes = _object(value, "declaration.argv_sha256", ("control", "candidate"))
    return {
        "control": _sha(hashes["control"], "declaration.argv_sha256.control"),
        "candidate": _sha(hashes["candidate"], "declaration.argv_sha256.candidate"),
    }


def _validate_measurement(
    value: object,
    label: str,
    *,
    allow_unavailable: bool,
) -> int | str:
    if value == "unavailable":
        if not allow_unavailable:
            raise ShadowRefused(f"{label} cannot be unavailable")
        return "unavailable"
    return _integer(value, label)


def _validate_dimension_map(
    value: object,
    label: str,
    *,
    costs: Mapping[str, int | str] | None = None,
) -> dict[str, int | str]:
    data = _object(value, label, COST_DIMENSIONS)
    validated: dict[str, int | str] = {}
    for dimension in COST_DIMENSIONS:
        unavailable = dimension in {"tokens", "money"}
        measured = _validate_measurement(
            data[dimension], f"{label}.{dimension}", allow_unavailable=unavailable
        )
        if costs is not None:
            cost = costs[dimension]
            if (cost == "unavailable") != (measured == "unavailable"):
                raise ShadowRefused(
                    f"{label}.{dimension} must match the availability of costs.{dimension}"
                )
        validated[dimension] = measured
    return validated


def _validate_counters(value: object, label: str) -> dict[str, int]:
    data = _object(value, label, COUNTER_KEYS)
    counters = {key: _integer(data[key], f"{label}.{key}") for key in COUNTER_KEYS}
    if counters["retries"] != 0:
        raise ShadowRefused(f"{label}.retries must be zero for one shadow")
    return counters


def _validate_output_fact(value: object, label: str) -> dict[str, str]:
    fact = _object(
        value,
        label,
        ("raw_b64", "raw_sha256", "normalized_b64", "normalized_sha256"),
    )
    raw_b64 = fact["raw_b64"]
    normalized_b64 = fact["normalized_b64"]
    if type(raw_b64) is not str:
        raise ShadowRefused(f"{label}.raw_b64 must be base64 text")
    if type(normalized_b64) is not str:
        raise ShadowRefused(f"{label}.normalized_b64 must be base64 text")
    raw = _base64_bytes(raw_b64, f"{label}.raw_b64")
    normalized = _base64_bytes(normalized_b64, f"{label}.normalized_b64")
    raw_digest = _sha(fact["raw_sha256"], f"{label}.raw_sha256")
    normalized_digest = _sha(fact["normalized_sha256"], f"{label}.normalized_sha256")
    if raw_digest != hashlib.sha256(raw).hexdigest():
        raise ShadowRefused(f"{label}.raw_sha256 does not match raw_b64")
    if normalized != normalize_output(raw):
        raise ShadowRefused(f"{label}.normalized_b64 is not normalized raw_b64")
    if normalized_digest != hashlib.sha256(normalized).hexdigest():
        raise ShadowRefused(f"{label}.normalized_sha256 does not match normalized_b64")
    return {
        "raw_b64": raw_b64,
        "raw_sha256": raw_digest,
        "normalized_b64": normalized_b64,
        "normalized_sha256": normalized_digest,
    }


def _validate_semantic_parity(
    canonical_b64: object, digest_value: object, label: str
) -> dict[str, str]:
    """Bind a canonical, non-executable semantic comparison fact to one arm."""

    encoded = _string(canonical_b64, f"{label}.semantic_parity_b64")
    raw = _base64_bytes(encoded, f"{label}.semantic_parity_b64")
    try:
        text = raw.decode("utf-8", errors="strict")
        parsed = load_json_strict(io.StringIO(text))
    except (ShadowRefused, UnicodeError) as error:
        raise ShadowRefused(
            f"{label}.semantic_parity_b64 is not canonical JSON"
        ) from error
    if not isinstance(parsed, Mapping):
        raise ShadowRefused(f"{label}.semantic_parity_b64 must encode a JSON object")
    if canonical_json_bytes(parsed) != raw:
        raise ShadowRefused(
            f"{label}.semantic_parity_b64 does not encode canonical JSON"
        )
    digest = _sha(digest_value, f"{label}.semantic_parity_sha256")
    if digest != hashlib.sha256(raw).hexdigest():
        raise ShadowRefused(
            f"{label}.semantic_parity_sha256 does not bind semantic_parity_b64"
        )
    return {
        "semantic_parity_b64": encoded,
        "semantic_parity_sha256": digest,
    }


def _validate_primary_metric(
    value: object, scenario: ShadowScenario
) -> dict[str, object]:
    """Require the one metric/extractor pair owned by this V3 scenario."""

    metric = _object(
        value,
        "declaration.primary_metric",
        ("id", "evidence_extractor", "noise", "strictly_lower"),
    )
    expected_id, expected_extractor = PRIMARY_METRIC_SPECS[scenario]
    metric_id = _string(metric["id"], "declaration.primary_metric.id")
    extractor = _string(
        metric["evidence_extractor"],
        "declaration.primary_metric.evidence_extractor",
    )
    if (metric_id, extractor) != (expected_id, expected_extractor):
        raise ShadowRefused(
            "declaration.primary_metric is not the closed metric/extractor pair "
            "for its V3 scenario"
        )
    noise = _integer(metric["noise"], "declaration.primary_metric.noise")
    if (
        _strict_boolean(
            metric["strictly_lower"],
            "declaration.primary_metric.strictly_lower",
        )
        is not True
    ):
        raise ShadowRefused("declaration.primary_metric.strictly_lower must be true")
    return {
        "id": metric_id,
        "evidence_extractor": extractor,
        "noise": noise,
        "strictly_lower": True,
    }


def _validate_primary_evidence(
    value: object,
    label: str,
    primary_metric: Mapping[str, object],
    *,
    raw_sha256: str,
    extracted_value: int,
) -> dict[str, object]:
    """Bind the declared number to code-extracted, raw stdout evidence only.

    ``primary_evidence`` is deliberately a small receipt, not another JSON
    payload that can assert its own value.  The authoritative number comes from
    the scenario-specific extractor applied to ``result.stdout.raw_b64``; this
    receipt can only name that exact raw stream and repeat its extracted value.
    """

    evidence = _object(
        value,
        label,
        ("id", "evidence_extractor", "value", "raw_sha256"),
    )
    metric_id = _string(evidence["id"], f"{label}.id")
    extractor = _string(evidence["evidence_extractor"], f"{label}.evidence_extractor")
    expected_id = primary_metric.get("id")
    expected_extractor = primary_metric.get("evidence_extractor")
    if (metric_id, extractor) != (expected_id, expected_extractor):
        raise ShadowRefused(
            f"{label} does not match the declaration's closed primary metric"
        )
    measured = _integer(evidence["value"], f"{label}.value")
    observed_raw_sha = _sha(evidence["raw_sha256"], f"{label}.raw_sha256")
    if observed_raw_sha != raw_sha256:
        raise ShadowRefused(
            f"{label}.raw_sha256 does not bind result.stdout.raw_sha256"
        )
    if measured != extracted_value:
        raise ShadowRefused(
            f"{label}.value does not match the code-extracted raw evidence"
        )
    return {
        "id": metric_id,
        "evidence_extractor": extractor,
        "value": measured,
        "raw_sha256": observed_raw_sha,
    }


def _validate_result(value: object, label: str) -> dict[str, object]:
    result = _object(value, label, ("exit_code", "stdout", "stderr", "result_sha256"))
    exit_code = result["exit_code"]
    if type(exit_code) is not int or not -255 <= exit_code <= 255:
        raise ShadowRefused(
            f"{label}.exit_code must be an integer from -255 through 255"
        )
    stdout = _validate_output_fact(result["stdout"], f"{label}.stdout")
    stderr = _validate_output_fact(result["stderr"], f"{label}.stderr")
    digest = _sha(result["result_sha256"], f"{label}.result_sha256")
    canonical = {"exit_code": exit_code, "stderr": stderr, "stdout": stdout}
    if digest != result_sha256(canonical):
        raise ShadowRefused(f"{label}.result_sha256 does not bind the result")
    return {**canonical, "result_sha256": digest}


def _validate_memo_semantic_stdout(
    encoded_value: object,
    digest_value: object,
    ordinary: str,
    label: str,
) -> dict[str, str]:
    """Bind memo parity after removing exactly one real parser-count record.

    The raw observer record remains in the arm's stdout provenance. The shared
    guard splitter rejects a missing, duplicate, lookalike, or malformed record
    before we compare the remaining normalized stdout bytes.
    """

    expected = normalize_output(ordinary.encode("utf-8"))
    encoded = _string(encoded_value, f"{label}.semantic_stdout_b64")
    actual = _base64_bytes(encoded, f"{label}.semantic_stdout_b64")
    digest = _sha(digest_value, f"{label}.semantic_stdout_sha256")
    if actual != expected:
        raise ShadowRefused(
            f"{label}.semantic_stdout_b64 is not normalized observer-stripped stdout"
        )
    if digest != hashlib.sha256(actual).hexdigest():
        raise ShadowRefused(
            f"{label}.semantic_stdout_sha256 does not bind semantic_stdout_b64"
        )
    return {"semantic_stdout_b64": encoded, "semantic_stdout_sha256": digest}


def _validate_gate_facts(
    value: object, label: str, scenario: ShadowScenario
) -> dict[str, object]:
    facts = _object(value, label, ("ids", "ids_sha256", "launched"))
    ids_value = facts["ids"]
    if type(ids_value) is not list:
        raise ShadowRefused(f"{label}.ids must be a JSON list")
    ids: list[str] = []
    for index, item in enumerate(ids_value):
        gate_id = _string(item, f"{label}.ids[{index}]")
        if gate_id not in GATE_IDS:
            raise ShadowRefused(f"{label}.ids[{index}] is not a closed GateId")
        if gate_id in ids:
            raise ShadowRefused(f"{label}.ids has a duplicate GateId {gate_id!r}")
        ids.append(gate_id)
    if scenario is ShadowScenario.EXECUTED_ROLE_GATE:
        if not ids or ids[0] != "lossless":
            raise ShadowRefused(f"{label}.ids must start with mandatory lossless")
    elif ids:
        raise ShadowRefused(
            f"{label}.ids are only valid for the executed role-gate scenario"
        )
    digest = _sha(facts["ids_sha256"], f"{label}.ids_sha256")
    if digest != gate_ids_sha256(ids):
        raise ShadowRefused(f"{label}.ids_sha256 does not bind the ordered GateIds")
    launched = _integer(facts["launched"], f"{label}.launched")
    if launched != len(ids):
        raise ShadowRefused(f"{label}.launched must equal the fixed GateId count")
    return {"ids": ids, "ids_sha256": digest, "launched": launched}


def _result_stdout_raw(result: Mapping[str, object], label: str) -> tuple[bytes, str]:
    """Return the already-digested raw stdout bytes from one validated arm."""

    stdout = result.get("stdout")
    if not isinstance(stdout, Mapping):
        raise ShadowRefused(f"{label}.result.stdout binding is malformed")
    raw_b64 = _string(stdout.get("raw_b64"), f"{label}.result.stdout.raw_b64")
    raw_sha = _sha(stdout.get("raw_sha256"), f"{label}.result.stdout.raw_sha256")
    raw = _base64_bytes(raw_b64, f"{label}.result.stdout.raw_b64")
    if hashlib.sha256(raw).hexdigest() != raw_sha:
        raise ShadowRefused(f"{label}.result.stdout raw binding is malformed")
    return raw, raw_sha


def _canonical_stdout_json(raw: bytes, label: str) -> dict[str, object]:
    """Parse exactly one canonical JSON object printed by a closed producer."""

    normalized = normalize_output(raw)
    if not normalized.endswith(b"\n") or normalized.count(b"\n") != 1:
        raise ShadowRefused(f"{label}.result.stdout is not one canonical JSON line")
    body = normalized[:-1]
    payload = _canonical_json_object(body, f"{label}.result.stdout")
    if canonical_json_bytes(payload) != body:
        raise ShadowRefused(f"{label}.result.stdout is not canonical producer JSON")
    return payload


def _mapping_string_list(value: object, label: str) -> list[str]:
    if type(value) is not list:
        raise ShadowRefused(f"{label} must be a JSON list")
    return [_string(item, f"{label}[{index}]") for index, item in enumerate(value)]


def _extract_memo_parser_calls(
    result: Mapping[str, object], label: str
) -> tuple[int, str]:
    raw, _ = _result_stdout_raw(result, label)
    try:
        ordinary, parser_calls = split_optimization_observer_output(
            raw.decode("utf-8", errors="strict")
        )
    except (UnicodeError, ValueError, RuntimeError) as error:
        raise ShadowRefused(
            f"{label}.result.stdout has a malformed memo observer record"
        ) from error
    return parser_calls, ordinary


def _extract_role_gate_actions(
    result: Mapping[str, object], gates: Mapping[str, object], label: str
) -> int:
    """Read actual dispatcher output instead of trusting a caller count."""

    raw, _ = _result_stdout_raw(result, label)
    try:
        _ordinary, transcript = split_executed_gate_observer_output(
            raw.decode("utf-8", errors="strict")
        )
    except (UnicodeError, ValueError, RuntimeError) as error:
        raise ShadowRefused(
            f"{label}.result.stdout has a malformed executed-gate observer record"
        ) from error
    declared_ids = gates.get("ids")
    declared_launched = gates.get("launched")
    if type(declared_ids) is not list or type(declared_launched) is not int:
        raise ShadowRefused(f"{label}.gate_facts binding is malformed")
    observed_ids = [str(gate) for gate in transcript.gate_ids]
    if observed_ids != declared_ids or transcript.launched != declared_launched:
        raise ShadowRefused(
            f"{label}.result.stdout observer does not match executed gate facts"
        )
    exit_code = result.get("exit_code")
    if type(exit_code) is not int or not transcript.exit_codes:
        raise ShadowRefused(f"{label}.result exit binding is malformed")
    if transcript.exit_codes[-1] != exit_code:
        raise ShadowRefused(
            f"{label}.result.stdout observer does not match the dispatcher exit"
        )
    return transcript.launched


def _extract_transport_bytes(
    result: Mapping[str, object], route: str, head: str, label: str
) -> int:
    """Derive transport bytes from the canonical context-packet manifest."""

    raw, _ = _result_stdout_raw(result, label)
    payload = _canonical_stdout_json(raw, label)
    common = {
        "schema_version",
        "requested_route",
        "route",
        "decision",
        "source_kind",
        "commit",
        "requests",
        "protocol",
        "recovery_contract",
        "full_read_paths",
        "protected_reopen_paths",
        "transport_bytes",
        "reasons",
    }
    candidate = route == SCENARIO_ROUTES[ShadowScenario.COMPACT_TRANSPORT][1]
    expected_keys = common | ({"packet", "packet_sha256"} if candidate else set())
    if set(payload) != expected_keys:
        raise ShadowRefused(f"{label}.result.stdout is not a transport manifest")
    if (
        payload["schema_version"] != TRANSPORT_SCHEMA_VERSION
        or payload["route"] != route
        or payload["requested_route"] != route
        or payload["source_kind"] != TRANSPORT_SOURCE_KIND
        or payload["commit"] != head
        or payload["recovery_contract"] != TRANSPORT_RECOVERY_CONTRACT
    ):
        raise ShadowRefused(f"{label}.result.stdout transport bindings are malformed")
    if payload["decision"] != ("packet" if candidate else "full-prefix"):
        raise ShadowRefused(f"{label}.result.stdout transport decision is not closed")
    requests = _mapping_string_list(
        payload["requests"], f"{label}.result.stdout.requests"
    )
    if not requests or len(requests) != len(set(requests)):
        raise ShadowRefused(f"{label}.result.stdout transport requests are malformed")
    full_paths = _mapping_string_list(
        payload["full_read_paths"], f"{label}.result.stdout.full_read_paths"
    )
    if not full_paths or full_paths != sorted(set(full_paths)):
        raise ShadowRefused(f"{label}.result.stdout full-read paths are malformed")
    for index, path in enumerate(full_paths):
        _safe_repository_path(path, f"{label}.result.stdout.full_read_paths[{index}]")
    if payload["protected_reopen_paths"] != full_paths:
        raise ShadowRefused(
            f"{label}.result.stdout does not retain protected reopen paths"
        )
    protocol = _object(
        payload["protocol"],
        f"{label}.result.stdout.protocol",
        (
            "path",
            "sha256",
            "stable_prefix_sha256",
            "stable_prefix_bytes",
            "full_prefix_sha256",
            "full_prefix_bytes",
        ),
    )
    if protocol["path"] != TRANSPORT_PROTOCOL_PATH:
        raise ShadowRefused(f"{label}.result.stdout protocol path is not closed")
    for name in ("sha256", "stable_prefix_sha256", "full_prefix_sha256"):
        _sha(protocol[name], f"{label}.result.stdout.protocol.{name}")
    stable_prefix = _integer(
        protocol["stable_prefix_bytes"],
        f"{label}.result.stdout.protocol.stable_prefix_bytes",
    )
    full_prefix = _integer(
        protocol["full_prefix_bytes"],
        f"{label}.result.stdout.protocol.full_prefix_bytes",
    )
    transport = _object(
        payload["transport_bytes"],
        f"{label}.result.stdout.transport_bytes",
        (
            "full_prefix",
            "complete_originals",
            "control_total",
            "stable_prefix",
            "packet",
            "verification_input",
            "candidate_total",
        ),
    )
    full_prefix_bytes = _integer(
        transport["full_prefix"], f"{label}.result.stdout.transport_bytes.full_prefix"
    )
    originals = _integer(
        transport["complete_originals"],
        f"{label}.result.stdout.transport_bytes.complete_originals",
    )
    control_total = _integer(
        transport["control_total"],
        f"{label}.result.stdout.transport_bytes.control_total",
    )
    stable_prefix_bytes = _integer(
        transport["stable_prefix"],
        f"{label}.result.stdout.transport_bytes.stable_prefix",
    )
    packet_bytes = _integer(
        transport["packet"], f"{label}.result.stdout.transport_bytes.packet"
    )
    verification_bytes = _integer(
        transport["verification_input"],
        f"{label}.result.stdout.transport_bytes.verification_input",
    )
    if (
        full_prefix_bytes != full_prefix
        or stable_prefix_bytes != stable_prefix
        or control_total != full_prefix_bytes + originals
    ):
        raise ShadowRefused(
            f"{label}.result.stdout transport byte accounting is malformed"
        )
    if not candidate:
        if (
            packet_bytes != 0
            or verification_bytes != 0
            or transport["candidate_total"] is not None
        ):
            raise ShadowRefused(
                f"{label}.result.stdout full transport bytes are malformed"
            )
        return control_total
    packet = _mapping_copy(payload["packet"], f"{label}.result.stdout.packet")
    packet_sha = _sha(payload["packet_sha256"], f"{label}.result.stdout.packet_sha256")
    canonical_packet = canonical_json_bytes(packet)
    if packet_sha != hashlib.sha256(canonical_packet).hexdigest():
        raise ShadowRefused(f"{label}.result.stdout packet_sha256 does not bind packet")
    if (
        packet.get("schema_version") != TRANSPORT_SCHEMA_VERSION
        or packet.get("decision") != "packet"
        or packet.get("commit") != head
        or packet_bytes != len(canonical_packet)
        or verification_bytes != packet_bytes
    ):
        raise ShadowRefused(
            f"{label}.result.stdout compact packet accounting is malformed"
        )
    candidate_total = _integer(
        transport["candidate_total"],
        f"{label}.result.stdout.transport_bytes.candidate_total",
    )
    if candidate_total != stable_prefix_bytes + 2 * packet_bytes:
        raise ShadowRefused(
            f"{label}.result.stdout candidate transport byte accounting is malformed"
        )
    return candidate_total


def _extract_grouped_probe_actions(
    result: Mapping[str, object], route: str, label: str
) -> int:
    """Derive action count from one canonical ``probe_runner --json`` payload."""

    raw, _ = _result_stdout_raw(result, label)
    payload = _canonical_stdout_json(raw, label)
    expected_keys = {
        "schema_version",
        "mode",
        "errors",
        "plan_errors",
        "selection",
        "plan",
        "pre_run_action_plan",
        "economics",
        "counters",
        "groups",
        "results",
        "fail_stop",
        "duration",
        "success",
    }
    if set(payload) != expected_keys or payload["schema_version"] != 1:
        raise ShadowRefused(f"{label}.result.stdout is not a probe-runner JSON payload")
    candidate = route == SCENARIO_ROUTES[ShadowScenario.GROUPED_PROBES][1]
    expected_mode = "grouped" if candidate else "full-singleton"
    if payload["mode"] != expected_mode:
        raise ShadowRefused(f"{label}.result.stdout probe mode does not bind its route")
    selection = _object(
        payload["selection"],
        f"{label}.result.stdout.selection",
        (
            "schema_version",
            "requested_route",
            "selected_route",
            "reason",
            "input_sha256",
            "evidence_plan_sha256",
            "sha256",
        ),
    )
    if (
        selection["schema_version"] != GROUPING_SELECTION_SCHEMA_VERSION
        or selection["selected_route"] != route
        or selection["requested_route"] != (route if candidate else None)
    ):
        raise ShadowRefused(
            f"{label}.result.stdout probe selection does not bind route"
        )
    for name in ("input_sha256", "sha256"):
        _sha(selection[name], f"{label}.result.stdout.selection.{name}")
    evidence_plan_sha = selection["evidence_plan_sha256"]
    if evidence_plan_sha is not None:
        _sha(evidence_plan_sha, f"{label}.result.stdout.selection.evidence_plan_sha256")
    selection_without_sha = dict(selection)
    declared_selection_sha = selection_without_sha.pop("sha256")
    if declared_selection_sha != sha256_json(selection_without_sha):
        raise ShadowRefused(f"{label}.result.stdout selection hash is malformed")
    counters = _object(
        payload["counters"],
        f"{label}.result.stdout.counters",
        (
            "groups_planned",
            "groups_started",
            "groups_matched",
            "groups_skipped",
            "baselines_measured",
            "baselines_inherited",
            "baseline_actions",
            "mutation_actions",
            "command_actions",
            "restorations_verified",
        ),
    )
    for name in counters:
        _integer(counters[name], f"{label}.result.stdout.counters.{name}")
    actions = _integer(
        counters["command_actions"], f"{label}.result.stdout.counters.command_actions"
    )
    if actions != (
        _integer(
            counters["baseline_actions"],
            f"{label}.result.stdout.counters.baseline_actions",
        )
        + _integer(
            counters["mutation_actions"],
            f"{label}.result.stdout.counters.mutation_actions",
        )
    ):
        raise ShadowRefused(
            f"{label}.result.stdout probe action accounting is malformed"
        )
    economics = _mapping_copy(payload["economics"], f"{label}.result.stdout.economics")
    if economics.get("observed_command_actions") != actions:
        raise ShadowRefused(f"{label}.result.stdout economics does not bind actions")
    return actions


def _extract_review_route_bytes(
    result: Mapping[str, object],
    scenario: ShadowScenario,
    route: str,
    head: str,
    label: str,
) -> tuple[int, str, str]:
    """Extract one review arm's all-in delivery bytes from its raw planner receipt.

    Source fan-out (`route_bytes`) alone is intentionally insufficient.  The
    shared planner now emits canonical grouped briefs, the full delivery input
    and digest, and one route-specific all-in receipt.  A full arm owns only
    its control total; a routed candidate owns only its candidate total plus
    the fixed-point size of that candidate planner stdout.  The caller compares
    the returned input and source-inventory digests between arms, so a
    convenient candidate receipt can never double as the control observation
    or measure a different source snapshot.
    """

    raw, _ = _result_stdout_raw(result, label)
    payload = _canonical_stdout_json(raw, label)
    if raw != canonical_json_bytes(payload) + b"\n":
        raise ShadowRefused(
            f"{label}.result.stdout requires exact canonical review planner bytes"
        )
    expected_keys = {
        "briefs",
        "consumer",
        "decision",
        "delivery_bytes",
        "delivery_input",
        "delivery_input_sha256",
        "expected_head",
        "observed_head",
        "protected_reopen",
        "reasons",
        "requested_route",
        "route_bytes",
        "routes",
        "schema",
        "selected_route",
    }
    if set(payload) != expected_keys:
        raise ShadowRefused(
            f"{label}.result.stdout requires the generalized all-in review delivery receipt; "
            "legacy route_bytes-only output is blocked"
        )
    consumer = REVIEW_CONSUMERS.get(scenario)
    candidate = route == SCENARIO_ROUTES[scenario][1]
    if (
        consumer is None
        or payload["schema"] != REVIEW_ROUTE_SCHEMA
        or payload["consumer"] != consumer
        or payload["requested_route"] != route
        or payload["selected_route"] != route
        or payload["expected_head"] != head
        or payload["observed_head"] != head
        or payload["decision"] != ("routed" if candidate else "full")
    ):
        raise ShadowRefused(
            f"{label}.result.stdout review route bindings are malformed"
        )

    routes = payload["routes"]
    if type(routes) is not list or not routes:
        raise ShadowRefused(f"{label}.result.stdout review routes are malformed")
    route_paths: list[str] = []
    sources: dict[str, tuple[int, str, tuple[str, ...]]] = {}
    bytes_by_cluster = dict.fromkeys(REVIEW_CLUSTERS, 0)
    for index, raw_route in enumerate(routes):
        route_row = _object(
            raw_route,
            f"{label}.result.stdout.routes[{index}]",
            ("byte_count", "clusters", "path", "sha256"),
        )
        path = _safe_repository_path(
            route_row["path"], f"{label}.result.stdout.routes[{index}].path"
        )
        if route_paths and path <= route_paths[-1]:
            raise ShadowRefused(f"{label}.result.stdout review paths are not ordered")
        size = _integer(
            route_row["byte_count"], f"{label}.result.stdout.routes[{index}].byte_count"
        )
        digest = _sha(
            route_row["sha256"], f"{label}.result.stdout.routes[{index}].sha256"
        )
        clusters = _mapping_string_list(
            route_row["clusters"], f"{label}.result.stdout.routes[{index}].clusters"
        )
        expected_clusters = tuple(
            cluster for cluster in REVIEW_CLUSTERS if cluster in clusters
        )
        if (
            not clusters
            or len(clusters) != len(set(clusters))
            or any(cluster not in REVIEW_CLUSTERS for cluster in clusters)
            or tuple(clusters) != expected_clusters
        ):
            raise ShadowRefused(f"{label}.result.stdout review clusters are malformed")
        route_paths.append(path)
        sources[path] = (size, digest, tuple(clusters))
        for cluster in clusters:
            bytes_by_cluster[cluster] += size
    source_inventory_sha = sha256_json(
        [
            {
                "byte_count": sources[path][0],
                "path": path,
                "sha256": sources[path][1],
            }
            for path in route_paths
        ]
    )
    route_bytes = _object(
        payload["route_bytes"], f"{label}.result.stdout.route_bytes", REVIEW_CLUSTERS
    )
    for cluster in REVIEW_CLUSTERS:
        declared = _integer(
            route_bytes[cluster], f"{label}.result.stdout.route_bytes.{cluster}"
        )
        if declared != bytes_by_cluster[cluster]:
            raise ShadowRefused(
                f"{label}.result.stdout route byte accounting is malformed"
            )
    reopen = _object(
        payload["protected_reopen"],
        f"{label}.result.stdout.protected_reopen",
        ("bytes", "paths"),
    )
    reopen_paths = _mapping_string_list(
        reopen["paths"], f"{label}.result.stdout.protected_reopen.paths"
    )
    reopen_bytes = _integer(
        reopen["bytes"], f"{label}.result.stdout.protected_reopen.bytes"
    )
    if reopen_paths != route_paths or reopen_bytes != sum(
        source[0] for source in sources.values()
    ):
        raise ShadowRefused(
            f"{label}.result.stdout protected reopen accounting is malformed"
        )

    delivery_input = _object(
        payload["delivery_input"],
        f"{label}.result.stdout.delivery_input",
        REVIEW_DELIVERY_INPUT_KEYS,
    )
    delivery_input_sha = _sha(
        payload["delivery_input_sha256"],
        f"{label}.result.stdout.delivery_input_sha256",
    )
    if (
        delivery_input_sha
        != hashlib.sha256(canonical_json_bytes(delivery_input)).hexdigest()
    ):
        raise ShadowRefused(
            f"{label}.result.stdout.delivery_input_sha256 does not bind delivery_input"
        )
    prefix_per_brief = _integer(
        delivery_input["full_prefix_bytes_per_brief"],
        f"{label}.result.stdout.delivery_input.full_prefix_bytes_per_brief",
    )
    control_rows = delivery_input["control_routes"]
    if type(control_rows) is not list or not control_rows:
        raise ShadowRefused(
            f"{label}.result.stdout.delivery_input.control_routes are malformed"
        )
    control_paths: list[str] = []
    for index, raw_control in enumerate(control_rows):
        control = _object(
            raw_control,
            f"{label}.result.stdout.delivery_input.control_routes[{index}]",
            ("assignments", "path"),
        )
        path = _safe_repository_path(
            control["path"],
            f"{label}.result.stdout.delivery_input.control_routes[{index}].path",
        )
        assignments = _mapping_string_list(
            control["assignments"],
            f"{label}.result.stdout.delivery_input.control_routes[{index}].assignments",
        )
        if (control_paths and path <= control_paths[-1]) or tuple(
            assignments
        ) != REVIEW_CLUSTERS:
            raise ShadowRefused(
                f"{label}.result.stdout.delivery_input control routes are not canonical full coverage"
            )
        control_paths.append(path)
    if control_paths != route_paths:
        raise ShadowRefused(
            f"{label}.result.stdout.delivery_input control routes do not bind planner paths"
        )

    raw_briefs = payload["briefs"]
    if type(raw_briefs) is not list or not raw_briefs:
        raise ShadowRefused(f"{label}.result.stdout review briefs are malformed")
    brief_paths: dict[str, tuple[str, ...]] = {}
    previous_cluster = -1
    for index, raw_brief in enumerate(raw_briefs):
        brief = _object(
            raw_brief,
            f"{label}.result.stdout.briefs[{index}]",
            ("cluster", "sources"),
        )
        cluster = _string(
            brief["cluster"], f"{label}.result.stdout.briefs[{index}].cluster"
        )
        if cluster not in REVIEW_CLUSTERS:
            raise ShadowRefused(
                f"{label}.result.stdout review brief cluster is not closed"
            )
        cluster_index = REVIEW_CLUSTERS.index(cluster)
        if cluster_index <= previous_cluster:
            raise ShadowRefused(f"{label}.result.stdout review briefs are not ordered")
        previous_cluster = cluster_index
        raw_sources = brief["sources"]
        if type(raw_sources) is not list or not raw_sources:
            raise ShadowRefused(
                f"{label}.result.stdout review brief sources are malformed"
            )
        paths: list[str] = []
        for source_index, raw_source in enumerate(raw_sources):
            source = _object(
                raw_source,
                f"{label}.result.stdout.briefs[{index}].sources[{source_index}]",
                ("path", "sha256"),
            )
            path = _safe_repository_path(
                source["path"],
                f"{label}.result.stdout.briefs[{index}].sources[{source_index}].path",
            )
            digest = _sha(
                source["sha256"],
                f"{label}.result.stdout.briefs[{index}].sources[{source_index}].sha256",
            )
            bound_source = sources.get(path)
            if (
                bound_source is None
                or digest != bound_source[1]
                or path in paths
                or (paths and path <= paths[-1])
            ):
                raise ShadowRefused(
                    f"{label}.result.stdout review brief sources do not bind routes"
                )
            paths.append(path)
        brief_paths[cluster] = tuple(paths)
    expected_brief_count = 0
    prompt_bytes = 0
    for cluster in REVIEW_CLUSTERS:
        expected_paths = tuple(
            path for path in route_paths if cluster in sources[path][2]
        )
        if expected_paths:
            expected_brief_count += 1
            prompt_bytes += sum(sources[path][0] for path in expected_paths)
            if brief_paths.get(cluster) != expected_paths:
                raise ShadowRefused(
                    f"{label}.result.stdout review briefs do not bind route memberships"
                )
        elif cluster in brief_paths:
            raise ShadowRefused(
                f"{label}.result.stdout review briefs contain an empty cluster"
            )
    if len(brief_paths) != expected_brief_count:
        raise ShadowRefused(f"{label}.result.stdout review brief coverage is malformed")

    receipt = _object(
        payload["delivery_bytes"],
        f"{label}.result.stdout.delivery_bytes",
        REVIEW_CANDIDATE_RECEIPT_KEYS if candidate else REVIEW_FULL_RECEIPT_KEYS,
    )
    receipt_prefix = _integer(
        receipt["full_prefix_bytes_per_brief"],
        f"{label}.result.stdout.delivery_bytes.full_prefix_bytes_per_brief",
    )
    if receipt_prefix != prefix_per_brief:
        raise ShadowRefused(
            f"{label}.result.stdout delivery receipt does not bind per-brief prefix"
        )
    if candidate:
        brief_count = _integer(
            receipt["candidate_brief_count"],
            f"{label}.result.stdout.delivery_bytes.candidate_brief_count",
        )
        prefix = _integer(
            receipt["candidate_prefix"],
            f"{label}.result.stdout.delivery_bytes.candidate_prefix",
        )
        prompt = _integer(
            receipt["candidate_prompt"],
            f"{label}.result.stdout.delivery_bytes.candidate_prompt",
        )
        planner_stdout = _integer(
            receipt["planner_stdout"],
            f"{label}.result.stdout.delivery_bytes.planner_stdout",
        )
        total = _integer(
            receipt["candidate"], f"{label}.result.stdout.delivery_bytes.candidate"
        )
        if (
            brief_count != expected_brief_count
            or prefix != prefix_per_brief * brief_count
            or prompt != prompt_bytes
            or planner_stdout != len(raw)
            or total != prefix + prompt + planner_stdout
        ):
            raise ShadowRefused(
                f"{label}.result.stdout candidate all-in delivery accounting is malformed"
            )
        return total, delivery_input_sha, source_inventory_sha

    brief_count = _integer(
        receipt["control_brief_count"],
        f"{label}.result.stdout.delivery_bytes.control_brief_count",
    )
    prefix = _integer(
        receipt["control_prefix"],
        f"{label}.result.stdout.delivery_bytes.control_prefix",
    )
    prompt = _integer(
        receipt["control_prompt"],
        f"{label}.result.stdout.delivery_bytes.control_prompt",
    )
    total = _integer(
        receipt["control"], f"{label}.result.stdout.delivery_bytes.control"
    )
    if (
        brief_count != expected_brief_count
        or prefix != prefix_per_brief * brief_count
        or prompt != prompt_bytes
        or total != prefix + prompt
    ):
        raise ShadowRefused(
            f"{label}.result.stdout full all-in delivery accounting is malformed"
        )
    return total, delivery_input_sha, source_inventory_sha


def _extract_node_actions(
    result: Mapping[str, object],
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    seed_entries: object,
    label: str,
) -> tuple[int, tuple[str, str, str]]:
    """Read the one closed 4→2 Node receipt through its code-owned parser."""

    raw, _ = _result_stdout_raw(result, label)
    payload = _canonical_stdout_json(raw, label)
    try:
        extracted = extract_node_shadow_evidence(
            payload,
            route=route,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            seed_sha256=seed_sha256,
            seed_entries=seed_entries,
        )
    except Exception as error:
        raise ShadowRefused(
            f"{label}.result.stdout Node evidence is malformed: {error}"
        ) from error
    data = _object(
        extracted,
        f"{label}.result.stdout Node extraction",
        ("node_actions", "binding_sha256", "output_sha256", "argv_sha256"),
    )
    actions = _integer(data["node_actions"], f"{label}.result.stdout.node_actions")
    binding = _sha(data["binding_sha256"], f"{label}.result.stdout.binding_sha256")
    output = _sha(data["output_sha256"], f"{label}.result.stdout.output_sha256")
    argv = _sha(data["argv_sha256"], f"{label}.result.stdout.argv_sha256")
    return actions, (binding, output, argv)


def _extract_primary_value(
    scenario: ShadowScenario,
    result: Mapping[str, object],
    gates: Mapping[str, object],
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    seed_entries: object | None,
    label: str,
) -> tuple[int, str | None, tuple[str, str] | None, tuple[str, str, str] | None]:
    """Dispatch only to the closed producer parser for the selected scenario."""

    if scenario is ShadowScenario.MEMOIZED_READER:
        value, ordinary = _extract_memo_parser_calls(result, label)
        return value, ordinary, None, None
    if scenario is ShadowScenario.EXECUTED_ROLE_GATE:
        return _extract_role_gate_actions(result, gates, label), None, None, None
    if scenario is ShadowScenario.COMPACT_TRANSPORT:
        return _extract_transport_bytes(result, route, head, label), None, None, None
    if scenario is ShadowScenario.GROUPED_PROBES:
        return _extract_grouped_probe_actions(result, route, label), None, None, None
    if scenario in REVIEW_CONSUMERS:
        value, delivery_input_sha, source_inventory_sha = _extract_review_route_bytes(
            result, scenario, route, head, label
        )
        return value, None, (delivery_input_sha, source_inventory_sha), None
    if scenario is ShadowScenario.DETERMINISTIC_NODE_REUSE:
        if seed_entries is None:
            raise ShadowRefused(f"{label}.Node seed declaration is malformed")
        value, node_bindings = _extract_node_actions(
            result,
            route,
            head,
            head_tree,
            index_tree,
            seed_sha256,
            seed_entries,
            label,
        )
        return value, None, None, node_bindings
    raise ShadowRefused(f"{label} has no closed raw-evidence extractor")


def _validate_arm(
    value: object,
    label: str,
    *,
    identity: str,
    route: str,
    scenario: ShadowScenario,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    seed_entries: object | None,
    argv_sha256: str,
    primary_metric: Mapping[str, object],
) -> dict[str, object]:
    required = [
        "identity",
        "route",
        "argv_sha256",
        "head",
        "head_tree",
        "index_tree",
        "seed_sha256",
        "gate_facts",
        "semantic_parity_b64",
        "semantic_parity_sha256",
        "primary_evidence",
        "started_monotonic_ns",
        "ended_monotonic_ns",
        "result",
        "counters",
        "costs",
    ]
    if scenario is ShadowScenario.MEMOIZED_READER:
        required.extend(("semantic_stdout_b64", "semantic_stdout_sha256"))
    arm = _object(
        value,
        label,
        tuple(required),
    )
    if arm["identity"] != identity:
        raise ShadowRefused(f"{label}.identity must be {identity!r}")
    if arm["route"] != route:
        raise ShadowRefused(f"{label}.route does not match the prospective route")
    argv_digest = _sha(arm["argv_sha256"], f"{label}.argv_sha256")
    if argv_digest != argv_sha256:
        raise ShadowRefused(f"{label}.argv_sha256 does not match its declaration")
    for field, expected in (
        ("head", head),
        ("head_tree", head_tree),
        ("index_tree", index_tree),
        ("seed_sha256", seed_sha256),
    ):
        if arm[field] != expected:
            raise ShadowRefused(f"{label}.{field} does not match its observation")
    gates = _validate_gate_facts(arm["gate_facts"], f"{label}.gate_facts", scenario)
    semantic_parity = _validate_semantic_parity(
        arm["semantic_parity_b64"],
        arm["semantic_parity_sha256"],
        label,
    )
    started = _integer(arm["started_monotonic_ns"], f"{label}.started_monotonic_ns")
    ended = _integer(arm["ended_monotonic_ns"], f"{label}.ended_monotonic_ns")
    if ended < started:
        raise ShadowRefused(f"{label}.ended_monotonic_ns precedes its start")
    result = _validate_result(arm["result"], f"{label}.result")
    (
        extracted_value,
        memo_ordinary,
        review_receipt_bindings,
        node_receipt_bindings,
    ) = _extract_primary_value(
        scenario,
        result,
        gates,
        route,
        head,
        head_tree,
        index_tree,
        seed_sha256,
        seed_entries,
        label,
    )
    _raw_stdout, raw_stdout_sha = _result_stdout_raw(result, label)
    primary_evidence = _validate_primary_evidence(
        arm["primary_evidence"],
        f"{label}.primary_evidence",
        primary_metric,
        raw_sha256=raw_stdout_sha,
        extracted_value=extracted_value,
    )
    memo_stdout: dict[str, str] = {}
    if scenario is ShadowScenario.MEMOIZED_READER:
        if memo_ordinary is None:
            raise ShadowRefused(f"{label}.memo raw-evidence extractor is malformed")
        memo_stdout = _validate_memo_semantic_stdout(
            arm["semantic_stdout_b64"],
            arm["semantic_stdout_sha256"],
            memo_ordinary,
            label,
        )
    counters = _validate_counters(arm["counters"], f"{label}.counters")
    costs = _validate_dimension_map(arm["costs"], f"{label}.costs")
    wall_clock = costs["wall_clock_ns"]
    if type(wall_clock) is not int or wall_clock != ended - started:
        raise ShadowRefused(
            f"{label}.costs.wall_clock_ns must equal its monotonic interval"
        )
    validated = {
        "identity": identity,
        "route": route,
        "argv_sha256": argv_digest,
        "head": head,
        "head_tree": head_tree,
        "index_tree": index_tree,
        "seed_sha256": seed_sha256,
        "gate_facts": gates,
        **semantic_parity,
        "primary_evidence": primary_evidence,
        **memo_stdout,
        "started_monotonic_ns": started,
        "ended_monotonic_ns": ended,
        "result": result,
        "counters": counters,
        "costs": costs,
    }
    if scenario in REVIEW_CONSUMERS:
        if review_receipt_bindings is None:
            raise ShadowRefused(f"{label}.review raw-evidence extractor is malformed")
        delivery_input_sha, source_inventory_sha = review_receipt_bindings
        validated["_review_delivery_input_sha256"] = delivery_input_sha
        validated["_review_source_inventory_sha256"] = source_inventory_sha
    elif review_receipt_bindings is not None:
        raise ShadowRefused(f"{label}.unexpected review delivery input binding")
    if scenario is ShadowScenario.DETERMINISTIC_NODE_REUSE:
        if node_receipt_bindings is None:
            raise ShadowRefused(f"{label}.Node raw-evidence extractor is malformed")
        binding_sha, output_sha, plan_argv_sha = node_receipt_bindings
        if plan_argv_sha != argv_digest:
            raise ShadowRefused(
                f"{label}.Node action-plan argv hash does not match its declaration"
            )
        validated["_node_binding_sha256"] = binding_sha
        validated["_node_output_sha256"] = output_sha
    elif node_receipt_bindings is not None:
        raise ShadowRefused(f"{label}.unexpected Node raw-evidence binding")
    return validated


def _validate_cleanup(value: object) -> dict[str, object]:
    cleanup = _object(
        value, "observation.cleanup", ("repository_writes", "external_result")
    )
    writes = _integer(
        cleanup["repository_writes"], "observation.cleanup.repository_writes"
    )
    if writes != 0:
        raise ShadowRefused("observation.cleanup.repository_writes must be zero")
    external = _mapping_copy(
        cleanup["external_result"], "observation.cleanup.external_result"
    )
    used = _strict_boolean(
        external.get("used"), "observation.cleanup.external_result.used"
    )
    if not used:
        raise ShadowRefused("observation.cleanup.external_result handoff is mandatory")
    expected = {
        "used",
        "mode",
        "atomic",
        "outside_repository",
        "parent_mode",
        "parent_empty",
        "delete_after_verifier",
    }
    if set(external) != expected:
        raise ShadowRefused(
            "observation.cleanup.external_result has an invalid handoff shape"
        )
    if external["mode"] != "0600":
        raise ShadowRefused("observation.cleanup.external_result.mode must be '0600'")
    if external["parent_mode"] != "0700":
        raise ShadowRefused(
            "observation.cleanup.external_result.parent_mode must be '0700'"
        )
    for field in (
        "atomic",
        "outside_repository",
        "parent_empty",
        "delete_after_verifier",
    ):
        if (
            _strict_boolean(
                external[field], f"observation.cleanup.external_result.{field}"
            )
            is not True
        ):
            raise ShadowRefused(
                f"observation.cleanup.external_result.{field} must be true"
            )
    return {
        "repository_writes": writes,
        "external_result": {
            "used": True,
            "mode": "0600",
            "atomic": True,
            "outside_repository": True,
            "parent_mode": "0700",
            "parent_empty": True,
            "delete_after_verifier": True,
        },
    }


def _validate_declaration(value: object, scenario: ShadowScenario) -> dict[str, object]:
    declaration = _object(
        value,
        "declaration",
        (
            "phase",
            "shadow_id",
            "revision",
            "source_b64",
            "source_sha256",
            "assertion_b64",
            "assertion_sha256",
            "seed_b64",
            "seed_sha256",
            "route",
            "argv_sha256",
            "primary_metric",
            "tolerances",
            "one_shadow",
            "declared_monotonic_ns",
            "declaration_sha256",
        ),
    )
    if declaration["phase"] != "prospective":
        raise ShadowRefused("declaration.phase must be 'prospective'")
    shadow_id = _identifier(declaration["shadow_id"], "declaration.shadow_id")
    revision = _identifier(declaration["revision"], "declaration.revision")
    source_b64, source_sha256, _ = _validate_frozen_bytes(
        declaration["source_b64"], declaration["source_sha256"], "declaration.source"
    )
    assertion_b64, assertion_sha256, _ = _validate_frozen_bytes(
        declaration["assertion_b64"],
        declaration["assertion_sha256"],
        "declaration.assertion",
    )
    seed_b64, seed_sha256, seed_raw = _validate_frozen_bytes(
        declaration["seed_b64"], declaration["seed_sha256"], "declaration.seed"
    )
    _validate_seed_manifest(seed_raw)
    route = _validate_route(declaration["route"], scenario)
    argv_sha256 = _validate_arm_argv_sha256(declaration["argv_sha256"])
    primary_metric = _validate_primary_metric(declaration["primary_metric"], scenario)
    tolerances = _validate_dimension_map(
        declaration["tolerances"], "declaration.tolerances"
    )
    if declaration["one_shadow"] != 1:
        raise ShadowRefused("declaration.one_shadow must be exactly one")
    declared = _integer(
        declaration["declared_monotonic_ns"], "declaration.declared_monotonic_ns"
    )
    digest = _sha(declaration["declaration_sha256"], "declaration.declaration_sha256")
    canonical = {
        "phase": "prospective",
        "shadow_id": shadow_id,
        "revision": revision,
        "source_b64": source_b64,
        "source_sha256": source_sha256,
        "assertion_b64": assertion_b64,
        "assertion_sha256": assertion_sha256,
        "seed_b64": seed_b64,
        "seed_sha256": seed_sha256,
        "route": route,
        "argv_sha256": argv_sha256,
        "primary_metric": primary_metric,
        "tolerances": tolerances,
        "one_shadow": 1,
        "declared_monotonic_ns": declared,
    }
    if digest != declaration_sha256(scenario.value, canonical):
        raise ShadowRefused(
            "declaration.declaration_sha256 does not bind the prospective fields"
        )
    return {**canonical, "declaration_sha256": digest}


def _validate_observation(
    value: object, scenario: ShadowScenario, declaration: Mapping[str, object]
) -> dict[str, object]:
    observation = _object(
        value,
        "observation",
        (
            "phase",
            "scenario",
            "shadow_id",
            "run_number",
            "declaration_sha256",
            "revision",
            "route_sha256",
            "head",
            "head_tree",
            "index_tree",
            "seed_sha256",
            "base_clean_before_seed",
            "base_detached",
            "started_monotonic_ns",
            "ended_monotonic_ns",
            "arms",
            "overhead",
            "cleanup",
        ),
    )
    if observation["phase"] != "observed":
        raise ShadowRefused("observation.phase must be 'observed'")
    route_binding = declaration["route"]
    if not isinstance(route_binding, Mapping):
        raise ShadowRefused("declaration route binding is malformed")
    route_digest = route_binding.get("sha256")
    if type(route_digest) is not str:
        raise ShadowRefused("declaration route binding is malformed")
    bindings = {
        "scenario": scenario.value,
        "shadow_id": declaration["shadow_id"],
        "revision": declaration["revision"],
        "declaration_sha256": declaration["declaration_sha256"],
        "route_sha256": route_digest,
        "seed_sha256": declaration["seed_sha256"],
        "base_clean_before_seed": True,
        "base_detached": True,
    }
    for field, expected in bindings.items():
        if observation[field] != expected:
            raise ShadowRefused(
                f"observation.{field} does not match its prospective binding"
            )
    head = _sha(observation["head"], "observation.head", git_object=True)
    head_tree = _sha(observation["head_tree"], "observation.head_tree", git_object=True)
    index_tree = _sha(
        observation["index_tree"], "observation.index_tree", git_object=True
    )
    if index_tree == head_tree:
        raise ShadowRefused(
            "observation.index_tree must bind the staged seed, not the clean head_tree"
        )
    seed_sha256 = _sha(observation["seed_sha256"], "observation.seed_sha256")
    declaration_seed_b64 = declaration["seed_b64"]
    if type(declaration_seed_b64) is not str:
        raise ShadowRefused("declaration seed binding is malformed")
    seed_manifest = _validate_seed_manifest(
        _base64_bytes(declaration_seed_b64, "declaration.seed_b64")
    )
    seed_entries = seed_manifest["entries"]
    if (
        _strict_boolean(
            observation["base_clean_before_seed"],
            "observation.base_clean_before_seed",
        )
        is not True
    ):
        raise ShadowRefused("observation.base_clean_before_seed must be true")
    if (
        _strict_boolean(observation["base_detached"], "observation.base_detached")
        is not True
    ):
        raise ShadowRefused("observation.base_detached must be true")
    if observation["run_number"] != 1:
        raise ShadowRefused("observation.run_number must be exactly one")
    started = _integer(
        observation["started_monotonic_ns"], "observation.started_monotonic_ns"
    )
    ended = _integer(
        observation["ended_monotonic_ns"], "observation.ended_monotonic_ns"
    )
    declared = declaration["declared_monotonic_ns"]
    if type(declared) is not int:
        raise ShadowRefused("declaration monotonic binding is malformed")
    if started < declared or ended < started:
        raise ShadowRefused("observation monotonic times do not follow its declaration")
    arms = _object(observation["arms"], "observation.arms", ("control", "candidate"))
    route = declaration["route"]
    if not isinstance(route, Mapping):
        raise ShadowRefused("declaration route binding is malformed")
    control_route = route["control"]
    candidate_route = route["candidate"]
    if type(control_route) is not str or type(candidate_route) is not str:
        raise ShadowRefused("declaration route labels are malformed")
    declaration_argv = declaration["argv_sha256"]
    if not isinstance(declaration_argv, Mapping):
        raise ShadowRefused("declaration argv bindings are malformed")
    primary_metric = declaration["primary_metric"]
    if not isinstance(primary_metric, Mapping):
        raise ShadowRefused("declaration primary metric binding is malformed")
    control_argv = declaration_argv.get("control")
    candidate_argv = declaration_argv.get("candidate")
    if type(control_argv) is not str or type(candidate_argv) is not str:
        raise ShadowRefused("declaration argv bindings are malformed")
    control = _validate_arm(
        arms["control"],
        "observation.arms.control",
        identity="control",
        route=control_route,
        scenario=scenario,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        seed_sha256=seed_sha256,
        seed_entries=seed_entries,
        argv_sha256=control_argv,
        primary_metric=primary_metric,
    )
    candidate = _validate_arm(
        arms["candidate"],
        "observation.arms.candidate",
        identity="candidate",
        route=candidate_route,
        scenario=scenario,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        seed_sha256=seed_sha256,
        seed_entries=seed_entries,
        argv_sha256=candidate_argv,
        primary_metric=primary_metric,
    )
    if scenario in REVIEW_CONSUMERS:
        control_delivery_input = control.pop("_review_delivery_input_sha256", None)
        candidate_delivery_input = candidate.pop("_review_delivery_input_sha256", None)
        if (
            type(control_delivery_input) is not str
            or type(candidate_delivery_input) is not str
            or control_delivery_input != candidate_delivery_input
        ):
            raise ShadowRefused(
                "control and candidate review receipts do not bind the same delivery input"
            )
        control_source_inventory = control.pop("_review_source_inventory_sha256", None)
        candidate_source_inventory = candidate.pop(
            "_review_source_inventory_sha256", None
        )
        if (
            type(control_source_inventory) is not str
            or type(candidate_source_inventory) is not str
            or control_source_inventory != candidate_source_inventory
        ):
            raise ShadowRefused(
                "control and candidate review receipts do not bind the same source inventory"
            )
    if scenario is ShadowScenario.DETERMINISTIC_NODE_REUSE:
        control_node_binding = control.pop("_node_binding_sha256", None)
        candidate_node_binding = candidate.pop("_node_binding_sha256", None)
        control_node_output = control.pop("_node_output_sha256", None)
        candidate_node_output = candidate.pop("_node_output_sha256", None)
        if (
            type(control_node_binding) is not str
            or type(candidate_node_binding) is not str
            or control_node_binding != candidate_node_binding
        ):
            raise ShadowRefused(
                "control and candidate Node receipts do not bind the same checkout/runtime facts"
            )
        if (
            type(control_node_output) is not str
            or type(candidate_node_output) is not str
            or control_node_output != candidate_node_output
        ):
            raise ShadowRefused("control and candidate Node action output facts differ")
    control_end = control["ended_monotonic_ns"]
    candidate_start = candidate["started_monotonic_ns"]
    if type(control_end) is not int or type(candidate_start) is not int:
        raise ShadowRefused("arm monotonic bindings are malformed")
    if candidate_start < control_end:
        raise ShadowRefused("candidate arm overlaps or precedes the control arm")
    if (
        control["semantic_parity_b64"] != candidate["semantic_parity_b64"]
        or control["semantic_parity_sha256"] != candidate["semantic_parity_sha256"]
    ):
        raise ShadowRefused("control and candidate semantic parity facts differ")
    if scenario is ShadowScenario.MEMOIZED_READER:
        if control.get("semantic_stdout_b64") != candidate.get(
            "semantic_stdout_b64"
        ) or control.get("semantic_stdout_sha256") != candidate.get(
            "semantic_stdout_sha256"
        ):
            raise ShadowRefused(
                "observer-stripped semantic stdout differs between control and candidate"
            )
        control_result = control["result"]
        candidate_result = candidate["result"]
        if not isinstance(control_result, Mapping) or not isinstance(
            candidate_result, Mapping
        ):
            raise ShadowRefused("arm result binding is malformed")
        control_stderr = control_result["stderr"]
        candidate_stderr = candidate_result["stderr"]
        if not isinstance(control_stderr, Mapping) or not isinstance(
            candidate_stderr, Mapping
        ):
            raise ShadowRefused("arm output binding is malformed")
        if control_stderr["normalized_sha256"] != candidate_stderr["normalized_sha256"]:
            raise ShadowRefused(
                "normalized stderr differs between control and candidate"
            )
    control_result = control["result"]
    candidate_result = candidate["result"]
    if not isinstance(control_result, Mapping) or not isinstance(
        candidate_result, Mapping
    ):
        raise ShadowRefused("arm result binding is malformed")
    if control_result["exit_code"] != candidate_result["exit_code"]:
        raise ShadowRefused("control and candidate exit_code differ")
    declared_tolerances = declaration["tolerances"]
    if not isinstance(declared_tolerances, Mapping):
        raise ShadowRefused("declaration cost bindings are malformed")
    for arm_name, arm_value in (("control", control), ("candidate", candidate)):
        arm_costs = arm_value["costs"]
        if not isinstance(arm_costs, Mapping):
            raise ShadowRefused(f"{arm_name} arm cost binding is malformed")
        for dimension in COST_DIMENSIONS:
            declared_unavailable = declared_tolerances[dimension] == "unavailable"
            if declared_unavailable != (arm_costs[dimension] == "unavailable"):
                raise ShadowRefused(
                    f"{arm_name} arm {dimension} availability differs from declaration"
                )
    overhead = _object(
        observation["overhead"], "observation.overhead", ("counters", "costs")
    )
    overhead_counters = _validate_counters(
        overhead["counters"], "observation.overhead.counters"
    )
    overhead_costs = _validate_dimension_map(
        overhead["costs"], "observation.overhead.costs"
    )
    for dimension in COST_DIMENSIONS:
        declared_unavailable = declared_tolerances[dimension] == "unavailable"
        if declared_unavailable != (overhead_costs[dimension] == "unavailable"):
            raise ShadowRefused(
                f"overhead {dimension} availability differs from declaration"
            )
    cleanup = _validate_cleanup(observation["cleanup"])
    return {
        "phase": "observed",
        "scenario": scenario.value,
        "shadow_id": declaration["shadow_id"],
        "run_number": 1,
        "declaration_sha256": declaration["declaration_sha256"],
        "revision": declaration["revision"],
        "route_sha256": route["sha256"],
        "head": head,
        "head_tree": head_tree,
        "index_tree": index_tree,
        "seed_sha256": seed_sha256,
        "base_clean_before_seed": True,
        "base_detached": True,
        "started_monotonic_ns": started,
        "ended_monotonic_ns": ended,
        "arms": {"control": control, "candidate": candidate},
        "overhead": {"counters": overhead_counters, "costs": overhead_costs},
        "cleanup": cleanup,
    }


def validate_envelope(
    value: object, *, expected_declaration_sha256: str | None = None
) -> dict[str, object]:
    """Validate and canonicalize exactly one closed V3 observation envelope.

    Successful validation proves only that the supplied observation is complete
    and internally bound.  It does not compare cost values, select a route, or
    make any admission or cutover decision.
    """

    envelope = _object(
        value, "envelope", ("schema", "scenario", "declaration", "observation")
    )
    if envelope["schema"] != SCHEMA:
        raise ShadowRefused(f"envelope.schema must be {SCHEMA!r}")
    scenario_value = _string(envelope["scenario"], "envelope.scenario")
    try:
        scenario = ShadowScenario(scenario_value)
    except ValueError as error:
        raise ShadowRefused(
            f"envelope.scenario is not a closed V3 scenario: {scenario_value!r}"
        ) from error
    declaration = _validate_declaration(envelope["declaration"], scenario)
    if expected_declaration_sha256 is not None:
        expected = _sha(expected_declaration_sha256, "expected_declaration_sha256")
        if declaration["declaration_sha256"] != expected:
            raise ShadowRefused(
                "declaration.declaration_sha256 does not match the committed B0 declaration"
            )
    observation = _validate_observation(envelope["observation"], scenario, declaration)
    return {
        "schema": SCHEMA,
        "scenario": scenario.value,
        "declaration": declaration,
        "observation": observation,
    }


def load_json_strict(stream: TextIO) -> object:
    """Load JSON while making duplicate object keys a refusal rather than a rewrite."""

    def pairs_hook(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ShadowRefused(f"duplicate JSON key {key!r}")
            result[key] = value
        return result

    try:
        return json.load(stream, object_pairs_hook=pairs_hook)
    except ShadowRefused:
        raise
    except (json.JSONDecodeError, OSError, UnicodeError) as error:
        raise ShadowRefused(f"invalid JSON input: {error}") from error


def _worktree_root(current_directory: Path) -> Path:
    """Validate one resolved worktree root without invoking Git or a shell."""

    try:
        root = current_directory.resolve(strict=True)
    except OSError as error:
        raise ShadowRefused(f"current directory cannot be resolved: {error}") from error
    if not root.is_dir():
        raise ShadowRefused("current directory must be a Git worktree root")
    marker = root / ".git"
    try:
        marker_mode = marker.lstat().st_mode
    except FileNotFoundError as error:
        raise ShadowRefused("current directory must be a Git worktree root") from error
    except OSError as error:
        raise ShadowRefused(f"cannot inspect Git worktree marker: {error}") from error
    if stat.S_ISDIR(marker_mode):
        return root
    if not stat.S_ISREG(marker_mode):
        raise ShadowRefused("current directory has an invalid .git worktree marker")
    try:
        marker_text = marker.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ShadowRefused(f"cannot read Git worktree marker: {error}") from error
    lines = marker_text.splitlines()
    if len(lines) != 1 or not lines[0].startswith("gitdir: "):
        raise ShadowRefused("current directory has an invalid .git worktree marker")
    git_directory_value = lines[0].removeprefix("gitdir: ")
    if not git_directory_value:
        raise ShadowRefused("current directory has an invalid .git worktree marker")
    git_directory = Path(git_directory_value)
    if not git_directory.is_absolute():
        git_directory = root / git_directory
    try:
        if not git_directory.resolve(strict=True).is_dir():
            raise ShadowRefused("current directory has an invalid .git worktree marker")
    except OSError as error:
        raise ShadowRefused(f"cannot resolve Git worktree marker: {error}") from error
    return root


def _cwd_worktree_root() -> Path:
    """Derive the only checkout root allowed to constrain a handoff write."""

    return _worktree_root(Path.cwd())


def _has_git_ancestor(directory: Path) -> bool:
    """Fail closed when an external target lives in any Git checkout."""

    for ancestor in (directory, *directory.parents):
        try:
            (ancestor / ".git").lstat()
        except FileNotFoundError:
            continue
        except OSError as error:
            raise ShadowRefused(
                f"cannot inspect result target ancestry: {error}"
            ) from error
        return True
    return False


def _external_target(target: Path) -> tuple[Path, Path]:
    if not target.is_absolute():
        raise ShadowRefused("result target must be an absolute path")
    try:
        root = _cwd_worktree_root()
        parent = target.parent.resolve(strict=True)
    except OSError as error:
        raise ShadowRefused(
            f"result target parent cannot be resolved: {error}"
        ) from error
    if not parent.is_dir():
        raise ShadowRefused("result target parent is not a directory")
    if target.name in {"", ".", ".."}:
        raise ShadowRefused("result target has no regular file name")
    destination = parent / target.name
    try:
        destination.relative_to(root)
    except ValueError:
        pass
    else:
        raise ShadowRefused("result target must be outside the repository")
    if _has_git_ancestor(parent):
        raise ShadowRefused("result target must be outside every Git worktree")
    try:
        os.lstat(destination)
    except FileNotFoundError:
        pass
    except OSError as error:
        raise ShadowRefused(f"cannot inspect result target: {error}") from error
    else:
        raise ShadowRefused("result target already exists")
    try:
        parent_mode = stat.S_IMODE(parent.stat().st_mode)
    except OSError as error:
        raise ShadowRefused(
            f"cannot inspect result target directory: {error}"
        ) from error
    if parent_mode != 0o700:
        raise ShadowRefused("result target directory must be mode 0700")
    try:
        if any(parent.iterdir()):
            raise ShadowRefused("result target directory must be empty before handoff")
    except ShadowRefused:
        raise
    except OSError as error:
        raise ShadowRefused(
            f"cannot inspect result target directory: {error}"
        ) from error
    return destination, parent


def write_external_result(
    value: object,
    *,
    target: Path,
    expected_declaration_sha256: str,
) -> Path:
    """Atomically write one envelope outside the derived checkout boundary."""

    envelope = validate_envelope(
        value, expected_declaration_sha256=expected_declaration_sha256
    )
    observation = envelope.get("observation")
    if not isinstance(observation, Mapping):
        raise ShadowRefused("envelope observation binding is malformed")
    cleanup = observation.get("cleanup")
    if not isinstance(cleanup, Mapping):
        raise ShadowRefused("envelope cleanup binding is malformed")
    external = cleanup.get("external_result")
    if not isinstance(external, Mapping) or external.get("used") is not True:
        raise ShadowRefused("envelope does not declare an external result handoff")
    destination, parent = _external_target(target)
    temporary_path: Path | None = None
    linked = False
    succeeded = False
    try:
        descriptor, temporary = tempfile.mkstemp(
            prefix=".optimization-shadow-", suffix=".tmp", dir=parent
        )
        temporary_path = Path(temporary)
        with os.fdopen(descriptor, "wb") as stream:
            os.fchmod(stream.fileno(), 0o600)
            stream.write(canonical_json_bytes(envelope))
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(temporary_path, destination)
        except FileExistsError as error:
            raise ShadowRefused(
                "result target appeared during atomic handoff"
            ) from error
        linked = True
        directory_descriptor = os.open(parent, os.O_RDONLY)
        try:
            os.fsync(directory_descriptor)
        finally:
            os.close(directory_descriptor)
        final_mode = stat.S_IMODE(os.stat(destination).st_mode)
        if final_mode != 0o600:
            raise ShadowRefused("atomic result target is not mode 0600")
        succeeded = True
        return target
    except OSError as error:
        raise ShadowRefused(
            f"cannot atomically write external result: {error}"
        ) from error
    finally:
        if temporary_path is not None:
            with contextlib.suppress(FileNotFoundError):
                temporary_path.unlink()
        if linked and not succeeded:
            # A failure after linking must not leave a partial handoff behind.
            with contextlib.suppress(FileNotFoundError):
                destination.unlink()


def _emit(value: object) -> None:
    sys.stdout.buffer.write(canonical_json_bytes(value) + b"\n")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    validate = subparsers.add_parser(
        "validate", help="validate one closed shadow envelope"
    )
    validate.add_argument("--declaration-sha256", required=True)
    validate.add_argument("--result-target", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    try:
        incoming = load_json_strict(sys.stdin)
        envelope = validate_envelope(
            incoming, expected_declaration_sha256=arguments.declaration_sha256
        )
        observation = envelope.get("observation")
        if not isinstance(observation, Mapping):
            raise ShadowRefused("envelope observation binding is malformed")
        cleanup = observation.get("cleanup")
        if not isinstance(cleanup, Mapping):
            raise ShadowRefused("envelope cleanup binding is malformed")
        external = cleanup.get("external_result")
        external_used = isinstance(external, Mapping) and external.get("used") is True
        if not external_used:
            raise ShadowRefused("external handoff is mandatory")
        write_external_result(
            envelope,
            target=arguments.result_target,
            expected_declaration_sha256=arguments.declaration_sha256,
        )
    except ShadowRefused as error:
        _emit({"decision": "blocked", "reason": str(error)})
        return 2
    _emit(
        {
            "decision": "observation",
            "envelope": envelope,
            "envelope_sha256": sha256_json(envelope),
        }
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
