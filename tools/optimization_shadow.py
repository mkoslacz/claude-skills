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
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass
from types import MappingProxyType, ModuleType
from typing import Never, Protocol, SupportsIndex, TextIO, cast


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


def _load_role_fixture_projector() -> Callable[..., bytes]:
    """Load the dispatcher-owned semantic assertion for the static role seed."""

    module = _load_project_module(
        "tools/lifecycle_gate_dispatch.py", "_optimization_shadow_role_fixture"
    )
    projector = getattr(module, "role_d2_fixture_semantic_projection", None)
    if not callable(projector):
        raise RuntimeError("canonical role D2 fixture projector is unavailable")
    return cast(Callable[..., bytes], projector)


def _load_role_fixture_plan_binder() -> Callable[..., object]:
    """Load the dispatcher-owned prospective plan binding for the static role seed."""

    module = _load_project_module(
        "tools/lifecycle_gate_dispatch.py", "_optimization_shadow_role_fixture_plan"
    )
    binder = getattr(module, "role_d2_fixture_binding", None)
    if not callable(binder):
        raise RuntimeError("canonical role D2 fixture plan binder is unavailable")
    return cast(Callable[..., object], binder)


def _load_role_direct_capture_api() -> ModuleType:
    """Load the dispatcher instance that owns in-memory role-capture proofs.

    Other extractors are intentionally source-loaded because they consume only
    bytes.  A direct capture is different: its issuer registry is process-local,
    so this boundary first reuses the canonical package module when a protected
    verifier imported it.  A fallback module is safe only for captures issued
    through this accessor in the same process.
    """

    source = Path(__file__).resolve().parents[1] / "tools/lifecycle_gate_dispatch.py"
    existing = sys.modules.get("tools.lifecycle_gate_dispatch")
    if isinstance(existing, ModuleType):
        module_file = getattr(existing, "__file__", None)
        if type(module_file) is str:
            try:
                if Path(module_file).resolve() == source:
                    return existing
            except OSError:
                pass
    return _load_project_module(
        "tools/lifecycle_gate_dispatch.py", "_optimization_shadow_role_direct_capture"
    )


def _load_node_shadow_extractor() -> Callable[..., Mapping[str, object]]:
    """Load the fixed Node producer's raw-receipt parser without running Node."""

    module = _load_project_module(
        "tools/node_gate_evidence.py", "_optimization_shadow_node_gate_evidence"
    )
    extractor = getattr(module, "extract_shadow_evidence", None)
    if not callable(extractor):
        raise RuntimeError("canonical Node shadow extractor is unavailable")
    return cast(Callable[..., Mapping[str, object]], extractor)


def _load_node_action_plan_sha256() -> Callable[[str, object], str]:
    """Load the Node producer's closed prospective plan digest helper."""

    module = sys.modules.get("_optimization_shadow_node_gate_evidence")
    if not isinstance(module, ModuleType):
        module = _load_project_module(
            "tools/node_gate_evidence.py", "_optimization_shadow_node_gate_evidence"
        )
    action_plan = getattr(module, "action_plan_sha256", None)
    if not callable(action_plan):
        raise RuntimeError("canonical Node action-plan helper is unavailable")
    return cast(Callable[[str, object], str], action_plan)


def _load_grouped_probe_shadow_extractor() -> Callable[..., Mapping[str, object]]:
    """Load the managed grouped-probe receipt reader without running a probe."""

    module = _load_project_module(
        "tools/probe_runner.py", "_optimization_shadow_grouped_probe"
    )
    extractor = getattr(module, "extract_shadow_grouped_probe_evidence", None)
    if not callable(extractor):
        raise RuntimeError("canonical grouped-probe shadow extractor is unavailable")
    return cast(Callable[..., Mapping[str, object]], extractor)


def _load_transport_projection_extractor() -> Callable[..., Mapping[str, object]]:
    """Load the compact transport producer's verified-index semantic adapter."""

    module = _load_project_module(
        "tools/context_packet.py", "_optimization_shadow_context_packet"
    )
    extractor = getattr(module, "extract_shadow_semantic_projection", None)
    if not callable(extractor):
        raise RuntimeError("canonical transport semantic adapter is unavailable")
    return cast(Callable[..., Mapping[str, object]], extractor)


def _load_transport_cost_extractor() -> Callable[..., Mapping[str, object]]:
    """Load the compact transport's root/index-derived primary extractor."""

    module = _load_project_module(
        "tools/context_packet.py", "_optimization_shadow_context_packet_cost"
    )
    extractor = getattr(module, "extract_shadow_transport_bytes", None)
    if not callable(extractor):
        raise RuntimeError("canonical transport primary extractor is unavailable")
    return cast(Callable[..., Mapping[str, object]], extractor)


split_optimization_observer_output = _load_guard_splitter()
split_executed_gate_observer_output = _load_dispatch_splitter()
extract_node_shadow_evidence = _load_node_shadow_extractor()
node_action_plan_sha256 = _load_node_action_plan_sha256()
extract_grouped_probe_evidence = _load_grouped_probe_shadow_extractor()


SCHEMA = "optimization-shadow-v3"
COMPARISON_SCHEMA = "shadow-cost-comparison-v2"
ROLE_D2_DIRECT_CAPTURE_COMPARISON_SCHEMA = "role-gate-direct-capture-comparison-v1"
SEMANTIC_PROJECTION_SCHEMA = "optimization-semantic-projection-v3"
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


class PublicEvidenceDecision(StrEnum):
    """The closed decision vocabulary available to serialized evidence."""

    PRELIMINARY = "preliminary"
    BLOCKED = "blocked"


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
# ``coordination`` is intentionally not a caller-entered cost.  The runner
# records local action counters and this module materializes the dimension
# from those counters.  Keeping the raw cost map smaller makes a hand-written
# ``coordination: 0`` incapable of masking extra launches.
OBSERVED_COST_DIMENSIONS = ("tokens", "money", "wall_clock_ns")
COORDINATION_COUNTER_KEYS = (
    "processes",
    "actions",
    "aborted_actions",
    "cleanup_actions",
)
RELATIVE_PPM_DENOMINATOR = 1_000_000
SEED_SCHEMA = "optimization-shadow-seed-v3"
SEED_ACTIONS = frozenset({"replace"})
TRANSPORT_SCHEMA_VERSION = 1
TRANSPORT_REQUEST_INPUT_SCHEMA = "compact-transport-requests-v3"
TRANSPORT_ACTION_PLAN_SCHEMA = "compact-transport-action-plan-v3"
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

# The five non-role fixture scenarios below are deliberately narrower than a
# generic command interface.  Their B0 declarations name only an action-plan
# digest, so this module owns the complete plan template and compares the
# declared seed bytes with the checked-in fixture manifest before accepting a
# digest.  A future protected verifier still owns the real arm execution and
# semantic review; these helpers neither run a command nor make an admission
# decision.
MEMOIZED_READER_ACTION_PLAN_SCHEMA = "memoized-reader-action-plan-v3"
GROUPED_PROBE_ACTION_PLAN_SCHEMA = "grouped-probe-action-plan-v3"
REVIEW_ROUTE_ACTION_PLAN_SCHEMA = "review-route-action-plan-v3"
REVIEW_ROUTE_DELIVERY_BASIS_SCHEMA = "review-route-delivery-basis-v1"
_B0_REPORT_HEAD_PLACEHOLDER = "<committed-b0-report-head>"
_NODE_B0_SEED_MANIFEST_PATH = (
    "tests/fixtures/default-optimization-admission-v3/seeds/node.json"
)
_NODE_B0_SEED_MANIFEST_SHA256 = (
    "129e352e4cb2f031db8fcdbef2961facdd2b1a5ed1b4a3e65210fea38d162373"
)
# This is the one fixture-only consumer tuple.  It is intentionally not a
# policy for ordinary Node work: the Node producer remains the sole owner of
# its runtime/transport semantics and this B0 boundary only freezes the two
# prospective action hashes that a later verifier must replay.
NODE_B0_CONSUMERS = (
    "impl-verify-node-gate-v3",
    "start-impl-node-gate-v3",
)
_GROUPED_PROBE_FIXTURE_FILE_SHA256: Mapping[str, str] = MappingProxyType(
    {
        "tests/fixtures/default-optimization-admission-v3/grouped/target.txt": (
            "b4b1a7d3857b4ff81d5c42b52628560bdb5bd37aee65c98bfe06906fb71a14fa"
        ),
        "tests/fixtures/default-optimization-admission-v3/grouped/control.json": (
            "71cd6a75bdcf1699ff77b400efb849724ebd0ab1d3be9069bdda541d0f01e7ac"
        ),
        "tests/fixtures/default-optimization-admission-v3/grouped/candidate.json": (
            "ecd9bae614399ecf0521ecd9230fdd8beade54c99723dd9173177dd95fa4382f"
        ),
        "tests/fixtures/default-optimization-admission-v3/grouped/grouped_suite.py": (
            "12714867c12171e643977745f83793463664bcecc143656ba24fce712a1bcc43"
        ),
    }
)
_STATIC_D2_SEED_MANIFESTS: Mapping[ShadowScenario, tuple[str, str]] = MappingProxyType(
    {
        ShadowScenario.MEMOIZED_READER: (
            "tests/fixtures/default-optimization-admission-v3/seeds/memo.json",
            "5f80f91ff26acf83b12c58b6482f64fdff40195d3f3dd3937a3691c956276776",
        ),
        ShadowScenario.GROUPED_PROBES: (
            "tests/fixtures/default-optimization-admission-v3/seeds/grouped.json",
            "7afd8cf75974fe8d346dce0948d2b6aa90f9ae2c48c3568dd396ef6f0ea5bc89",
        ),
        ShadowScenario.EXTENDED_REVIEW_ROUTE: (
            "tests/fixtures/default-optimization-admission-v3/seeds/review-extended.json",
            "31739b88f6527361117a311d64d3f983285298a2e67d5c90227babdfd77c4bb6",
        ),
        ShadowScenario.REDO_REVIEW_ROUTE: (
            "tests/fixtures/default-optimization-admission-v3/seeds/review-redo.json",
            "725d94c981e3e5b3c99a21e03e10edfbc83f7ce4078901bff6bcb5028667eec2",
        ),
        ShadowScenario.LATEST_REVIEW_ROUTE: (
            "tests/fixtures/default-optimization-admission-v3/seeds/review-latest.json",
            "e1d84f843504ebda8110a68f430ac3c026a1124f6c2a1112bc212cedac40fde6",
        ),
    }
)


@dataclass(frozen=True, slots=True)
class _ReviewFixtureActionPlan:
    """The closed fixture and all-in delivery basis for one review scenario."""

    fixture_id: str
    consumer: str
    manifest_path: str
    manifest_sha256: str
    source_paths: tuple[str, ...]
    seed_path: str
    prior_audit_path: str | None = None
    prior_audit_sha256: str | None = None


