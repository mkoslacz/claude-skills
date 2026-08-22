#!/usr/bin/env python3
"""Seal one closed V3 optimization-shadow observation without running it.

This is deliberately a data boundary, not a runner.  It accepts one JSON
envelope on stdin, validates its prospective declaration and the two observed
arms, and emits canonical JSON on stdout.  It has no subprocess import, takes
no command argument, and holds neither an observation registry nor a cache.
Every observed result is written once as new, atomic, mode-0600 JSON in a fresh
mode-0700 directory *outside* the repository for a fresh verifier to read.

The fixed schema is ``optimization-shadow-v3``.  Its top-level keys are
``schema``, ``scenario``, ``declaration``, and ``observation``.  A declaration
is sealed before either arm with its SHA-256; the observation has to repeat that
digest and every identity binding.  Thus a report can record the declaration
before a result exists, while this stateless tool still rejects a missing or
post-hoc substituted binding.  Cross-report duplicate detection belongs to the
fresh verifier's immutable report; this module can only reject a duplicate arm
or a run number other than one without inventing persistent state.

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
from collections.abc import Mapping, Sequence
import contextlib
from enum import StrEnum
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
from typing import TextIO
from types import MappingProxyType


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
COST_DIMENSIONS = ("tokens", "money", "wall_clock_ns", "coordination")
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
    raw = _base64_bytes(fact["raw_b64"], f"{label}.raw_b64")
    normalized = _base64_bytes(fact["normalized_b64"], f"{label}.normalized_b64")
    raw_digest = _sha(fact["raw_sha256"], f"{label}.raw_sha256")
    normalized_digest = _sha(fact["normalized_sha256"], f"{label}.normalized_sha256")
    if raw_digest != hashlib.sha256(raw).hexdigest():
        raise ShadowRefused(f"{label}.raw_sha256 does not match raw_b64")
    if normalized != normalize_output(raw):
        raise ShadowRefused(f"{label}.normalized_b64 is not normalized raw_b64")
    if normalized_digest != hashlib.sha256(normalized).hexdigest():
        raise ShadowRefused(f"{label}.normalized_sha256 does not match normalized_b64")
    return {
        "raw_b64": fact["raw_b64"],  # type: ignore[dict-item]
        "raw_sha256": raw_digest,
        "normalized_b64": fact["normalized_b64"],  # type: ignore[dict-item]
        "normalized_sha256": normalized_digest,
    }


def _validate_semantic_parity(
    canonical_b64: object, digest_value: object, label: str
) -> dict[str, str]:
    """Bind a canonical, non-executable semantic comparison fact to one arm."""

    raw = _base64_bytes(canonical_b64, f"{label}.semantic_parity_b64")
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
        "semantic_parity_b64": canonical_b64,  # type: ignore[dict-item]
        "semantic_parity_sha256": digest,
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
    argv_sha256: str,
) -> dict[str, object]:
    arm = _object(
        value,
        label,
        (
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
            "started_monotonic_ns",
            "ended_monotonic_ns",
            "result",
            "counters",
            "costs",
        ),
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
            raise ShadowRefused(f"{label}.{field} does not match its declaration")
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
    counters = _validate_counters(arm["counters"], f"{label}.counters")
    costs = _validate_dimension_map(arm["costs"], f"{label}.costs")
    wall_clock = costs["wall_clock_ns"]
    if type(wall_clock) is not int or wall_clock != ended - started:
        raise ShadowRefused(
            f"{label}.costs.wall_clock_ns must equal its monotonic interval"
        )
    return {
        "identity": identity,
        "route": route,
        "argv_sha256": argv_digest,
        "head": head,
        "head_tree": head_tree,
        "index_tree": index_tree,
        "seed_sha256": seed_sha256,
        "gate_facts": gates,
        **semantic_parity,
        "started_monotonic_ns": started,
        "ended_monotonic_ns": ended,
        "result": result,
        "counters": counters,
        "costs": costs,
    }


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
            "route",
            "head",
            "head_tree",
            "index_tree",
            "seed_sha256",
            "base_clean_before_seed",
            "base_detached",
            "argv_sha256",
            "primary_dimension",
            "tolerances",
            "noise",
            "one_shadow",
            "declared_monotonic_ns",
            "declaration_sha256",
        ),
    )
    if declaration["phase"] != "prospective":
        raise ShadowRefused("declaration.phase must be 'prospective'")
    shadow_id = _identifier(declaration["shadow_id"], "declaration.shadow_id")
    revision = _identifier(declaration["revision"], "declaration.revision")
    route = _validate_route(declaration["route"], scenario)
    head = _sha(declaration["head"], "declaration.head", git_object=True)
    # ``head_tree`` is the clean detached checkout before the seeded defect;
    # ``index_tree`` is the deliberately staged same-defect input.  They are
    # both identity bindings, not an equality assertion: requiring equality
    # would make the only permitted guide-shaped staged seed impossible.
    head_tree = _sha(declaration["head_tree"], "declaration.head_tree", git_object=True)
    index_tree = _sha(
        declaration["index_tree"], "declaration.index_tree", git_object=True
    )
    if index_tree == head_tree:
        raise ShadowRefused(
            "declaration.index_tree must bind the staged seed, not the clean head_tree"
        )
    seed = _sha(declaration["seed_sha256"], "declaration.seed_sha256")
    if (
        _strict_boolean(
            declaration["base_clean_before_seed"],
            "declaration.base_clean_before_seed",
        )
        is not True
    ):
        raise ShadowRefused("declaration.base_clean_before_seed must be true")
    if (
        _strict_boolean(declaration["base_detached"], "declaration.base_detached")
        is not True
    ):
        raise ShadowRefused("declaration.base_detached must be true")
    argv_sha256 = _validate_arm_argv_sha256(declaration["argv_sha256"])
    primary = _string(declaration["primary_dimension"], "declaration.primary_dimension")
    if primary not in COST_DIMENSIONS:
        raise ShadowRefused(
            "declaration.primary_dimension is not a closed cost dimension"
        )
    tolerances = _validate_dimension_map(
        declaration["tolerances"], "declaration.tolerances"
    )
    noise = _validate_dimension_map(declaration["noise"], "declaration.noise")
    if (tolerances[primary] == "unavailable") != (noise[primary] == "unavailable"):
        raise ShadowRefused(
            "declaration primary dimension has inconsistent noise/tolerance availability"
        )
    if tolerances[primary] == "unavailable":
        raise ShadowRefused("declaration.primary_dimension cannot be unavailable")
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
        "route": route,
        "head": head,
        "head_tree": head_tree,
        "index_tree": index_tree,
        "seed_sha256": seed,
        "base_clean_before_seed": True,
        "base_detached": True,
        "argv_sha256": argv_sha256,
        "primary_dimension": primary,
        "tolerances": tolerances,
        "noise": noise,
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
    bindings = {
        "scenario": scenario.value,
        "shadow_id": declaration["shadow_id"],
        "revision": declaration["revision"],
        "declaration_sha256": declaration["declaration_sha256"],
        "route_sha256": declaration["route"]["sha256"],  # type: ignore[index]
        "head": declaration["head"],
        "head_tree": declaration["head_tree"],
        "index_tree": declaration["index_tree"],
        "seed_sha256": declaration["seed_sha256"],
        "base_clean_before_seed": True,
        "base_detached": True,
    }
    for field, expected in bindings.items():
        if observation[field] != expected:
            raise ShadowRefused(
                f"observation.{field} does not match its prospective binding"
            )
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
    head = _string(declaration["head"], "declaration.head")
    head_tree = _string(declaration["head_tree"], "declaration.head_tree")
    index_tree = _string(declaration["index_tree"], "declaration.index_tree")
    seed_sha256 = _string(declaration["seed_sha256"], "declaration.seed_sha256")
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
        argv_sha256=control_argv,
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
        argv_sha256=candidate_argv,
    )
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
        for stream in ("stdout", "stderr"):
            control_result = control["result"]
            candidate_result = candidate["result"]
            if not isinstance(control_result, Mapping) or not isinstance(
                candidate_result, Mapping
            ):
                raise ShadowRefused("arm result binding is malformed")
            control_stream = control_result[stream]
            candidate_stream = candidate_result[stream]
            if not isinstance(control_stream, Mapping) or not isinstance(
                candidate_stream, Mapping
            ):
                raise ShadowRefused("arm output binding is malformed")
            if (
                control_stream["normalized_sha256"]
                != candidate_stream["normalized_sha256"]
            ):
                raise ShadowRefused(
                    f"normalized {stream} differs between control and candidate"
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
    declared_noise = declaration["noise"]
    if not isinstance(declared_tolerances, Mapping) or not isinstance(
        declared_noise, Mapping
    ):
        raise ShadowRefused("declaration cost bindings are malformed")
    for arm_name, arm_value in (("control", control), ("candidate", candidate)):
        arm_costs = arm_value["costs"]
        if not isinstance(arm_costs, Mapping):
            raise ShadowRefused(f"{arm_name} arm cost binding is malformed")
        for dimension in COST_DIMENSIONS:
            declared_unavailable = declared_tolerances[dimension] == "unavailable"
            if declared_unavailable != (declared_noise[dimension] == "unavailable"):
                raise ShadowRefused(
                    f"declaration {dimension} availability is inconsistent"
                )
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
    cleanup = _validate_cleanup(observation["cleanup"])
    return {
        "phase": "observed",
        "scenario": scenario.value,
        "shadow_id": declaration["shadow_id"],
        "run_number": 1,
        "declaration_sha256": declaration["declaration_sha256"],
        "revision": declaration["revision"],
        "route_sha256": route["sha256"],
        "head": declaration["head"],
        "head_tree": declaration["head_tree"],
        "index_tree": declaration["index_tree"],
        "seed_sha256": declaration["seed_sha256"],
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
    external = envelope["observation"]["cleanup"]["external_result"]  # type: ignore[index]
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
        external = envelope["observation"]["cleanup"]["external_result"]  # type: ignore[index]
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