_REVIEW_FIXTURE_ACTION_PLANS: Mapping[ShadowScenario, _ReviewFixtureActionPlan] = (
    MappingProxyType(
        {
            ShadowScenario.EXTENDED_REVIEW_ROUTE: _ReviewFixtureActionPlan(
                fixture_id="d2-review-extended-v1",
                consumer="extended",
                manifest_path=(
                    "tests/fixtures/default-optimization-admission-v3/reviews/extended/manifest.json"
                ),
                manifest_sha256=(
                    "077e984ba7d6c6dcdb42d7f1c3a64e0cbb9fc29b0e8b7061e4d6ba55123ae84e"
                ),
                source_paths=(
                    "tests/fixtures/default-optimization-admission-v3/reviews/extended/ambiguous.py",
                    "tests/fixtures/default-optimization-admission-v3/reviews/extended/covered.py",
                    "tests/fixtures/default-optimization-admission-v3/reviews/extended/sensitive.yml",
                ),
                seed_path=(
                    "tests/fixtures/default-optimization-admission-v3/seeds/review-extended.json"
                ),
            ),
            ShadowScenario.REDO_REVIEW_ROUTE: _ReviewFixtureActionPlan(
                fixture_id="d2-review-redo-v1",
                consumer="redo",
                manifest_path=(
                    "tests/fixtures/default-optimization-admission-v3/reviews/redo/manifest.json"
                ),
                manifest_sha256=(
                    "478319b206403888a597214bd21ad55a368099624588a3bb6db58781c4b9e92d"
                ),
                source_paths=(
                    "tests/fixtures/default-optimization-admission-v3/reviews/redo/ambiguous.py",
                    "tests/fixtures/default-optimization-admission-v3/reviews/redo/covered.py",
                    "tests/fixtures/default-optimization-admission-v3/reviews/redo/sensitive.yml",
                ),
                seed_path=(
                    "tests/fixtures/default-optimization-admission-v3/seeds/review-redo.json"
                ),
                prior_audit_path=(
                    "tests/fixtures/default-optimization-admission-v3/reviews/redo/prior-audit.md"
                ),
                prior_audit_sha256=(
                    "ef06afb3ef19c4521d43c18cfb4da9e8272c991e2cc84126c9928c895a00585f"
                ),
            ),
            ShadowScenario.LATEST_REVIEW_ROUTE: _ReviewFixtureActionPlan(
                fixture_id="d2-review-latest-v1",
                consumer="latest",
                manifest_path=(
                    "tests/fixtures/default-optimization-admission-v3/reviews/latest/manifest.json"
                ),
                manifest_sha256=(
                    "2b1e2c0173ca2e8749d51b6f9c7168566a68e3136e74f33e424187bd1849da0d"
                ),
                source_paths=(
                    "tests/fixtures/default-optimization-admission-v3/reviews/latest/covered.py",
                    "tests/fixtures/default-optimization-admission-v3/reviews/latest/sensitive.yml",
                ),
                seed_path=(
                    "tests/fixtures/default-optimization-admission-v3/seeds/review-latest.json"
                ),
            ),
        }
    )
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

# Every projection is generated by code from a closed producer stream.  The
# declaration only selects the adapter prospectively; it cannot carry a
# user-authored blob claiming that two executions found the same thing.
SEMANTIC_PROJECTION_ADAPTERS = MappingProxyType(
    {
        ShadowScenario.MEMOIZED_READER: "memo-observer-output-v3",
        ShadowScenario.EXECUTED_ROLE_GATE: "role-gate-execution-v3",
        ShadowScenario.COMPACT_TRANSPORT: "compact-transport-manifest-v3",
        ShadowScenario.GROUPED_PROBES: "grouped-probes-result-v3",
        ShadowScenario.EXTENDED_REVIEW_ROUTE: "extended-review-receipt-v3",
        ShadowScenario.REDO_REVIEW_ROUTE: "redo-review-receipt-v3",
        ShadowScenario.LATEST_REVIEW_ROUTE: "latest-review-receipt-v3",
        ShadowScenario.DETERMINISTIC_NODE_REUSE: "node-gate-output-v3",
    }
)
SEMANTIC_PROJECTION_ALLOWED_ADAPTERS = MappingProxyType(
    {
        scenario: frozenset({adapter})
        for scenario, adapter in SEMANTIC_PROJECTION_ADAPTERS.items()
    }
    | {
        ShadowScenario.EXECUTED_ROLE_GATE: frozenset(
            {
                "role-gate-execution-v3",
                "role-gate-fixture-v3",
            }
        ),
        ShadowScenario.COMPACT_TRANSPORT: frozenset(
            {
                "compact-transport-manifest-v3",
                "compact-transport-index-v3",
            }
        ),
    }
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


ROLE_D2_COMMITTED_B0_REPORT_SCHEMA = "role-d2-committed-b0-v1"
ROLE_D2_COMMITTED_B0_MARKER = "role-d2-committed-b0-marker-v1"
ROLE_D2_TRUSTED_GIT_EXECUTABLE = Path("/usr/bin/git")
GENERIC_B0_INVENTORY_REPORT_SCHEMA = "optimization-shadow-generic-b0-inventory-v1"
GENERIC_B0_INVENTORY_MARKER = "optimization-shadow-generic-b0-inventory-marker-v1"
# A B0 declaration is embedded only in the immutable lifecycle implementation
# report.  These literal delimiters are intentionally scenario-neutral: the
# role proof validates the enclosed declaration's role-specific adapter, seed,
# routes, and prospective action plans after extracting it.
OPTIMIZATION_SHADOW_B0_MARKER_BEGIN = "<!-- optimization-shadow-b0-v1:start -->"
OPTIMIZATION_SHADOW_B0_MARKER_END = "<!-- optimization-shadow-b0-v1:end -->"
GENERIC_B0_INVENTORY_MARKER_BEGIN = (
    "<!-- optimization-shadow-generic-b0-inventory-v1:start -->"
)
GENERIC_B0_INVENTORY_MARKER_END = (
    "<!-- optimization-shadow-generic-b0-inventory-v1:end -->"
)
_ROLE_D2_LIFECYCLE_REPORT_PATH = re.compile(
    r"^docs/impl-guides/(?:[A-Za-z0-9][A-Za-z0-9._-]*/)*[A-Za-z0-9][A-Za-z0-9._-]*-impl-report-[0-9]{8}-[0-9]{4}\.md$"
)
GENERIC_B0_INVENTORY_SCENARIOS = tuple(
    scenario
    for scenario in ShadowScenario
    if scenario is not ShadowScenario.EXECUTED_ROLE_GATE
)
GENERIC_B0_INVENTORY_SCENARIO_IDS = tuple(
    scenario.value for scenario in GENERIC_B0_INVENTORY_SCENARIOS
)


class CommittedB0DeclarationProof:
    """Issuer-created, process-local proof of one immutable committed B0 marker."""

    __slots__ = ("_issuer", "__weakref__")

    def __new__(cls, issuer: object) -> CommittedB0DeclarationProof:
        if issuer is not _ROLE_D2_B0_PROOF_ISSUER:
            raise TypeError("committed B0 proofs are protected-verifier-issued only")
        return super().__new__(cls)

    def __init__(self, issuer: object) -> None:
        self._issuer = issuer

    def __reduce__(self) -> Never:
        raise TypeError("committed B0 proofs cannot be serialized")

    def __reduce_ex__(self, protocol: SupportsIndex) -> Never:
        del protocol
        raise TypeError("committed B0 proofs cannot be serialized")

    def __copy__(self) -> CommittedB0DeclarationProof:
        raise TypeError("committed B0 proofs cannot be copied")

    def __deepcopy__(self, memo: object) -> CommittedB0DeclarationProof:
        del memo
        raise TypeError("committed B0 proofs cannot be copied")


@dataclass(frozen=True)
class _CommittedB0DeclarationProofState:
    """Issuer-local committed B0 facts, never reconstructed from report JSON."""

    root: Path
    git_dir: Path
    report_head: str
    report_head_tree: str
    report_path: str
    report_sha256: str
    declaration_sha256: str
    seed_sha256: str
    action_plan_sha256: tuple[str, str]
    issued_monotonic_ns: int


@dataclass(frozen=True)
class _RoleD2ProofCheckoutBinding:
    """One literal Git directory and worktree for committed-B0 proof reads."""

    root: Path
    git_dir: Path


@dataclass(frozen=True, slots=True)
class GenericB0Inventory:
    """Read-only immutable facts from one committed non-role B0 inventory.

    This is deliberately not an opaque admission proof, a lease, or a runner.
    It gives a later protected verifier only the report binding and the seven
    already-validated scenario-to-declaration digests.  It contains no full
    declaration payload, raw evidence, semantic admission claim, or selector
    decision.
    """

    root: Path
    git_dir: Path
    report_head: str
    report_head_tree: str
    report_path: str
    report_sha256: str
    vector_sha256: str
    declaration_sha256_by_scenario: Mapping[str, str]


_ROLE_D2_B0_PROOF_ISSUER = object()
_ROLE_D2_B0_PROOF_STATES: dict[
    CommittedB0DeclarationProof, _CommittedB0DeclarationProofState
] = {}
_ROLE_D2_B0_PROOF_LEASED: set[CommittedB0DeclarationProof] = set()
_ROLE_D2_B0_PROOF_CONSUMED: set[CommittedB0DeclarationProof] = set()
_ROLE_D2_B0_PROOF_LOCK = threading.Lock()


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


def _validate_observed_costs(value: object, label: str) -> dict[str, int | str]:
    """Validate runner-emitted costs, excluding derived coordination.

    Tokens and money may genuinely be unavailable at this runtime boundary.
    Wall-clock is always locally measurable.  Coordination is deliberately
    absent here and is derived from the closed local action counters below.
    """

    data = _object(value, label, OBSERVED_COST_DIMENSIONS)
    validated: dict[str, int | str] = {}
    for dimension in OBSERVED_COST_DIMENSIONS:
        unavailable = dimension in {"tokens", "money"}
        validated[dimension] = _validate_measurement(
            data[dimension], f"{label}.{dimension}", allow_unavailable=unavailable
        )
    return validated


def _validate_tolerance(
    value: object, label: str, *, dimension: str
) -> dict[str, int | str]:
    """Validate one closed material-regression rule fixed before execution."""

    data = _mapping_copy(value, label)
    kind = _string(data.get("kind"), f"{label}.kind")
    if kind == "unavailable":
        if set(data) != {"kind"}:
            raise ShadowRefused(f"{label}.unavailable has an invalid shape")
        if dimension not in {"tokens", "money"}:
            raise ShadowRefused(f"{label} cannot be unavailable")
        return {"kind": "unavailable"}
    if kind != "delta":
        raise ShadowRefused(f"{label}.kind must be 'unavailable' or 'delta'")
    if set(data) != {"kind", "absolute", "relative_ppm"}:
        raise ShadowRefused(f"{label}.delta has an invalid shape")
    absolute = _integer(data["absolute"], f"{label}.absolute")
    relative_ppm = _integer(data["relative_ppm"], f"{label}.relative_ppm")
    return {
        "kind": "delta",
        "absolute": absolute,
        "relative_ppm": relative_ppm,
    }


def _validate_tolerances(value: object, label: str) -> dict[str, dict[str, int | str]]:
    """Require a rule for every dimension rather than implicit zeroes."""

    data = _object(value, label, COST_DIMENSIONS)
    return {
        dimension: _validate_tolerance(
            data[dimension], f"{label}.{dimension}", dimension=dimension
        )
        for dimension in COST_DIMENSIONS
    }


def _validate_counters(value: object, label: str) -> dict[str, int]:
    data = _object(value, label, COUNTER_KEYS)
    counters = {key: _integer(data[key], f"{label}.{key}") for key in COUNTER_KEYS}
    if counters["retries"] != 0:
        raise ShadowRefused(f"{label}.retries must be zero for one shadow")
    return counters


def _derived_coordination(counters: Mapping[str, object], label: str) -> int:
    """Count local launches/actions from code-owned counter names only.

    The value is not read from a generic cost field.  ``processes`` accounts
    for starts, while the three action counters account for completed,
    abandoned, and cleanup work.  A fresh verifier must rederive the counters
    from its receipts; this transport boundary makes an asserted manual
    coordination value impossible.
    """

    total = 0
    for key in COORDINATION_COUNTER_KEYS:
        value = counters.get(key)
        if type(value) is not int or value < 0:
            raise ShadowRefused(f"{label}.{key} is not a valid coordination counter")
        total += value
    return total


def _materialize_costs(
    observed: Mapping[str, int | str], counters: Mapping[str, object], label: str
) -> dict[str, int | str]:
    """Return the four dimensions with coordination derived, never supplied."""

    return {
        "tokens": observed["tokens"],
        "money": observed["money"],
        "wall_clock_ns": observed["wall_clock_ns"],
        "coordination": _derived_coordination(counters, label),
    }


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


def _validate_semantic_projection_declaration(
    value: object, scenario: ShadowScenario
) -> dict[str, object]:
    """Freeze the code-owned semantic adapter before either arm starts.

    Older envelopes carried an arbitrary base64 JSON object called
    ``semantic_parity``.  Its digest proved only that a caller had copied the
    same assertion twice.  A declaration now selects a closed adapter, while
    each arm can carry only hashes that this module rederives from the actual
    producer output and its observation bindings.
    """

    data = _object(
        value,
        "declaration.semantic_projection",
        ("schema", "adapter", "input"),
    )
    if data["schema"] != SEMANTIC_PROJECTION_SCHEMA:
        raise ShadowRefused(
            "declaration.semantic_projection.schema is not the closed V3 schema"
        )
    adapter = _string(data["adapter"], "declaration.semantic_projection.adapter")
    allowed = SEMANTIC_PROJECTION_ALLOWED_ADAPTERS[scenario]
    if adapter not in allowed:
        raise ShadowRefused(
            "declaration.semantic_projection.adapter is not a closed adapter "
            "for its V3 scenario"
        )
    semantic_input = _validate_semantic_projection_input(data["input"], scenario)
    return {
        "schema": SEMANTIC_PROJECTION_SCHEMA,
        "adapter": adapter,
        "input": semantic_input,
    }


def _transport_request_tuple(value: object, label: str) -> tuple[str, ...]:
    """Validate one exact packet request tuple frozen before either arm.

    A raw transport receipt must never choose its own target.  This is input
    data rather than a semantic claim, but it is still canonical, digest-bound
    and later folded into both immutable action-plan hashes.
    """

    if type(value) is not list or not value:
        raise ShadowRefused(f"{label} must be a non-empty list")
    result: list[str] = []
    for index, raw in enumerate(value):
        request = _string(raw, f"{label}[{index}]")
        if request.count("#") != 1:
            raise ShadowRefused(f"{label}[{index}] is not an exact Markdown ref")
        path, identity = request.split("#", 1)
        if not path.endswith(".md"):
            raise ShadowRefused(f"{label}[{index}] must name a Markdown artifact")
        _safe_repository_path(path, f"{label}[{index}].path")
        if not re.fullmatch(r"(?:IMPL|OP|IV|EFF)-[0-9]+", identity):
            raise ShadowRefused(f"{label}[{index}] has an unsupported identity")
        if request in result:
            raise ShadowRefused(f"{label} must not contain duplicate refs")
        result.append(request)
    return tuple(result)


def transport_action_plan_sha256(route: str, requests: Sequence[str]) -> str:
    """Digest the closed two-command transport plan, not ambient CLI text."""

    return sha256_json(
        {
            "schema": TRANSPORT_ACTION_PLAN_SCHEMA,
            "route": route,
            "commands": ["transport-build", "transport-verify"],
            "index_binding": ["index-tree", "seed-sha256"],
            "requests": list(requests),
        }
    )


def _closed_static_file_bytes(
    relative_path: str,
    expected_sha256: str,
    label: str,
    *,
    canonical_json: bool,
) -> bytes:
    """Read one code-owned fixture byte-for-byte without accepting a redirect.

    The fixture manifests are source inputs to the prospective B0 declaration,
    not target-repository data.  A source edit is therefore a protocol edit: it
    must change the checked-in digest here in the same reviewed change.  JSON
    fixtures may carry one terminal LF in the repository; the declaration
    always carries their canonical no-LF bytes.
    """

    safe_relative = _safe_repository_path(relative_path, f"{label}.path")
    source = Path(__file__).resolve().parents[1] / safe_relative
    try:
        metadata = source.lstat()
        if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISREG(metadata.st_mode):
            raise ShadowRefused(f"{label} is not a regular code-owned file")
        raw = source.read_bytes()
    except ShadowRefused:
        raise
    except OSError as error:
        raise ShadowRefused(f"{label} is unavailable") from error

    if not canonical_json:
        if hashlib.sha256(raw).hexdigest() != _sha(expected_sha256, label):
            raise ShadowRefused(f"{label} does not match its code-owned digest")
        return raw

    try:
        value = load_json_strict(io.StringIO(raw.decode("utf-8", errors="strict")))
        canonical = canonical_json_bytes(_mapping_copy(value, label))
    except (ShadowRefused, UnicodeError) as error:
        raise ShadowRefused(f"{label} is not canonical JSON bytes") from error
    if raw not in {canonical, canonical + b"\n"}:
        raise ShadowRefused(f"{label} is not canonical JSON bytes")
    if hashlib.sha256(canonical).hexdigest() != _sha(expected_sha256, label):
        raise ShadowRefused(f"{label} does not match its code-owned digest")
    return canonical


def static_d2_seed_manifest_bytes(scenario: ShadowScenario) -> bytes:
    """Return one fixed canonical fixture seed for a non-role B0 declaration.

    Only memo, grouped probes, and the three review candidates use this narrow
    static-fixture authority.  Transport, role, and Node keep their existing
    dedicated plan mechanisms; this function intentionally does not generalize
    them or accept a caller-supplied seed path.
    """

    if not isinstance(scenario, ShadowScenario):
        raise ShadowRefused("static D2 seed scenario is not closed")
    try:
        relative_path, expected_sha256 = _STATIC_D2_SEED_MANIFESTS[scenario]
    except KeyError as error:
        raise ShadowRefused("static D2 seed scenario has no closed fixture") from error
    raw = _closed_static_file_bytes(
        relative_path,
        expected_sha256,
        f"{scenario.value} static seed manifest",
        canonical_json=True,
    )
    _validate_seed_manifest(raw)
    return raw


def node_b0_seed_manifest_bytes() -> bytes:
    """Return the one code-owned Node B0 seed, never a caller seed path."""

    raw = _closed_static_file_bytes(
        _NODE_B0_SEED_MANIFEST_PATH,
        _NODE_B0_SEED_MANIFEST_SHA256,
        "Node B0 static seed manifest",
        canonical_json=True,
    )
    _validate_seed_manifest(raw)
    return raw


def node_b0_action_plan_sha256(route: str) -> str:
    """Derive the Node producer's fixed B0 plan for its named consumers only."""

    scenario = ShadowScenario.DETERMINISTIC_NODE_REUSE
    selected = _closed_arm_route(scenario, route)
    try:
        digest = node_action_plan_sha256(selected, list(NODE_B0_CONSUMERS))
    except Exception as error:
        raise ShadowRefused("Node B0 action plan cannot be derived") from error
    return _sha(digest, "Node B0 action plan sha256")


def _closed_static_fixture_seed_sha256(
    scenario: ShadowScenario, seed_sha256: str
) -> str:
    """Require a declaration to carry exactly its code-owned fixture seed."""

    expected = hashlib.sha256(static_d2_seed_manifest_bytes(scenario)).hexdigest()
    declared = _sha(seed_sha256, f"{scenario.value} action-plan seed_sha256")
    if declared != expected:
        raise ShadowRefused(
            f"{scenario.value} declaration seed does not bind its closed fixture"
        )
    return expected


def _closed_arm_route(scenario: ShadowScenario, route: str) -> str:
    """Reject a plan made for any route outside the scenario's two B0 arms."""

    selected = _identifier(route, f"{scenario.value} action-plan route")
    if selected not in SCENARIO_ROUTES[scenario]:
        raise ShadowRefused(f"{scenario.value} action-plan route is not closed")
    return selected


def memoized_reader_action_plan_sha256(route: str, seed_sha256: str) -> str:
    """Hash the one real ``finding_guard check`` plan for each memo arm.

    Both routes are explicit, including the retained full reader.  The
    ``<committed-b0-report-head>`` slot is a fixed
    execution template slot, supplied only by the later verifier-owned checkout
    rather than by B0 Markdown or a shell string.
    """

    scenario = ShadowScenario.MEMOIZED_READER
    selected = _closed_arm_route(scenario, route)
    closed_seed_sha256 = _closed_static_fixture_seed_sha256(scenario, seed_sha256)
    argv = [
        "python3",
        "references/finding_guard.py",
        "check",
        "--root",
        ".",
        "--base",
        _B0_REPORT_HEAD_PLACEHOLDER,
        "--observer-json",
        "--reader-route",
        selected,
    ]
    return sha256_json(
        {
            "argv": argv,
            "base_binding": "committed-b0-report-head",
            "route": selected,
            "schema": MEMOIZED_READER_ACTION_PLAN_SCHEMA,
            "seed_sha256": closed_seed_sha256,
        }
    )


def grouped_probe_action_plan_sha256(route: str, seed_sha256: str) -> str:
    """Hash the fixed managed-probe fixture plan for a grouping arm."""

    scenario = ShadowScenario.GROUPED_PROBES
    selected = _closed_arm_route(scenario, route)
    closed_seed_sha256 = _closed_static_fixture_seed_sha256(scenario, seed_sha256)
    fixture_root = "tests/fixtures/default-optimization-admission-v3/grouped"
    target = f"{fixture_root}/target.txt"
    suite = f"{fixture_root}/grouped_suite.py"
    spec = f"{fixture_root}/{'control.json' if selected == SCENARIO_ROUTES[scenario][0] else 'candidate.json'}"
    fixture_files: list[dict[str, str]] = []
    for path, expected_sha256 in _GROUPED_PROBE_FIXTURE_FILE_SHA256.items():
        raw = _closed_static_file_bytes(
            path,
            expected_sha256,
            f"grouped probe fixture {path}",
            canonical_json=False,
        )
        fixture_files.append({"path": path, "sha256": hashlib.sha256(raw).hexdigest()})
    return sha256_json(
        {
            "fixture": "default-optimization-admission-v3/grouped",
            "fixture_files": fixture_files,
            "managed_probe_argv": ["python3", suite],
            "route": selected,
            "runner_argv": [
                "python3",
                "tools/probe_runner.py",
                "--root",
                ".",
                "--spec",
                spec,
                "--json",
            ],
            "schema": GROUPED_PROBE_ACTION_PLAN_SCHEMA,
            "seed_sha256": closed_seed_sha256,
            "target_path": target,
        }
    )


def _review_fixture_manifest(
    scenario: ShadowScenario, fixture: _ReviewFixtureActionPlan
) -> dict[str, object]:
    """Assert the code-owned fixture identity before hashing its action plan."""

    raw = _closed_static_file_bytes(
        fixture.manifest_path,
        fixture.manifest_sha256,
        f"{scenario.value} review fixture manifest",
        canonical_json=True,
    )
    manifest = _canonical_json_object(raw, f"{scenario.value} review fixture manifest")
    if set(manifest) != {"consumer", "fixture_id", "schema", "sources"}:
        raise ShadowRefused(
            f"{scenario.value} review fixture manifest has an open schema"
        )
    if (
        manifest.get("schema") != "review-shadow-fixture-manifest-v1"
        or manifest.get("fixture_id") != fixture.fixture_id
        or manifest.get("consumer") != fixture.consumer
    ):
        raise ShadowRefused(
            f"{scenario.value} review fixture manifest is not the closed fixture identity"
        )
    sources = manifest.get("sources")
    if type(sources) is not list:
        raise ShadowRefused(f"{scenario.value} review fixture sources are malformed")
    source_paths: list[str] = []
    for index, entry in enumerate(sources):
        data = _object(
            entry,
            f"{scenario.value} review fixture source {index}",
            ("assignments", "classification", "path", "witness_id"),
        )
        path = _safe_repository_path(
            data["path"], f"{scenario.value} review fixture source {index}.path"
        )
        classification = _string(
            data["classification"],
            f"{scenario.value} review fixture source {index}.classification",
        )
        assignments = _mapping_string_list(
            data["assignments"],
            f"{scenario.value} review fixture source {index}.assignments",
        )
        _string(
            data["witness_id"],
            f"{scenario.value} review fixture source {index}.witness_id",
        )
        if classification == "covered":
            expected_assignments = ("C3",)
        elif classification in {"ambiguous", "sensitive"}:
            expected_assignments = ("FULL",)
        else:
            raise ShadowRefused(
                f"{scenario.value} review fixture source {index}.classification is not closed"
            )
        if tuple(assignments) != expected_assignments:
            raise ShadowRefused(
                f"{scenario.value} review fixture source {index}.assignments are not closed"
            )
        source_paths.append(path)
    if tuple(source_paths) != fixture.source_paths:
        raise ShadowRefused(
            f"{scenario.value} review fixture source order is not code-owned"
        )
    return manifest


def _review_delivery_basis(fixture: _ReviewFixtureActionPlan) -> dict[str, object]:
    """Materialize the one all-in receipt basis for the static review fixture.

    Five bytes is deliberately a fixture constant, not a global prompt budget:
    it makes the planner's control/candidate accounting reproducible while the
    later protected verifier still observes both real arms and their semantic
    findings.  Every fixture source appears on a full C1--C5 control route.
    """

    return {
        "candidate_planner_stdout": "included-fixed-point-v1",
        "candidate_receipt": "separate-all-in-v3",
        "control_routes": [
            {"assignments": ["FULL"], "path": path} for path in fixture.source_paths
        ],
        "full_prefix_bytes_per_brief": 5,
        "schema": REVIEW_ROUTE_DELIVERY_BASIS_SCHEMA,
    }


def _review_route_planner_input(
    scenario: ShadowScenario,
    fixture: _ReviewFixtureActionPlan,
    route: str,
    seed_sha256: str,
    *,
    expected_head: str,
) -> dict[str, object]:
    """Derive the only planner stdin for one static review fixture arm.

    ``review_route_plan.py`` consumes stdin, so its argv cannot be the whole
    prospective action.  The planner calls its source digest field ``sha256``;
    every value below is specifically the digest of the staged fixture bytes,
    never the unseeded base.  ``expected_head`` is either the B0 template slot
    when this action is declared or the observed committed B0 head when a raw
    receipt is checked.
    """

    selected = _closed_arm_route(scenario, route)
    _closed_static_fixture_seed_sha256(scenario, seed_sha256)
    if expected_head != _B0_REPORT_HEAD_PLACEHOLDER:
        _sha(
            expected_head,
            f"{scenario.value} review planner expected_head",
            git_object=True,
        )
    manifest = _review_fixture_manifest(scenario, fixture)
    sources = manifest.get("sources")
    if type(sources) is not list:
        raise ShadowRefused(f"{scenario.value} review fixture sources are malformed")
    seed = _validate_seed_manifest(static_d2_seed_manifest_bytes(scenario))
    entries = seed.get("entries")
    if type(entries) is not list or len(entries) != len(sources):
        raise ShadowRefused(
            f"{scenario.value} review seed does not cover its closed fixture"
        )

    planner_sources: list[dict[str, object]] = []
    for index, (raw_source, raw_entry) in enumerate(zip(sources, entries, strict=True)):
        source = _object(
            raw_source,
            f"{scenario.value} review fixture source {index}",
            ("assignments", "classification", "path", "witness_id"),
        )
        entry = _object(
            raw_entry,
            f"{scenario.value} review seed entry {index}",
            ("path", "action", "expected_base_sha256", "staged_b64", "staged_sha256"),
        )
        path = _safe_repository_path(
            source["path"], f"{scenario.value} review fixture source {index}.path"
        )
        if path != entry["path"] or path != fixture.source_paths[index]:
            raise ShadowRefused(
                f"{scenario.value} review seed does not follow its closed fixture order"
            )
        staged_sha256 = _sha(
            entry["staged_sha256"],
            f"{scenario.value} review seed entry {index}.staged_sha256",
        )
        staged = _base64_bytes(
            entry["staged_b64"],
            f"{scenario.value} review seed entry {index}.staged_b64",
        )
        if hashlib.sha256(staged).hexdigest() != staged_sha256:
            raise ShadowRefused(
                f"{scenario.value} review staged source digest is malformed"
            )
        classification = _string(
            source["classification"],
            f"{scenario.value} review fixture source {index}.classification",
        )
        assignments = _mapping_string_list(
            source["assignments"],
            f"{scenario.value} review fixture source {index}.assignments",
        )
        planner_sources.append(
            {
                "assignments": assignments,
                "classification": classification,
                "path": path,
                "sha256": staged_sha256,
            }
        )
    if [source["path"] for source in planner_sources] != list(fixture.source_paths):
        raise ShadowRefused(
            f"{scenario.value} review planner source order is not closed"
        )
    delivery = {
        "control_routes": [
            {"assignments": ["FULL"], "path": path} for path in fixture.source_paths
        ],
        "full_prefix_bytes_per_brief": 5,
    }
    return {
        "consumer": fixture.consumer,
        "delivery": delivery,
        "expected_head": expected_head,
        "expected_paths": list(fixture.source_paths),
        "route": selected,
        "schema": REVIEW_ROUTE_SCHEMA,
        "sources": planner_sources,
    }


def review_route_planner_input(
    scenario: ShadowScenario, route: str, seed_sha256: str
) -> dict[str, object]:
    """Return the code-owned B0 planner stdin with its committed-head slot."""

    if not isinstance(scenario, ShadowScenario):
        raise ShadowRefused("review planner input scenario is not closed")
    try:
        fixture = _REVIEW_FIXTURE_ACTION_PLANS[scenario]
    except KeyError as error:
        raise ShadowRefused("review planner input scenario is not closed") from error
    return _review_route_planner_input(
        scenario,
        fixture,
        route,
        seed_sha256,
        expected_head=_B0_REPORT_HEAD_PLACEHOLDER,
    )


def review_route_action_plan_sha256(
    scenario: ShadowScenario, route: str, seed_sha256: str
) -> str:
    """Hash one closed static review-fixture planner/witness action plan.

    This is not a reviewer and does not turn the witness into a semantic verdict.
    It only freezes the fixture identity, selected route, all-in delivery input,
    and (for redo) the prior-audit byte basis before either arm could run.
    """

    if not isinstance(scenario, ShadowScenario):
        raise ShadowRefused("review action-plan scenario is not closed")
    try:
        fixture = _REVIEW_FIXTURE_ACTION_PLANS[scenario]
    except KeyError as error:
        raise ShadowRefused("review action-plan scenario is not closed") from error
    selected = _closed_arm_route(scenario, route)
    closed_seed_sha256 = _closed_static_fixture_seed_sha256(scenario, seed_sha256)
    if _STATIC_D2_SEED_MANIFESTS[scenario][0] != fixture.seed_path:
        raise ShadowRefused(f"{scenario.value} review seed path is not code-owned")
    planner_input = _review_route_planner_input(
        scenario,
        fixture,
        selected,
        closed_seed_sha256,
        expected_head=_B0_REPORT_HEAD_PLACEHOLDER,
    )
    planner_stdin_sha256 = hashlib.sha256(
        canonical_json_bytes(planner_input)
    ).hexdigest()
    prior_audit: dict[str, str] | None = None
    if fixture.prior_audit_path is not None or fixture.prior_audit_sha256 is not None:
        if fixture.prior_audit_path is None or fixture.prior_audit_sha256 is None:
            raise ShadowRefused(f"{scenario.value} prior-audit basis is incomplete")
        _closed_static_file_bytes(
            fixture.prior_audit_path,
            fixture.prior_audit_sha256,
            f"{scenario.value} prior-audit basis",
            canonical_json=False,
        )
        prior_audit = {
            "path": fixture.prior_audit_path,
            "sha256": fixture.prior_audit_sha256,
        }
    return sha256_json(
        {
            "delivery_basis": _review_delivery_basis(fixture),
            "fixture_id": fixture.fixture_id,
            "planner_argv": ["python3", "tools/review_route_plan.py", "--root", "."],
            "planner_input": planner_input,
            "planner_stdin_sha256": planner_stdin_sha256,
            "prior_audit": prior_audit,
            "route": selected,
            "schema": REVIEW_ROUTE_ACTION_PLAN_SCHEMA,
            "seed_sha256": closed_seed_sha256,
            "witness_argv": [
                "python3",
                "tools/review_shadow_evidence.py",
                "--root",
                ".",
                "--fixture-id",
                fixture.fixture_id,
                "--route",
                selected,
            ],
        }
    )


def _validate_static_fixture_action_plans(
    scenario: ShadowScenario,
    *,
    seed_raw: bytes,
    seed_sha256: str,
    route: Mapping[str, object],
    argv_sha256: Mapping[str, str],
) -> None:
    """Reject caller-selected argv hashes for the five closed fixture scenarios."""

    if scenario not in _STATIC_D2_SEED_MANIFESTS:
        return
    expected_seed = static_d2_seed_manifest_bytes(scenario)
    if (
        seed_raw != expected_seed
        or seed_sha256 != hashlib.sha256(expected_seed).hexdigest()
    ):
        raise ShadowRefused(
            f"{scenario.value} declaration seed does not match its code-owned fixture"
        )
    control = route.get("control")
    candidate = route.get("candidate")
    if type(control) is not str or type(candidate) is not str:
        raise ShadowRefused(f"{scenario.value} declaration route binding is malformed")
    if scenario is ShadowScenario.MEMOIZED_READER:
        expected = {
            "control": memoized_reader_action_plan_sha256(control, seed_sha256),
            "candidate": memoized_reader_action_plan_sha256(candidate, seed_sha256),
        }
    elif scenario is ShadowScenario.GROUPED_PROBES:
        expected = {
            "control": grouped_probe_action_plan_sha256(control, seed_sha256),
            "candidate": grouped_probe_action_plan_sha256(candidate, seed_sha256),
        }
    elif scenario in REVIEW_CONSUMERS:
        expected = {
            "control": review_route_action_plan_sha256(scenario, control, seed_sha256),
            "candidate": review_route_action_plan_sha256(
                scenario, candidate, seed_sha256
            ),
        }
    else:  # pragma: no cover - retained as an explicit closed-set guard.
        raise ShadowRefused(f"{scenario.value} has no code-owned fixture action plan")
    if dict(argv_sha256) != expected:
        raise ShadowRefused(
            f"declaration.argv_sha256 does not bind the closed {scenario.value} action plan"
        )


def _validate_node_b0_action_plans(
    scenario: ShadowScenario,
    *,
    seed_raw: bytes,
    seed_sha256: str,
    route: Mapping[str, object],
    argv_sha256: Mapping[str, str],
) -> None:
    """Bind the Node B0 declaration to its sole seed and two named consumers."""

    if scenario is not ShadowScenario.DETERMINISTIC_NODE_REUSE:
        return
    expected_seed = node_b0_seed_manifest_bytes()
    if (
        seed_raw != expected_seed
        or seed_sha256 != hashlib.sha256(expected_seed).hexdigest()
    ):
        raise ShadowRefused(
            "Node B0 declaration seed does not match its code-owned fixture"
        )
    control = route.get("control")
    candidate = route.get("candidate")
    if type(control) is not str or type(candidate) is not str:
        raise ShadowRefused("Node B0 declaration route binding is malformed")
    expected = {
        "control": node_b0_action_plan_sha256(control),
        "candidate": node_b0_action_plan_sha256(candidate),
    }
    if dict(argv_sha256) != expected:
        raise ShadowRefused(
            "declaration.argv_sha256 does not bind the closed Node B0 action plan"
        )


def _validate_semantic_projection_input(
    value: object, scenario: ShadowScenario
) -> dict[str, object] | None:
    if scenario is not ShadowScenario.COMPACT_TRANSPORT:
        if value is not None:
            raise ShadowRefused(
                "declaration.semantic_projection.input must be null outside compact transport"
            )
        return None
    data = _object(
        value,
        "declaration.semantic_projection.input",
        ("schema", "requests", "sha256"),
    )
    if data["schema"] != TRANSPORT_REQUEST_INPUT_SCHEMA:
        raise ShadowRefused(
            "declaration.semantic_projection.input.schema is not the closed transport input schema"
        )
    requests = _transport_request_tuple(
        data["requests"], "declaration.semantic_projection.input.requests"
    )
    digest = _sha(data["sha256"], "declaration.semantic_projection.input.sha256")
    if digest != sha256_json(
        {"schema": TRANSPORT_REQUEST_INPUT_SCHEMA, "requests": list(requests)}
    ):
        raise ShadowRefused(
            "declaration.semantic_projection.input.sha256 does not bind its requests"
        )
    return {
        "schema": TRANSPORT_REQUEST_INPUT_SCHEMA,
        "requests": list(requests),
        "sha256": digest,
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
    if noise != 0:
        raise ShadowRefused(
            "declaration.primary_metric.noise must be exactly zero for the "
            "one controlled V3 pair"
        )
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


def _result_stderr_raw(result: Mapping[str, object], label: str) -> tuple[bytes, str]:
    """Return the already-digested raw stderr bytes from one validated arm."""

    stderr = result.get("stderr")
    if not isinstance(stderr, Mapping):
        raise ShadowRefused(f"{label}.result.stderr binding is malformed")
    raw_b64 = _string(stderr.get("raw_b64"), f"{label}.result.stderr.raw_b64")
    raw_sha = _sha(stderr.get("raw_sha256"), f"{label}.result.stderr.raw_sha256")
    raw = _base64_bytes(raw_b64, f"{label}.result.stderr.raw_b64")
    if hashlib.sha256(raw).hexdigest() != raw_sha:
        raise ShadowRefused(f"{label}.result.stderr raw binding is malformed")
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


def _role_fixture_action_plan_sha256(
    *,
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    seed_entries: object | None,
    repository_root: Path | None,
    label: str,
) -> str:
    """Derive the V3 role arm's frozen action-plan hash from trusted state."""

    if repository_root is None:
        raise ShadowRefused(
            f"{label}.role fixture adapter requires a trusted repository_root"
        )
    if seed_entries is None:
        raise ShadowRefused(f"{label}.role fixture seed declaration is malformed")
    try:
        binding = _load_role_fixture_plan_binder()(
            root=repository_root,
            route=route,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            seed_sha256=seed_sha256,
            seed_entries=seed_entries,
        )
    except Exception as error:
        raise ShadowRefused(
            f"{label}.role fixture plan binding is malformed: {error}"
        ) from error
    action_plan = getattr(binding, "action_plan_sha256", None)
    return _sha(action_plan, f"{label}.role fixture action-plan SHA")


def _validate_role_fixture_counters(
    counters: Mapping[str, int], gates: Mapping[str, object], label: str
) -> None:
    """Prevent a real dispatcher transcript from being priced as zero work."""

    launched = gates.get("launched")
    if type(launched) is not int:
        raise ShadowRefused(f"{label}.gate_facts launch binding is malformed")
    for key in ("processes", "commands", "actions"):
        if counters.get(key) != launched:
            raise ShadowRefused(
                f"{label}.{key} must equal the observed role gate launches"
            )
    for key in ("aborted_actions", "cleanup_actions"):
        if counters.get(key) != 0:
            raise ShadowRefused(
                f"{label}.{key} must be zero for the closed role fixture"
            )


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
    result: Mapping[str, object],
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    seed_entries: object | None,
    declared_semantic_projection: Mapping[str, object],
    repository_root: Path | None,
    label: str,
) -> int:
    """Derive transport bytes from the canonical context-packet manifest."""

    raw, _ = _result_stdout_raw(result, label)
    payload = _canonical_stdout_json(raw, label)
    adapter = declared_semantic_projection.get("adapter")
    semantic_input = declared_semantic_projection.get("input")
    if adapter == "compact-transport-index-v3":
        if seed_entries is None:
            raise ShadowRefused(f"{label}.transport seed declaration is malformed")
        if repository_root is None:
            raise ShadowRefused(
                f"{label}.transport primary extractor requires a trusted repository_root"
            )
        if not isinstance(semantic_input, Mapping):
            raise ShadowRefused(
                f"{label}.transport primary extractor semantic input is malformed"
            )
        expected_requests = _transport_request_tuple(
            semantic_input.get("requests"),
            f"{label}.transport primary extractor requests",
        )
        try:
            extracted = _load_transport_cost_extractor()(
                payload,
                route=route,
                head=head,
                head_tree=head_tree,
                index_tree=index_tree,
                seed_sha256=seed_sha256,
                seed_entries=seed_entries,
                expected_requests=expected_requests,
                root=repository_root,
            )
        except Exception as error:
            raise ShadowRefused(
                f"{label}.result.stdout transport primary extractor is malformed: {error}"
            ) from error
        data = _object(
            extracted,
            f"{label}.result.stdout transport primary extraction",
            ("transport_bytes",),
        )
        return _integer(
            data["transport_bytes"],
            f"{label}.result.stdout transport primary extraction.transport_bytes",
        )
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
    receipt_keys = expected_keys | {"transport_index_receipt"}
    if set(payload) not in {frozenset(expected_keys), frozenset(receipt_keys)}:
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


def _extract_grouped_fixture_evidence(
    result: Mapping[str, object],
    *,
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    seed_entries: object,
    repository_root: Path,
    label: str,
) -> tuple[int, dict[str, object]]:
    """Read the managed grouped fixture through its false-only adapter."""

    raw, _ = _result_stdout_raw(result, label)
    payload = _canonical_stdout_json(raw, label)
    try:
        extracted = extract_grouped_probe_evidence(
            payload,
            route=route,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            seed_sha256=seed_sha256,
            seed_entries=seed_entries,
            root=repository_root,
        )
    except Exception as error:
        raise ShadowRefused(
            f"{label}.result.stdout grouped fixture evidence is malformed: {error}"
        ) from error
    data = _object(
        extracted,
        f"{label}.result.stdout grouped fixture extraction",
        ("projection", "command_actions", "admission_ready"),
    )
    actions = _integer(
        data["command_actions"], f"{label}.result.stdout.command_actions"
    )
    if (
        _strict_boolean(
            data["admission_ready"],
            f"{label}.result.stdout grouped fixture admission_ready",
        )
        is not False
    ):
        raise ShadowRefused(
            f"{label}.result.stdout grouped fixture attempted public admission"
        )
    return actions, _mapping_copy(
        data["projection"], f"{label}.result.stdout grouped fixture projection"
    )


def _static_review_receipt_basis(
    scenario: ShadowScenario,
    route: str,
    head: str,
    seed_sha256: str,
) -> dict[str, object]:
    """Project a closed review planner input into its observable receipt basis.

    The raw planner protocol does not echo stdin wholesale.  Its route rows and
    normalized delivery input are the exact observable projection of that
    stdin, so compare them to this code-derived basis rather than accepting a
    merely self-consistent arbitrary source inventory.
    """

    try:
        fixture = _REVIEW_FIXTURE_ACTION_PLANS[scenario]
    except KeyError as error:
        raise ShadowRefused(
            "review receipt scenario is not a closed fixture"
        ) from error
    planner_input = _review_route_planner_input(
        scenario,
        fixture,
        route,
        seed_sha256,
        expected_head=head,
    )
    raw_sources = planner_input["sources"]
    if type(raw_sources) is not list:
        raise ShadowRefused("closed review planner input sources are malformed")
    seed = _validate_seed_manifest(static_d2_seed_manifest_bytes(scenario))
    entries = seed.get("entries")
    if type(entries) is not list or len(entries) != len(raw_sources):
        raise ShadowRefused("closed review planner input seed is malformed")
    candidate = route == SCENARIO_ROUTES[scenario][1]
    routes: list[dict[str, object]] = []
    for index, (raw_source, raw_entry) in enumerate(
        zip(raw_sources, entries, strict=True)
    ):
        source = _object(
            raw_source,
            f"closed review planner source {index}",
            ("assignments", "classification", "path", "sha256"),
        )
        entry = _object(
            raw_entry,
            f"closed review planner seed entry {index}",
            ("path", "action", "expected_base_sha256", "staged_b64", "staged_sha256"),
        )
        path = _safe_repository_path(source["path"], f"closed review source {index}")
        digest = _sha(source["sha256"], f"closed review source {index}.sha256")
        staged = _base64_bytes(
            entry["staged_b64"], f"closed review seed entry {index}.staged_b64"
        )
        if (
            entry["path"] != path
            or entry["staged_sha256"] != digest
            or hashlib.sha256(staged).hexdigest() != digest
        ):
            raise ShadowRefused(
                "closed review planner source does not bind staged seed"
            )
        classification = source["classification"]
        assignments = _mapping_string_list(
            source["assignments"], f"closed review source {index}.assignments"
        )
        if not candidate or classification in {"ambiguous", "sensitive"}:
            clusters = list(REVIEW_CLUSTERS)
        elif classification == "covered":
            clusters = assignments
            if fixture.consumer == "latest":
                clusters = [
                    cluster
                    for cluster in REVIEW_CLUSTERS
                    if cluster in {*assignments, "C1", "C2"}
                ]
        else:
            raise ShadowRefused(
                "closed review planner source classification is malformed"
            )
        routes.append(
            {
                "byte_count": len(staged),
                "clusters": clusters,
                "path": path,
                "sha256": digest,
            }
        )
    delivery = planner_input["delivery"]
    if not isinstance(delivery, Mapping):
        raise ShadowRefused("closed review planner delivery input is malformed")
    prefix = _integer(
        delivery.get("full_prefix_bytes_per_brief"),
        "closed review planner delivery prefix",
    )
    return {
        "delivery_input": {
            "control_routes": [
                {"assignments": list(REVIEW_CLUSTERS), "path": row["path"]}
                for row in routes
            ],
            "full_prefix_bytes_per_brief": prefix,
        },
        "planner_input": planner_input,
        "routes": routes,
    }


def _extract_review_route_bytes(
    result: Mapping[str, object],
    scenario: ShadowScenario,
    route: str,
    head: str,
    seed_sha256: str,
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
    static_basis = _static_review_receipt_basis(scenario, route, head, seed_sha256)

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
    expected_routes = static_basis["routes"]
    if routes != expected_routes:
        raise ShadowRefused(
            f"{label}.result.stdout review routes do not bind the closed planner input"
        )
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
    expected_delivery_input = static_basis["delivery_input"]
    if delivery_input != expected_delivery_input:
        raise ShadowRefused(
            f"{label}.result.stdout delivery input does not bind the closed planner input"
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
    declared_semantic_projection: Mapping[str, object],
    repository_root: Path | None,
    label: str,
) -> tuple[int, str | None, tuple[str, str] | None, tuple[str, str, str] | None]:
    """Dispatch only to the closed producer parser for the selected scenario."""

    if scenario is ShadowScenario.MEMOIZED_READER:
        value, ordinary = _extract_memo_parser_calls(result, label)
        return value, ordinary, None, None
    if scenario is ShadowScenario.EXECUTED_ROLE_GATE:
        if declared_semantic_projection.get("adapter") == "role-gate-fixture-v3":
            raw, _raw_sha = _result_stdout_raw(result, label)
            stderr, _stderr_sha = _result_stderr_raw(result, label)
            exit_code = result.get("exit_code")
            if type(exit_code) is not int:
                raise ShadowRefused(f"{label}.result exit binding is malformed")
            if repository_root is None or seed_entries is None:
                raise ShadowRefused(
                    f"{label}.role fixture primary extractor requires a trusted root and seed"
                )
            try:
                _load_role_fixture_projector()(
                    raw,
                    stderr,
                    exit_code,
                    root=repository_root,
                    route=route,
                    head=head,
                    head_tree=head_tree,
                    index_tree=index_tree,
                    seed_sha256=seed_sha256,
                    seed_entries=seed_entries,
                )
            except Exception as error:
                raise ShadowRefused(
                    f"{label}.role fixture primary evidence is malformed: {error}"
                ) from error
        return _extract_role_gate_actions(result, gates, label), None, None, None
    if scenario is ShadowScenario.COMPACT_TRANSPORT:
        return (
            _extract_transport_bytes(
                result,
                route,
                head,
                head_tree,
                index_tree,
                seed_sha256,
                seed_entries,
                declared_semantic_projection,
                repository_root,
                label,
            ),
            None,
            None,
            None,
        )
    if scenario is ShadowScenario.GROUPED_PROBES:
        if repository_root is not None and seed_entries is not None:
            actions, _projection = _extract_grouped_fixture_evidence(
                result,
                route=route,
                head=head,
                head_tree=head_tree,
                index_tree=index_tree,
                seed_sha256=seed_sha256,
                seed_entries=seed_entries,
                repository_root=repository_root,
                label=label,
            )
            return actions, None, None, None
        return _extract_grouped_probe_actions(result, route, label), None, None, None
    if scenario in REVIEW_CONSUMERS:
        value, delivery_input_sha, source_inventory_sha = _extract_review_route_bytes(
            result, scenario, route, head, seed_sha256, label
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


def _semantic_projection_components(
    scenario: ShadowScenario,
    result: Mapping[str, object],
    *,
    adapter: str,
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    seed_entries: object | None,
    semantic_input: object | None,
    node_receipt_bindings: tuple[str, str, str] | None,
    repository_root: Path | None,
    label: str,
) -> tuple[dict[str, object], bool]:
    """Derive the scenario's semantic comparison projection from raw evidence.

    This is deliberately an extension point, but not a trust hook: an adapter
    gets the already validated producer stream and returns a canonical mapping
    computed from it.  The arm envelope carries only the resulting hashes and
    a hard-negative ``admission_ready`` marker.  No generic adapter may make a
    serialized receipt admission-capable: even a complete code-derived
    projection is preliminary evidence for the fresh protected verifier.
    """

    raw, _raw_sha = _result_stdout_raw(result, label)
    exit_code = result.get("exit_code")
    if type(exit_code) is not int:
        raise ShadowRefused(f"{label}.result exit binding is malformed")
    if scenario is ShadowScenario.MEMOIZED_READER:
        try:
            ordinary, _parser_calls = split_optimization_observer_output(
                raw.decode("utf-8", errors="strict")
            )
        except (UnicodeError, ValueError, RuntimeError) as error:
            raise ShadowRefused(
                f"{label}.result.stdout has a malformed memo observer record"
            ) from error
        stderr = result.get("stderr")
        if not isinstance(stderr, Mapping):
            raise ShadowRefused(f"{label}.result.stderr binding is malformed")
        stderr_normalized = _sha(
            stderr.get("normalized_sha256"),
            f"{label}.result.stderr.normalized_sha256",
        )
        return (
            {
                "exit_code": exit_code,
                "stderr_normalized_sha256": stderr_normalized,
                "stdout_observer_stripped_sha256": hashlib.sha256(
                    normalize_output(ordinary.encode("utf-8"))
                ).hexdigest(),
            },
            False,
        )
    if scenario is ShadowScenario.EXECUTED_ROLE_GATE:
        if adapter == "role-gate-fixture-v3":
            stderr, _stderr_sha = _result_stderr_raw(result, label)
            if repository_root is None or seed_entries is None:
                raise ShadowRefused(
                    f"{label}.role fixture semantic adapter requires a trusted root and seed"
                )
            try:
                projected = _load_role_fixture_projector()(
                    raw,
                    stderr,
                    exit_code,
                    root=repository_root,
                    route=route,
                    head=head,
                    head_tree=head_tree,
                    index_tree=index_tree,
                    seed_sha256=seed_sha256,
                    seed_entries=seed_entries,
                )
            except Exception as error:
                raise ShadowRefused(
                    f"{label}.result role fixture semantic adapter is malformed: {error}"
                ) from error
            projection = _canonical_json_object(
                projected, f"{label}.result role fixture semantic projection"
            )
            if canonical_json_bytes(projection) != projected:
                raise ShadowRefused(
                    f"{label}.result role fixture semantic projection is not canonical"
                )
            # A serialized envelope can preserve this exact raw transcript as
            # useful evidence, but it cannot prove that the bytes came from a
            # fresh dispatcher launch.  Only the same-process direct-capture
            # comparator below may add that issuer-bound fact.
            return projection, False
        # Gate choice is intentionally the thing under test, so it cannot be
        # part of equivalence. The ordinary dispatcher adapter has only the
        # process outcome and remains evidence-only.  The static fixture
        # adapter also remains false in generic JSON; its direct capture proof
        # is intentionally unavailable at this serialization boundary.
        return ({"exit_code": exit_code}, False)
    if scenario is ShadowScenario.COMPACT_TRANSPORT:
        payload = _canonical_stdout_json(raw, label)
        if not isinstance(semantic_input, Mapping):
            raise ShadowRefused(
                f"{label}.transport semantic projection input is malformed"
            )
        expected_requests_value = semantic_input.get("requests")
        expected_requests = _transport_request_tuple(
            expected_requests_value,
            f"{label}.transport semantic projection input.requests",
        )
        payload_requests = _mapping_string_list(
            payload.get("requests"), f"{label}.result.stdout.requests"
        )
        if tuple(payload_requests) != expected_requests:
            raise ShadowRefused(
                f"{label}.result.stdout transport requests differ from the frozen declaration"
            )
        if adapter == "compact-transport-index-v3":
            if seed_entries is None:
                raise ShadowRefused(
                    f"{label}.transport semantic projection seed is malformed"
                )
            if repository_root is None:
                raise ShadowRefused(
                    f"{label}.transport semantic adapter requires a trusted repository_root"
                )
            try:
                extracted = _load_transport_projection_extractor()(
                    payload,
                    route=route,
                    head=head,
                    head_tree=head_tree,
                    index_tree=index_tree,
                    seed_sha256=seed_sha256,
                    seed_entries=seed_entries,
                    expected_requests=expected_requests,
                    root=repository_root,
                )
            except Exception as error:
                raise ShadowRefused(
                    f"{label}.result.stdout transport semantic adapter is malformed: {error}"
                ) from error
            extracted_data = _object(
                extracted,
                f"{label}.result.stdout transport semantic adapter",
                ("projection", "replay_ready"),
            )
            projection = _mapping_copy(
                extracted_data["projection"],
                f"{label}.result.stdout transport semantic projection",
            )
            replay_ready = _strict_boolean(
                extracted_data["replay_ready"],
                f"{label}.result.stdout transport semantic adapter.replay_ready",
            )
            if replay_ready is not True:
                raise ShadowRefused(
                    f"{label}.result.stdout transport semantic adapter did not "
                    "complete its protected replay"
                )
            return projection, False
        if adapter != "compact-transport-manifest-v3":
            raise ShadowRefused(f"{label}.transport semantic adapter is not closed")
        return (
            {
                "commit": _sha(
                    payload.get("commit"),
                    f"{label}.result.stdout.commit",
                    git_object=True,
                ),
                "full_read_paths": _mapping_string_list(
                    payload.get("full_read_paths"),
                    f"{label}.result.stdout.full_read_paths",
                ),
                "requests": payload_requests,
            },
            False,
        )
    if scenario is ShadowScenario.GROUPED_PROBES:
        if repository_root is not None and seed_entries is not None:
            _actions, projection = _extract_grouped_fixture_evidence(
                result,
                route=route,
                head=head,
                head_tree=head_tree,
                index_tree=index_tree,
                seed_sha256=seed_sha256,
                seed_entries=seed_entries,
                repository_root=repository_root,
                label=label,
            )
            return projection, False
        payload = _canonical_stdout_json(raw, label)
        success = _strict_boolean(
            payload.get("success"), f"{label}.result.stdout.success"
        )
        # These are closed fields of the real probe result.  Candidate route
        # selection itself is intentionally excluded; its projection remains
        # evidence-only even when a future adapter validates more mutations.
        return (
            {
                "errors": payload.get("errors"),
                "plan_errors": payload.get("plan_errors"),
                "results": payload.get("results"),
                "success": success,
            },
            False,
        )
    if scenario in REVIEW_CONSUMERS:
        consumer = REVIEW_CONSUMERS[scenario]
        return ({"consumer": consumer, "head": head}, False)
    if scenario is ShadowScenario.DETERMINISTIC_NODE_REUSE:
        if node_receipt_bindings is None:
            raise ShadowRefused(f"{label}.Node semantic projection is malformed")
        binding_sha, output_sha, _argv_sha = node_receipt_bindings
        return (
            {
                "binding_sha256": binding_sha,
                "output_sha256": output_sha,
            },
            False,
        )
    raise ShadowRefused(f"{label} has no closed semantic projection adapter")


def _semantic_projection_binding(
    *,
    adapter: str,
    scenario: ShadowScenario,
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    raw_sha256: str,
) -> str:
    """Bind a projection to the exact raw stream and observed checkout facts."""

    return sha256_json(
        {
            "adapter": adapter,
            "head": head,
            "head_tree": head_tree,
            "index_tree": index_tree,
            "raw_sha256": raw_sha256,
            "route": route,
            "scenario": scenario.value,
            "seed_sha256": seed_sha256,
        }
    )


def _validate_semantic_projection_arm(
    value: object,
    label: str,
    *,
    scenario: ShadowScenario,
    declared_projection: Mapping[str, object],
    result: Mapping[str, object],
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    seed_entries: object | None,
    node_receipt_bindings: tuple[str, str, str] | None,
    repository_root: Path | None,
) -> dict[str, object]:
    """Reject caller-authored semantic JSON and rederive both receipt hashes."""

    receipt = _object(
        value,
        f"{label}.semantic_projection",
        (
            "schema",
            "adapter",
            "binding_sha256",
            "projection_sha256",
            "admission_ready",
        ),
    )
    if receipt["schema"] != SEMANTIC_PROJECTION_SCHEMA:
        raise ShadowRefused(f"{label}.semantic_projection.schema is not closed")
    adapter = _string(receipt["adapter"], f"{label}.semantic_projection.adapter")
    declared_adapter = declared_projection.get("adapter")
    if type(declared_adapter) is not str or adapter != declared_adapter:
        raise ShadowRefused(
            f"{label}.semantic_projection.adapter does not match the prospective declaration"
        )
    raw, raw_sha = _result_stdout_raw(result, label)
    # Read ``raw`` above so a future adapter cannot accidentally accept a
    # detached digest.  The current adapters consume it through ``result``.
    del raw
    projection, derived_admission_ready = _semantic_projection_components(
        scenario,
        result,
        adapter=adapter,
        route=route,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        seed_sha256=seed_sha256,
        seed_entries=seed_entries,
        semantic_input=declared_projection.get("input"),
        node_receipt_bindings=node_receipt_bindings,
        repository_root=repository_root,
        label=label,
    )
    projection = _mapping_copy(projection, f"{label}.semantic projection")
    expected_binding = _semantic_projection_binding(
        adapter=adapter,
        scenario=scenario,
        route=route,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        seed_sha256=seed_sha256,
        raw_sha256=raw_sha,
    )
    expected_projection = sha256_json(projection)
    binding_sha = _sha(
        receipt["binding_sha256"], f"{label}.semantic_projection.binding_sha256"
    )
    projection_sha = _sha(
        receipt["projection_sha256"],
        f"{label}.semantic_projection.projection_sha256",
    )
    if binding_sha != expected_binding:
        raise ShadowRefused(
            f"{label}.semantic_projection.binding_sha256 is not code-derived"
        )
    if projection_sha != expected_projection:
        raise ShadowRefused(
            f"{label}.semantic_projection.projection_sha256 is not code-derived"
        )
    stated_ready = _strict_boolean(
        receipt["admission_ready"],
        f"{label}.semantic_projection.admission_ready",
    )
    if stated_ready is not False:
        raise ShadowRefused(f"{label}.semantic_projection must remain evidence-only")
    if derived_admission_ready is not False:
        raise ShadowRefused(
            f"{label}.semantic_projection adapter attempted public admission"
        )
    return {
        "schema": SEMANTIC_PROJECTION_SCHEMA,
        "adapter": adapter,
        "binding_sha256": binding_sha,
        "projection_sha256": projection_sha,
        "admission_ready": False,
    }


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
    declared_semantic_projection: Mapping[str, object],
    repository_root: Path | None,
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
        "semantic_projection",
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
    role_fixture_adapter = (
        scenario is ShadowScenario.EXECUTED_ROLE_GATE
        and declared_semantic_projection.get("adapter") == "role-gate-fixture-v3"
    )
    if role_fixture_adapter:
        expected_action_plan = _role_fixture_action_plan_sha256(
            route=route,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            seed_sha256=seed_sha256,
            seed_entries=seed_entries,
            repository_root=repository_root,
            label=label,
        )
        if argv_digest != expected_action_plan or argv_sha256 != expected_action_plan:
            raise ShadowRefused(
                f"{label}.argv_sha256 does not bind the derived role fixture action plan"
            )
    elif argv_digest != argv_sha256:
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
        declared_semantic_projection,
        repository_root,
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
    if scenario is ShadowScenario.DETERMINISTIC_NODE_REUSE:
        if node_receipt_bindings is None:
            raise ShadowRefused(f"{label}.Node raw-evidence extractor is malformed")
        _binding_sha, _output_sha, plan_argv_sha = node_receipt_bindings
        if plan_argv_sha != argv_digest:
            raise ShadowRefused(
                f"{label}.Node action-plan argv hash does not match its declaration"
            )
    semantic_projection = _validate_semantic_projection_arm(
        arm["semantic_projection"],
        label,
        scenario=scenario,
        declared_projection=declared_semantic_projection,
        result=result,
        route=route,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        seed_sha256=seed_sha256,
        seed_entries=seed_entries,
        node_receipt_bindings=node_receipt_bindings,
        repository_root=repository_root,
    )
    counters = _validate_counters(arm["counters"], f"{label}.counters")
    if role_fixture_adapter:
        _validate_role_fixture_counters(counters, gates, f"{label}.counters")
    observed_costs = _validate_observed_costs(arm["costs"], f"{label}.costs")
    wall_clock = observed_costs["wall_clock_ns"]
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
        "semantic_projection": semantic_projection,
        "primary_evidence": primary_evidence,
        **memo_stdout,
        "started_monotonic_ns": started,
        "ended_monotonic_ns": ended,
        "result": result,
        "counters": counters,
        "costs": observed_costs,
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
            "semantic_projection",
            "comparison",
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
    semantic_projection = _validate_semantic_projection_declaration(
        declaration["semantic_projection"], scenario
    )
    if scenario is ShadowScenario.COMPACT_TRANSPORT:
        transport_input = semantic_projection["input"]
        if not isinstance(transport_input, Mapping):
            raise ShadowRefused("compact transport semantic input is malformed")
        requests = transport_input.get("requests")
        if type(requests) is not list or any(
            type(item) is not str for item in requests
        ):
            raise ShadowRefused(
                "compact transport semantic input requests are malformed"
            )
        for arm_name, route_name in route.items():
            if arm_name == "sha256":
                continue
            if arm_name not in {"control", "candidate"} or type(route_name) is not str:
                raise ShadowRefused("compact transport route binding is malformed")
            expected_argv = transport_action_plan_sha256(route_name, requests)
            if argv_sha256[arm_name] != expected_argv:
                raise ShadowRefused(
                    "declaration.argv_sha256 does not bind the frozen compact "
                    f"transport request tuple for {arm_name}"
                )
    _validate_static_fixture_action_plans(
        scenario,
        seed_raw=seed_raw,
        seed_sha256=seed_sha256,
        route=route,
        argv_sha256=argv_sha256,
    )
    _validate_node_b0_action_plans(
        scenario,
        seed_raw=seed_raw,
        seed_sha256=seed_sha256,
        route=route,
        argv_sha256=argv_sha256,
    )
    if declaration["comparison"] != COMPARISON_SCHEMA:
        raise ShadowRefused("declaration.comparison is not the closed cost comparator")
    tolerances = _validate_tolerances(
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
        "semantic_projection": semantic_projection,
        "comparison": COMPARISON_SCHEMA,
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
    value: object,
    scenario: ShadowScenario,
    declaration: Mapping[str, object],
    *,
    repository_root: Path | None,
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
    declared_semantic_projection = declaration["semantic_projection"]
    if not isinstance(declared_semantic_projection, Mapping):
        raise ShadowRefused("declaration semantic projection binding is malformed")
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
        declared_semantic_projection=declared_semantic_projection,
        repository_root=repository_root,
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
        declared_semantic_projection=declared_semantic_projection,
        repository_root=repository_root,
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
    control_projection = control["semantic_projection"]
    candidate_projection = candidate["semantic_projection"]
    if not isinstance(control_projection, Mapping) or not isinstance(
        candidate_projection, Mapping
    ):
        raise ShadowRefused("arm semantic projection binding is malformed")
    if control_projection.get("adapter") != candidate_projection.get(
        "adapter"
    ) or control_projection.get("projection_sha256") != candidate_projection.get(
        "projection_sha256"
    ):
        raise ShadowRefused("control and candidate semantic projections differ")
    declared_tolerances = declaration["tolerances"]
    if not isinstance(declared_tolerances, Mapping):
        raise ShadowRefused("declaration cost bindings are malformed")
    for arm_name, arm_value in (("control", control), ("candidate", candidate)):
        arm_costs = arm_value["costs"]
        if not isinstance(arm_costs, Mapping):
            raise ShadowRefused(f"{arm_name} arm cost binding is malformed")
        for dimension in COST_DIMENSIONS:
            rule = declared_tolerances.get(dimension)
            if not isinstance(rule, Mapping):
                raise ShadowRefused("declaration cost rule is malformed")
            declared_unavailable = rule.get("kind") == "unavailable"
            if dimension == "coordination":
                if declared_unavailable:
                    raise ShadowRefused(
                        "coordination cannot be unavailable in a V3 observation"
                    )
                continue
            if declared_unavailable != (arm_costs[dimension] == "unavailable"):
                raise ShadowRefused(
                    f"{arm_name} arm {dimension} availability differs from declaration"
                )
    overhead = _object(
        observation["overhead"], "observation.overhead", ("candidate_attributed",)
    )
    candidate_attributed = _object(
        overhead["candidate_attributed"],
        "observation.overhead.candidate_attributed",
        ("counters", "costs"),
    )
    overhead_counters = _validate_counters(
        candidate_attributed["counters"],
        "observation.overhead.candidate_attributed.counters",
    )
    if (
        scenario is ShadowScenario.EXECUTED_ROLE_GATE
        and declared_semantic_projection.get("adapter") == "role-gate-fixture-v3"
        and any(value != 0 for value in overhead_counters.values())
    ):
        raise ShadowRefused(
            "role fixture candidate-attributed overhead must be zero; "
            "dispatcher launches are bound to the arm transcript"
        )
    overhead_observed_costs = _validate_observed_costs(
        candidate_attributed["costs"],
        "observation.overhead.candidate_attributed.costs",
    )
    for dimension in COST_DIMENSIONS:
        rule = declared_tolerances.get(dimension)
        if not isinstance(rule, Mapping):
            raise ShadowRefused("declaration cost rule is malformed")
        declared_unavailable = rule.get("kind") == "unavailable"
        if dimension == "coordination":
            if declared_unavailable:
                raise ShadowRefused(
                    "coordination cannot be unavailable in a V3 observation"
                )
            continue
        if declared_unavailable != (
            overhead_observed_costs[dimension] == "unavailable"
        ):
            raise ShadowRefused(
                f"candidate-attributed overhead {dimension} availability differs from declaration"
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
        "overhead": {
            "candidate_attributed": {
                "counters": overhead_counters,
                "costs": overhead_observed_costs,
            }
        },
        "cleanup": cleanup,
    }


def validate_envelope(
    value: object,
    *,
    expected_declaration_sha256: str | None = None,
    repository_root: Path | None = None,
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
    trusted_root: Path | None = None
    if repository_root is not None:
        trusted_root = _worktree_root(repository_root)
    observation = _validate_observation(
        envelope["observation"],
        scenario,
        declaration,
        repository_root=trusted_root,
    )
    return {
        "schema": SCHEMA,
        "scenario": scenario.value,
        "declaration": declaration,
        "observation": observation,
    }


def _relative_allowance(control: int, relative_ppm: int) -> int:
    """Ceiling ``control * ppm / 1_000_000`` without float rounding."""

    numerator = control * relative_ppm
    return (numerator + RELATIVE_PPM_DENOMINATOR - 1) // RELATIVE_PPM_DENOMINATOR


def _compare_validated_envelope(envelope: Mapping[str, object]) -> dict[str, object]:
    """Evaluate only the fixed economics facts of a validated envelope.

    The result is deliberately *not* an admission, selector, or default
    decision.  A fresh protected verifier still owns semantic verification,
    Git provenance, and any later selector-only change.  This deterministic
    comparison merely makes its cost rule replayable instead of interpreting
    prose or a manually typed coordination number.
    """

    declaration = envelope.get("declaration")
    observation = envelope.get("observation")
    if not isinstance(declaration, Mapping) or not isinstance(observation, Mapping):
        raise ShadowRefused("validated envelope bindings are malformed")
    if declaration.get("comparison") != COMPARISON_SCHEMA:
        raise ShadowRefused("validated envelope has no closed cost comparator")
    primary_metric = declaration.get("primary_metric")
    tolerances = declaration.get("tolerances")
    arms = observation.get("arms")
    overhead = observation.get("overhead")
    if not all(
        isinstance(value, Mapping)
        for value in (primary_metric, tolerances, arms, overhead)
    ):
        raise ShadowRefused("validated comparison bindings are malformed")
    primary_metric = cast(Mapping[str, object], primary_metric)
    tolerances = cast(Mapping[str, object], tolerances)
    arms = cast(Mapping[str, object], arms)
    overhead = cast(Mapping[str, object], overhead)
    if (
        primary_metric.get("noise") != 0
        or primary_metric.get("strictly_lower") is not True
    ):
        raise ShadowRefused(
            "validated comparison has no strict zero-noise primary rule"
        )
    control = arms.get("control")
    candidate = arms.get("candidate")
    candidate_attributed = overhead.get("candidate_attributed")
    if not all(
        isinstance(value, Mapping)
        for value in (control, candidate, candidate_attributed)
    ):
        raise ShadowRefused("validated comparison arm bindings are malformed")
    control = cast(Mapping[str, object], control)
    candidate = cast(Mapping[str, object], candidate)
    candidate_attributed = cast(Mapping[str, object], candidate_attributed)
    control_primary = control.get("primary_evidence")
    candidate_primary = candidate.get("primary_evidence")
    if not isinstance(control_primary, Mapping) or not isinstance(
        candidate_primary, Mapping
    ):
        raise ShadowRefused("validated comparison primary bindings are malformed")
    control_value = _integer(control_primary.get("value"), "control primary value")
    candidate_value = _integer(
        candidate_primary.get("value"), "candidate primary value"
    )
    primary_pass = candidate_value < control_value

    control_observed_costs = control.get("costs")
    candidate_observed_costs = candidate.get("costs")
    overhead_observed_costs = candidate_attributed.get("costs")
    control_counters = control.get("counters")
    candidate_counters = candidate.get("counters")
    overhead_counters = candidate_attributed.get("counters")
    if not all(
        isinstance(value, Mapping)
        for value in (
            control_observed_costs,
            candidate_observed_costs,
            overhead_observed_costs,
            control_counters,
            candidate_counters,
            overhead_counters,
        )
    ):
        raise ShadowRefused("validated comparison cost bindings are malformed")
    control_costs = _materialize_costs(
        cast(Mapping[str, int | str], control_observed_costs),
        cast(Mapping[str, object], control_counters),
        "control counters",
    )
    candidate_costs = _materialize_costs(
        cast(Mapping[str, int | str], candidate_observed_costs),
        cast(Mapping[str, object], candidate_counters),
        "candidate counters",
    )
    overhead_costs = _materialize_costs(
        cast(Mapping[str, int | str], overhead_observed_costs),
        cast(Mapping[str, object], overhead_counters),
        "candidate-attributed overhead counters",
    )
    dimensions: dict[str, dict[str, object]] = {}
    cost_pass = True
    for dimension in COST_DIMENSIONS:
        rule = tolerances.get(dimension)
        if not isinstance(rule, Mapping):
            raise ShadowRefused(
                f"validated comparison rule for {dimension} is malformed"
            )
        kind = rule.get("kind")
        control_cost = control_costs.get(dimension)
        candidate_cost = candidate_costs.get(dimension)
        overhead_cost = overhead_costs.get(dimension)
        if kind == "unavailable":
            if (
                control_cost != "unavailable"
                or candidate_cost != "unavailable"
                or overhead_cost != "unavailable"
            ):
                raise ShadowRefused(
                    f"validated comparison {dimension} availability is malformed"
                )
            dimensions[dimension] = {
                "kind": "unavailable",
                "status": "unavailable",
            }
            continue
        if kind != "delta":
            raise ShadowRefused(f"validated comparison {dimension} rule is malformed")
        if not all(
            type(value) is int and value >= 0
            for value in (control_cost, candidate_cost, overhead_cost)
        ):
            raise ShadowRefused(f"validated comparison {dimension} cost is malformed")
        numeric_control = _integer(control_cost, f"{dimension} control cost")
        numeric_candidate = _integer(candidate_cost, f"{dimension} candidate cost")
        numeric_overhead = _integer(overhead_cost, f"{dimension} overhead cost")
        absolute = _integer(rule.get("absolute"), f"{dimension} absolute tolerance")
        relative_ppm = _integer(
            rule.get("relative_ppm"), f"{dimension} relative ppm tolerance"
        )
        allowed = max(absolute, _relative_allowance(numeric_control, relative_ppm))
        candidate_total = numeric_candidate + numeric_overhead
        delta = candidate_total - numeric_control
        passed = delta <= allowed
        cost_pass = cost_pass and passed
        dimensions[dimension] = {
            "kind": "delta",
            "control": numeric_control,
            "candidate": numeric_candidate,
            "candidate_attributed_overhead": numeric_overhead,
            "candidate_total": candidate_total,
            "delta": delta,
            "allowed": allowed,
            "passed": passed,
        }

    control_projection = control.get("semantic_projection")
    candidate_projection = candidate.get("semantic_projection")
    if not isinstance(control_projection, Mapping) or not isinstance(
        candidate_projection, Mapping
    ):
        raise ShadowRefused("validated comparison semantic bindings are malformed")
    projection_equal = control_projection.get("adapter") == candidate_projection.get(
        "adapter"
    ) and control_projection.get("projection_sha256") == candidate_projection.get(
        "projection_sha256"
    )
    if (
        control_projection.get("admission_ready") is not False
        or candidate_projection.get("admission_ready") is not False
    ):
        raise ShadowRefused("validated comparison has a public admission marker")
    mechanical_match = primary_pass and cost_pass and projection_equal
    return {
        "schema": COMPARISON_SCHEMA,
        "decision": (
            PublicEvidenceDecision.PRELIMINARY
            if mechanical_match
            else PublicEvidenceDecision.BLOCKED
        ),
        "mechanical_match": mechanical_match,
        "primary": {
            "control": control_value,
            "candidate": candidate_value,
            "noise": 0,
            "strictly_lower": True,
            "passed": primary_pass,
        },
        "dimensions": dimensions,
        "semantic_projection": {
            "adapter": control_projection.get("adapter"),
            "projection_sha256": control_projection.get("projection_sha256"),
            "equal": projection_equal,
            "admission_ready": False,
        },
    }


def compare_envelope(
    value: object,
    *,
    expected_declaration_sha256: str | None = None,
    repository_root: Path | None = None,
) -> dict[str, object]:
    """Return preliminary mechanical evidence, never an admission decision."""

    return _compare_validated_envelope(
        validate_envelope(
            value,
            expected_declaration_sha256=expected_declaration_sha256,
            repository_root=repository_root,
        )
    )


def _role_d2_trusted_git_executable() -> str:
    """Return the code-owned Git executable for committed-B0 proof reads."""

    try:
        metadata = ROLE_D2_TRUSTED_GIT_EXECUTABLE.lstat()
    except OSError as error:
        raise ShadowRefused(
            "committed B0 trusted Git executable is unavailable"
        ) from error
    if (
        not stat.S_ISREG(metadata.st_mode)
        or ROLE_D2_TRUSTED_GIT_EXECUTABLE.is_symlink()
        or not os.access(ROLE_D2_TRUSTED_GIT_EXECUTABLE, os.X_OK)
    ):
        raise ShadowRefused("committed B0 trusted Git executable is unsafe")
    return str(ROLE_D2_TRUSTED_GIT_EXECUTABLE)


def _role_d2_proof_subprocess_env() -> dict[str, str]:
    """Return the full allowlist environment for immutable B0 proof Git."""

    return {
        "PATH": "/usr/bin:/bin",
        "LC_ALL": "C",
        "LANG": "C",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_ATTR_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_NO_LAZY_FETCH": "1",
        "GIT_NO_REPLACE_OBJECTS": "1",
    }


def _role_d2_proof_bound_git_argv(
    checkout: _RoleD2ProofCheckoutBinding, *arguments: str
) -> list[str]:
    """Build an immutable-Git argv pinned to one proof checkout."""

    return [
        _role_d2_trusted_git_executable(),
        "--no-replace-objects",
        f"--git-dir={checkout.git_dir}",
        f"--work-tree={checkout.root}",
        "-c",
        "core.fsmonitor=false",
        "-c",
        f"core.hooksPath={os.devnull}",
        *arguments,
    ]


def _role_d2_run_proof_git(
    checkout: _RoleD2ProofCheckoutBinding, *arguments: str
) -> subprocess.CompletedProcess[bytes]:
    """Run one proof Git command with no caller-controlled environment."""

    try:
        return subprocess.run(
            _role_d2_proof_bound_git_argv(checkout, *arguments),
            cwd=checkout.root,
            check=False,
            capture_output=True,
            shell=False,
            env=_role_d2_proof_subprocess_env(),
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ShadowRefused("committed B0 Git checkout could not be read") from error


def _role_d2_proof_git_directory(root: Path) -> Path:
    """Resolve a normal or linked-worktree Git dir without Git discovery."""

    marker = root / ".git"
    try:
        marker_mode = marker.lstat().st_mode
    except OSError as error:
        raise ShadowRefused("committed B0 Git marker is unavailable") from error
    if stat.S_ISDIR(marker_mode):
        if marker.is_symlink():
            raise ShadowRefused("committed B0 Git directory is a symlink")
        git_dir = marker
    elif stat.S_ISREG(marker_mode):
        if marker.is_symlink():
            raise ShadowRefused("committed B0 Git marker is a symlink")
        try:
            marker_text = marker.read_bytes().decode("utf-8", errors="strict")
        except (OSError, UnicodeError) as error:
            raise ShadowRefused("committed B0 Git marker is malformed") from error
        lines = marker_text.splitlines()
        if (
            len(lines) != 1
            or marker_text != f"{lines[0]}\n"
            or not lines[0].startswith("gitdir: ")
        ):
            raise ShadowRefused("committed B0 Git marker is malformed")
        location = lines[0].removeprefix("gitdir: ")
        if not location:
            raise ShadowRefused("committed B0 Git marker is malformed")
        git_dir = Path(location)
        if not git_dir.is_absolute():
            git_dir = root / git_dir
    else:
        raise ShadowRefused("committed B0 Git marker is not a file or directory")
    try:
        resolved = git_dir.resolve(strict=True)
        mode = git_dir.lstat().st_mode
    except OSError as error:
        raise ShadowRefused("committed B0 Git directory is unavailable") from error
    if not stat.S_ISDIR(mode) or git_dir.is_symlink() or not resolved.is_dir():
        raise ShadowRefused("committed B0 Git directory is unsafe")
    return resolved


def _role_d2_proof_checkout_binding(root: Path) -> _RoleD2ProofCheckoutBinding:
    """Prove proof Git resolves to the caller's literal target worktree."""

    try:
        target_root = root.resolve(strict=True)
    except OSError as error:
        raise ShadowRefused("committed B0 proof root cannot be resolved") from error
    if target_root.is_symlink() or not target_root.is_dir():
        raise ShadowRefused("committed B0 proof root is not a checkout directory")
    checkout = _RoleD2ProofCheckoutBinding(
        target_root, _role_d2_proof_git_directory(target_root)
    )
    local_worktree = _role_d2_run_proof_git(
        checkout, "config", "--get-all", "core.worktree"
    )
    if local_worktree.returncode == 0:
        raise ShadowRefused("committed B0 local core.worktree is not allowed")
    if local_worktree.returncode != 1:
        raise ShadowRefused("cannot read committed B0 local core.worktree")
    local_bare = _role_d2_run_proof_git(checkout, "config", "--get-all", "core.bare")
    if local_bare.returncode not in {0, 1}:
        raise ShadowRefused("cannot read committed B0 local core.bare")
    if local_bare.returncode == 0 and (
        not local_bare.stdout.splitlines()
        or any(value != b"false" for value in local_bare.stdout.splitlines())
    ):
        raise ShadowRefused("committed B0 local core.bare is not false")
    top_level = _role_d2_run_proof_git(checkout, "rev-parse", "--show-toplevel")
    git_dir = _role_d2_run_proof_git(checkout, "rev-parse", "--absolute-git-dir")
    bare = _role_d2_run_proof_git(checkout, "rev-parse", "--is-bare-repository")
    if (
        top_level.returncode != 0
        or git_dir.returncode != 0
        or bare.returncode != 0
        or top_level.stdout != f"{target_root}\n".encode()
        or git_dir.stdout != f"{checkout.git_dir}\n".encode()
        or bare.stdout != b"false\n"
    ):
        raise ShadowRefused("committed B0 Git worktree binding is not exact")
    return checkout


def _role_d2_proof_git(
    checkout: _RoleD2ProofCheckoutBinding, *arguments: str, label: str
) -> bytes:
    """Read immutable Git objects from an already-bound clean checkout."""

    try:
        completed = _role_d2_run_proof_git(checkout, *arguments)
    except ShadowRefused as error:
        raise ShadowRefused(f"committed B0 {label} could not be read") from error
    if completed.returncode != 0:
        raise ShadowRefused(f"committed B0 {label} is unavailable")
    return completed.stdout


def _role_d2_git_object_text(raw: bytes, label: str) -> str:
    """Accept exactly one immutable Git object digest emitted by Git."""

    try:
        text = raw.decode("ascii", errors="strict")
    except UnicodeError as error:
        raise ShadowRefused(f"committed B0 {label} is malformed") from error
    if not text.endswith("\n") or text.count("\n") != 1:
        raise ShadowRefused(f"committed B0 {label} is malformed")
    return _sha(text[:-1], f"committed B0 {label}", git_object=True)


def _role_d2_lifecycle_b0_path(value: str) -> str:
    """Accept only a verifier-selected implementation-report Markdown path.

    The public lifecycle issuer receives this value directly from the fresh
    protected verifier's lifecycle selection—not from an envelope, raw result,
    marker JSON, or comparator caller.  Keeping it under implementation-guide
    paths and requiring Markdown keeps the disposable fixture report visibly
    distinct from a real lifecycle artifact.
    """

    path = _safe_repository_path(value, "role D2 lifecycle B0 report path")
    if _ROLE_D2_LIFECYCLE_REPORT_PATH.fullmatch(path) is None:
        raise ShadowRefused(
            "role D2 lifecycle B0 report path must name a closed implementation-report Markdown path"
        )
    return path


def _role_d2_committed_b0_report_bytes(
    checkout: _RoleD2ProofCheckoutBinding,
    report_head: str,
    report_path: str,
) -> tuple[str, bytes]:
    """Read only a literal commit blob and prove its index/worktree bytes stay put."""

    literal_head = _sha(report_head, "committed B0 report_head", git_object=True)
    path = _safe_repository_path(report_path, "committed B0 report path")
    _role_d2_proof_git(
        checkout,
        "cat-file",
        "-e",
        f"{literal_head}^{{commit}}",
        label="report commit",
    )
    report_tree = _role_d2_git_object_text(
        _role_d2_proof_git(
            checkout,
            "rev-parse",
            "--verify",
            "--end-of-options",
            f"{literal_head}^{{tree}}",
            label="report tree",
        ),
        "report tree",
    )
    object_spec = f"{literal_head}:{path}"
    _role_d2_proof_git(
        checkout,
        "cat-file",
        "-e",
        "--end-of-options",
        object_spec,
        label="report blob",
    )
    committed = _role_d2_proof_git(
        checkout,
        "show",
        "--no-textconv",
        "--format=",
        "--end-of-options",
        object_spec,
        label="report blob",
    )
    indexed = _role_d2_proof_git(
        checkout,
        "show",
        "--no-textconv",
        "--format=",
        "--end-of-options",
        f":{path}",
        label="report index blob",
    )
    worktree = checkout.root.joinpath(*PurePosixPath(path).parts)
    try:
        mode = worktree.lstat().st_mode
        resolved = worktree.resolve(strict=True)
        resolved.relative_to(checkout.root)
        if not stat.S_ISREG(mode) or worktree.is_symlink():
            raise ShadowRefused("committed B0 report worktree path is not a file")
        working = resolved.read_bytes()
    except ShadowRefused:
        raise
    except (OSError, ValueError) as error:
        raise ShadowRefused(
            "committed B0 report worktree path is unavailable"
        ) from error
    if indexed != committed or working != committed:
        raise ShadowRefused(
            "committed B0 report differs from its literal commit in index/worktree"
        )
    return report_tree, committed


def _role_d2_canonical_marker(raw: bytes) -> dict[str, object]:
    """Decode one strict canonical marker; duplicate keys never overwrite evidence."""

    def pairs_hook(pairs: list[tuple[str, object]]) -> dict[str, object]:
        marker: dict[str, object] = {}
        for key, value in pairs:
            if key in marker:
                raise ShadowRefused(f"committed B0 marker has duplicate key {key!r}")
            marker[key] = value
        return marker

    def reject_constant(value: str) -> Never:
        raise ValueError(f"non-finite JSON number {value!r}")

    try:
        text = raw.decode("utf-8", errors="strict")
        parsed = json.loads(
            text,
            object_pairs_hook=pairs_hook,
            parse_constant=reject_constant,
        )
    except ShadowRefused:
        raise
    except (UnicodeError, ValueError, json.JSONDecodeError) as error:
        raise ShadowRefused("committed B0 marker is not strict JSON") from error
    if type(parsed) is not dict:
        raise ShadowRefused("committed B0 marker must be a JSON object")
    if canonical_json_bytes(parsed) != raw:
        raise ShadowRefused("committed B0 marker is not canonical JSON")
    return parsed


def _role_d2_lifecycle_markdown_marker(raw: bytes) -> bytes:
    """Extract exactly one canonical marker from a committed Markdown report.

    The delimiters and JSON fence are literal so prose, a second marker, a
    loose JSON code block, or an appended reseal cannot silently become B0
    authority.  The enclosed bytes are subsequently checked by
    :func:`_role_d2_canonical_marker`; this function intentionally does not
    parse any other report content.
    """

    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeError as error:
        raise ShadowRefused("committed B0 lifecycle report is not UTF-8") from error
    begin = OPTIMIZATION_SHADOW_B0_MARKER_BEGIN
    end = OPTIMIZATION_SHADOW_B0_MARKER_END
    if text.count(begin) != 1 or text.count(end) != 1:
        raise ShadowRefused("committed B0 lifecycle marker must occur exactly once")
    before, remainder = text.split(begin, 1)
    del before
    opening = "\n```json\n"
    closing = "\n```\n" + end
    if not remainder.startswith(opening):
        raise ShadowRefused("committed B0 lifecycle marker fence is malformed")
    enclosed_and_suffix = remainder[len(opening) :]
    closing_index = enclosed_and_suffix.find(closing)
    if closing_index < 0:
        raise ShadowRefused("committed B0 lifecycle marker fence is malformed")
    marker_text = enclosed_and_suffix[:closing_index]
    suffix = enclosed_and_suffix[closing_index + len(closing) :]
    # A second literal marker was already rejected above.  The exact closer
    # also prevents arbitrary content from being read as part of the marker.
    if not marker_text:
        raise ShadowRefused("committed B0 lifecycle marker fence is malformed")
    del suffix
    return marker_text.encode("utf-8")


def _role_d2_static_seed_and_action_plans(
    capture_api: ModuleType,
) -> tuple[bytes, str, tuple[str, str]]:
    """Read the source-owned static seed and two source-owned action plans."""

    module_file = getattr(capture_api, "__file__", None)
    manifest_name = getattr(capture_api, "ROLE_D2_FIXTURE_SEED_MANIFEST", None)
    action_plan = getattr(capture_api, "role_d2_fixture_action_plan_sha256", None)
    fixture_paths = getattr(capture_api, "ROLE_D2_FIXTURE_PATHS", None)
    if (
        type(module_file) is not str
        or type(manifest_name) is not str
        or not callable(action_plan)
        or type(fixture_paths) is not tuple
    ):
        raise ShadowRefused("role D2 static fixture authority is unavailable")
    manifest_path = Path(module_file).resolve().parents[1] / manifest_name
    try:
        if manifest_path.is_symlink() or not manifest_path.is_file():
            raise ShadowRefused("role D2 static seed is unavailable")
        seed_raw = manifest_path.read_bytes()
    except ShadowRefused:
        raise
    except OSError as error:
        raise ShadowRefused("role D2 static seed is unavailable") from error
    manifest = _validate_seed_manifest(seed_raw)
    entries = manifest.get("entries")
    if (
        type(entries) is not list
        or tuple(
            entry.get("path") if type(entry) is dict else None for entry in entries
        )
        != fixture_paths
    ):
        raise ShadowRefused("role D2 static seed paths are not closed")
    seed_sha256 = hashlib.sha256(seed_raw).hexdigest()
    control_route, candidate_route = SCENARIO_ROUTES[ShadowScenario.EXECUTED_ROLE_GATE]
    try:
        plans = (
            action_plan(control_route, seed_sha256),
            action_plan(candidate_route, seed_sha256),
        )
    except Exception as error:
        raise ShadowRefused("role D2 static action plans are unavailable") from error
    if any(type(plan) is not str or not _SHA256.fullmatch(plan) for plan in plans):
        raise ShadowRefused("role D2 static action plans are malformed")
    return seed_raw, seed_sha256, cast(tuple[str, str], plans)


def _validate_role_d2_committed_b0_marker(
    raw: bytes,
    capture_api: ModuleType,
) -> tuple[str, str, tuple[str, str]]:
    """Validate the one full prospective role declaration sealed in a marker."""

    marker = _object(
        _role_d2_canonical_marker(raw),
        "committed B0 marker",
        ("schema", "marker", "scenario", "declaration"),
    )
    if marker["schema"] != ROLE_D2_COMMITTED_B0_REPORT_SCHEMA:
        raise ShadowRefused("committed B0 marker schema is not closed")
    if marker["marker"] != ROLE_D2_COMMITTED_B0_MARKER:
        raise ShadowRefused("committed B0 marker is not exact")
    if marker["scenario"] != ShadowScenario.EXECUTED_ROLE_GATE.value:
        raise ShadowRefused("committed B0 marker scenario is not the role fixture")
    declaration = _validate_declaration(
        marker["declaration"], ShadowScenario.EXECUTED_ROLE_GATE
    )
    semantic = declaration.get("semantic_projection")
    if (
        not isinstance(semantic, Mapping)
        or semantic.get("adapter") != "role-gate-fixture-v3"
        or semantic.get("input") is not None
    ):
        raise ShadowRefused("committed B0 marker role adapter is not closed")
    seed_raw, seed_sha256, expected_plans = _role_d2_static_seed_and_action_plans(
        capture_api
    )
    seed_b64 = declaration.get("seed_b64")
    if (
        type(seed_b64) is not str
        or _base64_bytes(seed_b64, "committed B0 declaration.seed_b64") != seed_raw
        or declaration.get("seed_sha256") != seed_sha256
    ):
        raise ShadowRefused("committed B0 marker does not bind the static role seed")
    control_route, candidate_route = SCENARIO_ROUTES[ShadowScenario.EXECUTED_ROLE_GATE]
    expected_routes = {
        "control": control_route,
        "candidate": candidate_route,
        "sha256": route_sha256(control_route, candidate_route),
    }
    if declaration.get("route") != expected_routes:
        raise ShadowRefused("committed B0 marker role routes are not closed")
    if declaration.get("argv_sha256") != {
        "control": expected_plans[0],
        "candidate": expected_plans[1],
    }:
        raise ShadowRefused("committed B0 marker role action plans are not closed")
    declaration_sha256 = _sha(
        declaration.get("declaration_sha256"),
        "committed B0 declaration_sha256",
    )
    return declaration_sha256, seed_sha256, expected_plans


def _issue_role_d2_committed_b0_proof(
    *,
    checkout: _RoleD2ProofCheckoutBinding,
    report_head: str,
    report_tree: str,
    report_path: str,
    report_raw: bytes,
    marker_raw: bytes,
) -> CommittedB0DeclarationProof:
    """Issue one opaque proof from one already-read immutable report blob.

    The only caller obtains both ``report_raw`` and ``marker_raw`` from the
    same `_role_d2_committed_b0_report_bytes` result.  Keeping them together
    avoids a second read in which a report could be changed between marker
    validation and proof-state hashing.
    """

    capture_api = _load_role_direct_capture_api()
    declaration_sha256, seed_sha256, action_plans = (
        _validate_role_d2_committed_b0_marker(marker_raw, capture_api)
    )
    proof = CommittedB0DeclarationProof(_ROLE_D2_B0_PROOF_ISSUER)
    _ROLE_D2_B0_PROOF_STATES[proof] = _CommittedB0DeclarationProofState(
        root=checkout.root,
        git_dir=checkout.git_dir,
        report_head=report_head,
        report_head_tree=report_tree,
        report_path=report_path,
        report_sha256=hashlib.sha256(report_raw).hexdigest(),
        declaration_sha256=declaration_sha256,
        seed_sha256=seed_sha256,
        action_plan_sha256=action_plans,
        issued_monotonic_ns=time.monotonic_ns(),
    )
    return proof


def issue_role_d2_committed_b0_proof(
    root: Path,
    report_head: str,
    *,
    report_path: str,
) -> CommittedB0DeclarationProof:
    """Issue a production proof from a protected selected Markdown report.

    This is a protected-verifier entry point.  Its ``report_path``
    is selected by the verifier's closed lifecycle identity before this call;
    it is not accepted by an envelope, raw JSON, a generic comparator, or a
    caller-provided report payload.  The issuer reads only
    ``git show <literal report_head>:<safe path>`` plus matching index and
    worktree bytes, then extracts exactly one fenced canonical marker from
    that immutable Markdown blob.  It never falls back to ``HEAD``.
    """

    if not isinstance(root, Path):
        raise ShadowRefused("committed B0 proof root must be a Path")
    trusted_root = _worktree_root(root)
    checkout = _role_d2_proof_checkout_binding(trusted_root)
    literal_head = _sha(report_head, "committed B0 report_head", git_object=True)
    selected_path = _role_d2_lifecycle_b0_path(report_path)
    report_tree, report_raw = _role_d2_committed_b0_report_bytes(
        checkout, literal_head, selected_path
    )
    return _issue_role_d2_committed_b0_proof(
        checkout=checkout,
        report_head=literal_head,
        report_tree=report_tree,
        report_path=selected_path,
        report_raw=report_raw,
        marker_raw=_role_d2_lifecycle_markdown_marker(report_raw),
    )


def generic_b0_inventory_vector_sha256(
    declarations: Sequence[tuple[str, str]],
) -> str:
    """Hash the one closed, ordered non-role declaration-digest vector.

    This digest is only a compact identity for a committed Markdown marker.
    It does not turn the listed declarations into an observation, an admission,
    a reservation, or a runnable plan.
    """

    pairs: list[tuple[str, str]] = []
    for index, pair in enumerate(declarations):
        if type(pair) is not tuple or len(pair) != 2:
            raise ShadowRefused(
                f"generic B0 inventory vector entry {index} is malformed"
            )
        scenario = _string(pair[0], f"generic B0 inventory vector scenario {index}")
        digest = _sha(
            pair[1], f"generic B0 inventory vector declaration_sha256 {index}"
        )
        pairs.append((scenario, digest))
    if tuple(scenario for scenario, _digest in pairs) != (
        GENERIC_B0_INVENTORY_SCENARIO_IDS
    ):
        raise ShadowRefused(
            "generic B0 inventory vector is not the closed ordered non-role scenario set"
        )
    return sha256_json(
        {
            "schema": GENERIC_B0_INVENTORY_REPORT_SCHEMA,
            "marker": GENERIC_B0_INVENTORY_MARKER,
            "declarations": [
                {
                    "scenario": scenario,
                    "declaration_sha256": declaration_sha256,
                }
                for scenario, declaration_sha256 in pairs
            ],
        }
    )


def _generic_b0_inventory_lifecycle_markdown_marker(raw: bytes) -> bytes:
    """Extract exactly one separate canonical non-role B0 inventory marker.

    The role-only declaration has its own marker and remains intentionally
    outside this vector.  This extractor reads no loose JSON fence or prose,
    so a report cannot append or substitute an inventory after its declaration
    was committed.
    """

    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeError as error:
        raise ShadowRefused(
            "committed generic B0 inventory report is not UTF-8"
        ) from error
    begin = GENERIC_B0_INVENTORY_MARKER_BEGIN
    end = GENERIC_B0_INVENTORY_MARKER_END
    if text.count(begin) != 1 or text.count(end) != 1:
        raise ShadowRefused(
            "committed generic B0 inventory marker must occur exactly once"
        )
    _before, remainder = text.split(begin, 1)
    opening = "\n```json\n"
    closing = "\n```\n" + end
    if not remainder.startswith(opening):
        raise ShadowRefused("committed generic B0 inventory marker fence is malformed")
    enclosed_and_suffix = remainder[len(opening) :]
    closing_index = enclosed_and_suffix.find(closing)
    if closing_index < 0:
        raise ShadowRefused("committed generic B0 inventory marker fence is malformed")
    marker_text = enclosed_and_suffix[:closing_index]
    if not marker_text:
        raise ShadowRefused("committed generic B0 inventory marker fence is malformed")
    return marker_text.encode("utf-8")


def _validate_generic_b0_inventory_marker(
    raw: bytes,
) -> tuple[dict[str, str], str]:
    """Validate all seven sealed declarations but expose only their digests."""

    marker = _object(
        _role_d2_canonical_marker(raw),
        "committed generic B0 inventory marker",
        ("schema", "marker", "declarations", "vector_sha256"),
    )
    if marker["schema"] != GENERIC_B0_INVENTORY_REPORT_SCHEMA:
        raise ShadowRefused("committed generic B0 inventory schema is not closed")
    if marker["marker"] != GENERIC_B0_INVENTORY_MARKER:
        raise ShadowRefused("committed generic B0 inventory marker is not exact")
    raw_declarations = marker["declarations"]
    if type(raw_declarations) is not list:
        raise ShadowRefused(
            "committed generic B0 inventory declarations must be a list"
        )
    if len(raw_declarations) != len(GENERIC_B0_INVENTORY_SCENARIOS):
        raise ShadowRefused(
            "committed generic B0 inventory must contain exactly seven declarations"
        )

    entries: list[tuple[str, object]] = []
    scenarios: list[str] = []
    for index, raw_entry in enumerate(raw_declarations):
        entry = _object(
            raw_entry,
            f"committed generic B0 inventory declarations[{index}]",
            ("scenario", "declaration"),
        )
        scenario = _string(
            entry["scenario"],
            f"committed generic B0 inventory declarations[{index}].scenario",
        )
        if scenario in scenarios:
            raise ShadowRefused(
                "committed generic B0 inventory has a duplicate scenario"
            )
        scenarios.append(scenario)
        entries.append((scenario, entry["declaration"]))

    if tuple(scenarios) != GENERIC_B0_INVENTORY_SCENARIO_IDS:
        raise ShadowRefused(
            "committed generic B0 inventory is not the closed ordered non-role scenario set"
        )

    declaration_digests: list[tuple[str, str]] = []
    for scenario, raw_declaration in entries:
        typed_scenario = ShadowScenario(scenario)
        declaration = _validate_declaration(raw_declaration, typed_scenario)
        declaration_digests.append(
            (
                scenario,
                _sha(
                    declaration["declaration_sha256"],
                    f"committed generic B0 inventory {scenario} declaration_sha256",
                ),
            )
        )

    vector_sha256 = _sha(
        marker["vector_sha256"], "committed generic B0 inventory vector_sha256"
    )
    if vector_sha256 != generic_b0_inventory_vector_sha256(declaration_digests):
        raise ShadowRefused(
            "committed generic B0 inventory vector_sha256 does not bind its declarations"
        )
    return dict(declaration_digests), vector_sha256


def read_generic_b0_inventory(
    root: Path,
    report_head: str,
    *,
    report_path: str,
) -> GenericB0Inventory:
    """Read one committed generic B0 inventory through a hardened checkout.

    This read-only seam is for a fresh protected verifier after it has selected
    its own disposable checkout and lifecycle report.  It neither creates
    process state nor performs an arm, seed replay, reservation, comparison,
    admission, default change, or D2 decision.  The returned mapping is
    immutable and intentionally omits every full declaration payload.
    """

    if not isinstance(root, Path):
        raise ShadowRefused("committed generic B0 inventory root must be a Path")
    trusted_root = _worktree_root(root)
    checkout = _role_d2_proof_checkout_binding(trusted_root)
    literal_head = _sha(
        report_head, "committed generic B0 inventory report_head", git_object=True
    )
    selected_path = _role_d2_lifecycle_b0_path(report_path)
    report_tree, report_raw = _role_d2_committed_b0_report_bytes(
        checkout, literal_head, selected_path
    )
    declaration_digests, vector_sha256 = _validate_generic_b0_inventory_marker(
        _generic_b0_inventory_lifecycle_markdown_marker(report_raw)
    )
    return GenericB0Inventory(
        root=checkout.root,
        git_dir=checkout.git_dir,
        report_head=literal_head,
        report_head_tree=report_tree,
        report_path=selected_path,
        report_sha256=hashlib.sha256(report_raw).hexdigest(),
        vector_sha256=vector_sha256,
        declaration_sha256_by_scenario=MappingProxyType(declaration_digests),
    )


def _committed_b0_proof_state(
    proof: object,
) -> _CommittedB0DeclarationProofState:
    """Read only an issuer-created live proof; decoded marker JSON is inert."""

    if (
        type(proof) is not CommittedB0DeclarationProof
        or getattr(proof, "_issuer", None) is not _ROLE_D2_B0_PROOF_ISSUER
    ):
        raise ShadowRefused("committed B0 proof is not protected-verifier-issued")
    state = _ROLE_D2_B0_PROOF_STATES.get(proof)
    if state is None:
        raise ShadowRefused("committed B0 proof has no issuer state")
    return state


def _claim_role_d2_committed_b0_proof(
    proof: object,
    *,
    trusted_root: Path,
    control_facts: Mapping[str, object],
    candidate_facts: Mapping[str, object],
) -> _CommittedB0DeclarationProofState:
    """Lease a proof only when it predates and exactly binds the capture pair."""

    state = _committed_b0_proof_state(proof)
    if state.root != trusted_root:
        raise ShadowRefused("committed B0 proof belongs to another root")
    for label, facts in (("control", control_facts), ("candidate", candidate_facts)):
        if _string(facts.get("root"), f"{label} direct capture root") != str(
            trusted_root
        ):
            raise ShadowRefused("committed B0 proof capture root is malformed")
        if facts.get("head") != state.report_head:
            raise ShadowRefused("committed B0 proof report head differs from capture")
        if facts.get("head_tree") != state.report_head_tree:
            raise ShadowRefused("committed B0 proof report tree differs from capture")
        if facts.get("seed_sha256") != state.seed_sha256:
            raise ShadowRefused("committed B0 proof seed differs from capture")
        started = facts.get("started_monotonic_ns")
        if type(started) is not int or started <= state.issued_monotonic_ns:
            raise ShadowRefused("committed B0 proof was not issued before capture")
    if (
        control_facts.get("action_plan_sha256") != state.action_plan_sha256[0]
        or candidate_facts.get("action_plan_sha256") != state.action_plan_sha256[1]
    ):
        raise ShadowRefused("committed B0 proof action plans differ from capture")
    checkout = _role_d2_proof_checkout_binding(state.root)
    if checkout.git_dir != state.git_dir:
        raise ShadowRefused("committed B0 proof Git binding changed after issue")
    report_tree, report_raw = _role_d2_committed_b0_report_bytes(
        checkout, state.report_head, state.report_path
    )
    if (
        report_tree != state.report_head_tree
        or hashlib.sha256(report_raw).hexdigest() != state.report_sha256
    ):
        raise ShadowRefused("committed B0 proof report changed after issue")
    with _ROLE_D2_B0_PROOF_LOCK:
        typed_proof = cast(CommittedB0DeclarationProof, proof)
        if (
            typed_proof in _ROLE_D2_B0_PROOF_CONSUMED
            or typed_proof in _ROLE_D2_B0_PROOF_LEASED
        ):
            raise ShadowRefused("committed B0 proof has already been consumed")
        _ROLE_D2_B0_PROOF_LEASED.add(typed_proof)
    return state


def _finish_role_d2_committed_b0_proof(proof: object, *, consume: bool) -> None:
    """Release a prevalidation refusal or consume one completed proof decision."""

    typed_proof = cast(CommittedB0DeclarationProof, proof)
    with _ROLE_D2_B0_PROOF_LOCK:
        if typed_proof not in _ROLE_D2_B0_PROOF_LEASED:
            raise ShadowRefused("committed B0 proof is not leased")
        _ROLE_D2_B0_PROOF_LEASED.remove(typed_proof)
        if consume:
            _ROLE_D2_B0_PROOF_CONSUMED.add(typed_proof)


def _role_d2_direct_capture_arm_matches(
    arm_value: object,
    facts_value: object,
    *,
    trusted_root: Path,
    expected_route: str,
    label: str,
) -> None:
    """Require a generic arm to be byte-for-byte the issued direct capture."""

    arm = _mapping_copy(arm_value, label)
    facts = _mapping_copy(facts_value, f"{label}.direct_capture")
    if _string(facts.get("root"), f"{label}.direct_capture.root") != str(trusted_root):
        raise ShadowRefused(f"{label} direct capture belongs to another root")
    for field in ("route", "head", "head_tree", "index_tree", "seed_sha256"):
        captured = _string(facts.get(field), f"{label}.direct_capture.{field}")
        observed = arm.get(field)
        if observed != captured:
            raise ShadowRefused(f"{label}.{field} does not match its direct capture")
    if arm.get("route") != expected_route:
        raise ShadowRefused(f"{label} direct capture has the wrong closed arm route")
    action_plan = _sha(
        facts.get("action_plan_sha256"),
        f"{label}.direct_capture.action_plan_sha256",
    )
    if arm.get("argv_sha256") != action_plan:
        raise ShadowRefused(
            f"{label}.argv_sha256 does not match its direct capture action plan"
        )
    raw_gate_ids = facts.get("gate_ids")
    raw_argv = facts.get("argv_sha256")
    if (
        type(raw_gate_ids) is not tuple
        or type(raw_argv) is not tuple
        or not raw_gate_ids
        or len(raw_gate_ids) != len(raw_argv)
        or any(type(value) is not str for value in raw_gate_ids)
        or any(type(value) is not str for value in raw_argv)
    ):
        raise ShadowRefused(f"{label} direct capture gate facts are malformed")
    gate_ids = tuple(cast(tuple[str, ...], raw_gate_ids))
    argv_sha256 = tuple(cast(tuple[str, ...], raw_argv))
    gates = arm.get("gate_facts")
    if not isinstance(gates, Mapping):
        raise ShadowRefused(f"{label}.gate_facts binding is malformed")
    if gates.get("ids") != list(gate_ids) or gates.get("launched") != len(gate_ids):
        raise ShadowRefused(f"{label}.gate_facts do not match its direct capture")
    if gate_ids[-1] != "markdown-report-reader":
        raise ShadowRefused(f"{label} direct capture did not stop at report reader")
    result = arm.get("result")
    if not isinstance(result, Mapping):
        raise ShadowRefused(f"{label}.result binding is malformed")
    stdout, _stdout_sha = _result_stdout_raw(result, label)
    stderr, _stderr_sha = _result_stderr_raw(result, label)
    captured_stdout = facts.get("stdout")
    captured_stderr = facts.get("stderr")
    captured_exit = facts.get("exit_code")
    if (
        type(captured_stdout) is not bytes
        or type(captured_stderr) is not bytes
        or type(captured_exit) is not int
        or stdout != captured_stdout
        or stderr != captured_stderr
        or result.get("exit_code") != captured_exit
    ):
        raise ShadowRefused(f"{label}.result does not match its direct capture")
    started = facts.get("started_monotonic_ns")
    ended = facts.get("ended_monotonic_ns")
    if (
        type(started) is not int
        or type(ended) is not int
        or started < 0
        or ended < started
        or arm.get("started_monotonic_ns") != started
        or arm.get("ended_monotonic_ns") != ended
    ):
        raise ShadowRefused(f"{label}.timing does not match its direct capture")
    expected_costs: dict[str, int | str] = {
        "tokens": "unavailable",
        "money": "unavailable",
        "wall_clock_ns": ended - started,
    }
    if arm.get("costs") != expected_costs:
        raise ShadowRefused(f"{label}.costs do not match its direct capture")
    primary = arm.get("primary_evidence")
    if not isinstance(primary, Mapping):
        raise ShadowRefused(f"{label}.primary_evidence binding is malformed")
    if (
        primary.get("value") != len(gate_ids)
        or primary.get("raw_sha256") != hashlib.sha256(captured_stdout).hexdigest()
    ):
        raise ShadowRefused(
            f"{label}.primary_evidence does not match its direct capture"
        )
    semantic = arm.get("semantic_projection")
    if not isinstance(semantic, Mapping):
        raise ShadowRefused(f"{label}.semantic_projection binding is malformed")
    expected_projection = _sha(
        facts.get("semantic_projection_sha256"),
        f"{label}.direct_capture.semantic_projection_sha256",
    )
    if (
        semantic.get("projection_sha256") != expected_projection
        or semantic.get("admission_ready") is not False
    ):
        raise ShadowRefused(
            f"{label}.semantic_projection does not match its direct capture"
        )
    expected_counters = dict.fromkeys(COUNTER_KEYS, 0)
    for key in ("processes", "commands", "actions"):
        expected_counters[key] = len(gate_ids)
    if arm.get("counters") != expected_counters:
        raise ShadowRefused(f"{label}.counters do not match its direct capture")
    # The exact per-gate argv sequence is already authenticated in the direct
    # observer.  Keep an explicit closed-length check here so a future fact
    # shape cannot accidentally price an action-plan digest alone.
    if len(argv_sha256) != len(gate_ids):
        raise ShadowRefused(f"{label} direct capture argv sequence is malformed")


def _role_d2_direct_capture_overhead_matches(observation: Mapping[str, object]) -> None:
    """Require the proof-owned role path to carry no candidate-only work."""

    overhead = observation.get("overhead")
    if not isinstance(overhead, Mapping):
        raise ShadowRefused("direct role comparison overhead is malformed")
    candidate_attributed = overhead.get("candidate_attributed")
    if not isinstance(candidate_attributed, Mapping):
        raise ShadowRefused("direct role comparison overhead is malformed")
    expected_counters = dict.fromkeys(COUNTER_KEYS, 0)
    expected_costs: dict[str, int | str] = {
        "tokens": "unavailable",
        "money": "unavailable",
        "wall_clock_ns": 0,
    }
    if (
        candidate_attributed.get("counters") != expected_counters
        or candidate_attributed.get("costs") != expected_costs
    ):
        raise ShadowRefused(
            "candidate-attributed overhead does not match the direct role capture"
        )


def _role_d2_direct_capture_cost_pass(comparison: Mapping[str, object]) -> bool:
    """Read the existing fixed four-budget result without reinterpreting it."""

    dimensions = comparison.get("dimensions")
    if not isinstance(dimensions, Mapping):
        raise ShadowRefused("direct role comparison dimensions are malformed")
    if set(dimensions) != set(COST_DIMENSIONS):
        raise ShadowRefused("direct role comparison dimensions are incomplete")
    for dimension in COST_DIMENSIONS:
        value = dimensions.get(dimension)
        if not isinstance(value, Mapping):
            raise ShadowRefused("direct role comparison dimension is malformed")
        if value.get("kind") == "unavailable":
            if value.get("status") != "unavailable":
                raise ShadowRefused("direct role unavailable dimension is malformed")
            continue
        if value.get("kind") != "delta" or value.get("passed") is not True:
            return False
    return True


def compare_role_d2_direct_captures(
    value: object,
    *,
    control_capture: object,
    candidate_capture: object,
    committed_b0_proof: object,
    repository_root: Path | None = None,
) -> dict[str, object]:
    """Compare one role fixture pair with issuer-local direct-capture proof.

    Generic V3 JSON remains evidence-only for ``role-gate-fixture-v3``.  This
    protected-only entry point can become mechanically eligible only while the
    two dispatcher-issued capture handles still exist in this verifier process.
    It accepts no raw stream, command, route, or counter input beyond the
    already generic-validated envelope, then consumes a completed pair and its
    pre-capture committed-B0 proof so neither can be reused or reconstituted
    from an external result file.
    """

    if repository_root is None:
        raise ShadowRefused(
            "direct role comparison requires its trusted repository_root"
        )
    trusted_root = _worktree_root(repository_root)
    # Reject forged, decoded, or reconstructed proof-shaped values before
    # leasing direct captures.  A valid issuer proof is then leased alongside
    # the pair below and released only for a pre-decision refusal.
    _committed_b0_proof_state(committed_b0_proof)
    capture_api = _load_role_direct_capture_api()
    claim = getattr(capture_api, "claim_role_d2_direct_capture_pair", None)
    finish = getattr(capture_api, "finish_role_d2_direct_capture_pair", None)
    if not callable(claim) or not callable(finish):
        raise ShadowRefused("dispatcher direct-capture API is unavailable")
    try:
        control_facts, candidate_facts = claim(control_capture, candidate_capture)
    except Exception as error:
        raise ShadowRefused(f"direct role capture is unavailable: {error}") from error

    proof_claimed = False
    completed = False
    try:
        if not isinstance(control_facts, Mapping) or not isinstance(
            candidate_facts, Mapping
        ):
            raise ShadowRefused("direct role capture facts are malformed")
        proof_state = _claim_role_d2_committed_b0_proof(
            committed_b0_proof,
            trusted_root=trusted_root,
            control_facts=control_facts,
            candidate_facts=candidate_facts,
        )
        proof_claimed = True
        envelope = validate_envelope(
            value,
            expected_declaration_sha256=proof_state.declaration_sha256,
            repository_root=trusted_root,
        )
        if envelope.get("scenario") != ShadowScenario.EXECUTED_ROLE_GATE.value:
            raise ShadowRefused("direct role comparison accepts only the role scenario")
        declaration = envelope.get("declaration")
        observation = envelope.get("observation")
        if not isinstance(declaration, Mapping) or not isinstance(observation, Mapping):
            raise ShadowRefused("direct role comparison envelope is malformed")
        projection = declaration.get("semantic_projection")
        if (
            not isinstance(projection, Mapping)
            or projection.get("adapter") != "role-gate-fixture-v3"
        ):
            raise ShadowRefused(
                "direct role comparison requires the closed role fixture adapter"
            )
        seed_b64 = declaration.get("seed_b64")
        if type(seed_b64) is not str:
            raise ShadowRefused("direct role comparison seed declaration is malformed")
        seed_manifest = _validate_seed_manifest(
            _base64_bytes(seed_b64, "declaration.seed_b64")
        )
        seed_entries = seed_manifest.get("entries")
        if type(seed_entries) is not list:
            raise ShadowRefused("direct role comparison seed entries are malformed")
        expected_entries_sha = hashlib.sha256(
            canonical_json_bytes(seed_entries)
        ).hexdigest()
        for label, facts in (
            ("control", control_facts),
            ("candidate", candidate_facts),
        ):
            fact_map = _mapping_copy(facts, f"{label}.direct_capture")
            if fact_map.get("seed_entries_sha256") != expected_entries_sha:
                raise ShadowRefused(
                    f"{label} direct capture seed entries differ from the envelope"
                )
        routes = declaration.get("route")
        arms = observation.get("arms")
        if not isinstance(routes, Mapping) or not isinstance(arms, Mapping):
            raise ShadowRefused("direct role comparison arm bindings are malformed")
        _role_d2_direct_capture_arm_matches(
            arms.get("control"),
            control_facts,
            trusted_root=trusted_root,
            expected_route=SCENARIO_ROUTES[ShadowScenario.EXECUTED_ROLE_GATE][0],
            label="observation.arms.control",
        )
        _role_d2_direct_capture_arm_matches(
            arms.get("candidate"),
            candidate_facts,
            trusted_root=trusted_root,
            expected_route=SCENARIO_ROUTES[ShadowScenario.EXECUTED_ROLE_GATE][1],
            label="observation.arms.candidate",
        )
        if observation.get("started_monotonic_ns") != control_facts.get(
            "started_monotonic_ns"
        ) or observation.get("ended_monotonic_ns") != candidate_facts.get(
            "ended_monotonic_ns"
        ):
            raise ShadowRefused(
                "direct role comparison observation timing does not match its captures"
            )
        _role_d2_direct_capture_overhead_matches(observation)
        if (
            routes.get("control")
            != SCENARIO_ROUTES[ShadowScenario.EXECUTED_ROLE_GATE][0]
            or routes.get("candidate")
            != SCENARIO_ROUTES[ShadowScenario.EXECUTED_ROLE_GATE][1]
        ):
            raise ShadowRefused("direct role comparison routes are not the closed pair")

        generic_comparison = _compare_validated_envelope(envelope)
        generic_semantics = generic_comparison.get("semantic_projection")
        primary = generic_comparison.get("primary")
        if not isinstance(generic_semantics, Mapping) or not isinstance(
            primary, Mapping
        ):
            raise ShadowRefused("direct role generic comparison is malformed")
        if generic_semantics.get("admission_ready") is not False:
            raise ShadowRefused(
                "generic role fixture receipts must remain evidence-only"
            )
        eligible = (
            primary.get("passed") is True
            and generic_semantics.get("equal") is True
            and _role_d2_direct_capture_cost_pass(generic_comparison)
        )
        completed = True
        return {
            "schema": ROLE_D2_DIRECT_CAPTURE_COMPARISON_SCHEMA,
            "decision": "mechanically-eligible" if eligible else "blocked",
            "same_process_capture": True,
            "generic_comparison": generic_comparison,
        }
    finally:
        proof_finish_error: Exception | None = None
        capture_finish_error: Exception | None = None
        if proof_claimed:
            try:
                _finish_role_d2_committed_b0_proof(
                    committed_b0_proof, consume=completed
                )
            except Exception as error:
                proof_finish_error = error
        try:
            finish(control_capture, candidate_capture, consume=completed)
        except Exception as error:
            capture_finish_error = error
        if completed and proof_finish_error is not None:
            raise ShadowRefused(
                f"committed B0 proof could not be consumed: {proof_finish_error}"
            ) from proof_finish_error
        if completed and capture_finish_error is not None:
            raise ShadowRefused(
                f"direct role capture could not be consumed: {capture_finish_error}"
            ) from capture_finish_error


def verify_report_provenance(
    value: object,
    *,
    report_head: str,
    report_head_tree: str,
    replayed_index_tree: str,
    report_head_files: Mapping[str, bytes],
    expected_declaration_sha256: str | None = None,
    repository_root: Path | None = None,
) -> dict[str, object]:
    """Cross-bind the observed pair to a fresh verifier's report-head replay.

    Git commands remain outside this stateless helper.  The protected verifier
    supplies the resolved report commit/tree and recomputed seeded index tree;
    this function validates their shape, proves that the frozen seed applies
    to the supplied report-HEAD bytes, and refuses any mismatch.  It is the
    narrow seam that prevents an envelope from being replayed against a parent
    commit or a convenient different staged index.
    """

    envelope = validate_envelope(
        value,
        expected_declaration_sha256=expected_declaration_sha256,
        repository_root=repository_root,
    )
    expected_head = _sha(report_head, "report_head", git_object=True)
    expected_tree = _sha(report_head_tree, "report_head_tree", git_object=True)
    expected_index = _sha(replayed_index_tree, "replayed_index_tree", git_object=True)
    observation = envelope["observation"]
    declaration = envelope["declaration"]
    if not isinstance(observation, Mapping) or not isinstance(declaration, Mapping):
        raise ShadowRefused("validated report provenance bindings are malformed")
    if observation.get("head") != expected_head:
        raise ShadowRefused("observation.head does not match the committed B0 report")
    if observation.get("head_tree") != expected_tree:
        raise ShadowRefused(
            "observation.head_tree does not match the committed B0 report tree"
        )
    if observation.get("index_tree") != expected_index:
        raise ShadowRefused(
            "observation.index_tree does not match the verifier's seeded replay"
        )
    seed_b64 = declaration.get("seed_b64")
    if type(seed_b64) is not str:
        raise ShadowRefused("declaration seed binding is malformed")
    # The return value is intentionally unused: applying it validates every
    # frozen base blob before the verifier compares its own Git index tree.
    apply_seed_manifest(
        _base64_bytes(seed_b64, "declaration.seed_b64"), report_head_files
    )
    return envelope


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
    repository_root: Path | None = None,
) -> Path:
    """Atomically write one envelope outside the derived checkout boundary."""

    envelope = validate_envelope(
        value,
        expected_declaration_sha256=expected_declaration_sha256,
        repository_root=repository_root,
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
        repository_root = _cwd_worktree_root()
        envelope = validate_envelope(
            incoming,
            expected_declaration_sha256=arguments.declaration_sha256,
            repository_root=repository_root,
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
            repository_root=repository_root,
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
