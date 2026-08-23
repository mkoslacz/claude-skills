from __future__ import annotations

import ast
import base64
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from tools import lifecycle_gate_dispatch as dispatch
from tools import node_gate_evidence as node_evidence
from tools import context_packet
from tools import optimization_shadow as shadow
from tools import probe_runner
from tools import review_route_plan as planner


ROOT = Path(__file__).resolve().parents[1]
ROLE_D2_FIXTURE_B0_REPORT_PATH = (
    "docs/impl-guides/d2-fixtures/role-fixture-impl-report-20990101-0000.md"
)
ROLE_D2_FIXTURE_B0_WALL_TOLERANCE_NS = 300_000_000_000
EXPECTED_SCENARIO_ROUTES: dict[str, tuple[str, str]] = {
    "memoized-reader-v3": ("full-no-cache-v2", "candidate-memoized-v3"),
    "executed-role-gate-v3": ("full-staged-v2", "candidate-role-aware-v3"),
    "compact-transport-v3": ("full-prefix", "candidate-compact-transport-v3"),
    "grouped-probes-v3": ("full-singleton", "candidate-grouped-v3"),
    "extended-review-route-v3": (
        "full-extended-review-v2",
        "candidate-extended-review-route-v3",
    ),
    "redo-review-route-v3": (
        "full-redo-review-v2",
        "candidate-redo-review-route-v3",
    ),
    "latest-review-route-v3": (
        "full-latest-review-v2",
        "candidate-latest-review-route-v3",
    ),
    "deterministic-node-reuse-v3": (
        "full-node-execution-v2",
        "candidate-node-reuse-v3",
    ),
}

EXPECTED_PRIMARY_METRICS: dict[str, tuple[str, str]] = {
    "memoized-reader-v3": (
        "parser_calls",
        "finding-guard-parser-observer-v3",
    ),
    "executed-role-gate-v3": (
        "executed_gate_actions",
        "lifecycle-gate-dispatch-observer-v3",
    ),
    "compact-transport-v3": (
        "transport_bytes",
        "context-packet-transport-bytes-v3",
    ),
    "grouped-probes-v3": (
        "command_actions",
        "probe-runner-command-actions-v3",
    ),
    "extended-review-route-v3": (
        "review_route_bytes",
        "extended-review-route-bytes-v3",
    ),
    "redo-review-route-v3": (
        "review_route_bytes",
        "redo-review-route-bytes-v3",
    ),
    "latest-review-route-v3": (
        "review_route_bytes",
        "latest-review-route-bytes-v3",
    ),
    "deterministic-node-reuse-v3": (
        "node_actions",
        "deterministic-node-actions-v3",
    ),
}
REVIEW_SCENARIOS = frozenset(
    {
        shadow.ShadowScenario.EXTENDED_REVIEW_ROUTE.value,
        shadow.ShadowScenario.REDO_REVIEW_ROUTE.value,
        shadow.ShadowScenario.LATEST_REVIEW_ROUTE.value,
    }
)


def output_fact(raw: bytes) -> dict[str, str]:
    normalized = shadow.normalize_output(raw)
    return {
        "raw_b64": base64.b64encode(raw).decode("ascii"),
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
        "normalized_b64": base64.b64encode(normalized).decode("ascii"),
        "normalized_sha256": hashlib.sha256(normalized).hexdigest(),
    }


def result(raw: bytes = b"same\n", *, exit_code: int = 0) -> dict[str, object]:
    value: dict[str, object] = {
        "exit_code": exit_code,
        "stdout": output_fact(raw),
        "stderr": output_fact(b""),
    }
    value["result_sha256"] = shadow.result_sha256(value)
    return value


def counters(**overrides: int) -> dict[str, int]:
    value = dict.fromkeys(shadow.COUNTER_KEYS, 0)
    value.update(overrides)
    return value


def costs(wall_clock_ns: int) -> dict[str, int | str]:
    return {
        "tokens": "unavailable",
        "money": "unavailable",
        "wall_clock_ns": wall_clock_ns,
    }


def gate_facts(ids: list[str]) -> dict[str, object]:
    return {
        "ids": ids,
        "ids_sha256": shadow.gate_ids_sha256(ids),
        "launched": len(ids),
    }


def frozen_bytes(raw: bytes) -> tuple[str, str]:
    return (
        base64.b64encode(raw).decode("ascii"),
        hashlib.sha256(raw).hexdigest(),
    )


SEED_PATH = "fixtures/staged.md"
SEED_BASE_BYTES = b"base fixture bytes\n"
SEED_STAGED_BYTES = b"deliberately staged fixture bytes\n"


def deterministic_seed_bytes() -> bytes:
    staged_b64, staged_sha256 = frozen_bytes(SEED_STAGED_BYTES)
    return shadow.canonical_json_bytes(
        {
            "schema": shadow.SEED_SCHEMA,
            "entries": [
                {
                    "path": SEED_PATH,
                    "action": "replace",
                    "expected_base_sha256": hashlib.sha256(SEED_BASE_BYTES).hexdigest(),
                    "staged_b64": staged_b64,
                    "staged_sha256": staged_sha256,
                }
            ],
        }
    )


def static_fixture_seed_bytes(scenario: str) -> bytes:
    """Use the same code-owned fixture seed a prospective generic B0 needs."""

    typed = shadow.ShadowScenario(scenario)
    if typed in {
        shadow.ShadowScenario.MEMOIZED_READER,
        shadow.ShadowScenario.GROUPED_PROBES,
        shadow.ShadowScenario.EXTENDED_REVIEW_ROUTE,
        shadow.ShadowScenario.REDO_REVIEW_ROUTE,
        shadow.ShadowScenario.LATEST_REVIEW_ROUTE,
    }:
        return shadow.static_d2_seed_manifest_bytes(typed)
    if typed is shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE:
        return shadow.node_b0_seed_manifest_bytes()
    return deterministic_seed_bytes()


def static_fixture_action_plans(
    scenario: str, control_route: str, candidate_route: str, seed_sha256: str
) -> dict[str, str] | None:
    """Return only the closed fixture declaration plans owned by source code."""

    typed = shadow.ShadowScenario(scenario)
    if typed is shadow.ShadowScenario.MEMOIZED_READER:
        plan = shadow.memoized_reader_action_plan_sha256
        return {
            "control": plan(control_route, seed_sha256),
            "candidate": plan(candidate_route, seed_sha256),
        }
    if typed is shadow.ShadowScenario.GROUPED_PROBES:
        plan = shadow.grouped_probe_action_plan_sha256
        return {
            "control": plan(control_route, seed_sha256),
            "candidate": plan(candidate_route, seed_sha256),
        }
    if typed in REVIEW_SCENARIOS:
        return {
            "control": shadow.review_route_action_plan_sha256(
                typed, control_route, seed_sha256
            ),
            "candidate": shadow.review_route_action_plan_sha256(
                typed, candidate_route, seed_sha256
            ),
        }
    if typed is shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE:
        return {
            "control": shadow.node_b0_action_plan_sha256(control_route),
            "candidate": shadow.node_b0_action_plan_sha256(candidate_route),
        }
    return None


def report_head_files_for_seed(data: dict[str, object]) -> dict[str, bytes]:
    """Supply the exact unseeded files a fixture declaration expects at B0."""

    declaration = data["declaration"]
    assert isinstance(declaration, dict)
    seed_b64 = declaration["seed_b64"]
    assert isinstance(seed_b64, str)
    manifest = shadow._validate_seed_manifest(base64.b64decode(seed_b64))
    entries = manifest["entries"]
    assert isinstance(entries, list)
    result: dict[str, bytes] = {}
    for entry in entries:
        assert isinstance(entry, dict)
        path = entry["path"]
        assert isinstance(path, str)
        result[path] = (ROOT / path).read_bytes()
    return result


def transport_semantic_input() -> dict[str, object]:
    requests = ["docs/audits/example.md#OP-01"]
    return {
        "schema": shadow.TRANSPORT_REQUEST_INPUT_SCHEMA,
        "requests": requests,
        "sha256": shadow.sha256_json(
            {
                "schema": shadow.TRANSPORT_REQUEST_INPUT_SCHEMA,
                "requests": requests,
            }
        ),
    }


def semantic_input_for(scenario: str) -> dict[str, object] | None:
    if scenario == shadow.ShadowScenario.COMPACT_TRANSPORT.value:
        return transport_semantic_input()
    return None


def primary_evidence(scenario: str, value: int, raw: bytes) -> dict[str, object]:
    metric, extractor = shadow.PRIMARY_METRIC_SPECS[shadow.ShadowScenario(scenario)]
    return {
        "id": metric,
        "evidence_extractor": extractor,
        "value": value,
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
    }


def semantic_projection_receipt(
    scenario: str,
    raw: bytes,
    *,
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    exit_code: int = 0,
    adapter: str | None = None,
    seed_entries: object | None = None,
    repository_root: Path | None = None,
    stderr: bytes = b"",
) -> dict[str, object]:
    """Build only the hash receipt that the core rederives from raw evidence."""

    result_value = result(raw, exit_code=exit_code)
    result_value["stderr"] = output_fact(stderr)
    result_value["result_sha256"] = shadow.result_sha256(result_value)
    selected_adapter = (
        adapter or shadow.SEMANTIC_PROJECTION_ADAPTERS[shadow.ShadowScenario(scenario)]
    )
    node_bindings: tuple[str, str, str] | None = None
    semantic_input = semantic_input_for(scenario)
    if scenario == shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE.value:
        seed_manifest = shadow._validate_seed_manifest(
            shadow.node_b0_seed_manifest_bytes()
        )
        seed_entries = seed_manifest["entries"]
        assert isinstance(seed_entries, list)
        _actions, node_bindings = shadow._extract_node_actions(
            result_value,
            route,
            head,
            head_tree,
            index_tree,
            seed_sha256,
            seed_entries,
            "fixture",
        )
    projection, ready = shadow._semantic_projection_components(
        shadow.ShadowScenario(scenario),
        result_value,
        adapter=selected_adapter,
        route=route,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        seed_sha256=seed_sha256,
        seed_entries=seed_entries,
        semantic_input=semantic_input,
        node_receipt_bindings=node_bindings,
        repository_root=repository_root,
        label="fixture",
    )
    raw_sha256 = hashlib.sha256(raw).hexdigest()
    return {
        "schema": shadow.SEMANTIC_PROJECTION_SCHEMA,
        "adapter": selected_adapter,
        "binding_sha256": shadow._semantic_projection_binding(
            adapter=selected_adapter,
            scenario=shadow.ShadowScenario(scenario),
            route=route,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            seed_sha256=seed_sha256,
            raw_sha256=raw_sha256,
        ),
        "projection_sha256": shadow.sha256_json(projection),
        "admission_ready": ready,
    }


def memo_stdout(
    parser_calls: int,
    *,
    line_ending: bytes = b"\n",
    ordinary: bytes = b"same",
) -> bytes:
    observer = b"optimization-observer-v3 " + shadow.canonical_json_bytes(
        {
            "canonical_parser_calls": parser_calls,
            "schema": "optimization-observer-v3",
        }
    )
    return ordinary + line_ending + observer + line_ending


def memo_semantic_stdout(raw: bytes) -> dict[str, str]:
    ordinary, _ = shadow.split_optimization_observer_output(raw.decode("utf-8"))
    normalized = shadow.normalize_output(ordinary.encode("utf-8"))
    return {
        "semantic_stdout_b64": base64.b64encode(normalized).decode("ascii"),
        "semantic_stdout_sha256": hashlib.sha256(normalized).hexdigest(),
    }


def role_stdout(
    ids: list[str],
    *,
    ordinary: bytes = b'{"dispatcher":"ordinary-plan"}\n',
    exit_code: int = 0,
) -> bytes:
    gates = tuple(dispatch.GateId(gate_id) for gate_id in ids)
    commands = dispatch.commands_for_gate_ids(gates)
    argv_sha256 = tuple(
        hashlib.sha256(
            json.dumps(
                list(command.argv), separators=(",", ":"), ensure_ascii=True
            ).encode("utf-8")
        ).hexdigest()
        for command in commands
    )
    transcript = dispatch.ExecutedGateTranscript(
        gate_ids=gates,
        argv_sha256=argv_sha256,
        launched=len(gates),
        exit_codes=tuple(0 for _ in gates[:-1]) + (exit_code,),
    )
    return (
        ordinary
        + dispatch._executed_gate_observer_line(transcript).encode("utf-8")
        + b"\n"
    )


def role_fixture_stderr() -> bytes:
    return (
        f"{dispatch.ROLE_D2_FIXTURE_FAILURES[0]}\r\n"
        f"{dispatch.ROLE_D2_FIXTURE_FAILURES[1]} "
        f"({dispatch.ROLE_D2_FIXTURE_TEST})\r\n"
        f"{dispatch.ROLE_D2_FIXTURE_FAILURES[2]}\r\n"
        f"{dispatch.ROLE_D2_FIXTURE_REPORT}: "
        f"missing {dispatch.ROLE_D2_FIXTURE_MISSING_LABEL}\r\n"
        f"FAILED (failures={len(dispatch.ROLE_D2_FIXTURE_FAILURES)})\r\n"
    ).encode()


def role_fixture_committed_b0_marker(seed_raw: bytes) -> dict[str, object]:
    """Build the full V3 declaration embedded in a disposable B0 report.

    This helper is deliberately test-only.  The named integration commits its
    Markdown report before staging the fixture seed, then the production proof
    issuer reads the report only through a literal Git commit/blob path.
    """

    data = envelope(shadow.ShadowScenario.EXECUTED_ROLE_GATE.value)
    declaration = data["declaration"]
    assert isinstance(declaration, dict)
    seed_b64, seed_sha256 = frozen_bytes(seed_raw)
    control_route, candidate_route = EXPECTED_SCENARIO_ROUTES[
        shadow.ShadowScenario.EXECUTED_ROLE_GATE.value
    ]
    declaration["seed_b64"] = seed_b64
    declaration["seed_sha256"] = seed_sha256
    declaration["semantic_projection"] = {
        "schema": shadow.SEMANTIC_PROJECTION_SCHEMA,
        "adapter": "role-gate-fixture-v3",
        "input": None,
    }
    declaration["argv_sha256"] = {
        "control": dispatch.role_d2_fixture_action_plan_sha256(
            control_route, seed_sha256
        ),
        "candidate": dispatch.role_d2_fixture_action_plan_sha256(
            candidate_route, seed_sha256
        ),
    }
    tolerances = declaration["tolerances"]
    assert isinstance(tolerances, dict)
    tolerances["wall_clock_ns"] = {
        "kind": "delta",
        "absolute": ROLE_D2_FIXTURE_B0_WALL_TOLERANCE_NS,
        "relative_ppm": 0,
    }
    reseal(data)
    return {
        "schema": shadow.ROLE_D2_COMMITTED_B0_REPORT_SCHEMA,
        "marker": shadow.ROLE_D2_COMMITTED_B0_MARKER,
        "scenario": shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
        "declaration": copy.deepcopy(declaration),
    }


def role_fixture_committed_b0_report(seed_raw: bytes) -> bytes:
    """Render the marker inside known-valid unseeded implementation-report bytes.

    The actual report-reader gate scans every ``*-impl-report-*`` path.  The
    disposable B0 report therefore starts as the static fixture report's
    unseeded, known-valid HEAD bytes, then appends a fenced marker that the
    Markdown reader treats as inert.  It is a separate unseeded path, never a
    seed target or a report-reader input substitution.
    """

    marker = shadow.canonical_json_bytes(role_fixture_committed_b0_marker(seed_raw))
    report_base = (ROOT / dispatch.ROLE_D2_FIXTURE_REPORT).read_bytes()
    if not report_base.endswith(b"\n"):
        report_base += b"\n"
    return (
        report_base
        + b"\n"
        + shadow.OPTIMIZATION_SHADOW_B0_MARKER_BEGIN.encode("ascii")
        + b"\n```json\n"
        + marker
        + b"\n```\n"
        + shadow.OPTIMIZATION_SHADOW_B0_MARKER_END.encode("ascii")
        + b"\n"
    )


def role_fixture_checkout(
    *, b0_report: bytes | None = None
) -> tuple[tempfile.TemporaryDirectory[str], Path, bytes]:
    """Build a disposable checkout with B0 committed before the static seed."""

    directory = tempfile.TemporaryDirectory()
    root = Path(directory.name) / "repo"

    def git(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )

    subprocess.run(
        ["git", "clone", "--quiet", "--shared", str(ROOT), str(root)],
        check=True,
        capture_output=True,
    )
    git("config", "user.email", "role-fixture@example.test")
    git("config", "user.name", "Role fixture")
    for relative in dispatch.ROLE_D2_FIXTURE_PATHS + (
        dispatch.ROLE_D2_FIXTURE_SEED_MANIFEST,
        "references/finding_guard.py",
    ):
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, destination)
    git("add", "--", *dispatch.ROLE_D2_FIXTURE_PATHS)
    git("add", "--", dispatch.ROLE_D2_FIXTURE_SEED_MANIFEST)
    git("add", "--", "references/finding_guard.py")
    # The static role fixture may already be present at the cloned base.  Keep
    # the fixture's distinct pre-B0 commit in that case too, rather than
    # letting `git commit` fail solely because its tree is byte-identical.
    git("commit", "--allow-empty", "-qm", "role fixture base")
    seed_raw = (ROOT / dispatch.ROLE_D2_FIXTURE_SEED_MANIFEST).read_bytes()
    b0_report_path = root / ROLE_D2_FIXTURE_B0_REPORT_PATH
    b0_report_path.parent.mkdir(parents=True, exist_ok=True)
    b0_report_path.write_bytes(
        role_fixture_committed_b0_report(seed_raw) if b0_report is None else b0_report
    )
    git("add", "--", ROLE_D2_FIXTURE_B0_REPORT_PATH)
    git("commit", "-qm", "role fixture committed B0")
    manifest = json.loads(seed_raw)
    for entry in manifest["entries"]:
        assert isinstance(entry, dict)
        (root / entry["path"]).write_bytes(
            base64.b64decode(entry["staged_b64"], validate=True)
        )
    git("add", "--", *(entry["path"] for entry in manifest["entries"]))
    return directory, root, seed_raw


def role_fixture_envelope() -> tuple[
    dict[str, object], tempfile.TemporaryDirectory[str], Path, bytes
]:
    """Return an inert, fully bound serialized role-fixture envelope.

    The deliberately synthetic observer proves the generic JSON parser's
    integrity constraints only.  It must remain evidence-only; the mandatory
    non-discover integration target owns the one actual dispatcher pair.
    """

    directory, root, seed_raw = role_fixture_checkout()

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    manifest = json.loads(seed_raw)
    entries = manifest["entries"]
    assert isinstance(entries, list)
    head = git("rev-parse", "HEAD")
    head_tree = git("rev-parse", "HEAD^{tree}")
    index_tree = git("write-tree")
    control_route, candidate_route = EXPECTED_SCENARIO_ROUTES[
        shadow.ShadowScenario.EXECUTED_ROLE_GATE.value
    ]
    bindings = {
        name: dispatch.role_d2_fixture_binding(
            root=root,
            route=route,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            seed_sha256=hashlib.sha256(seed_raw).hexdigest(),
            seed_entries=entries,
        )
        for name, route in (
            ("control", control_route),
            ("candidate", candidate_route),
        )
    }
    data = envelope(shadow.ShadowScenario.EXECUTED_ROLE_GATE.value)
    marker = role_fixture_committed_b0_marker(seed_raw)
    marker_declaration = marker["declaration"]
    assert isinstance(marker_declaration, dict)
    data["declaration"] = copy.deepcopy(marker_declaration)
    declaration = data["declaration"]
    observation = data["observation"]
    assert isinstance(declaration, dict)
    assert isinstance(observation, dict)
    seed_sha256 = hashlib.sha256(seed_raw).hexdigest()
    observation["declaration_sha256"] = declaration["declaration_sha256"]
    observation["seed_sha256"] = seed_sha256
    observation["head"] = head
    observation["head_tree"] = head_tree
    observation["index_tree"] = index_tree
    arms = observation["arms"]
    assert isinstance(arms, dict)
    for identity, binding in bindings.items():
        arm_value = arms[identity]
        assert isinstance(arm_value, dict)
        raw = role_stdout(list(binding.gate_ids), exit_code=1)
        stderr = role_fixture_stderr()
        exit_code = 1
        arm_value["argv_sha256"] = binding.action_plan_sha256
        arm_value["head"] = head
        arm_value["head_tree"] = head_tree
        arm_value["index_tree"] = index_tree
        arm_value["seed_sha256"] = seed_sha256
        arm_value["gate_facts"] = gate_facts(list(binding.gate_ids))
        arm_value["result"] = result(raw, exit_code=exit_code)
        arm_result = arm_value["result"]
        assert isinstance(arm_result, dict)
        arm_result["stderr"] = output_fact(stderr)
        arm_result["result_sha256"] = shadow.result_sha256(arm_result)
        arm_value["primary_evidence"] = primary_evidence(
            shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
            len(binding.gate_ids),
            raw,
        )
        arm_value["semantic_projection"] = semantic_projection_receipt(
            shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
            raw,
            route=binding.route,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            seed_sha256=seed_sha256,
            exit_code=exit_code,
            adapter="role-gate-fixture-v3",
            seed_entries=entries,
            repository_root=root,
            stderr=stderr,
        )
        arm_value["counters"] = counters(
            processes=len(binding.gate_ids),
            commands=len(binding.gate_ids),
            actions=len(binding.gate_ids),
        )
    return data, directory, root, seed_raw


def _hash(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


def transport_stdout(route: str, head: str) -> tuple[bytes, int]:
    protocol = {
        "path": shadow.TRANSPORT_PROTOCOL_PATH,
        "sha256": _hash("protocol"),
        "stable_prefix_sha256": _hash("stable-prefix"),
        "stable_prefix_bytes": 10,
        "full_prefix_sha256": _hash("full-prefix"),
        "full_prefix_bytes": 20,
    }
    payload: dict[str, object] = {
        "schema_version": shadow.TRANSPORT_SCHEMA_VERSION,
        "requested_route": route,
        "route": route,
        "decision": "full-prefix",
        "source_kind": shadow.TRANSPORT_SOURCE_KIND,
        "commit": head,
        "requests": ["docs/audits/example.md#OP-01"],
        "protocol": protocol,
        "recovery_contract": shadow.TRANSPORT_RECOVERY_CONTRACT,
        "full_read_paths": ["docs/audits/example.md"],
        "protected_reopen_paths": ["docs/audits/example.md"],
        "transport_bytes": {
            "full_prefix": 20,
            "complete_originals": 50,
            "control_total": 70,
            "stable_prefix": 10,
            "packet": 0,
            "verification_input": 0,
            "candidate_total": None,
        },
        "reasons": [],
    }
    candidate = (
        route == shadow.SCENARIO_ROUTES[shadow.ShadowScenario.COMPACT_TRANSPORT][1]
    )
    if candidate:
        packet = {
            "schema_version": shadow.TRANSPORT_SCHEMA_VERSION,
            "decision": "packet",
            "commit": head,
            "requests": ["docs/audits/example.md#OP-01"],
        }
        packet_bytes = shadow.canonical_json_bytes(packet)
        payload.update(
            {
                "decision": "packet",
                "packet": packet,
                "packet_sha256": hashlib.sha256(packet_bytes).hexdigest(),
                "transport_bytes": {
                    "full_prefix": 20,
                    "complete_originals": 50,
                    "control_total": 70,
                    "stable_prefix": 10,
                    "packet": len(packet_bytes),
                    "verification_input": len(packet_bytes),
                    "candidate_total": 10 + 2 * len(packet_bytes),
                },
            }
        )
    transport = payload["transport_bytes"]
    assert isinstance(transport, dict)
    value = transport["candidate_total"] if candidate else transport["control_total"]
    assert isinstance(value, int)
    return shadow.canonical_json_bytes(payload) + b"\n", value


def grouped_probe_stdout(route: str, actions: int) -> bytes:
    candidate = route == shadow.SCENARIO_ROUTES[shadow.ShadowScenario.GROUPED_PROBES][1]
    selection: dict[str, object] = {
        "schema_version": shadow.GROUPING_SELECTION_SCHEMA_VERSION,
        "requested_route": route if candidate else None,
        "selected_route": route,
        "reason": "valid-attributable-evidence-plan"
        if candidate
        else "default-route-omitted",
        "input_sha256": _hash("probe-input"),
        "evidence_plan_sha256": _hash("probe-plan") if candidate else None,
    }
    selection["sha256"] = shadow.sha256_json(selection)
    baseline_actions = actions // 2
    mutation_actions = actions - baseline_actions
    payload: dict[str, object] = {
        "schema_version": 1,
        "mode": "grouped" if candidate else "full-singleton",
        "errors": [],
        "plan_errors": [],
        "selection": selection,
        "plan": {},
        "pre_run_action_plan": {},
        "economics": {"observed_command_actions": actions},
        "counters": {
            "groups_planned": 1,
            "groups_started": 1,
            "groups_matched": 1,
            "groups_skipped": 0,
            "baselines_measured": 1,
            "baselines_inherited": 0,
            "baseline_actions": baseline_actions,
            "mutation_actions": mutation_actions,
            "command_actions": actions,
            "restorations_verified": 1,
        },
        "groups": [],
        "results": [],
        "fail_stop": {},
        "duration": {},
        "success": True,
    }
    return shadow.canonical_json_bytes(payload) + b"\n"


def review_route_stdout(
    scenario: str,
    route: str,
    head: str,
    *,
    prefix_per_brief: int = 5,
) -> tuple[bytes, int]:
    typed = shadow.ShadowScenario(scenario)
    seed_sha256 = hashlib.sha256(static_fixture_seed_bytes(scenario)).hexdigest()
    basis = shadow._static_review_receipt_basis(typed, route, head, seed_sha256)
    planner_input = basis["planner_input"]
    routes = basis["routes"]
    delivery_input = copy.deepcopy(basis["delivery_input"])
    assert isinstance(planner_input, dict)
    assert isinstance(routes, list)
    assert isinstance(delivery_input, dict)
    delivery_input["full_prefix_bytes_per_brief"] = prefix_per_brief
    consumer = planner_input["consumer"]
    assert isinstance(consumer, str)
    candidate = route == EXPECTED_SCENARIO_ROUTES[scenario][1]
    route_bytes: dict[str, int] = {}
    for cluster in shadow.REVIEW_CLUSTERS:
        route_bytes[cluster] = sum(
            row["byte_count"]
            for row in routes
            if isinstance(row, dict)
            and isinstance(row.get("byte_count"), int)
            and isinstance(row.get("clusters"), list)
            and cluster in row["clusters"]
        )
    briefs: list[dict[str, object]] = []
    for cluster in shadow.REVIEW_CLUSTERS:
        brief_sources = [
            {"path": row["path"], "sha256": row["sha256"]}
            for row in routes
            if isinstance(row, dict)
            and isinstance(row.get("clusters"), list)
            and cluster in row["clusters"]
        ]
        if brief_sources:
            briefs.append({"cluster": cluster, "sources": brief_sources})
    delivery_input_sha256 = hashlib.sha256(
        shadow.canonical_json_bytes(delivery_input)
    ).hexdigest()
    payload: dict[str, object] = {
        "briefs": briefs,
        "consumer": consumer,
        "decision": "routed" if candidate else "full",
        "delivery_input": delivery_input,
        "delivery_input_sha256": delivery_input_sha256,
        "expected_head": head,
        "observed_head": head,
        "protected_reopen": {
            "bytes": sum(
                row["byte_count"]
                for row in routes
                if isinstance(row, dict) and isinstance(row.get("byte_count"), int)
            ),
            "paths": [
                row["path"]
                for row in routes
                if isinstance(row, dict) and isinstance(row.get("path"), str)
            ],
        },
        "reasons": [],
        "requested_route": route,
        "route_bytes": route_bytes,
        "routes": routes,
        "schema": shadow.REVIEW_ROUTE_SCHEMA,
        "selected_route": route,
    }
    prompt = sum(route_bytes.values())
    brief_count = len(briefs)
    prefix = prefix_per_brief * brief_count
    if not candidate:
        control = prefix + prompt
        payload["delivery_bytes"] = {
            "control": control,
            "control_brief_count": brief_count,
            "control_prefix": prefix,
            "control_prompt": prompt,
            "full_prefix_bytes_per_brief": prefix_per_brief,
        }
        return shadow.canonical_json_bytes(payload) + b"\n", control

    planner_stdout = 0
    for _ in range(32):
        candidate_total = prefix + prompt + planner_stdout
        payload["delivery_bytes"] = {
            "candidate": candidate_total,
            "candidate_brief_count": brief_count,
            "candidate_prefix": prefix,
            "candidate_prompt": prompt,
            "full_prefix_bytes_per_brief": prefix_per_brief,
            "planner_stdout": planner_stdout,
        }
        raw = shadow.canonical_json_bytes(payload) + b"\n"
        if len(raw) == planner_stdout:
            return raw, candidate_total
        planner_stdout = len(raw)
    raise AssertionError("review fixture fixed-point did not stabilize")


def node_action_record(action: str) -> dict[str, object]:
    argv = dict(node_evidence.FIXED_ACTIONS)[action]
    stdout = f"{action}-stdout\n".encode()
    stderr = b""
    return {
        "id": action,
        "argv": list(argv),
        "argv_sha256": node_evidence.sha256_json(list(argv)),
        "stdout_b64": base64.b64encode(stdout).decode("ascii"),
        "stdout_sha256": hashlib.sha256(stdout).hexdigest(),
        "stderr_b64": base64.b64encode(stderr).decode("ascii"),
        "stderr_sha256": hashlib.sha256(stderr).hexdigest(),
        "exit_code": 0,
        "started_monotonic_ns": 10,
        "ended_monotonic_ns": 11,
    }


def node_seed_sha256() -> str:
    return hashlib.sha256(shadow.node_b0_seed_manifest_bytes()).hexdigest()


def node_seed_entries() -> list[dict[str, str]]:
    manifest = shadow._validate_seed_manifest(shadow.node_b0_seed_manifest_bytes())
    entries = manifest["entries"]
    assert isinstance(entries, list)
    result: list[dict[str, str]] = []
    for raw in entries:
        assert isinstance(raw, dict)
        result.append(
            {
                "path": str(raw["path"]),
                "action": str(raw["action"]),
                "expected_base_sha256": str(raw["expected_base_sha256"]),
                "staged_b64": str(raw["staged_b64"]),
                "staged_sha256": str(raw["staged_sha256"]),
            }
        )
    return result


def node_binding(
    head: str, head_tree: str, index_tree: str, seed_sha256: str
) -> dict[str, object]:
    entries = node_seed_entries()
    paths = [entry["path"] for entry in entries]
    return {
        "cycle_id": "cycle-01",
        "batch_id": "batch-01",
        "producer_id": "producer-01",
        "run_id": "run-01",
        "task_class": "gates",
        "producer_authority": "evidence-only",
        "producer_route": node_evidence.CANDIDATE_ROUTE,
        "execution_owner": "producer-01",
        "verdict_owner": "verifier-01",
        "writer_terminal_evidence": [
            {
                "owner": "writer-01",
                "terminal_state": "complete",
                "final_head": head,
                "joined_at": "2020-01-01T00:00:00Z",
                "workspace_closeout": "clean",
            }
        ],
        "canonical_cwd": "/private/checkout",
        "worktree_git_dir": "/private/checkout/.git",
        "head": head,
        "head_tree": head_tree,
        "index_tree": index_tree,
        "staged_seed": {
            "schema": node_evidence.STAGED_SEED_SCHEMA,
            "seed_sha256": seed_sha256,
            "head_tree": head_tree,
            "index_tree": index_tree,
            "entries": [
                {
                    "path": entry["path"],
                    "expected_base_sha256": entry["expected_base_sha256"],
                    "staged_sha256": entry["staged_sha256"],
                    "worktree_sha256": entry["staged_sha256"],
                }
                for entry in entries
            ],
        },
        "staged_paths": paths,
        "tracked_worktree_diff": [],
        "untracked_paths": [],
        "report_stage": "before-report-staging",
        "verified_base": head,
        "subject_paths": paths,
        "subject_digests": dict.fromkeys(paths, "e" * 64),
        "committed_subject_diff": [],
        "tracked_subject_diff": [],
        "staged_subject_paths": paths,
        "untracked_subject_paths": [],
        "subject_comparison_statuses": [0, 0, 0, 0],
        "node_version": "v22.0.0",
        "npm_version": "10.0.0",
        "platform": "test-platform",
        "runtime_identity": {"implementation": "CPython", "version": "3.12.0"},
        "tool_versions": {
            "git": "git version test",
            "node": "v22.0.0",
            "npm": "10.0.0",
        },
        "environment_selectors": {
            "platform": "test-platform",
            "node_executable": "/closed/node",
            "npm_executable": "/closed/npm",
            "python_executable": "/closed/python",
        },
        "tool_path": node_evidence.TOOL_PATH,
        "tool_sha256": "f" * 64,
    }


def node_evidence_stdout(
    route: str,
    head: str,
    head_tree: str,
    index_tree: str,
    *,
    seed_sha256: str | None = None,
) -> tuple[bytes, int]:
    candidate = (
        route
        == shadow.SCENARIO_ROUTES[shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE][1]
    )
    consumers = list(shadow.NODE_B0_CONSUMERS)
    records = [node_action_record(action) for action in node_evidence.ACTION_IDS]
    binding = node_binding(
        head, head_tree, index_tree, seed_sha256 or node_seed_sha256()
    )
    payload = {
        "schema": node_evidence.SCHEMA,
        "route": route,
        "binding": binding,
        "consumers": consumers,
        "actions": (
            {
                "producer": {"kind": "executed", "records": records},
                "consumers": [
                    {
                        "id": consumer,
                        "kind": "reused",
                        "directly_read": True,
                        "envelope_sha256": "1" * 64,
                        "sentinel_sha256": "2" * 64,
                        "binding_sha256": node_evidence.sha256_json(binding),
                        "claim_sha256": str(index + 3) * 64,
                        "claim_index": index,
                    }
                    for index, consumer in enumerate(consumers)
                ],
            }
            if candidate
            else {
                "producer": {"kind": "none"},
                "consumers": [
                    {"id": consumer, "kind": "executed", "records": records}
                    for consumer in consumers
                ],
            }
        ),
        "external_batch": (
            {
                "kind": "external",
                "envelope_sha256": "1" * 64,
                "sentinel_sha256": "2" * 64,
                "directory_mode": "0700",
                "file_mode": "0600",
                "claim_before_actions": True,
                "outside_repository": True,
                "complete": True,
            }
            if candidate
            else {"kind": "none"}
        ),
    }
    return shadow.canonical_json_bytes(payload) + b"\n", 2 if candidate else 4


def node_plan_sha256(route: str, _head: str, _head_tree: str, _index_tree: str) -> str:
    return shadow.node_b0_action_plan_sha256(route)


def scenario_stdout(
    scenario: str,
    route: str,
    *,
    head: str,
    head_tree: str,
    index_tree: str,
    ids: list[str],
    requested_value: int,
) -> tuple[bytes, int]:
    if scenario == shadow.ShadowScenario.MEMOIZED_READER.value:
        return memo_stdout(requested_value), requested_value
    if scenario == shadow.ShadowScenario.EXECUTED_ROLE_GATE.value:
        return role_stdout(ids), len(ids)
    if scenario == shadow.ShadowScenario.COMPACT_TRANSPORT.value:
        return transport_stdout(route, head)
    if scenario == shadow.ShadowScenario.GROUPED_PROBES.value:
        return grouped_probe_stdout(route, requested_value), requested_value
    if scenario in {
        shadow.ShadowScenario.EXTENDED_REVIEW_ROUTE.value,
        shadow.ShadowScenario.REDO_REVIEW_ROUTE.value,
        shadow.ShadowScenario.LATEST_REVIEW_ROUTE.value,
    }:
        return review_route_stdout(scenario, route, head)
    if scenario == shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE.value:
        return node_evidence_stdout(route, head, head_tree, index_tree)
    raise AssertionError(f"unknown fixture scenario {scenario}")


def arm(
    identity: str,
    route: str,
    *,
    scenario: str,
    started: int,
    ended: int,
    ids: list[str],
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    argv_sha256: str,
    primary_value: int,
    raw: bytes | None = None,
) -> dict[str, object]:
    if raw is None:
        raw, primary_value = scenario_stdout(
            scenario,
            route,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            ids=ids,
            requested_value=primary_value,
        )
    value: dict[str, object] = {
        "identity": identity,
        "route": route,
        "argv_sha256": argv_sha256,
        "head": head,
        "head_tree": head_tree,
        "index_tree": index_tree,
        "seed_sha256": seed_sha256,
        "gate_facts": gate_facts(ids),
        "semantic_projection": semantic_projection_receipt(
            scenario,
            raw,
            route=route,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            seed_sha256=seed_sha256,
        ),
        "primary_evidence": primary_evidence(scenario, primary_value, raw),
        "started_monotonic_ns": started,
        "ended_monotonic_ns": ended,
        "result": result(raw),
        "counters": counters(processes=len(ids), commands=len(ids), actions=len(ids)),
        "costs": costs(ended - started),
    }
    if scenario == shadow.ShadowScenario.MEMOIZED_READER.value:
        value.update(memo_semantic_stdout(raw))
    return value


def replace_arm_raw(
    arm_value: dict[str, object],
    *,
    scenario: str,
    raw: bytes,
    primary_value: int,
    exit_code: int = 0,
    recompute_projection: bool = True,
) -> None:
    """Reseal a raw-producer mutation without changing its measured value.

    The mutation tests use this to prove that merely resealing the raw stream,
    its result digest, and its raw SHA receipt cannot make a caller-selected
    primary value pass.  The semantic receipt is also recomputed so a test can
    reach the intended primary-extractor boundary rather than fail earlier on
    a stale projection hash.
    """

    arm_value["result"] = result(raw, exit_code=exit_code)
    arm_value["primary_evidence"] = primary_evidence(
        scenario,
        primary_value,
        raw,
    )
    if scenario == shadow.ShadowScenario.MEMOIZED_READER.value:
        arm_value.update(memo_semantic_stdout(raw))
    if not recompute_projection:
        return
    route = arm_value["route"]
    head = arm_value["head"]
    head_tree = arm_value["head_tree"]
    index_tree = arm_value["index_tree"]
    seed_sha256 = arm_value["seed_sha256"]
    assert isinstance(route, str)
    assert isinstance(head, str)
    assert isinstance(head_tree, str)
    assert isinstance(index_tree, str)
    assert isinstance(seed_sha256, str)
    arm_value["semantic_projection"] = semantic_projection_receipt(
        scenario,
        raw,
        route=route,
        head=head,
        head_tree=head_tree,
        index_tree=index_tree,
        seed_sha256=seed_sha256,
        exit_code=exit_code,
    )


def replace_review_receipts(
    data: dict[str, object],
    *,
    scenario: str,
    head: str,
    control_raw: bytes,
    control_value: int,
    candidate_raw: bytes,
    candidate_value: int,
) -> None:
    """Bind one B0 review envelope to two raw receipts from the real planner."""

    observation = data["observation"]
    assert isinstance(observation, dict)
    observation["head"] = head
    arms = observation["arms"]
    assert isinstance(arms, dict)
    control = arms["control"]
    candidate = arms["candidate"]
    assert isinstance(control, dict)
    assert isinstance(candidate, dict)
    control["head"] = head
    candidate["head"] = head
    replace_arm_raw(
        control,
        scenario=scenario,
        raw=control_raw,
        primary_value=control_value,
    )
    replace_arm_raw(
        candidate,
        scenario=scenario,
        raw=candidate_raw,
        primary_value=candidate_value,
    )


def envelope(
    scenario: str = shadow.ShadowScenario.MEMOIZED_READER.value,
    *,
    external_result: bool = True,
) -> dict[str, object]:
    control_route, candidate_route = EXPECTED_SCENARIO_ROUTES[scenario]
    route = {"control": control_route, "candidate": candidate_route}
    route["sha256"] = shadow.route_sha256(route["control"], route["candidate"])
    observation_head = "a" * 40
    observation_head_tree = "b" * 40
    observation_index_tree = "d" * 40
    semantic_input = semantic_input_for(scenario)
    argv_sha256 = {
        "control": hashlib.sha256(b"control-argv").hexdigest(),
        "candidate": hashlib.sha256(b"candidate-argv").hexdigest(),
    }
    if scenario == shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE.value:
        argv_sha256 = {
            "control": node_plan_sha256(
                control_route,
                observation_head,
                observation_head_tree,
                observation_index_tree,
            ),
            "candidate": node_plan_sha256(
                candidate_route,
                observation_head,
                observation_head_tree,
                observation_index_tree,
            ),
        }
    if scenario == shadow.ShadowScenario.COMPACT_TRANSPORT.value:
        assert isinstance(semantic_input, dict)
        requests = semantic_input["requests"]
        assert isinstance(requests, list)
        argv_sha256 = {
            "control": shadow.transport_action_plan_sha256(control_route, requests),
            "candidate": shadow.transport_action_plan_sha256(candidate_route, requests),
        }
    seed_b64, seed_sha256 = frozen_bytes(static_fixture_seed_bytes(scenario))
    static_plans = static_fixture_action_plans(
        scenario, control_route, candidate_route, seed_sha256
    )
    if static_plans is not None:
        argv_sha256 = static_plans
    source_b64, source_sha256 = frozen_bytes(
        b"docs/audits/default-optimization-admission.md#OP-01"
    )
    assertion_b64, assertion_sha256 = frozen_bytes(
        b"semantic parity and declared primary reduction"
    )
    primary_id, primary_extractor = shadow.PRIMARY_METRIC_SPECS[
        shadow.ShadowScenario(scenario)
    ]
    declaration: dict[str, object] = {
        "phase": "prospective",
        "shadow_id": "shadow-run-v3",
        "revision": "D2-TEST-v3",
        "source_b64": source_b64,
        "source_sha256": source_sha256,
        "assertion_b64": assertion_b64,
        "assertion_sha256": assertion_sha256,
        "seed_b64": seed_b64,
        "seed_sha256": seed_sha256,
        "route": route,
        "argv_sha256": argv_sha256,
        "primary_metric": {
            "id": primary_id,
            "evidence_extractor": primary_extractor,
            "noise": 0,
            "strictly_lower": True,
        },
        "semantic_projection": {
            "schema": shadow.SEMANTIC_PROJECTION_SCHEMA,
            "adapter": shadow.SEMANTIC_PROJECTION_ADAPTERS[
                shadow.ShadowScenario(scenario)
            ],
            "input": semantic_input,
        },
        "comparison": shadow.COMPARISON_SCHEMA,
        "tolerances": {
            "tokens": {"kind": "unavailable"},
            "money": {"kind": "unavailable"},
            "wall_clock_ns": {
                "kind": "delta",
                "absolute": 1,
                "relative_ppm": 0,
            },
            "coordination": {
                "kind": "delta",
                "absolute": 0,
                "relative_ppm": 0,
            },
        },
        "one_shadow": 1,
        "declared_monotonic_ns": 10,
    }
    declaration["declaration_sha256"] = shadow.declaration_sha256(scenario, declaration)
    ids = ["lossless", "markdown-finding-reader"]
    candidate_ids = ["lossless"]
    if scenario != shadow.ShadowScenario.EXECUTED_ROLE_GATE.value:
        ids = []
        candidate_ids = []
    control_primary, candidate_primary = {
        shadow.ShadowScenario.MEMOIZED_READER.value: (2, 1),
        shadow.ShadowScenario.EXECUTED_ROLE_GATE.value: (2, 1),
        shadow.ShadowScenario.COMPACT_TRANSPORT.value: (70, 10),
        shadow.ShadowScenario.GROUPED_PROBES.value: (10, 5),
        shadow.ShadowScenario.EXTENDED_REVIEW_ROUTE.value: (50, 10),
        shadow.ShadowScenario.REDO_REVIEW_ROUTE.value: (50, 10),
        shadow.ShadowScenario.LATEST_REVIEW_ROUTE.value: (50, 10),
        shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE.value: (4, 2),
    }[scenario]
    cleanup: dict[str, object] = {
        "repository_writes": 0,
        "external_result": {"used": False},
    }
    if external_result:
        cleanup["external_result"] = {
            "used": True,
            "mode": "0600",
            "atomic": True,
            "outside_repository": True,
            "parent_mode": "0700",
            "parent_empty": True,
            "delete_after_verifier": True,
        }
    seed_digest = declaration["seed_sha256"]
    assert isinstance(seed_digest, str)
    observation: dict[str, object] = {
        "phase": "observed",
        "scenario": scenario,
        "shadow_id": declaration["shadow_id"],
        "run_number": 1,
        "declaration_sha256": declaration["declaration_sha256"],
        "revision": declaration["revision"],
        "route_sha256": route["sha256"],
        "head": observation_head,
        "head_tree": observation_head_tree,
        # The clean detached report head and deliberately staged seed differ.
        "index_tree": observation_index_tree,
        "seed_sha256": seed_digest,
        "base_clean_before_seed": True,
        "base_detached": True,
        "started_monotonic_ns": 11,
        "ended_monotonic_ns": 40,
        "arms": {
            "control": arm(
                "control",
                route["control"],
                scenario=scenario,
                started=12,
                ended=20,
                ids=ids,
                head=observation_head,
                head_tree=observation_head_tree,
                index_tree=observation_index_tree,
                seed_sha256=seed_digest,
                argv_sha256=argv_sha256["control"],
                primary_value=control_primary,
            ),
            "candidate": arm(
                "candidate",
                route["candidate"],
                scenario=scenario,
                started=21,
                ended=27,
                ids=candidate_ids,
                head=observation_head,
                head_tree=observation_head_tree,
                index_tree=observation_index_tree,
                seed_sha256=seed_digest,
                argv_sha256=argv_sha256["candidate"],
                primary_value=candidate_primary,
            ),
        },
        "overhead": {
            "candidate_attributed": {
                "counters": counters(),
                "costs": costs(0),
            }
        },
        "cleanup": cleanup,
    }
    return {
        "schema": shadow.SCHEMA,
        "scenario": scenario,
        "declaration": declaration,
        "observation": observation,
    }


def reseal(data: dict[str, object]) -> None:
    declaration = data["declaration"]
    assert isinstance(declaration, dict)
    scenario = data["scenario"]
    assert isinstance(scenario, str)
    declaration["declaration_sha256"] = shadow.declaration_sha256(scenario, declaration)


def declared_sha(data: dict[str, object]) -> str:
    declaration = data["declaration"]
    assert isinstance(declaration, dict)
    digest = declaration["declaration_sha256"]
    assert isinstance(digest, str)
    return digest


def generic_b0_inventory_marker() -> dict[str, object]:
    """Build only the separate seven-scenario B0 inventory marker for tests."""

    declarations: list[dict[str, object]] = []
    declaration_digests: list[tuple[str, str]] = []
    for scenario in shadow.GENERIC_B0_INVENTORY_SCENARIO_IDS:
        source = envelope(scenario)
        declaration = source["declaration"]
        assert isinstance(declaration, dict)
        digest = declared_sha(source)
        declarations.append(
            {"scenario": scenario, "declaration": copy.deepcopy(declaration)}
        )
        declaration_digests.append((scenario, digest))
    return {
        "schema": shadow.GENERIC_B0_INVENTORY_REPORT_SCHEMA,
        "marker": shadow.GENERIC_B0_INVENTORY_MARKER,
        "declarations": declarations,
        "vector_sha256": shadow.generic_b0_inventory_vector_sha256(declaration_digests),
    }


def reseal_generic_b0_inventory_marker(marker: dict[str, object]) -> None:
    """Recompute test-only internal declaration/vector digests after mutation."""

    declarations = marker["declarations"]
    assert isinstance(declarations, list)
    declaration_digests: list[tuple[str, str]] = []
    for entry in declarations:
        assert isinstance(entry, dict)
        scenario = entry["scenario"]
        declaration = entry["declaration"]
        assert isinstance(scenario, str)
        assert isinstance(declaration, dict)
        declaration["declaration_sha256"] = shadow.declaration_sha256(
            scenario, declaration
        )
        declaration_digests.append((scenario, declaration["declaration_sha256"]))
    marker["vector_sha256"] = shadow.generic_b0_inventory_vector_sha256(
        declaration_digests
    )


def generic_b0_inventory_report(
    seed_raw: bytes, *, marker: dict[str, object] | None = None
) -> bytes:
    """Append a strict non-role inventory beside the existing role-only marker."""

    marker_raw = shadow.canonical_json_bytes(
        generic_b0_inventory_marker() if marker is None else marker
    )
    report = role_fixture_committed_b0_report(seed_raw)
    if not report.endswith(b"\n"):
        report += b"\n"
    return (
        report
        + b"\n"
        + shadow.GENERIC_B0_INVENTORY_MARKER_BEGIN.encode("ascii")
        + b"\n```json\n"
        + marker_raw
        + b"\n```\n"
        + shadow.GENERIC_B0_INVENTORY_MARKER_END.encode("ascii")
        + b"\n"
    )


class OptimizationShadowTests(unittest.TestCase):
    def test_closed_scenario_inventory_is_exact_and_each_shape_validates(self) -> None:
        self.assertEqual(
            shadow.SCENARIO_IDS,
            (
                "memoized-reader-v3",
                "executed-role-gate-v3",
                "compact-transport-v3",
                "grouped-probes-v3",
                "extended-review-route-v3",
                "redo-review-route-v3",
                "latest-review-route-v3",
                "deterministic-node-reuse-v3",
            ),
        )
        self.assertEqual(
            {
                scenario.value: route
                for scenario, route in shadow.SCENARIO_ROUTES.items()
            },
            EXPECTED_SCENARIO_ROUTES,
        )
        self.assertEqual(
            {
                scenario.value: metric
                for scenario, metric in shadow.PRIMARY_METRIC_SPECS.items()
            },
            EXPECTED_PRIMARY_METRICS,
        )
        for scenario in shadow.SCENARIO_IDS:
            with self.subTest(scenario=scenario):
                validated = shadow.validate_envelope(envelope(scenario))
                self.assertEqual(validated["scenario"], scenario)
                observation = validated["observation"]
                assert isinstance(observation, dict)
                arms = observation["arms"]
                assert isinstance(arms, dict)
                for arm in arms.values():
                    assert isinstance(arm, dict)
                    semantic = arm["semantic_projection"]
                    assert isinstance(semantic, dict)
                    self.assertIs(semantic["admission_ready"], False)

    def test_closed_b0_fixture_plans_reject_declared_arbitrary_argv(self) -> None:
        """Only the code-owned command templates may seal these B0 arms."""

        scenarios = (
            shadow.ShadowScenario.MEMOIZED_READER,
            shadow.ShadowScenario.GROUPED_PROBES,
            shadow.ShadowScenario.EXTENDED_REVIEW_ROUTE,
            shadow.ShadowScenario.REDO_REVIEW_ROUTE,
            shadow.ShadowScenario.LATEST_REVIEW_ROUTE,
            shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE,
        )
        for scenario in scenarios:
            with self.subTest(scenario=scenario.value):
                source = envelope(scenario.value)
                declaration = source["declaration"]
                assert isinstance(declaration, dict)
                seed_b64 = declaration["seed_b64"]
                seed_sha256 = declaration["seed_sha256"]
                routes = declaration["route"]
                argv_sha256 = declaration["argv_sha256"]
                assert isinstance(seed_b64, str)
                assert isinstance(seed_sha256, str)
                assert isinstance(routes, dict)
                assert isinstance(argv_sha256, dict)
                control_route = routes["control"]
                candidate_route = routes["candidate"]
                assert isinstance(control_route, str)
                assert isinstance(candidate_route, str)
                expected_seed = (
                    shadow.node_b0_seed_manifest_bytes()
                    if scenario is shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE
                    else shadow.static_d2_seed_manifest_bytes(scenario)
                )
                self.assertEqual(base64.b64decode(seed_b64), expected_seed)
                expected = static_fixture_action_plans(
                    scenario.value,
                    control_route,
                    candidate_route,
                    seed_sha256,
                )
                self.assertIsNotNone(expected)
                self.assertEqual(argv_sha256, expected)
                self.assertEqual(
                    shadow.validate_envelope(source)["scenario"], scenario.value
                )

                forged = envelope(scenario.value)
                forged_declaration = forged["declaration"]
                forged_observation = forged["observation"]
                assert isinstance(forged_declaration, dict)
                assert isinstance(forged_observation, dict)
                forged_argv = forged_declaration["argv_sha256"]
                assert isinstance(forged_argv, dict)
                forged_argv["candidate"] = hashlib.sha256(
                    b"caller-selected argv"
                ).hexdigest()
                reseal(forged)
                forged_observation["declaration_sha256"] = declared_sha(forged)
                forged_arms = forged_observation["arms"]
                assert isinstance(forged_arms, dict)
                forged_candidate = forged_arms["candidate"]
                assert isinstance(forged_candidate, dict)
                forged_candidate["argv_sha256"] = forged_argv["candidate"]
                with self.assertRaisesRegex(
                    shadow.ShadowRefused,
                    "does not bind the closed .* action plan",
                ):
                    shadow.validate_envelope(forged)

    def test_grouped_fixture_reader_rejects_retargeted_stdout_through_core(
        self,
    ) -> None:
        """The core invokes the read-only grouped adapter when given its checkout."""

        scenario = shadow.ShadowScenario.GROUPED_PROBES.value
        control_route, candidate_route = EXPECTED_SCENARIO_ROUTES[scenario]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*argv: str) -> str:
                return subprocess.run(
                    ["git", *argv],
                    cwd=root,
                    check=True,
                    capture_output=True,
                    text=True,
                ).stdout.strip()

            for relative in (
                probe_runner.GROUPED_PROBE_TARGET_PATH,
                *probe_runner.GROUPED_PROBE_FIXTURE_STATIC_PATHS,
            ):
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes((ROOT / relative).read_bytes())
            seed_raw = shadow.static_d2_seed_manifest_bytes(
                shadow.ShadowScenario.GROUPED_PROBES
            )
            seed_path = root / probe_runner.GROUPED_PROBE_SEED_MANIFEST_PATH
            seed_path.parent.mkdir(parents=True, exist_ok=True)
            seed_path.write_bytes(seed_raw)
            git("init", "-q")
            git("config", "user.email", "shadow@example.test")
            git("config", "user.name", "Optimization Shadow")
            git(
                "add",
                probe_runner.GROUPED_PROBE_TARGET_PATH,
                *probe_runner.GROUPED_PROBE_FIXTURE_STATIC_PATHS,
                probe_runner.GROUPED_PROBE_SEED_MANIFEST_PATH,
            )
            git("commit", "-qm", "closed grouped fixture base")
            seed = shadow._validate_seed_manifest(seed_raw)
            entries = seed["entries"]
            assert isinstance(entries, list)
            for entry in entries:
                assert isinstance(entry, dict)
                path = entry["path"]
                staged_b64 = entry["staged_b64"]
                assert isinstance(path, str)
                assert isinstance(staged_b64, str)
                (root / path).write_bytes(base64.b64decode(staged_b64, validate=True))
            git("add", *(str(entry["path"]) for entry in entries))
            head = git("rev-parse", "HEAD")
            head_tree = git("rev-parse", "HEAD^{tree}")
            index_tree = git("write-tree")

            def payload_for(route: str) -> dict[str, object]:
                spec_path = (
                    probe_runner.GROUPED_PROBE_CONTROL_SPEC_PATH
                    if route == control_route
                    else probe_runner.GROUPED_PROBE_CANDIDATE_SPEC_PATH
                )
                batch = probe_runner.execute_with_evidence(
                    probe_runner.load_spec(root / spec_path), root
                )
                self.assertTrue(batch.ok, batch.as_dict())
                return batch.as_dict()

            control_payload = payload_for(control_route)
            candidate_payload = payload_for(candidate_route)
            source = envelope(scenario)
            observation = source["observation"]
            assert isinstance(observation, dict)
            observation.update(
                {"head": head, "head_tree": head_tree, "index_tree": index_tree}
            )
            arms = observation["arms"]
            assert isinstance(arms, dict)
            seed_sha256 = hashlib.sha256(seed_raw).hexdigest()
            for identity, route, payload, action_count in (
                ("control", control_route, control_payload, 4),
                ("candidate", candidate_route, candidate_payload, 3),
            ):
                arm_value = arms[identity]
                assert isinstance(arm_value, dict)
                raw = shadow.canonical_json_bytes(payload) + b"\n"
                arm_value.update(
                    {
                        "head": head,
                        "head_tree": head_tree,
                        "index_tree": index_tree,
                        "seed_sha256": seed_sha256,
                        "result": result(raw),
                        "primary_evidence": primary_evidence(
                            scenario, action_count, raw
                        ),
                        "semantic_projection": semantic_projection_receipt(
                            scenario,
                            raw,
                            route=route,
                            head=head,
                            head_tree=head_tree,
                            index_tree=index_tree,
                            seed_sha256=seed_sha256,
                            seed_entries=entries,
                            repository_root=root,
                        ),
                    }
                )
            self.assertEqual(
                shadow.validate_envelope(source, repository_root=root)["scenario"],
                scenario,
            )

            retargeted = copy.deepcopy(source)
            retargeted_observation = retargeted["observation"]
            assert isinstance(retargeted_observation, dict)
            retargeted_arms = retargeted_observation["arms"]
            assert isinstance(retargeted_arms, dict)
            candidate = retargeted_arms["candidate"]
            assert isinstance(candidate, dict)
            changed_payload = copy.deepcopy(candidate_payload)
            selection = changed_payload["selection"]
            assert isinstance(selection, dict)
            selection["input_sha256"] = "0" * 64
            selection_without_sha = dict(selection)
            selection_without_sha.pop("sha256")
            selection["sha256"] = shadow.sha256_json(selection_without_sha)
            changed_raw = shadow.canonical_json_bytes(changed_payload) + b"\n"
            candidate["result"] = result(changed_raw)
            candidate["primary_evidence"] = primary_evidence(scenario, 3, changed_raw)
            with self.assertRaisesRegex(
                shadow.ShadowRefused,
                "grouped fixture evidence is malformed.*fixed seeded managed-probe receipt",
            ):
                shadow.validate_envelope(retargeted, repository_root=root)

    def test_closed_action_plan_preimages_bind_grouped_bytes_and_review_stdin(
        self,
    ) -> None:
        """Specs, suite bytes, and planner stdin all alter their prospective hash."""

        grouped = shadow.ShadowScenario.GROUPED_PROBES
        grouped_seed = hashlib.sha256(
            shadow.static_d2_seed_manifest_bytes(grouped)
        ).hexdigest()
        grouped_route = shadow.SCENARIO_ROUTES[grouped][0]
        grouped_plan = shadow.grouped_probe_action_plan_sha256(
            grouped_route, grouped_seed
        )
        original_reader = shadow._closed_static_file_bytes
        for changed_path in shadow._GROUPED_PROBE_FIXTURE_FILE_SHA256:
            with self.subTest(grouped_path=changed_path):

                def changed_reader(
                    path: str,
                    expected_sha256: str,
                    label: str,
                    *,
                    canonical_json: bool,
                    _changed_path: str = changed_path,
                ) -> bytes:
                    raw = original_reader(
                        path,
                        expected_sha256,
                        label,
                        canonical_json=canonical_json,
                    )
                    return (
                        raw + b"\n# altered fixture input\n"
                        if path == _changed_path
                        else raw
                    )

                with patch.object(
                    shadow, "_closed_static_file_bytes", side_effect=changed_reader
                ):
                    self.assertNotEqual(
                        grouped_plan,
                        shadow.grouped_probe_action_plan_sha256(
                            grouped_route, grouped_seed
                        ),
                    )

        review = shadow.ShadowScenario.EXTENDED_REVIEW_ROUTE
        review_seed = hashlib.sha256(
            shadow.static_d2_seed_manifest_bytes(review)
        ).hexdigest()
        review_route = shadow.SCENARIO_ROUTES[review][1]
        review_plan = shadow.review_route_action_plan_sha256(
            review, review_route, review_seed
        )
        changed_input = copy.deepcopy(
            shadow.review_route_planner_input(review, review_route, review_seed)
        )
        changed_sources = changed_input["sources"]
        assert isinstance(changed_sources, list)
        assert isinstance(changed_sources[0], dict)
        changed_sources[0]["sha256"] = "0" * 64
        with patch.object(
            shadow, "_review_route_planner_input", return_value=changed_input
        ):
            self.assertNotEqual(
                review_plan,
                shadow.review_route_action_plan_sha256(
                    review, review_route, review_seed
                ),
            )

    def test_node_b0_declaration_rejects_foreign_seed_and_consumer_plan(self) -> None:
        """Neither a valid foreign seed nor a different Node consumer pair is B0."""

        scenario = shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE.value
        foreign_seed = deterministic_seed_bytes()
        foreign_seed_b64, foreign_seed_sha256 = frozen_bytes(foreign_seed)
        wrong_seed = envelope(scenario)
        declaration = wrong_seed["declaration"]
        observation = wrong_seed["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(observation, dict)
        declaration["seed_b64"] = foreign_seed_b64
        declaration["seed_sha256"] = foreign_seed_sha256
        reseal(wrong_seed)
        observation["declaration_sha256"] = declared_sha(wrong_seed)
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "Node B0 declaration seed does not match"
        ):
            shadow.validate_envelope(wrong_seed)

        wrong_consumers = envelope(scenario)
        declaration = wrong_consumers["declaration"]
        observation = wrong_consumers["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(observation, dict)
        argv_sha256 = declaration["argv_sha256"]
        route = declaration["route"]
        assert isinstance(argv_sha256, dict)
        assert isinstance(route, dict)
        foreign_consumers = [shadow.NODE_B0_CONSUMERS[0], "zz-consumer"]
        for arm in ("control", "candidate"):
            selected_route = route[arm]
            assert isinstance(selected_route, str)
            argv_sha256[arm] = node_evidence.action_plan_sha256(
                selected_route, foreign_consumers
            )
        reseal(wrong_consumers)
        observation["declaration_sha256"] = declared_sha(wrong_consumers)
        with self.assertRaisesRegex(shadow.ShadowRefused, "closed Node B0 action plan"):
            shadow.validate_envelope(wrong_consumers)

    def test_all_generic_scenarios_remain_preliminary_evidence(self) -> None:
        """No serialized scenario can turn matching mechanics into admission."""

        for scenario in shadow.SCENARIO_IDS:
            with self.subTest(scenario=scenario):
                comparison = shadow.compare_envelope(envelope(scenario))
                self.assertIn(
                    comparison["decision"],
                    {
                        shadow.PublicEvidenceDecision.PRELIMINARY,
                        shadow.PublicEvidenceDecision.BLOCKED,
                    },
                )
                self.assertNotEqual(comparison["decision"], "mechanically-eligible")
                self.assertEqual(
                    comparison["mechanical_match"],
                    comparison["decision"] == shadow.PublicEvidenceDecision.PRELIMINARY,
                )
                semantic = comparison["semantic_projection"]
                assert isinstance(semantic, dict)
                self.assertIs(semantic["admission_ready"], False)

    def test_every_generic_scenario_refuses_a_public_admission_marker(self) -> None:
        """A future adapter cannot reopen the serialized admission channel."""

        for scenario in shadow.SCENARIO_IDS:
            with self.subTest(scenario=scenario):
                source = envelope(scenario)
                observation = source["observation"]
                assert isinstance(observation, dict)
                arms = observation["arms"]
                assert isinstance(arms, dict)
                for arm in arms.values():
                    assert isinstance(arm, dict)
                    semantic = arm["semantic_projection"]
                    assert isinstance(semantic, dict)
                    semantic["admission_ready"] = True
                with self.assertRaisesRegex(
                    shadow.ShadowRefused, "must remain evidence-only"
                ):
                    shadow.validate_envelope(source)

    def test_full_envelope_binds_prospective_declaration_raw_and_normalized_output(
        self,
    ) -> None:
        source = envelope()
        validated = shadow.validate_envelope(source)
        self.assertEqual(validated, source)
        declaration = validated["declaration"]
        observation = validated["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(observation, dict)
        self.assertNotIn("head", declaration)
        self.assertNotIn("head_tree", declaration)
        self.assertNotIn("index_tree", declaration)
        self.assertNotEqual(observation["head_tree"], observation["index_tree"])
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        candidate_result = candidate["result"]
        assert isinstance(candidate_result, dict)
        stdout = candidate_result["stdout"]
        assert isinstance(stdout, dict)
        raw_stdout = base64.b64decode(stdout["raw_b64"])
        self.assertIn(b"optimization-observer-v3 ", raw_stdout)
        self.assertIn(b'"canonical_parser_calls":1', raw_stdout)
        control = arms["control"]
        assert isinstance(control, dict)
        control_result = control["result"]
        assert isinstance(control_result, dict)
        control_stdout = control_result["stdout"]
        assert isinstance(control_stdout, dict)
        self.assertNotEqual(control_stdout["raw_sha256"], stdout["raw_sha256"])
        self.assertEqual(
            control["semantic_stdout_sha256"],
            candidate["semantic_stdout_sha256"],
        )

    def test_memo_observer_keeps_raw_lower_counts_but_compares_stripped_stdout(
        self,
    ) -> None:
        source = envelope(shadow.ShadowScenario.MEMOIZED_READER.value)
        observation = source["observation"]
        assert isinstance(observation, dict)
        arms = observation["arms"]
        assert isinstance(arms, dict)
        control = arms["control"]
        candidate = arms["candidate"]
        assert isinstance(control, dict)
        assert isinstance(candidate, dict)
        control_evidence = control["primary_evidence"]
        candidate_evidence = candidate["primary_evidence"]
        assert isinstance(control_evidence, dict)
        assert isinstance(candidate_evidence, dict)
        self.assertGreater(control_evidence["value"], candidate_evidence["value"])
        control_raw = control["result"]
        candidate_raw = candidate["result"]
        assert isinstance(control_raw, dict)
        assert isinstance(candidate_raw, dict)
        control_stdout = control_raw["stdout"]
        candidate_stdout = candidate_raw["stdout"]
        assert isinstance(control_stdout, dict)
        assert isinstance(candidate_stdout, dict)
        self.assertNotEqual(
            control_stdout["raw_sha256"], candidate_stdout["raw_sha256"]
        )
        self.assertEqual(
            control["semantic_stdout_sha256"],
            candidate["semantic_stdout_sha256"],
        )
        self.assertEqual(
            shadow.validate_envelope(source)["scenario"],
            shadow.ShadowScenario.MEMOIZED_READER.value,
        )

        malformed = envelope(shadow.ShadowScenario.MEMOIZED_READER.value)
        malformed_observation = malformed["observation"]
        assert isinstance(malformed_observation, dict)
        malformed_arms = malformed_observation["arms"]
        assert isinstance(malformed_arms, dict)
        malformed_candidate = malformed_arms["candidate"]
        assert isinstance(malformed_candidate, dict)
        malformed_raw = b"same\noptimization-observer-v3 {not-json}\n"
        malformed_candidate["result"] = result(malformed_raw)
        with self.assertRaisesRegex(shadow.ShadowRefused, "malformed memo observer"):
            shadow.validate_envelope(malformed)

    def test_staged_index_seed_is_accepted_but_clean_head_or_changed_seed_refuses(
        self,
    ) -> None:
        source = envelope()
        observation = source["observation"]
        assert isinstance(observation, dict)
        self.assertNotEqual(
            observation["head_tree"],
            observation["index_tree"],
        )
        shadow.validate_envelope(source)

        no_seed = envelope()
        observation = no_seed["observation"]
        assert isinstance(observation, dict)
        observation["index_tree"] = observation["head_tree"]
        with self.assertRaisesRegex(shadow.ShadowRefused, "staged seed"):
            shadow.validate_envelope(no_seed)

        changed_seed = envelope()
        changed_observation = changed_seed["observation"]
        assert isinstance(changed_observation, dict)
        changed_observation["index_tree"] = "e" * 40
        with self.assertRaisesRegex(shadow.ShadowRefused, "its observation"):
            shadow.validate_envelope(changed_seed)

    def test_comparator_counts_candidate_overhead_and_derives_coordination(
        self,
    ) -> None:
        source = envelope()
        comparison = shadow.compare_envelope(source)
        self.assertEqual(
            comparison["decision"], shadow.PublicEvidenceDecision.PRELIMINARY
        )
        self.assertTrue(comparison["mechanical_match"])
        dimensions = comparison["dimensions"]
        assert isinstance(dimensions, dict)
        wall_clock = dimensions["wall_clock_ns"]
        coordination = dimensions["coordination"]
        assert isinstance(wall_clock, dict)
        assert isinstance(coordination, dict)
        self.assertEqual(wall_clock["candidate_total"], 6)
        self.assertEqual(coordination["candidate_total"], 0)

        overhead = source["observation"]
        assert isinstance(overhead, dict)
        overhead_data = overhead["overhead"]
        assert isinstance(overhead_data, dict)
        attributed = overhead_data["candidate_attributed"]
        assert isinstance(attributed, dict)
        overhead_costs = attributed["costs"]
        assert isinstance(overhead_costs, dict)
        overhead_costs["wall_clock_ns"] = 4
        blocked = shadow.compare_envelope(source)
        self.assertEqual(blocked["decision"], "blocked")
        blocked_dimensions = blocked["dimensions"]
        assert isinstance(blocked_dimensions, dict)
        blocked_wall = blocked_dimensions["wall_clock_ns"]
        assert isinstance(blocked_wall, dict)
        self.assertEqual(blocked_wall["candidate_attributed_overhead"], 4)
        self.assertEqual(blocked_wall["candidate_total"], 10)
        self.assertFalse(blocked_wall["passed"])

        coordination_source = envelope()
        coordination_observation = coordination_source["observation"]
        assert isinstance(coordination_observation, dict)
        coordination_arms = coordination_observation["arms"]
        assert isinstance(coordination_arms, dict)
        coordination_candidate = coordination_arms["candidate"]
        assert isinstance(coordination_candidate, dict)
        coordination_counters = coordination_candidate["counters"]
        assert isinstance(coordination_counters, dict)
        coordination_counters["actions"] = 1
        derived = shadow.compare_envelope(coordination_source)
        derived_dimensions = derived["dimensions"]
        assert isinstance(derived_dimensions, dict)
        derived_coordination = derived_dimensions["coordination"]
        assert isinstance(derived_coordination, dict)
        self.assertEqual(derived_coordination["candidate_total"], 1)
        self.assertFalse(derived_coordination["passed"])
        self.assertEqual(derived["decision"], "blocked")

        manual_cost = envelope()
        manual_observation = manual_cost["observation"]
        assert isinstance(manual_observation, dict)
        manual_arms = manual_observation["arms"]
        assert isinstance(manual_arms, dict)
        manual_candidate = manual_arms["candidate"]
        assert isinstance(manual_candidate, dict)
        manual_costs = manual_candidate["costs"]
        assert isinstance(manual_costs, dict)
        manual_costs["coordination"] = 0
        with self.assertRaisesRegex(shadow.ShadowRefused, "unknown field"):
            shadow.validate_envelope(manual_cost)

    def test_comparator_uses_ceiling_relative_delta_and_strict_zero_noise_primary(
        self,
    ) -> None:
        source = envelope()
        declaration = source["declaration"]
        observation = source["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(observation, dict)
        tolerances = declaration["tolerances"]
        assert isinstance(tolerances, dict)
        tolerances["wall_clock_ns"] = {
            "kind": "delta",
            "absolute": 0,
            "relative_ppm": 250_000,
        }
        reseal(source)
        observation["declaration_sha256"] = declared_sha(source)
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        candidate["ended_monotonic_ns"] = 31
        candidate_costs = candidate["costs"]
        assert isinstance(candidate_costs, dict)
        candidate_costs["wall_clock_ns"] = 10
        passing = shadow.compare_envelope(source)
        passing_dimensions = passing["dimensions"]
        assert isinstance(passing_dimensions, dict)
        passing_wall = passing_dimensions["wall_clock_ns"]
        assert isinstance(passing_wall, dict)
        self.assertEqual(passing_wall["allowed"], 2)
        self.assertTrue(passing_wall["passed"])

        candidate["ended_monotonic_ns"] = 32
        candidate_costs["wall_clock_ns"] = 11
        failing = shadow.compare_envelope(source)
        failing_dimensions = failing["dimensions"]
        assert isinstance(failing_dimensions, dict)
        failing_wall = failing_dimensions["wall_clock_ns"]
        assert isinstance(failing_wall, dict)
        self.assertEqual(failing_wall["allowed"], 2)
        self.assertFalse(failing_wall["passed"])

        equal_primary = envelope()
        equal_observation = equal_primary["observation"]
        assert isinstance(equal_observation, dict)
        equal_arms = equal_observation["arms"]
        assert isinstance(equal_arms, dict)
        equal_candidate = equal_arms["candidate"]
        assert isinstance(equal_candidate, dict)
        replace_arm_raw(
            equal_candidate,
            scenario=shadow.ShadowScenario.MEMOIZED_READER.value,
            raw=memo_stdout(2),
            primary_value=2,
        )
        equal_result = shadow.compare_envelope(equal_primary)
        equal_primary_result = equal_result["primary"]
        assert isinstance(equal_primary_result, dict)
        self.assertFalse(equal_primary_result["passed"])
        self.assertEqual(equal_result["decision"], "blocked")

        noise = envelope()
        noise_declaration = noise["declaration"]
        noise_observation = noise["observation"]
        assert isinstance(noise_declaration, dict)
        assert isinstance(noise_observation, dict)
        primary = noise_declaration["primary_metric"]
        assert isinstance(primary, dict)
        primary["noise"] = 1
        reseal(noise)
        noise_observation["declaration_sha256"] = declared_sha(noise)
        with self.assertRaisesRegex(shadow.ShadowRefused, "exactly zero"):
            shadow.validate_envelope(noise)

    def test_semantic_projection_is_code_derived_not_caller_authored_json(self) -> None:
        source = envelope()
        observation = source["observation"]
        assert isinstance(observation, dict)
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        candidate["semantic_parity_b64"] = base64.b64encode(b"{}").decode("ascii")
        with self.assertRaisesRegex(shadow.ShadowRefused, "unknown field"):
            shadow.validate_envelope(source)

        forged = envelope()
        forged_observation = forged["observation"]
        assert isinstance(forged_observation, dict)
        forged_arms = forged_observation["arms"]
        assert isinstance(forged_arms, dict)
        forged_candidate = forged_arms["candidate"]
        assert isinstance(forged_candidate, dict)
        receipt = forged_candidate["semantic_projection"]
        assert isinstance(receipt, dict)
        receipt["projection_sha256"] = "0" * 64
        with self.assertRaisesRegex(shadow.ShadowRefused, "not code-derived"):
            shadow.validate_envelope(forged)

        adapter = envelope()
        adapter_declaration = adapter["declaration"]
        adapter_observation = adapter["observation"]
        assert isinstance(adapter_declaration, dict)
        assert isinstance(adapter_observation, dict)
        declaration_projection = adapter_declaration["semantic_projection"]
        assert isinstance(declaration_projection, dict)
        declaration_projection["adapter"] = "caller-made-up-v3"
        reseal(adapter)
        adapter_observation["declaration_sha256"] = declared_sha(adapter)
        with self.assertRaisesRegex(shadow.ShadowRefused, "closed adapter"):
            shadow.validate_envelope(adapter)

        index_adapter = envelope(shadow.ShadowScenario.COMPACT_TRANSPORT.value)
        index_declaration = index_adapter["declaration"]
        index_observation = index_adapter["observation"]
        assert isinstance(index_declaration, dict)
        assert isinstance(index_observation, dict)
        index_declaration_projection = index_declaration["semantic_projection"]
        assert isinstance(index_declaration_projection, dict)
        index_declaration_projection["adapter"] = "compact-transport-index-v3"
        reseal(index_adapter)
        index_observation["declaration_sha256"] = declared_sha(index_adapter)
        index_arms = index_observation["arms"]
        assert isinstance(index_arms, dict)
        for arm_value in index_arms.values():
            assert isinstance(arm_value, dict)
            index_receipt = arm_value["semantic_projection"]
            assert isinstance(index_receipt, dict)
            index_receipt["adapter"] = "compact-transport-index-v3"
        with self.assertRaisesRegex(
            shadow.ShadowRefused,
            "transport (?:primary extractor|semantic adapter) is malformed",
        ):
            shadow.validate_envelope(index_adapter, repository_root=Path.cwd())

    def test_transport_target_tuple_is_prospective_and_cannot_be_retargeted(
        self,
    ) -> None:
        source = envelope(shadow.ShadowScenario.COMPACT_TRANSPORT.value)
        declaration = source["declaration"]
        observation = source["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(observation, dict)
        projection = declaration["semantic_projection"]
        assert isinstance(projection, dict)
        frozen_input = projection["input"]
        assert isinstance(frozen_input, dict)
        frozen_input["requests"] = ["docs/audits/example.md#OP-02"]
        frozen_input["sha256"] = shadow.sha256_json(
            {
                "schema": shadow.TRANSPORT_REQUEST_INPUT_SCHEMA,
                "requests": frozen_input["requests"],
            }
        )
        reseal(source)
        observation["declaration_sha256"] = declared_sha(source)
        with self.assertRaisesRegex(
            shadow.ShadowRefused,
            "argv_sha256 does not bind the frozen compact transport request tuple",
        ):
            shadow.validate_envelope(source)

        raw_target = envelope(shadow.ShadowScenario.COMPACT_TRANSPORT.value)
        raw_observation = raw_target["observation"]
        assert isinstance(raw_observation, dict)
        arms = raw_observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        candidate_result = candidate["result"]
        assert isinstance(candidate_result, dict)
        stdout = candidate_result["stdout"]
        assert isinstance(stdout, dict)
        raw = base64.b64decode(stdout["raw_b64"])
        payload = json.loads(raw)
        payload["requests"] = ["docs/audits/example.md#OP-02"]
        packet = payload["packet"]
        assert isinstance(packet, dict)
        packet["requests"] = ["docs/audits/example.md#OP-02"]
        payload["packet_sha256"] = hashlib.sha256(
            shadow.canonical_json_bytes(packet)
        ).hexdigest()
        retargeted_raw = shadow.canonical_json_bytes(payload) + b"\n"
        primary = candidate["primary_evidence"]
        assert isinstance(primary, dict)
        primary_value = primary["value"]
        assert isinstance(primary_value, int)
        candidate["result"] = result(retargeted_raw)
        candidate["primary_evidence"] = primary_evidence(
            shadow.ShadowScenario.COMPACT_TRANSPORT.value,
            primary_value,
            retargeted_raw,
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused,
            "transport requests differ from the frozen declaration",
        ):
            shadow.validate_envelope(raw_target)

    def test_transport_index_adapter_uses_the_explicit_target_worktree_root(
        self,
    ) -> None:
        """The code checkout and the D2 target checkout can be different."""
        fixture_root = (
            Path(__file__).resolve().parent
            / "fixtures/default-optimization-admission-v3"
        )
        workspace_root = Path(__file__).resolve().parents[1]
        source_relative = (
            "tests/fixtures/default-optimization-admission-v3/transport/source.md"
        )
        guide_relative = (
            "tests/fixtures/default-optimization-admission-v3/transport/guide.md"
        )
        seed_raw = (fixture_root / "seeds/transport.json").read_bytes()
        seed = json.loads(seed_raw)
        self.assertIsInstance(seed, dict)
        entries = seed["entries"]
        self.assertIsInstance(entries, list)
        with tempfile.TemporaryDirectory() as target_name:
            target = Path(target_name)

            def git(*argv: str) -> str:
                return subprocess.run(
                    ["git", *argv],
                    cwd=target,
                    check=True,
                    capture_output=True,
                    text=True,
                ).stdout.strip()

            git("init", "-q")
            git("config", "user.email", "target@example.com")
            git("config", "user.name", "Transport Target")
            for relative in (source_relative, guide_relative):
                destination = target / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes((workspace_root / relative).read_bytes())
            git("add", "--", source_relative, guide_relative)
            git("commit", "-qm", "transport target fixture")
            head = git("rev-parse", "HEAD")
            head_tree = git("rev-parse", "HEAD^{tree}")
            entry = entries[0]
            self.assertIsInstance(entry, dict)
            staged_b64 = entry["staged_b64"]
            self.assertIsInstance(staged_b64, str)
            (target / guide_relative).write_bytes(base64.b64decode(staged_b64))
            git("add", "--", guide_relative)
            index_tree = git("write-tree")
            seed_sha256 = hashlib.sha256(seed_raw).hexdigest()
            request = f"{guide_relative}#IMPL-01"
            candidate_build = context_packet.build_transport_manifest(
                target,
                head,
                [request],
                route=context_packet.COMPACT_TRANSPORT_ROUTE,
                index_tree=index_tree,
                seed_sha256=seed_sha256,
            )
            candidate = context_packet.verify_transport_manifest(
                target,
                head,
                [request],
                candidate_build,
                route=context_packet.COMPACT_TRANSPORT_ROUTE,
                index_tree=index_tree,
                seed_sha256=seed_sha256,
            )
            semantic_input = {
                "schema": shadow.TRANSPORT_REQUEST_INPUT_SCHEMA,
                "requests": [request],
                "sha256": shadow.sha256_json(
                    {
                        "schema": shadow.TRANSPORT_REQUEST_INPUT_SCHEMA,
                        "requests": [request],
                    }
                ),
            }
            result_value = result(shadow.canonical_json_bytes(candidate) + b"\n")
            projection, admission_ready = shadow._semantic_projection_components(
                shadow.ShadowScenario.COMPACT_TRANSPORT,
                result_value,
                adapter=context_packet.TRANSPORT_INDEX_ADAPTER,
                route=context_packet.COMPACT_TRANSPORT_ROUTE,
                head=head,
                head_tree=head_tree,
                index_tree=index_tree,
                seed_sha256=seed_sha256,
                seed_entries=entries,
                semantic_input=semantic_input,
                node_receipt_bindings=None,
                repository_root=target,
                label="separate target",
            )
            self.assertFalse(admission_ready)
            self.assertEqual(projection["requests"], [request])
            with (
                patch.object(
                    shadow,
                    "_load_transport_projection_extractor",
                    return_value=lambda _payload, **_kwargs: {
                        "projection": projection,
                        "admission_ready": True,
                    },
                ),
                self.assertRaisesRegex(
                    shadow.ShadowRefused,
                    "missing field\\(s\\): replay_ready",
                ),
            ):
                shadow._semantic_projection_components(
                    shadow.ShadowScenario.COMPACT_TRANSPORT,
                    result_value,
                    adapter=context_packet.TRANSPORT_INDEX_ADAPTER,
                    route=context_packet.COMPACT_TRANSPORT_ROUTE,
                    head=head,
                    head_tree=head_tree,
                    index_tree=index_tree,
                    seed_sha256=seed_sha256,
                    seed_entries=entries,
                    semantic_input=semantic_input,
                    node_receipt_bindings=None,
                    repository_root=target,
                    label="legacy positive adapter",
                )
            with self.assertRaisesRegex(
                shadow.ShadowRefused, "transport semantic adapter is malformed"
            ):
                shadow._semantic_projection_components(
                    shadow.ShadowScenario.COMPACT_TRANSPORT,
                    result_value,
                    adapter=context_packet.TRANSPORT_INDEX_ADAPTER,
                    route=context_packet.COMPACT_TRANSPORT_ROUTE,
                    head=head,
                    head_tree=head_tree,
                    index_tree=index_tree,
                    seed_sha256=seed_sha256,
                    seed_entries=entries,
                    semantic_input=semantic_input,
                    node_receipt_bindings=None,
                    repository_root=Path.cwd(),
                    label="wrong toolkit root",
                )

    def test_transport_retargeting_still_needs_the_original_b0_hash(self) -> None:
        """A self-consistent new tuple is not a substitute for committed B0."""
        source = envelope(shadow.ShadowScenario.COMPACT_TRANSPORT.value)
        original_declaration_sha256 = declared_sha(source)
        declaration = source["declaration"]
        observation = source["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(observation, dict)
        projection_input = declaration["semantic_projection"]
        assert isinstance(projection_input, dict)
        frozen_input = projection_input["input"]
        assert isinstance(frozen_input, dict)
        retargeted_requests = ["docs/audits/example.md#OP-02"]
        frozen_input["requests"] = retargeted_requests
        frozen_input["sha256"] = shadow.sha256_json(
            {
                "schema": shadow.TRANSPORT_REQUEST_INPUT_SCHEMA,
                "requests": retargeted_requests,
            }
        )
        routes = declaration["route"]
        argv_hashes = declaration["argv_sha256"]
        assert isinstance(routes, dict)
        assert isinstance(argv_hashes, dict)
        for arm_name in ("control", "candidate"):
            route = routes[arm_name]
            assert isinstance(route, str)
            argv_hashes[arm_name] = shadow.transport_action_plan_sha256(
                route, retargeted_requests
            )

        arms = observation["arms"]
        assert isinstance(arms, dict)
        for arm_name in ("control", "candidate"):
            arm_value = arms[arm_name]
            assert isinstance(arm_value, dict)
            route = arm_value["route"]
            head = arm_value["head"]
            head_tree = arm_value["head_tree"]
            index_tree = arm_value["index_tree"]
            seed_sha256 = arm_value["seed_sha256"]
            assert all(
                isinstance(value, str)
                for value in (route, head, head_tree, index_tree, seed_sha256)
            )
            declared_argv = argv_hashes[arm_name]
            assert isinstance(declared_argv, str)
            arm_value["argv_sha256"] = declared_argv
            raw, _unused = transport_stdout(route, head)
            payload = json.loads(raw)
            payload["requests"] = retargeted_requests
            packet = payload.get("packet")
            if isinstance(packet, dict):
                packet["requests"] = retargeted_requests
                payload["packet_sha256"] = hashlib.sha256(
                    shadow.canonical_json_bytes(packet)
                ).hexdigest()
            retargeted_raw = shadow.canonical_json_bytes(payload) + b"\n"
            primary = arm_value["primary_evidence"]
            assert isinstance(primary, dict)
            primary_value = primary["value"]
            assert isinstance(primary_value, int)
            arm_value["result"] = result(retargeted_raw)
            arm_value["primary_evidence"] = primary_evidence(
                shadow.ShadowScenario.COMPACT_TRANSPORT.value,
                primary_value,
                retargeted_raw,
            )
            semantic_projection = {
                "commit": head,
                "full_read_paths": payload["full_read_paths"],
                "requests": retargeted_requests,
            }
            arm_value["semantic_projection"] = {
                "schema": shadow.SEMANTIC_PROJECTION_SCHEMA,
                "adapter": "compact-transport-manifest-v3",
                "binding_sha256": shadow._semantic_projection_binding(
                    adapter="compact-transport-manifest-v3",
                    scenario=shadow.ShadowScenario.COMPACT_TRANSPORT,
                    route=route,
                    head=head,
                    head_tree=head_tree,
                    index_tree=index_tree,
                    seed_sha256=seed_sha256,
                    raw_sha256=hashlib.sha256(retargeted_raw).hexdigest(),
                ),
                "projection_sha256": shadow.sha256_json(semantic_projection),
                "admission_ready": False,
            }

        reseal(source)
        observation["declaration_sha256"] = declared_sha(source)
        validated_declaration = shadow.validate_envelope(source)["declaration"]
        assert isinstance(validated_declaration, dict)
        self.assertEqual(
            validated_declaration["declaration_sha256"],
            declared_sha(source),
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused,
            "does not match the committed B0 declaration",
        ):
            shadow.validate_envelope(
                source,
                expected_declaration_sha256=original_declaration_sha256,
            )

    def test_fresh_report_provenance_cross_binds_head_tree_seed_and_index(self) -> None:
        source = envelope()
        report_head_files = report_head_files_for_seed(source)
        seeded_path = next(iter(report_head_files))
        verified = shadow.verify_report_provenance(
            source,
            report_head="a" * 40,
            report_head_tree="b" * 40,
            replayed_index_tree="d" * 40,
            report_head_files=report_head_files,
            expected_declaration_sha256=declared_sha(source),
        )
        self.assertEqual(verified, source)
        cases = (
            ({"report_head": "e" * 40}, "does not match the committed B0 report"),
            (
                {"report_head_tree": "e" * 40},
                "does not match the committed B0 report tree",
            ),
            (
                {"replayed_index_tree": "e" * 40},
                "does not match the verifier's seeded replay",
            ),
            (
                {"report_head_files": {seeded_path: b"wrong base bytes\n"}},
                "expected_base_sha256",
            ),
        )
        for override, expected in cases:
            with self.subTest(override=override):
                arguments: dict[str, object] = {
                    "report_head": "a" * 40,
                    "report_head_tree": "b" * 40,
                    "replayed_index_tree": "d" * 40,
                    "report_head_files": report_head_files,
                    "expected_declaration_sha256": declared_sha(source),
                }
                arguments.update(override)
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    shadow.verify_report_provenance(source, **arguments)  # type: ignore[arg-type]

    def test_prospective_declaration_freezes_bytes_not_its_future_report_head(
        self,
    ) -> None:
        source = envelope()
        declaration = source["declaration"]
        observation = source["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(observation, dict)
        self.assertEqual(
            set(declaration),
            {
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
            },
        )
        expected = declared_sha(source)
        for field, replacement, error in (
            ("source_b64", "eA==", "source_sha256"),
            ("assertion_b64", "eA==", "assertion_sha256"),
            ("seed_b64", "eA==", "seed_sha256"),
        ):
            with self.subTest(field=field):
                mutated = envelope()
                mutated_declaration = mutated["declaration"]
                assert isinstance(mutated_declaration, dict)
                mutated_declaration[field] = replacement
                with self.assertRaisesRegex(shadow.ShadowRefused, error):
                    shadow.validate_envelope(
                        mutated, expected_declaration_sha256=expected
                    )

        declaration["head"] = observation["head"]
        with self.assertRaisesRegex(shadow.ShadowRefused, "unknown field"):
            shadow.validate_envelope(source, expected_declaration_sha256=expected)

    def test_binding_and_result_mutations_refuse_individually(self) -> None:
        changes: dict[str, tuple[object, str]] = {
            "unknown scenario": ("unknown-v3", "closed V3 scenario"),
            "post-result declaration digest": ("0" * 64, "prospective binding"),
            "second run": (2, "run_number"),
            "dirty base": (False, "base_clean_before_seed"),
            "changed staged index": ("e" * 40, "its observation"),
        }
        for name, (replacement, expected) in changes.items():
            with self.subTest(name=name):
                source = envelope()
                declaration = source["declaration"]
                observation = source["observation"]
                assert isinstance(declaration, dict)
                assert isinstance(observation, dict)
                if name == "unknown scenario":
                    source["scenario"] = replacement
                    observation["scenario"] = replacement
                elif name == "post-result declaration digest":
                    observation["declaration_sha256"] = replacement
                elif name == "second run":
                    observation["run_number"] = replacement
                elif name == "dirty base":
                    observation["base_clean_before_seed"] = replacement
                else:
                    observation["index_tree"] = replacement
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    shadow.validate_envelope(source)

    def test_closed_route_pair_and_closed_primary_metric_refuse(self) -> None:
        cross_scenario = envelope()
        declaration = cross_scenario["declaration"]
        observation = cross_scenario["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(observation, dict)
        route = declaration["route"]
        assert isinstance(route, dict)
        route["candidate"] = "candidate-role-aware-v3"
        route["sha256"] = shadow.route_sha256(route["control"], route["candidate"])
        reseal(cross_scenario)
        observation["route_sha256"] = route["sha256"]
        observation["declaration_sha256"] = declaration["declaration_sha256"]
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        candidate["route"] = route["candidate"]
        with self.assertRaisesRegex(shadow.ShadowRefused, "closed pair"):
            shadow.validate_envelope(cross_scenario)

        wrong_primary = envelope()
        wrong_declaration = wrong_primary["declaration"]
        wrong_observation = wrong_primary["observation"]
        assert isinstance(wrong_declaration, dict)
        assert isinstance(wrong_observation, dict)
        primary_metric = wrong_declaration["primary_metric"]
        assert isinstance(primary_metric, dict)
        primary_metric["id"] = "tokens"
        reseal(wrong_primary)
        wrong_observation["declaration_sha256"] = wrong_declaration[
            "declaration_sha256"
        ]
        with self.assertRaisesRegex(shadow.ShadowRefused, "closed metric/extractor"):
            shadow.validate_envelope(wrong_primary)

    def test_primary_metric_noise_and_evidence_cannot_be_post_result_selected(
        self,
    ) -> None:
        cases = (
            ("missing noise", None, "missing field"),
            ("non-strict primary", False, "strictly_lower must be true"),
        )
        for name, replacement, expected in cases:
            with self.subTest(name=name):
                source = envelope()
                declaration = source["declaration"]
                observation = source["observation"]
                assert isinstance(declaration, dict)
                assert isinstance(observation, dict)
                primary_metric = declaration["primary_metric"]
                assert isinstance(primary_metric, dict)
                if name == "missing noise":
                    del primary_metric["noise"]
                else:
                    primary_metric["strictly_lower"] = replacement
                reseal(source)
                observation["declaration_sha256"] = declared_sha(source)
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    shadow.validate_envelope(source)

        source = envelope()
        observation = source["observation"]
        assert isinstance(observation, dict)
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        evidence = candidate["primary_evidence"]
        assert isinstance(evidence, dict)
        evidence["value"] = 99
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "does not match the code-extracted raw evidence"
        ):
            shadow.validate_envelope(source)

    def test_raw_producer_metric_mutations_cannot_be_resealed_by_the_caller(
        self,
    ) -> None:
        """Each closed extractor defeats a valid-looking stale metric receipt."""

        compact = envelope(shadow.ShadowScenario.COMPACT_TRANSPORT.value)
        compact_observation = compact["observation"]
        assert isinstance(compact_observation, dict)
        compact_arms = compact_observation["arms"]
        assert isinstance(compact_arms, dict)
        compact_candidate = compact_arms["candidate"]
        assert isinstance(compact_candidate, dict)
        compact_evidence = compact_candidate["primary_evidence"]
        compact_result = compact_candidate["result"]
        assert isinstance(compact_evidence, dict)
        assert isinstance(compact_result, dict)
        compact_stdout = compact_result["stdout"]
        assert isinstance(compact_stdout, dict)
        compact_payload = json.loads(base64.b64decode(compact_stdout["raw_b64"]))
        assert isinstance(compact_payload, dict)
        compact_protocol = compact_payload["protocol"]
        compact_transport = compact_payload["transport_bytes"]
        assert isinstance(compact_protocol, dict)
        assert isinstance(compact_transport, dict)
        compact_protocol["stable_prefix_bytes"] = 11
        compact_transport["stable_prefix"] = 11
        packet = compact_payload["packet"]
        assert isinstance(packet, dict)
        compact_transport["candidate_total"] = 11 + 2 * len(
            shadow.canonical_json_bytes(packet)
        )
        compact_raw = shadow.canonical_json_bytes(compact_payload) + b"\n"
        compact_value = compact_evidence["value"]
        assert isinstance(compact_value, int)
        replace_arm_raw(
            compact_candidate,
            scenario=shadow.ShadowScenario.COMPACT_TRANSPORT.value,
            raw=compact_raw,
            primary_value=compact_value,
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "does not match the code-extracted raw evidence"
        ):
            shadow.validate_envelope(compact)

        grouped = envelope(shadow.ShadowScenario.GROUPED_PROBES.value)
        grouped_observation = grouped["observation"]
        assert isinstance(grouped_observation, dict)
        grouped_arms = grouped_observation["arms"]
        assert isinstance(grouped_arms, dict)
        grouped_candidate = grouped_arms["candidate"]
        assert isinstance(grouped_candidate, dict)
        grouped_evidence = grouped_candidate["primary_evidence"]
        grouped_result = grouped_candidate["result"]
        assert isinstance(grouped_evidence, dict)
        assert isinstance(grouped_result, dict)
        grouped_stdout = grouped_result["stdout"]
        assert isinstance(grouped_stdout, dict)
        grouped_payload = json.loads(base64.b64decode(grouped_stdout["raw_b64"]))
        assert isinstance(grouped_payload, dict)
        grouped_counters = grouped_payload["counters"]
        grouped_economics = grouped_payload["economics"]
        assert isinstance(grouped_counters, dict)
        assert isinstance(grouped_economics, dict)
        grouped_counters["baseline_actions"] = 3
        grouped_counters["command_actions"] = 6
        grouped_economics["observed_command_actions"] = 6
        grouped_raw = shadow.canonical_json_bytes(grouped_payload) + b"\n"
        grouped_value = grouped_evidence["value"]
        assert isinstance(grouped_value, int)
        replace_arm_raw(
            grouped_candidate,
            scenario=shadow.ShadowScenario.GROUPED_PROBES.value,
            raw=grouped_raw,
            primary_value=grouped_value,
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "does not match the code-extracted raw evidence"
        ):
            shadow.validate_envelope(grouped)

        node = envelope(shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE.value)
        node_observation = node["observation"]
        assert isinstance(node_observation, dict)
        node_arms = node_observation["arms"]
        assert isinstance(node_arms, dict)
        node_candidate = node_arms["candidate"]
        assert isinstance(node_candidate, dict)
        node_evidence = node_candidate["primary_evidence"]
        node_result = node_candidate["result"]
        assert isinstance(node_evidence, dict)
        assert isinstance(node_result, dict)
        node_stdout = node_result["stdout"]
        assert isinstance(node_stdout, dict)
        node_payload = json.loads(base64.b64decode(node_stdout["raw_b64"]))
        assert isinstance(node_payload, dict)
        node_payload["node_actions"] = 2
        node_raw = shadow.canonical_json_bytes(node_payload) + b"\n"
        node_value = node_evidence["value"]
        assert isinstance(node_value, int)
        replace_arm_raw(
            node_candidate,
            scenario=shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE.value,
            raw=node_raw,
            primary_value=node_value,
            recompute_projection=False,
        )
        with self.assertRaisesRegex(shadow.ShadowRefused, "Node evidence is malformed"):
            shadow.validate_envelope(node)

    def test_role_requires_the_real_dispatcher_observer_even_when_raw_is_resealed(
        self,
    ) -> None:
        source = envelope(shadow.ShadowScenario.EXECUTED_ROLE_GATE.value)
        observation = source["observation"]
        assert isinstance(observation, dict)
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        fake_raw = b'{"launched":1,"observer":"not-dispatcher"}\n'
        replace_arm_raw(
            candidate,
            scenario=shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
            raw=fake_raw,
            primary_value=1,
            recompute_projection=False,
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "malformed executed-gate observer"
        ):
            shadow.validate_envelope(source)

    def test_review_route_bytes_without_generalized_all_in_receipts_are_blocked(
        self,
    ) -> None:
        for scenario in REVIEW_SCENARIOS:
            source = envelope(scenario)
            observation = source["observation"]
            assert isinstance(observation, dict)
            arms = observation["arms"]
            assert isinstance(arms, dict)
            candidate = arms["candidate"]
            assert isinstance(candidate, dict)
            candidate_result = candidate["result"]
            assert isinstance(candidate_result, dict)
            candidate_stdout = candidate_result["stdout"]
            assert isinstance(candidate_stdout, dict)
            legacy_payload = json.loads(base64.b64decode(candidate_stdout["raw_b64"]))
            assert isinstance(legacy_payload, dict)
            for field in (
                "briefs",
                "delivery_bytes",
                "delivery_input",
                "delivery_input_sha256",
            ):
                legacy_payload.pop(field)
            legacy_raw = shadow.canonical_json_bytes(legacy_payload) + b"\n"
            replace_arm_raw(
                candidate,
                scenario=scenario,
                raw=legacy_raw,
                primary_value=0,
            )
            with (
                self.subTest(scenario=scenario),
                self.assertRaisesRegex(
                    shadow.ShadowRefused,
                    "generalized all-in review delivery receipt",
                ),
            ):
                shadow.validate_envelope(source)

    def test_review_all_in_receipts_bind_briefs_input_and_arm_specific_totals(
        self,
    ) -> None:
        scenario = shadow.ShadowScenario.EXTENDED_REVIEW_ROUTE.value
        control_route, candidate_route = EXPECTED_SCENARIO_ROUTES[scenario]

        stale_metric = envelope(scenario)
        stale_observation = stale_metric["observation"]
        assert isinstance(stale_observation, dict)
        stale_arms = stale_observation["arms"]
        assert isinstance(stale_arms, dict)
        stale_candidate = stale_arms["candidate"]
        assert isinstance(stale_candidate, dict)
        stale_evidence = stale_candidate["primary_evidence"]
        assert isinstance(stale_evidence, dict)
        old_value = stale_evidence["value"]
        assert isinstance(old_value, int)
        alternative_raw, _ = review_route_stdout(
            scenario,
            candidate_route,
            "a" * 40,
            prefix_per_brief=7,
        )
        replace_arm_raw(
            stale_candidate,
            scenario=scenario,
            raw=alternative_raw,
            primary_value=old_value,
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "does not bind the closed planner input"
        ):
            shadow.validate_envelope(stale_metric)

        different_input = envelope(scenario)
        different_observation = different_input["observation"]
        assert isinstance(different_observation, dict)
        different_arms = different_observation["arms"]
        assert isinstance(different_arms, dict)
        different_candidate = different_arms["candidate"]
        assert isinstance(different_candidate, dict)
        alternative_raw, alternative_value = review_route_stdout(
            scenario,
            candidate_route,
            "a" * 40,
            prefix_per_brief=7,
        )
        replace_arm_raw(
            different_candidate,
            scenario=scenario,
            raw=alternative_raw,
            primary_value=alternative_value,
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "does not bind the closed planner input"
        ):
            shadow.validate_envelope(different_input)

        bad_brief = envelope(scenario)
        bad_observation = bad_brief["observation"]
        assert isinstance(bad_observation, dict)
        bad_arms = bad_observation["arms"]
        assert isinstance(bad_arms, dict)
        bad_candidate = bad_arms["candidate"]
        assert isinstance(bad_candidate, dict)
        bad_result = bad_candidate["result"]
        assert isinstance(bad_result, dict)
        bad_stdout = bad_result["stdout"]
        assert isinstance(bad_stdout, dict)
        bad_payload = json.loads(base64.b64decode(bad_stdout["raw_b64"]))
        assert isinstance(bad_payload, dict)
        bad_briefs = bad_payload["briefs"]
        assert isinstance(bad_briefs, list)
        assert isinstance(bad_briefs[0], dict)
        bad_briefs[0]["sources"] = []
        malformed_raw = shadow.canonical_json_bytes(bad_payload) + b"\n"
        replace_arm_raw(
            bad_candidate,
            scenario=scenario,
            raw=malformed_raw,
            primary_value=0,
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "brief sources are malformed"
        ):
            shadow.validate_envelope(bad_brief)

        wrong_shape = envelope(scenario)
        wrong_observation = wrong_shape["observation"]
        assert isinstance(wrong_observation, dict)
        wrong_arms = wrong_observation["arms"]
        assert isinstance(wrong_arms, dict)
        wrong_control = wrong_arms["control"]
        assert isinstance(wrong_control, dict)
        control_raw, control_value = review_route_stdout(
            scenario,
            control_route,
            "a" * 40,
        )
        candidate_raw, _ = review_route_stdout(
            scenario,
            candidate_route,
            "a" * 40,
        )
        control_payload = json.loads(control_raw)
        candidate_payload = json.loads(candidate_raw)
        assert isinstance(control_payload, dict)
        assert isinstance(candidate_payload, dict)
        control_payload["delivery_bytes"] = candidate_payload["delivery_bytes"]
        wrong_shape_raw = shadow.canonical_json_bytes(control_payload) + b"\n"
        replace_arm_raw(
            wrong_control,
            scenario=scenario,
            raw=wrong_shape_raw,
            primary_value=control_value,
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "missing field|unknown field"
        ):
            shadow.validate_envelope(wrong_shape)

        for mutation, expected in (
            ("delivery input digest", "does not bind delivery_input"),
            (
                "non-full control route",
                "(?:not canonical full coverage|closed planner input)",
            ),
            ("brief source digest", "brief sources do not bind routes"),
            ("receipt prefix", "does not bind per-brief prefix"),
            ("candidate stdout fixed point", "candidate all-in delivery accounting"),
        ):
            source = envelope(scenario)
            observation = source["observation"]
            assert isinstance(observation, dict)
            arms = observation["arms"]
            assert isinstance(arms, dict)
            candidate = arms["candidate"]
            assert isinstance(candidate, dict)
            candidate_result = candidate["result"]
            assert isinstance(candidate_result, dict)
            candidate_stdout = candidate_result["stdout"]
            assert isinstance(candidate_stdout, dict)
            payload = json.loads(base64.b64decode(candidate_stdout["raw_b64"]))
            assert isinstance(payload, dict)
            if mutation == "delivery input digest":
                payload["delivery_input_sha256"] = "0" * 64
            elif mutation == "non-full control route":
                delivery_input = payload["delivery_input"]
                assert isinstance(delivery_input, dict)
                controls = delivery_input["control_routes"]
                assert isinstance(controls, list)
                assert isinstance(controls[0], dict)
                controls[0]["assignments"] = ["C1"]
                payload["delivery_input_sha256"] = hashlib.sha256(
                    shadow.canonical_json_bytes(delivery_input)
                ).hexdigest()
            elif mutation == "brief source digest":
                briefs = payload["briefs"]
                assert isinstance(briefs, list)
                assert isinstance(briefs[0], dict)
                brief_sources = briefs[0]["sources"]
                assert isinstance(brief_sources, list)
                assert isinstance(brief_sources[0], dict)
                brief_sources[0]["sha256"] = "0" * 64
            else:
                delivery_bytes = payload["delivery_bytes"]
                assert isinstance(delivery_bytes, dict)
                if mutation == "receipt prefix":
                    delivery_bytes["full_prefix_bytes_per_brief"] = 6
                else:
                    delivery_bytes["planner_stdout"] = 0
            raw = shadow.canonical_json_bytes(payload) + b"\n"
            replace_arm_raw(
                candidate,
                scenario=scenario,
                raw=raw,
                primary_value=0,
            )
            with (
                self.subTest(mutation=mutation),
                self.assertRaisesRegex(shadow.ShadowRefused, expected),
            ):
                shadow.validate_envelope(source)

    def test_static_b0_review_receipts_refuse_other_planner_input(
        self,
    ) -> None:
        """A valid planner receipt cannot substitute a different B0 stdin.

        Two sources deliberately share C3.  The real producer must issue one
        candidate brief containing both sources, rather than inflating prefix
        cost by source membership.  The B0 fixture must still refuse it: its
        code-owned action plan names a different source inventory and stdin.
        """

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*argv: str) -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    ["git", *argv],
                    cwd=root,
                    check=True,
                    capture_output=True,
                    text=True,
                )

            git("init", "-q")
            git("config", "user.email", "shadow@example.com")
            git("config", "user.name", "Optimization Shadow")
            source_paths = ("src/a.py", "src/b.py")
            for path, content in zip(
                source_paths, (b"A" * 2_000, b"B" * 2_000), strict=True
            ):
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
            git("add", "--", "src")
            git("commit", "-qm", "planner fixture")
            head = git("rev-parse", "HEAD").stdout.strip()
            source_digests = {
                path: hashlib.sha256((root / path).read_bytes()).hexdigest()
                for path in source_paths
            }
            sources = [
                {
                    "path": path,
                    "sha256": source_digests[path],
                    "classification": "covered",
                    "assignments": ["C3"],
                }
                for path in source_paths
            ]
            delivery = {
                "full_prefix_bytes_per_brief": 97,
                "control_routes": [
                    {"path": path, "assignments": [planner.FULL]}
                    for path in source_paths
                ],
            }
            consumers = {
                shadow.ShadowScenario.EXTENDED_REVIEW_ROUTE.value: "extended",
                shadow.ShadowScenario.REDO_REVIEW_ROUTE.value: "redo",
                shadow.ShadowScenario.LATEST_REVIEW_ROUTE.value: "latest",
            }
            for scenario, consumer in consumers.items():
                with self.subTest(scenario=scenario):
                    control_route, candidate_route = EXPECTED_SCENARIO_ROUTES[scenario]
                    common: dict[str, object] = {
                        "schema": planner.SCHEMA,
                        "expected_head": head,
                        "expected_paths": list(source_paths),
                        "consumer": consumer,
                        "sources": sources,
                        "delivery": delivery,
                    }
                    control_receipt = planner.build_route_plan(
                        root, {**common, "route": control_route}
                    )
                    candidate_receipt = planner.build_route_plan(
                        root, {**common, "route": candidate_route}
                    )

                    self.assertEqual(control_receipt["decision"], "full")
                    self.assertEqual(candidate_receipt["decision"], "routed")
                    candidate_briefs = candidate_receipt["briefs"]
                    self.assertIsInstance(candidate_briefs, list)
                    expected_clusters = (
                        ["C1", "C2", "C3"] if consumer == "latest" else ["C3"]
                    )
                    self.assertEqual(
                        [brief["cluster"] for brief in candidate_briefs],
                        expected_clusters,
                    )
                    for brief in candidate_briefs:
                        self.assertIsInstance(brief, dict)
                        self.assertEqual(
                            brief["sources"],
                            [
                                {"path": path, "sha256": source_digests[path]}
                                for path in source_paths
                            ],
                        )
                    control_delivery = control_receipt["delivery_bytes"]
                    candidate_delivery = candidate_receipt["delivery_bytes"]
                    assert isinstance(control_delivery, dict)
                    assert isinstance(candidate_delivery, dict)
                    control_value = control_delivery["control"]
                    candidate_value = candidate_delivery["candidate"]
                    assert isinstance(control_value, int)
                    assert isinstance(candidate_value, int)
                    control_raw = planner.canonical_json_bytes(control_receipt) + b"\n"
                    candidate_raw = (
                        planner.canonical_json_bytes(candidate_receipt) + b"\n"
                    )

                    source = envelope(scenario)
                    replace_review_receipts(
                        source,
                        scenario=scenario,
                        head=head,
                        control_raw=control_raw,
                        control_value=control_value,
                        candidate_raw=candidate_raw,
                        candidate_value=candidate_value,
                    )
                    with self.assertRaisesRegex(
                        shadow.ShadowRefused,
                        "do not bind the closed planner input",
                    ):
                        shadow.validate_envelope(source)

                    tampered_receipt = copy.deepcopy(candidate_receipt)
                    routes = tampered_receipt["routes"]
                    briefs = tampered_receipt["briefs"]
                    assert isinstance(routes, list)
                    assert isinstance(briefs, list)
                    assert isinstance(routes[0], dict)
                    changed_path = routes[0]["path"]
                    assert isinstance(changed_path, str)
                    routes[0]["sha256"] = "f" * 64
                    for brief in briefs:
                        assert isinstance(brief, dict)
                        brief_sources = brief["sources"]
                        assert isinstance(brief_sources, list)
                        for brief_source in brief_sources:
                            assert isinstance(brief_source, dict)
                            if brief_source["path"] == changed_path:
                                brief_source["sha256"] = "f" * 64
                    tampered_raw = (
                        planner.canonical_json_bytes(tampered_receipt) + b"\n"
                    )
                    mismatch = envelope(scenario)
                    replace_review_receipts(
                        mismatch,
                        scenario=scenario,
                        head=head,
                        control_raw=control_raw,
                        control_value=control_value,
                        candidate_raw=tampered_raw,
                        candidate_value=candidate_value,
                    )
                    with self.assertRaisesRegex(
                        shadow.ShadowRefused, "do not bind the closed planner input"
                    ):
                        shadow.validate_envelope(mismatch)

    def test_seed_manifest_is_closed_ordered_and_replays_only_its_bound_head_bytes(
        self,
    ) -> None:
        seed_raw = deterministic_seed_bytes()
        self.assertEqual(
            shadow.apply_seed_manifest(seed_raw, {SEED_PATH: SEED_BASE_BYTES}),
            {SEED_PATH: SEED_STAGED_BYTES},
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "does not bind supplied HEAD"
        ):
            shadow.apply_seed_manifest(seed_raw, {SEED_PATH: b"wrong base\n"})

        def mutated_seed(**entry_changes: object) -> bytes:
            manifest = json.loads(seed_raw)
            assert isinstance(manifest, dict)
            entries = manifest["entries"]
            assert isinstance(entries, list)
            assert len(entries) == 1
            entry = entries[0]
            assert isinstance(entry, dict)
            entry.update(entry_changes)
            return shadow.canonical_json_bytes(manifest)

        for changes, expected in (
            ({"path": "../outside.md"}, "safe repository-relative"),
            ({"path": ".git/config"}, "safe repository-relative"),
            ({"action": "delete"}, "action is not closed"),
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaisesRegex(shadow.ShadowRefused, expected),
            ):
                shadow.apply_seed_manifest(
                    mutated_seed(**changes),
                    {SEED_PATH: SEED_BASE_BYTES},
                )

        bare = shadow.canonical_json_bytes({"entries": []})
        source = envelope()
        declaration = source["declaration"]
        observation = source["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(observation, dict)
        declaration["seed_b64"], declaration["seed_sha256"] = frozen_bytes(bare)
        reseal(source)
        observation["declaration_sha256"] = declared_sha(source)
        with self.assertRaisesRegex(shadow.ShadowRefused, "seed_manifest"):
            shadow.validate_envelope(source)

        malformed_schema = json.loads(seed_raw)
        assert isinstance(malformed_schema, dict)
        malformed_schema["schema"] = "other-seed-v3"
        with self.assertRaisesRegex(shadow.ShadowRefused, "schema"):
            shadow._validate_seed_manifest(
                shadow.canonical_json_bytes(malformed_schema)
            )

        empty_entries = {"schema": shadow.SEED_SCHEMA, "entries": []}
        with self.assertRaisesRegex(shadow.ShadowRefused, "non-empty list"):
            shadow._validate_seed_manifest(shadow.canonical_json_bytes(empty_entries))

        unordered = json.loads(seed_raw)
        assert isinstance(unordered, dict)
        unordered_entries = unordered["entries"]
        assert isinstance(unordered_entries, list)
        assert len(unordered_entries) == 1
        second_entry = dict(unordered_entries[0])
        second_entry["path"] = "a-before-fixtures.md"
        unordered_entries.append(second_entry)
        with self.assertRaisesRegex(shadow.ShadowRefused, "strictly ordered"):
            shadow._validate_seed_manifest(shadow.canonical_json_bytes(unordered))

        bad_staged_sha = json.loads(seed_raw)
        assert isinstance(bad_staged_sha, dict)
        bad_staged_entries = bad_staged_sha["entries"]
        assert isinstance(bad_staged_entries, list)
        assert isinstance(bad_staged_entries[0], dict)
        bad_staged_entries[0]["staged_sha256"] = "0" * 64
        with self.assertRaisesRegex(shadow.ShadowRefused, "does not bind staged_b64"):
            shadow._validate_seed_manifest(shadow.canonical_json_bytes(bad_staged_sha))

        unchanged_seed = json.loads(seed_raw)
        assert isinstance(unchanged_seed, dict)
        unchanged_entries = unchanged_seed["entries"]
        assert isinstance(unchanged_entries, list)
        assert isinstance(unchanged_entries[0], dict)
        unchanged_entries[0]["expected_base_sha256"] = unchanged_entries[0][
            "staged_sha256"
        ]
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "does not describe a staged change"
        ):
            shadow._validate_seed_manifest(shadow.canonical_json_bytes(unchanged_seed))

        with self.assertRaisesRegex(shadow.ShadowRefused, "cannot read"):
            shadow.apply_seed_manifest(seed_raw, {})

    def test_every_literal_route_rejects_a_cross_scenario_candidate(self) -> None:
        pairs = tuple(EXPECTED_SCENARIO_ROUTES.items())
        for index, (scenario, (_, candidate)) in enumerate(pairs):
            with self.subTest(scenario=scenario):
                source = envelope(scenario)
                replacement = pairs[(index + 1) % len(pairs)][1][1]
                self.assertNotEqual(candidate, replacement)
                declaration = source["declaration"]
                observation = source["observation"]
                assert isinstance(declaration, dict)
                assert isinstance(observation, dict)
                route = declaration["route"]
                assert isinstance(route, dict)
                route["candidate"] = replacement
                route["sha256"] = shadow.route_sha256(
                    route["control"],
                    replacement,
                )
                reseal(source)
                observation["declaration_sha256"] = declared_sha(source)
                observation["route_sha256"] = route["sha256"]
                arms = observation["arms"]
                assert isinstance(arms, dict)
                candidate_arm = arms["candidate"]
                assert isinstance(candidate_arm, dict)
                candidate_arm["route"] = replacement
                with self.assertRaisesRegex(shadow.ShadowRefused, "closed pair"):
                    shadow.validate_envelope(source)

    def test_missing_duplicate_or_command_like_data_cannot_be_interpreted(self) -> None:
        missing = envelope()
        declaration = missing["declaration"]
        assert isinstance(declaration, dict)
        del declaration["seed_sha256"]
        with self.assertRaisesRegex(shadow.ShadowRefused, "missing field"):
            shadow.validate_envelope(missing)

        injected = envelope()
        observation = injected["observation"]
        assert isinstance(observation, dict)
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        candidate["command"] = "sh -c 'touch SHOULD_NOT_EXIST'"
        with self.assertRaisesRegex(shadow.ShadowRefused, "unknown field"):
            shadow.validate_envelope(injected)

        gate_injection = envelope(shadow.ShadowScenario.EXECUTED_ROLE_GATE.value)
        gate_observation = gate_injection["observation"]
        assert isinstance(gate_observation, dict)
        gate_arms = gate_observation["arms"]
        assert isinstance(gate_arms, dict)
        gate_control = gate_arms["control"]
        assert isinstance(gate_control, dict)
        facts = gate_control["gate_facts"]
        assert isinstance(facts, dict)
        facts["ids"] = ["lossless", "sh -c touch-marker"]
        facts["ids_sha256"] = shadow.gate_ids_sha256(facts["ids"])
        with self.assertRaisesRegex(shadow.ShadowRefused, "closed GateId"):
            shadow.validate_envelope(gate_injection)

        duplicate_json = '{"schema":"one","schema":"two"}'
        with self.assertRaisesRegex(shadow.ShadowRefused, "duplicate JSON key"):
            shadow.load_json_strict(io.StringIO(duplicate_json))

    def test_malformed_result_parity_retry_and_gate_count_refuse(self) -> None:
        cases: list[tuple[str, object, str]] = [
            ("bad base64", "not base64!", "strict base64"),
            ("retry", 1, "retries"),
            ("gate launched mismatch", 9, "launched"),
        ]
        for name, replacement, expected in cases:
            with self.subTest(name=name):
                source = envelope(shadow.ShadowScenario.EXECUTED_ROLE_GATE.value)
                observation = source["observation"]
                assert isinstance(observation, dict)
                arms = observation["arms"]
                assert isinstance(arms, dict)
                control = arms["control"]
                assert isinstance(control, dict)
                if name == "bad base64":
                    result_value = control["result"]
                    assert isinstance(result_value, dict)
                    stdout = result_value["stdout"]
                    assert isinstance(stdout, dict)
                    stdout["raw_b64"] = replacement
                elif name == "retry":
                    count = control["counters"]
                    assert isinstance(count, dict)
                    count["retries"] = replacement
                else:
                    facts = control["gate_facts"]
                    assert isinstance(facts, dict)
                    facts["launched"] = replacement
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    shadow.validate_envelope(source)

        mismatch = envelope()
        mismatch_observation = mismatch["observation"]
        assert isinstance(mismatch_observation, dict)
        mismatch_arms = mismatch_observation["arms"]
        assert isinstance(mismatch_arms, dict)
        candidate = mismatch_arms["candidate"]
        assert isinstance(candidate, dict)
        different_stdout = memo_stdout(1, ordinary=b"different")
        replace_arm_raw(
            candidate,
            scenario=shadow.ShadowScenario.MEMOIZED_READER.value,
            raw=different_stdout,
            primary_value=1,
        )
        with self.assertRaisesRegex(shadow.ShadowRefused, "semantic stdout differs"):
            shadow.validate_envelope(mismatch)

    def test_schema_and_result_fact_boundaries_refuse_malformed_data(self) -> None:
        helper_cases = (
            (
                lambda: shadow.canonical_json_bytes({"bad": {"set"}}),
                "not canonical JSON",
            ),
            (lambda: shadow._mapping_copy([], "value"), "JSON object"),
            (lambda: shadow._mapping_copy({1: "value"}, "value"), "non-string key"),
            (
                lambda: shadow._object({"wanted": 1, "extra": 2}, "shape", ("wanted",)),
                "unknown field",
            ),
            (lambda: shadow._string("", "text"), "non-empty string"),
            (lambda: shadow._identifier("not safe!", "id"), "safe identifier"),
            (lambda: shadow._sha("F" * 64, "hash"), "lowercase SHA-256"),
            (
                lambda: shadow._sha("a" * 39, "tree", git_object=True),
                "lowercase Git object digest",
            ),
            (lambda: shadow._integer(True, "number"), "non-negative integer"),
            (lambda: shadow._strict_boolean(1, "flag"), "must be a boolean"),
            (lambda: shadow._base64_bytes(None, "bytes"), "base64 text"),
            (lambda: shadow._base64_bytes("not base64!", "bytes"), "strict base64"),
            (lambda: shadow._base64_bytes("Zh==", "bytes"), "canonical base64"),
            (
                lambda: shadow._validate_measurement(
                    "unavailable", "measure", allow_unavailable=False
                ),
                "cannot be unavailable",
            ),
        )
        for check, expected in helper_cases:
            with (
                self.subTest(expected=expected),
                self.assertRaisesRegex(shadow.ShadowRefused, expected),
            ):
                check()

        with self.assertRaisesRegex(shadow.ShadowRefused, "unknown field"):
            shadow._validate_observed_costs(
                {**costs(1), "coordination": 0}, "availability"
            )
        with self.assertRaisesRegex(shadow.ShadowRefused, "invalid shape"):
            shadow._validate_tolerance(
                {"kind": "delta", "absolute": 0},
                "tolerance",
                dimension="wall_clock_ns",
            )
        with self.assertRaisesRegex(shadow.ShadowRefused, "cannot be unavailable"):
            shadow._validate_tolerance(
                {"kind": "unavailable"},
                "tolerance",
                dimension="coordination",
            )

        raw_digest = output_fact(b"raw\n")
        raw_digest["raw_sha256"] = "0" * 64
        with self.assertRaisesRegex(shadow.ShadowRefused, "raw_sha256"):
            shadow._validate_output_fact(raw_digest, "fact")

        not_normalized = output_fact(b"raw\r\n")
        not_normalized["normalized_b64"] = not_normalized["raw_b64"]
        not_normalized["normalized_sha256"] = not_normalized["raw_sha256"]
        with self.assertRaisesRegex(shadow.ShadowRefused, "not normalized"):
            shadow._validate_output_fact(not_normalized, "fact")

        normalized_digest = output_fact(b"raw\n")
        normalized_digest["normalized_sha256"] = "0" * 64
        with self.assertRaisesRegex(shadow.ShadowRefused, "normalized_sha256"):
            shadow._validate_output_fact(normalized_digest, "fact")

        for raw, expected in (
            (b"not json", "not canonical JSON"),
            (b"[]", "must encode a JSON object"),
            (b'{"z":1,"a":2}', "does not encode canonical JSON"),
        ):
            with (
                self.subTest(canonical_json=raw),
                self.assertRaisesRegex(shadow.ShadowRefused, expected),
            ):
                shadow._canonical_json_object(raw, "raw")

        for path, expected in (
            ("unsafe\\path", "safe repository-relative"),
            ("a//not-canonical", "canonical repository-relative"),
        ):
            with (
                self.subTest(repository_path=path),
                self.assertRaisesRegex(shadow.ShadowRefused, expected),
            ):
                shadow._safe_repository_path(path, "path")

        with self.assertRaisesRegex(shadow.ShadowRefused, "does not bind its route"):
            shadow._validate_route(
                {
                    "control": "full-no-cache-v2",
                    "candidate": "candidate-memoized-v3",
                    "sha256": "0" * 64,
                },
                shadow.ShadowScenario.MEMOIZED_READER,
            )

        not_text: dict[str, object] = dict(output_fact(b"raw\n"))
        not_text["raw_b64"] = None
        with self.assertRaisesRegex(shadow.ShadowRefused, "raw_b64 must be base64"):
            shadow._validate_output_fact(not_text, "fact")

        not_normalized_text: dict[str, object] = dict(output_fact(b"raw\n"))
        not_normalized_text["normalized_b64"] = None
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "normalized_b64 must be base64"
        ):
            shadow._validate_output_fact(not_normalized_text, "fact")

        invalid_exit = result()
        invalid_exit["exit_code"] = 256
        with self.assertRaisesRegex(shadow.ShadowRefused, "-255 through 255"):
            shadow._validate_result(invalid_exit, "result")

        unbound_result = result()
        unbound_result["result_sha256"] = "0" * 64
        with self.assertRaisesRegex(shadow.ShadowRefused, "does not bind the result"):
            shadow._validate_result(unbound_result, "result")

    def test_role_logs_can_differ_but_cannot_self_author_semantic_admission(
        self,
    ) -> None:
        source = envelope(shadow.ShadowScenario.EXECUTED_ROLE_GATE.value)
        observation = source["observation"]
        assert isinstance(observation, dict)
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        candidate_raw = role_stdout(
            ["lossless"], ordinary=b"candidate ran a smaller fixed gate set\n"
        )
        replace_arm_raw(
            candidate,
            scenario=shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
            raw=candidate_raw,
            primary_value=1,
        )
        self.assertEqual(
            shadow.validate_envelope(source)["scenario"],
            shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
        )

        mismatch = envelope(shadow.ShadowScenario.EXECUTED_ROLE_GATE.value)
        mismatch_observation = mismatch["observation"]
        assert isinstance(mismatch_observation, dict)
        mismatch_arms = mismatch_observation["arms"]
        assert isinstance(mismatch_arms, dict)
        mismatch_candidate = mismatch_arms["candidate"]
        assert isinstance(mismatch_candidate, dict)
        projection = mismatch_candidate["semantic_projection"]
        assert isinstance(projection, dict)
        projection["admission_ready"] = True
        with self.assertRaisesRegex(shadow.ShadowRefused, "must remain evidence-only"):
            shadow.validate_envelope(mismatch)

    def test_role_fixture_adapter_derives_the_seeded_report_reader_semantics(
        self,
    ) -> None:
        """Serialized role-fixture JSON is useful evidence but never admission."""

        source, directory, root, seed_raw = role_fixture_envelope()
        self.addCleanup(directory.cleanup)
        expected_declaration = declared_sha(source)
        validated = shadow.validate_envelope(
            source,
            expected_declaration_sha256=expected_declaration,
            repository_root=root,
        )
        comparison = shadow.compare_envelope(
            source,
            expected_declaration_sha256=expected_declaration,
            repository_root=root,
        )
        self.assertEqual(
            validated["scenario"], shadow.ShadowScenario.EXECUTED_ROLE_GATE.value
        )
        comparison_semantic = comparison["semantic_projection"]
        comparison_primary = comparison["primary"]
        assert isinstance(comparison_semantic, dict)
        assert isinstance(comparison_primary, dict)
        self.assertFalse(comparison_semantic["admission_ready"])
        self.assertEqual(
            comparison["decision"], shadow.PublicEvidenceDecision.PRELIMINARY
        )
        self.assertTrue(comparison["mechanical_match"])
        self.assertEqual(comparison_primary["control"], 6)
        self.assertEqual(comparison_primary["candidate"], 5)

        true_receipt = copy.deepcopy(source)
        true_observation = true_receipt["observation"]
        assert isinstance(true_observation, dict)
        true_arms = true_observation["arms"]
        assert isinstance(true_arms, dict)
        for arm_value in true_arms.values():
            assert isinstance(arm_value, dict)
            receipt = arm_value["semantic_projection"]
            assert isinstance(receipt, dict)
            receipt["admission_ready"] = True
        with self.assertRaisesRegex(shadow.ShadowRefused, "must remain evidence-only"):
            shadow.validate_envelope(true_receipt, repository_root=root)

        with self.assertRaisesRegex(shadow.ShadowRefused, "protected-verifier-issued"):
            shadow.compare_role_d2_direct_captures(
                source,
                control_capture=object(),
                candidate_capture=object(),
                committed_b0_proof=object(),
                repository_root=root,
            )
        with self.assertRaisesRegex(TypeError, "dispatcher-issued"):
            dispatch.RoleD2DirectCapture(object())
        reconstructed = object.__new__(dispatch.RoleD2DirectCapture)
        with self.assertRaisesRegex(dispatch.DispatchRefused, "not dispatcher-issued"):
            dispatch.role_d2_direct_capture_facts(reconstructed)

        no_root = copy.deepcopy(source)
        with self.assertRaisesRegex(shadow.ShadowRefused, "trusted repository_root"):
            shadow.validate_envelope(no_root)

        old_seed = copy.deepcopy(source)
        old_declaration = old_seed["declaration"]
        old_observation = old_seed["observation"]
        assert isinstance(old_declaration, dict)
        assert isinstance(old_observation, dict)
        seed_b64, seed_sha = frozen_bytes(deterministic_seed_bytes())
        old_declaration["seed_b64"] = seed_b64
        old_declaration["seed_sha256"] = seed_sha
        reseal(old_seed)
        old_observation["declaration_sha256"] = old_declaration["declaration_sha256"]
        old_observation["seed_sha256"] = seed_sha
        old_arms = old_observation["arms"]
        assert isinstance(old_arms, dict)
        for arm_value in old_arms.values():
            assert isinstance(arm_value, dict)
            arm_value["seed_sha256"] = seed_sha
        with self.assertRaisesRegex(shadow.ShadowRefused, "fixture seed SHA"):
            shadow.validate_envelope(old_seed, repository_root=root)

        forged_argv = copy.deepcopy(source)
        forged_declaration = forged_argv["declaration"]
        forged_observation = forged_argv["observation"]
        assert isinstance(forged_declaration, dict)
        assert isinstance(forged_observation, dict)
        argv = forged_declaration["argv_sha256"]
        assert isinstance(argv, dict)
        argv["candidate"] = "0" * 64
        reseal(forged_argv)
        forged_observation["declaration_sha256"] = forged_declaration[
            "declaration_sha256"
        ]
        forged_arms = forged_observation["arms"]
        assert isinstance(forged_arms, dict)
        forged_candidate = forged_arms["candidate"]
        assert isinstance(forged_candidate, dict)
        forged_candidate["argv_sha256"] = "0" * 64
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "derived role fixture action plan"
        ):
            shadow.validate_envelope(forged_argv, repository_root=root)

        zeroed_counters = copy.deepcopy(source)
        zeroed_observation = zeroed_counters["observation"]
        assert isinstance(zeroed_observation, dict)
        zeroed_arms = zeroed_observation["arms"]
        assert isinstance(zeroed_arms, dict)
        zeroed_candidate = zeroed_arms["candidate"]
        assert isinstance(zeroed_candidate, dict)
        zeroed_candidate["counters"] = counters()
        with self.assertRaisesRegex(shadow.ShadowRefused, "must equal the observed"):
            shadow.validate_envelope(zeroed_counters, repository_root=root)

        short_transcript = copy.deepcopy(source)
        short_observation = short_transcript["observation"]
        assert isinstance(short_observation, dict)
        short_arms = short_observation["arms"]
        assert isinstance(short_arms, dict)
        short_candidate = short_arms["candidate"]
        assert isinstance(short_candidate, dict)
        short_candidate["gate_facts"] = gate_facts(
            ["lossless", "markdown-report-reader"]
        )
        short_raw = role_stdout(["lossless", "markdown-report-reader"], exit_code=1)
        short_candidate["result"] = result(short_raw, exit_code=1)
        short_result = short_candidate["result"]
        assert isinstance(short_result, dict)
        short_result["stderr"] = output_fact(role_fixture_stderr())
        short_result["result_sha256"] = shadow.result_sha256(short_result)
        short_candidate["primary_evidence"] = primary_evidence(
            shadow.ShadowScenario.EXECUTED_ROLE_GATE.value, 2, short_raw
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "role fixture primary evidence"
        ):
            shadow.validate_envelope(short_transcript, repository_root=root)

        wrong_index = copy.deepcopy(source)
        wrong_observation = wrong_index["observation"]
        assert isinstance(wrong_observation, dict)
        wrong_observation["index_tree"] = "f" * 40
        wrong_arms = wrong_observation["arms"]
        assert isinstance(wrong_arms, dict)
        for arm_value in wrong_arms.values():
            assert isinstance(arm_value, dict)
            arm_value["index_tree"] = "f" * 40
        with self.assertRaisesRegex(shadow.ShadowRefused, "checkout does not match"):
            shadow.validate_envelope(wrong_index, repository_root=root)

        source_declaration = source["declaration"]
        assert isinstance(source_declaration, dict)
        self.assertEqual(
            hashlib.sha256(seed_raw).hexdigest(), source_declaration["seed_sha256"]
        )

    def test_role_direct_capture_consumes_a_completed_blocked_pair(self) -> None:
        """A completed cost refusal consumes, unlike a malformed precheck."""

        source, directory, root, seed_raw = role_fixture_envelope()
        self.addCleanup(directory.cleanup)
        observation = source["observation"]
        declaration = source["declaration"]
        assert isinstance(observation, dict)
        assert isinstance(declaration, dict)
        arms = observation["arms"]
        assert isinstance(arms, dict)
        control = arms["control"]
        candidate = arms["candidate"]
        assert isinstance(control, dict)
        assert isinstance(candidate, dict)
        report_head = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD^{commit}"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        proof = shadow.issue_role_d2_committed_b0_proof(
            root,
            report_head,
            report_path=ROLE_D2_FIXTURE_B0_REPORT_PATH,
        )
        # The direct comparator owns the outer interval as the pair's exact
        # first/last arm bounds; ordinary generic fixture timings do not claim
        # that issuer fact on their own.
        started = time.monotonic_ns() + 1
        control["started_monotonic_ns"] = started
        control["ended_monotonic_ns"] = started + 8
        control["costs"] = costs(8)
        candidate["started_monotonic_ns"] = started + 9
        candidate["ended_monotonic_ns"] = started + 15
        candidate["costs"] = costs(6)
        observation["started_monotonic_ns"] = control["started_monotonic_ns"]
        observation["ended_monotonic_ns"] = candidate["ended_monotonic_ns"]
        seed_manifest = json.loads(seed_raw)
        assert isinstance(seed_manifest, dict)
        seed_entries = seed_manifest["entries"]
        assert isinstance(seed_entries, list)
        entries_sha = hashlib.sha256(
            shadow.canonical_json_bytes(seed_entries)
        ).hexdigest()

        def facts_for(arm: dict[str, object]) -> dict[str, object]:
            result_value = arm["result"]
            gates = arm["gate_facts"]
            semantic = arm["semantic_projection"]
            assert isinstance(result_value, dict)
            assert isinstance(gates, dict)
            assert isinstance(semantic, dict)
            stdout = result_value["stdout"]
            stderr = result_value["stderr"]
            gate_ids = gates["ids"]
            assert isinstance(stdout, dict)
            assert isinstance(stderr, dict)
            assert isinstance(gate_ids, list)
            raw_b64 = stdout["raw_b64"]
            stderr_b64 = stderr["raw_b64"]
            assert isinstance(raw_b64, str)
            assert isinstance(stderr_b64, str)
            return {
                "root": str(root.resolve()),
                "route": arm["route"],
                "head": arm["head"],
                "head_tree": arm["head_tree"],
                "index_tree": arm["index_tree"],
                "seed_sha256": arm["seed_sha256"],
                "seed_entries_sha256": entries_sha,
                "gate_ids": tuple(gate_ids),
                "argv_sha256": tuple("0" * 64 for _ in gate_ids),
                "action_plan_sha256": arm["argv_sha256"],
                "fixture_binding_sha256": "0" * 64,
                "semantic_projection_sha256": semantic["projection_sha256"],
                "stdout": base64.b64decode(raw_b64, validate=True),
                "stderr": base64.b64decode(stderr_b64, validate=True),
                "exit_code": result_value["exit_code"],
                "started_monotonic_ns": arm["started_monotonic_ns"],
                "ended_monotonic_ns": arm["ended_monotonic_ns"],
            }

        class Issuer:
            def __init__(self) -> None:
                self.consumed = False
                self.finish_calls: list[bool] = []

            def claim_role_d2_direct_capture_pair(
                self, _control: object, _candidate: object
            ) -> tuple[dict[str, object], dict[str, object]]:
                if self.consumed:
                    raise RuntimeError("already consumed")
                return facts_for(control), facts_for(candidate)

            def finish_role_d2_direct_capture_pair(
                self, _control: object, _candidate: object, *, consume: bool
            ) -> None:
                self.finish_calls.append(consume)
                self.consumed = self.consumed or consume

        issuer = Issuer()
        control_capture = object()
        candidate_capture = object()
        with self.assertRaises(TypeError):
            shadow.compare_role_d2_direct_captures(  # type: ignore[call-arg]
                source,
                control_capture=control_capture,
                candidate_capture=candidate_capture,
                repository_root=root,
            )
        # A declaration resealed after proof issue cannot let a live handle be
        # paired with a new B0 value.  That refusal occurs before a completed
        # decision, so both proof and direct-capture leases are released.
        resealed = copy.deepcopy(source)
        resealed_declaration = resealed["declaration"]
        resealed_observation = resealed["observation"]
        assert isinstance(resealed_declaration, dict)
        assert isinstance(resealed_observation, dict)
        resealed_tolerances = resealed_declaration["tolerances"]
        assert isinstance(resealed_tolerances, dict)
        wall_tolerance = resealed_tolerances["wall_clock_ns"]
        assert isinstance(wall_tolerance, dict)
        wall_tolerance["absolute"] = ROLE_D2_FIXTURE_B0_WALL_TOLERANCE_NS + 1
        reseal(resealed)
        resealed_observation["declaration_sha256"] = resealed_declaration[
            "declaration_sha256"
        ]
        with (
            patch.object(shadow, "_load_role_direct_capture_api", return_value=issuer),
            self.assertRaisesRegex(shadow.ShadowRefused, "committed B0 declaration"),
        ):
            shadow.compare_role_d2_direct_captures(
                resealed,
                control_capture=control_capture,
                candidate_capture=candidate_capture,
                committed_b0_proof=proof,
                repository_root=root,
            )
        self.assertEqual(issuer.finish_calls, [False])
        # The actual non-discover integration covers issuer-created handles and
        # real CLI evidence. This focused seam proves the second terminal path:
        # completed but materially blocked comparisons consume the same lease.
        with (
            patch.object(shadow, "_load_role_direct_capture_api", return_value=issuer),
            patch.object(
                shadow, "_role_d2_direct_capture_cost_pass", return_value=False
            ),
        ):
            blocked = shadow.compare_role_d2_direct_captures(
                source,
                control_capture=control_capture,
                candidate_capture=candidate_capture,
                committed_b0_proof=proof,
                repository_root=root,
            )
            self.assertEqual(blocked["decision"], "blocked")
            self.assertEqual(issuer.finish_calls, [False, True])
            with self.assertRaisesRegex(shadow.ShadowRefused, "already consumed"):
                shadow.compare_role_d2_direct_captures(
                    source,
                    control_capture=control_capture,
                    candidate_capture=candidate_capture,
                    committed_b0_proof=proof,
                    repository_root=root,
                )

    def test_generic_b0_inventory_is_a_closed_read_only_committed_binding(
        self,
    ) -> None:
        """Seven non-role declarations are inventory facts, never an admission API."""

        seed_raw = (ROOT / dispatch.ROLE_D2_FIXTURE_SEED_MANIFEST).read_bytes()
        marker = generic_b0_inventory_marker()
        report = generic_b0_inventory_report(seed_raw, marker=marker)
        marker_raw = shadow.canonical_json_bytes(marker)
        self.assertEqual(
            shadow._generic_b0_inventory_lifecycle_markdown_marker(report), marker_raw
        )

        def report_head(root: Path) -> str:
            return subprocess.run(
                ["git", "-C", str(root), "rev-parse", "HEAD^{commit}"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()

        directory, root, _seed = role_fixture_checkout(b0_report=report)
        self.addCleanup(directory.cleanup)
        head = report_head(root)
        inventory = shadow.read_generic_b0_inventory(
            root,
            head,
            report_path=ROLE_D2_FIXTURE_B0_REPORT_PATH,
        )
        declarations = marker["declarations"]
        assert isinstance(declarations, list)
        expected = {
            entry["scenario"]: entry["declaration"]["declaration_sha256"]
            for entry in declarations
            if isinstance(entry, dict)
            and isinstance(entry.get("scenario"), str)
            and isinstance(entry.get("declaration"), dict)
            and isinstance(entry["declaration"].get("declaration_sha256"), str)
        }
        self.assertEqual(
            tuple(inventory.declaration_sha256_by_scenario),
            shadow.GENERIC_B0_INVENTORY_SCENARIO_IDS,
        )
        self.assertEqual(dict(inventory.declaration_sha256_by_scenario), expected)
        self.assertEqual(inventory.root, root.resolve())
        self.assertEqual(inventory.report_head, head)
        self.assertEqual(inventory.report_path, ROLE_D2_FIXTURE_B0_REPORT_PATH)
        self.assertEqual(inventory.report_sha256, hashlib.sha256(report).hexdigest())
        self.assertEqual(inventory.vector_sha256, marker["vector_sha256"])
        self.assertFalse(
            any(
                "admission" in field or "eligible" in field
                for field in inventory.__dataclass_fields__
            )
        )
        with self.assertRaises(TypeError):
            inventory.declaration_sha256_by_scenario[
                shadow.ShadowScenario.MEMOIZED_READER.value
            ] = "0" * 64  # type: ignore[index]

        def refusal_for_marker(report_bytes: bytes, pattern: str) -> None:
            with self.assertRaisesRegex(shadow.ShadowRefused, pattern):
                shadow._validate_generic_b0_inventory_marker(
                    shadow._generic_b0_inventory_lifecycle_markdown_marker(report_bytes)
                )

        duplicate_marker = (
            report
            + b"\n"
            + shadow.GENERIC_B0_INVENTORY_MARKER_BEGIN.encode("ascii")
            + b"\n```json\n{}\n```\n"
            + shadow.GENERIC_B0_INVENTORY_MARKER_END.encode("ascii")
            + b"\n"
        )
        malformed_marker = report.replace(
            shadow.GENERIC_B0_INVENTORY_MARKER_BEGIN.encode("ascii") + b"\n```json\n",
            shadow.GENERIC_B0_INVENTORY_MARKER_BEGIN.encode("ascii") + b"\n```JSON\n",
            1,
        )
        # Build the pretty marker bytes directly: the regular renderer always
        # canonicalizes its marker payload.
        pretty_marker = json.dumps(
            marker, ensure_ascii=False, sort_keys=True, indent=2
        ).encode("utf-8")
        noncanonical_marker = report.replace(marker_raw, pretty_marker, 1)

        extra_field = copy.deepcopy(marker)
        extra_field["extra"] = "inert but forbidden"
        missing_declaration = copy.deepcopy(marker)
        missing_entries = missing_declaration["declarations"]
        assert isinstance(missing_entries, list)
        assert isinstance(missing_entries[0], dict)
        del missing_entries[0]["declaration"]
        reordered = copy.deepcopy(marker)
        reordered_entries = reordered["declarations"]
        assert isinstance(reordered_entries, list)
        reordered_entries.reverse()
        duplicate_scenario = copy.deepcopy(marker)
        duplicate_entries = duplicate_scenario["declarations"]
        assert isinstance(duplicate_entries, list)
        assert isinstance(duplicate_entries[1], dict)
        duplicate_entries[1]["scenario"] = duplicate_entries[0]["scenario"]
        extra_declaration = copy.deepcopy(marker)
        extra_entries = extra_declaration["declarations"]
        assert isinstance(extra_entries, list)
        extra_entries.append(copy.deepcopy(extra_entries[-1]))
        extra_declaration_fact = copy.deepcopy(marker)
        extra_declaration_entries = extra_declaration_fact["declarations"]
        assert isinstance(extra_declaration_entries, list)
        assert isinstance(extra_declaration_entries[0], dict)
        extra_declaration_value = extra_declaration_entries[0]["declaration"]
        assert isinstance(extra_declaration_value, dict)
        extra_declaration_value["extra"] = "forbidden"
        reseal_generic_b0_inventory_marker(extra_declaration_fact)
        bad_seed = copy.deepcopy(marker)
        bad_seed_entries = bad_seed["declarations"]
        assert isinstance(bad_seed_entries, list)
        assert isinstance(bad_seed_entries[0], dict)
        bad_seed_declaration = bad_seed_entries[0]["declaration"]
        assert isinstance(bad_seed_declaration, dict)
        bad_seed_declaration["seed_sha256"] = "0" * 64
        reseal_generic_b0_inventory_marker(bad_seed)
        bad_action_hash = copy.deepcopy(marker)
        bad_action_entries = bad_action_hash["declarations"]
        assert isinstance(bad_action_entries, list)
        assert isinstance(bad_action_entries[0], dict)
        bad_action_declaration = bad_action_entries[0]["declaration"]
        assert isinstance(bad_action_declaration, dict)
        bad_action_plans = bad_action_declaration["argv_sha256"]
        assert isinstance(bad_action_plans, dict)
        bad_action_plans["candidate"] = "not-a-sha"
        reseal_generic_b0_inventory_marker(bad_action_hash)
        bad_vector = copy.deepcopy(marker)
        bad_vector["vector_sha256"] = "0" * 64

        for name, rejected_report, pattern in (
            ("missing", role_fixture_committed_b0_report(seed_raw), "exactly once"),
            ("duplicate", duplicate_marker, "exactly once"),
            ("malformed", malformed_marker, "marker fence"),
            ("noncanonical", noncanonical_marker, "not canonical JSON"),
            (
                "extra-marker-field",
                generic_b0_inventory_report(seed_raw, marker=extra_field),
                "unknown field",
            ),
            (
                "missing-declaration",
                generic_b0_inventory_report(seed_raw, marker=missing_declaration),
                "missing field",
            ),
            (
                "reordered",
                generic_b0_inventory_report(seed_raw, marker=reordered),
                "closed ordered",
            ),
            (
                "duplicate-scenario",
                generic_b0_inventory_report(seed_raw, marker=duplicate_scenario),
                "duplicate scenario",
            ),
            (
                "extra-declaration",
                generic_b0_inventory_report(seed_raw, marker=extra_declaration),
                "exactly seven",
            ),
            (
                "extra-declaration-fact",
                generic_b0_inventory_report(seed_raw, marker=extra_declaration_fact),
                "declaration has unknown field",
            ),
            (
                "seed-fact",
                generic_b0_inventory_report(seed_raw, marker=bad_seed),
                "seed_sha256 does not bind",
            ),
            (
                "action-hash-fact",
                generic_b0_inventory_report(seed_raw, marker=bad_action_hash),
                "argv_sha256.candidate must be a lowercase SHA-256",
            ),
            (
                "vector",
                generic_b0_inventory_report(seed_raw, marker=bad_vector),
                "vector_sha256 does not bind",
            ),
        ):
            with self.subTest(marker=name):
                refusal_for_marker(rejected_report, pattern)

        # The report blob is bound three ways: literal commit object, index,
        # and worktree.  Mutating only the checked-out Markdown bytes cannot
        # substitute a freshly rehashed inventory vector.
        report_path = root / ROLE_D2_FIXTURE_B0_REPORT_PATH
        report_path.write_bytes(report_path.read_bytes() + b"\nworktree mutation\n")
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "differs from its literal commit"
        ):
            shadow.read_generic_b0_inventory(
                root,
                head,
                report_path=ROLE_D2_FIXTURE_B0_REPORT_PATH,
            )

        clean_directory, clean_root, _clean_seed = role_fixture_checkout(
            b0_report=report
        )
        self.addCleanup(clean_directory.cleanup)
        clean_head = report_head(clean_root)
        with self.assertRaisesRegex(shadow.ShadowRefused, "report blob is unavailable"):
            shadow.read_generic_b0_inventory(
                clean_root,
                clean_head,
                report_path=(
                    "docs/impl-guides/d2-fixtures/other-fixture-impl-report-"
                    "20990101-0000.md"
                ),
            )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "report commit is unavailable"
        ):
            shadow.read_generic_b0_inventory(
                clean_root,
                "0" * 40,
                report_path=ROLE_D2_FIXTURE_B0_REPORT_PATH,
            )
        indexed_report_path = clean_root / ROLE_D2_FIXTURE_B0_REPORT_PATH
        indexed_report_path.write_bytes(
            indexed_report_path.read_bytes() + b"\nstaged index mutation\n"
        )
        subprocess.run(
            [
                "git",
                "-C",
                str(clean_root),
                "add",
                "--",
                ROLE_D2_FIXTURE_B0_REPORT_PATH,
            ],
            check=True,
            capture_output=True,
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "differs from its literal commit"
        ):
            shadow.read_generic_b0_inventory(
                clean_root,
                clean_head,
                report_path=ROLE_D2_FIXTURE_B0_REPORT_PATH,
            )

    def test_committed_role_b0_proof_requires_one_pre_capture_markdown_marker(
        self,
    ) -> None:
        """A fixture marker is a committed proof input, not reusable JSON."""

        seed_raw = (ROOT / dispatch.ROLE_D2_FIXTURE_SEED_MANIFEST).read_bytes()
        valid_report = role_fixture_committed_b0_report(seed_raw)
        marker = shadow.canonical_json_bytes(role_fixture_committed_b0_marker(seed_raw))
        self.assertEqual(
            shadow._role_d2_lifecycle_markdown_marker(valid_report), marker
        )

        duplicate_marker = (
            valid_report
            + b"\n"
            + shadow.OPTIMIZATION_SHADOW_B0_MARKER_BEGIN.encode("ascii")
            + b"\n```json\n{}\n```\n"
            + shadow.OPTIMIZATION_SHADOW_B0_MARKER_END.encode("ascii")
            + b"\n"
        )
        malformed_marker = valid_report.replace(b"\n```json\n", b"\n```JSON\n", 1)
        wrong_marker = copy.deepcopy(role_fixture_committed_b0_marker(seed_raw))
        wrong_declaration = wrong_marker["declaration"]
        assert isinstance(wrong_declaration, dict)
        wrong_argv = wrong_declaration["argv_sha256"]
        assert isinstance(wrong_argv, dict)
        wrong_argv["candidate"] = "0" * 64
        wrong_declaration["declaration_sha256"] = shadow.declaration_sha256(
            shadow.ShadowScenario.EXECUTED_ROLE_GATE.value, wrong_declaration
        )
        wrong_declaration_marker = shadow.canonical_json_bytes(wrong_marker)
        wrong_declaration_report = valid_report.replace(
            marker, wrong_declaration_marker
        )

        for name, report, pattern in (
            ("duplicate", duplicate_marker, "exactly once"),
            ("malformed", malformed_marker, "marker fence"),
            ("wrong-declaration", wrong_declaration_report, "action plans"),
        ):
            with self.subTest(marker=name):
                directory, root, _seed = role_fixture_checkout(b0_report=report)
                self.addCleanup(directory.cleanup)
                report_head = subprocess.run(
                    ["git", "-C", str(root), "rev-parse", "HEAD^{commit}"],
                    check=True,
                    capture_output=True,
                    text=True,
                ).stdout.strip()
                with self.assertRaisesRegex(shadow.ShadowRefused, pattern):
                    shadow.issue_role_d2_committed_b0_proof(
                        root,
                        report_head,
                        report_path=ROLE_D2_FIXTURE_B0_REPORT_PATH,
                    )

        directory, root, _seed = role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        report_head = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD^{commit}"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "closed implementation-report"
        ):
            shadow.issue_role_d2_committed_b0_proof(
                root,
                report_head,
                report_path="docs/impl-guides/d2-fixtures/not-a-report.json",
            )
        proof = shadow.issue_role_d2_committed_b0_proof(
            root,
            report_head,
            report_path=ROLE_D2_FIXTURE_B0_REPORT_PATH,
        )
        state = shadow._committed_b0_proof_state(proof)
        facts = {
            "root": str(root.resolve()),
            "head": "f" * 40,
            "head_tree": state.report_head_tree,
            "seed_sha256": state.seed_sha256,
            "action_plan_sha256": state.action_plan_sha256[0],
            "started_monotonic_ns": state.issued_monotonic_ns + 1,
        }
        with self.assertRaisesRegex(shadow.ShadowRefused, "report head differs"):
            shadow._claim_role_d2_committed_b0_proof(
                proof,
                trusted_root=root.resolve(),
                control_facts=facts,
                candidate_facts={
                    **facts,
                    "action_plan_sha256": state.action_plan_sha256[1],
                },
            )
        with self.assertRaisesRegex(shadow.ShadowRefused, "another root"):
            shadow._claim_role_d2_committed_b0_proof(
                proof,
                trusted_root=ROOT.resolve(),
                control_facts=facts,
                candidate_facts=facts,
            )

    def test_committed_role_b0_proof_uses_trusted_git_environment(self) -> None:
        """A proof issuer never resolves Git or configuration from its caller."""

        directory, root, _seed = role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        report_head = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD^{commit}"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        fake_directory = root / "fake-bin"
        fake_directory.mkdir()
        fake_marker = root / "fake-git-ran"
        fake_git = fake_directory / "git"
        fake_git.write_text(
            "#!/bin/sh\nprintf fake > " + shlex.quote(str(fake_marker)) + "\nexit 73\n",
            encoding="utf-8",
        )
        fake_git.chmod(0o700)
        original_run = subprocess.run
        calls: list[tuple[list[object], dict[str, str], object]] = []

        def captured_run(argv: object, **kwargs: object) -> object:
            self.assertIsInstance(argv, list)
            environment = kwargs.get("env")
            self.assertIsInstance(environment, dict)
            calls.append((argv, dict(environment), kwargs.get("cwd")))
            self.assertIs(kwargs.get("shell"), False)
            return original_run(argv, **kwargs)

        poisoned = {
            "PATH": str(fake_directory),
            "HOME": str(root / "hostile-home"),
            "XDG_CONFIG_HOME": str(root / "hostile-xdg"),
            "LD_PRELOAD": str(root / "hostile-loader.dylib"),
            "DYLD_INSERT_LIBRARIES": str(root / "hostile-dyld.dylib"),
            "GIT_DIR": str(root / ".git"),
            "GIT_INDEX_FILE": str(root / "foreign.index"),
            "GIT_WORK_TREE": str(root),
            "PYTHONHOME": str(root),
            "PYTHONPATH": str(root),
        }
        with (
            patch.dict(os.environ, poisoned, clear=False),
            patch.object(shadow.subprocess, "run", side_effect=captured_run),
        ):
            proof = shadow.issue_role_d2_committed_b0_proof(
                root,
                report_head,
                report_path=ROLE_D2_FIXTURE_B0_REPORT_PATH,
            )

        self.assertIsInstance(proof, shadow.CommittedB0DeclarationProof)
        self.assertTrue(calls)
        expected_environment = shadow._role_d2_proof_subprocess_env()
        for argv, environment, cwd in calls:
            self.assertEqual(argv[0], str(shadow.ROLE_D2_TRUSTED_GIT_EXECUTABLE))
            self.assertIn(f"--git-dir={root.resolve() / '.git'}", argv)
            self.assertIn(f"--work-tree={root.resolve()}", argv)
            self.assertEqual(environment, expected_environment)
            self.assertEqual(cwd, root.resolve())
        self.assertFalse(fake_marker.exists())

    def test_committed_role_b0_proof_refuses_local_core_worktree(self) -> None:
        """An immutable B0 proof cannot read through a redirected worktree."""

        directory, root, _seed = role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        report_head = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD^{commit}"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        alternate = root.parent / f"{root.name}-alternate-proof-worktree"
        self.addCleanup(shutil.rmtree, alternate, ignore_errors=True)
        shutil.copytree(root, alternate, ignore=shutil.ignore_patterns(".git"))
        subprocess.run(
            [
                "git",
                "-C",
                str(root),
                "config",
                "--local",
                "core.worktree",
                str(alternate),
            ],
            check=True,
            capture_output=True,
        )

        with self.assertRaisesRegex(shadow.ShadowRefused, "local core.worktree"):
            shadow.issue_role_d2_committed_b0_proof(
                root,
                report_head,
                report_path=ROLE_D2_FIXTURE_B0_REPORT_PATH,
            )

    def test_committed_role_b0_proof_accepts_a_safely_bound_linked_worktree(
        self,
    ) -> None:
        """The proof reader supports Git's normal linked-worktree marker."""

        directory, root, seed_raw = role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        linked = root.parent / f"{root.name}-linked-proof-worktree"

        def remove_linked_worktree() -> None:
            subprocess.run(
                ["git", "-C", str(root), "worktree", "remove", "--force", str(linked)],
                check=False,
                capture_output=True,
            )
            shutil.rmtree(linked, ignore_errors=True)

        self.addCleanup(remove_linked_worktree)
        subprocess.run(
            [
                "git",
                "-C",
                str(root),
                "worktree",
                "add",
                "--detach",
                str(linked),
                "HEAD",
            ],
            check=True,
            capture_output=True,
        )
        seed = json.loads(seed_raw)
        entries = seed["entries"]
        self.assertIsInstance(entries, list)
        for entry in entries:
            self.assertIsInstance(entry, dict)
            (linked / entry["path"]).write_bytes(
                base64.b64decode(entry["staged_b64"], validate=True)
            )
        subprocess.run(
            [
                "git",
                "-C",
                str(linked),
                "add",
                "--",
                *(entry["path"] for entry in entries),
            ],
            check=True,
            capture_output=True,
        )
        report_head = subprocess.run(
            ["git", "-C", str(linked), "rev-parse", "HEAD^{commit}"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

        proof = shadow.issue_role_d2_committed_b0_proof(
            linked,
            report_head,
            report_path=ROLE_D2_FIXTURE_B0_REPORT_PATH,
        )
        state = shadow._committed_b0_proof_state(proof)
        self.assertEqual(state.root, linked.resolve())
        self.assertNotEqual(state.git_dir, linked / ".git")

    def test_scenario_specific_gate_arm_and_timing_boundaries_refuse(self) -> None:
        non_role_gates = envelope()
        non_role_observation = non_role_gates["observation"]
        assert isinstance(non_role_observation, dict)
        non_role_arms = non_role_observation["arms"]
        assert isinstance(non_role_arms, dict)
        non_role_control = non_role_arms["control"]
        assert isinstance(non_role_control, dict)
        non_role_control["gate_facts"] = gate_facts(["lossless"])
        with self.assertRaisesRegex(shadow.ShadowRefused, "only valid"):
            shadow.validate_envelope(non_role_gates)

        missing_lossless = envelope(shadow.ShadowScenario.EXECUTED_ROLE_GATE.value)
        missing_observation = missing_lossless["observation"]
        assert isinstance(missing_observation, dict)
        missing_arms = missing_observation["arms"]
        assert isinstance(missing_arms, dict)
        missing_control = missing_arms["control"]
        assert isinstance(missing_control, dict)
        missing_control["gate_facts"] = gate_facts(["markdown-finding-reader"])
        with self.assertRaisesRegex(shadow.ShadowRefused, "mandatory lossless"):
            shadow.validate_envelope(missing_lossless)

        duplicate_gate = envelope(shadow.ShadowScenario.EXECUTED_ROLE_GATE.value)
        duplicate_observation = duplicate_gate["observation"]
        assert isinstance(duplicate_observation, dict)
        duplicate_arms = duplicate_observation["arms"]
        assert isinstance(duplicate_arms, dict)
        duplicate_control = duplicate_arms["control"]
        assert isinstance(duplicate_control, dict)
        duplicate_control["gate_facts"] = gate_facts(["lossless", "lossless"])
        with self.assertRaisesRegex(shadow.ShadowRefused, "duplicate GateId"):
            shadow.validate_envelope(duplicate_gate)

        bad_identity = envelope()
        identity_observation = bad_identity["observation"]
        assert isinstance(identity_observation, dict)
        identity_arms = identity_observation["arms"]
        assert isinstance(identity_arms, dict)
        identity_control = identity_arms["control"]
        assert isinstance(identity_control, dict)
        identity_control["identity"] = "candidate"
        with self.assertRaisesRegex(shadow.ShadowRefused, "identity must be 'control'"):
            shadow.validate_envelope(bad_identity)

        bad_route = envelope()
        route_observation = bad_route["observation"]
        assert isinstance(route_observation, dict)
        route_arms = route_observation["arms"]
        assert isinstance(route_arms, dict)
        route_candidate = route_arms["candidate"]
        assert isinstance(route_candidate, dict)
        route_candidate["route"] = "candidate-role-aware-v3"
        with self.assertRaisesRegex(shadow.ShadowRefused, "prospective route"):
            shadow.validate_envelope(bad_route)

        backwards_arm = envelope()
        backwards_observation = backwards_arm["observation"]
        assert isinstance(backwards_observation, dict)
        backwards_arms = backwards_observation["arms"]
        assert isinstance(backwards_arms, dict)
        backwards_candidate = backwards_arms["candidate"]
        assert isinstance(backwards_candidate, dict)
        backwards_candidate["ended_monotonic_ns"] = 20
        with self.assertRaisesRegex(shadow.ShadowRefused, "precedes its start"):
            shadow.validate_envelope(backwards_arm)

        bad_wall_clock = envelope()
        wall_observation = bad_wall_clock["observation"]
        assert isinstance(wall_observation, dict)
        wall_arms = wall_observation["arms"]
        assert isinstance(wall_arms, dict)
        wall_candidate = wall_arms["candidate"]
        assert isinstance(wall_candidate, dict)
        wall_costs = wall_candidate["costs"]
        assert isinstance(wall_costs, dict)
        wall_costs["wall_clock_ns"] = 0
        with self.assertRaisesRegex(shadow.ShadowRefused, "must equal its monotonic"):
            shadow.validate_envelope(bad_wall_clock)

        overlapping_arms = envelope()
        overlap_observation = overlapping_arms["observation"]
        assert isinstance(overlap_observation, dict)
        overlap_arms = overlap_observation["arms"]
        assert isinstance(overlap_arms, dict)
        overlap_candidate = overlap_arms["candidate"]
        assert isinstance(overlap_candidate, dict)
        overlap_candidate["started_monotonic_ns"] = 19
        overlap_costs = overlap_candidate["costs"]
        assert isinstance(overlap_costs, dict)
        overlap_costs["wall_clock_ns"] = 8
        with self.assertRaisesRegex(shadow.ShadowRefused, "overlaps or precedes"):
            shadow.validate_envelope(overlapping_arms)

        different_exit = envelope()
        exit_observation = different_exit["observation"]
        assert isinstance(exit_observation, dict)
        exit_arms = exit_observation["arms"]
        assert isinstance(exit_arms, dict)
        exit_candidate = exit_arms["candidate"]
        assert isinstance(exit_candidate, dict)
        replace_arm_raw(
            exit_candidate,
            scenario=shadow.ShadowScenario.MEMOIZED_READER.value,
            raw=memo_stdout(1),
            primary_value=1,
            exit_code=1,
        )
        with self.assertRaisesRegex(shadow.ShadowRefused, "exit_code differ"):
            shadow.validate_envelope(different_exit)

    def test_committed_declaration_argv_and_per_arm_input_bindings_cannot_change(
        self,
    ) -> None:
        source = envelope()
        expected = declared_sha(source)
        observation = source["observation"]
        assert isinstance(observation, dict)
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        candidate["argv_sha256"] = "0" * 64
        with self.assertRaisesRegex(shadow.ShadowRefused, "argv_sha256 does not match"):
            shadow.validate_envelope(source, expected_declaration_sha256=expected)

        resealed = envelope()
        old_declaration = declared_sha(resealed)
        declaration = resealed["declaration"]
        resealed_observation = resealed["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(resealed_observation, dict)
        argv = declaration["argv_sha256"]
        assert isinstance(argv, dict)
        argv["candidate"] = "0" * 64
        reseal(resealed)
        resealed_observation["declaration_sha256"] = declared_sha(resealed)
        resealed_arms = resealed_observation["arms"]
        assert isinstance(resealed_arms, dict)
        resealed_candidate = resealed_arms["candidate"]
        assert isinstance(resealed_candidate, dict)
        resealed_candidate["argv_sha256"] = "0" * 64
        with self.assertRaisesRegex(
            shadow.ShadowRefused,
            "(?:committed B0 declaration|does not bind the closed)",
        ):
            shadow.validate_envelope(
                resealed, expected_declaration_sha256=old_declaration
            )

        foreign_index = envelope()
        foreign_observation = foreign_index["observation"]
        assert isinstance(foreign_observation, dict)
        foreign_arms = foreign_observation["arms"]
        assert isinstance(foreign_arms, dict)
        foreign_control = foreign_arms["control"]
        assert isinstance(foreign_control, dict)
        foreign_control["index_tree"] = "e" * 40
        with self.assertRaisesRegex(shadow.ShadowRefused, "index_tree does not match"):
            shadow.validate_envelope(foreign_index)

    def test_node_plan_is_prospective_and_raw_mutations_cannot_reseal_it(self) -> None:
        scenario = shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE.value
        source = envelope(scenario)
        declaration = source["declaration"]
        observation = source["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(observation, dict)
        declaration_argv = declaration["argv_sha256"]
        arms = observation["arms"]
        assert isinstance(declaration_argv, dict)
        assert isinstance(arms, dict)
        control = arms["control"]
        assert isinstance(control, dict)
        control_result = control["result"]
        assert isinstance(control_result, dict)
        stdout = control_result["stdout"]
        assert isinstance(stdout, dict)
        raw = base64.b64decode(stdout["raw_b64"])
        payload = json.loads(raw)
        assert isinstance(payload, dict)
        frozen = declaration_argv["control"]
        assert isinstance(frozen, str)

        mutations = {
            "head": lambda value: (
                value["binding"].update(head="9" * 40),
                value["binding"]["writer_terminal_evidence"][0].update(
                    final_head="9" * 40
                ),
            ),
            "head_tree": lambda value: (
                value["binding"].update(head_tree="8" * 40),
                value["binding"]["staged_seed"].update(head_tree="8" * 40),
            ),
            "index_tree": lambda value: (
                value["binding"].update(index_tree="7" * 40),
                value["binding"]["staged_seed"].update(index_tree="7" * 40),
            ),
            "runtime": lambda value: value["binding"]["runtime_identity"].update(
                version="3.14.99"
            ),
        }
        for name, mutate in mutations.items():
            with self.subTest(binding=name):
                changed = copy.deepcopy(payload)
                mutate(changed)  # type: ignore[no-untyped-call]
                binding = changed["binding"]
                assert isinstance(binding, dict)
                extracted = node_evidence.extract_shadow_evidence(
                    changed,
                    route=shadow.SCENARIO_ROUTES[
                        shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE
                    ][0],
                    head=binding["head"],
                    head_tree=binding["head_tree"],
                    index_tree=binding["index_tree"],
                    seed_sha256=node_seed_sha256(),
                    seed_entries=node_seed_entries(),
                )
                self.assertEqual(extracted["argv_sha256"], frozen)

        def raw_mutation(case: str) -> dict[str, object]:
            changed_source = envelope(scenario)
            changed_observation = changed_source["observation"]
            assert isinstance(changed_observation, dict)
            changed_arms = changed_observation["arms"]
            assert isinstance(changed_arms, dict)
            changed_control = changed_arms["control"]
            assert isinstance(changed_control, dict)
            changed_result = changed_control["result"]
            assert isinstance(changed_result, dict)
            changed_stdout = changed_result["stdout"]
            assert isinstance(changed_stdout, dict)
            changed_payload = json.loads(base64.b64decode(changed_stdout["raw_b64"]))
            assert isinstance(changed_payload, dict)
            if case == "action":
                actions = changed_payload["actions"]
                assert isinstance(actions, dict)
                consumers = actions["consumers"]
                assert isinstance(consumers, list)
                records = consumers[0]["records"]
                assert isinstance(records, list)
                records[0]["argv"] = ["npm", "run", "anything"]
            elif case == "route":
                changed_payload["route"] = "candidate-node-reuse-v3"
            else:
                changed_payload["consumers"] = [
                    shadow.NODE_B0_CONSUMERS[0],
                    "zz-consumer",
                ]
                actions = changed_payload["actions"]
                assert isinstance(actions, dict)
                consumers = actions["consumers"]
                assert isinstance(consumers, list)
                consumers[1]["id"] = "zz-consumer"
            changed_raw = shadow.canonical_json_bytes(changed_payload) + b"\n"
            replace_arm_raw(
                changed_control,
                scenario=scenario,
                raw=changed_raw,
                primary_value=4,
                recompute_projection=False,
            )
            return changed_source

        for case, expected in (
            ("action", "Node evidence is malformed"),
            ("route", "Node evidence is malformed"),
            ("consumer", "action-plan argv hash"),
        ):
            with (
                self.subTest(raw=case),
                self.assertRaisesRegex(shadow.ShadowRefused, expected),
            ):
                shadow.validate_envelope(raw_mutation(case))

        bad_seed = envelope(scenario)
        bad_observation = bad_seed["observation"]
        assert isinstance(bad_observation, dict)
        bad_arms = bad_observation["arms"]
        assert isinstance(bad_arms, dict)
        bad_control = bad_arms["control"]
        assert isinstance(bad_control, dict)
        bad_result = bad_control["result"]
        assert isinstance(bad_result, dict)
        bad_stdout = bad_result["stdout"]
        assert isinstance(bad_stdout, dict)
        bad_payload = json.loads(base64.b64decode(bad_stdout["raw_b64"]))
        assert isinstance(bad_payload, dict)
        bad_binding = bad_payload["binding"]
        assert isinstance(bad_binding, dict)
        bad_staged_seed = bad_binding["staged_seed"]
        assert isinstance(bad_staged_seed, dict)
        bad_entries = bad_staged_seed["entries"]
        assert isinstance(bad_entries, list)
        bad_entries[0]["expected_base_sha256"] = "f" * 64
        bad_raw = shadow.canonical_json_bytes(bad_payload) + b"\n"
        replace_arm_raw(
            bad_control,
            scenario=scenario,
            raw=bad_raw,
            primary_value=4,
            recompute_projection=False,
        )
        with self.assertRaisesRegex(shadow.ShadowRefused, "declared B0 seed"):
            shadow.validate_envelope(bad_seed)

    def test_cost_availability_and_fresh_private_sink_are_mandatory(self) -> None:
        measured_tokens = envelope()
        measured_observation = measured_tokens["observation"]
        assert isinstance(measured_observation, dict)
        measured_arms = measured_observation["arms"]
        assert isinstance(measured_arms, dict)
        measured_control = measured_arms["control"]
        assert isinstance(measured_control, dict)
        measured_costs = measured_control["costs"]
        assert isinstance(measured_costs, dict)
        measured_costs["tokens"] = 1
        with self.assertRaisesRegex(shadow.ShadowRefused, "availability differs"):
            shadow.validate_envelope(measured_tokens)

        mismatched_tolerance = envelope()
        mismatch_declaration = mismatched_tolerance["declaration"]
        mismatch_observation = mismatched_tolerance["observation"]
        assert isinstance(mismatch_declaration, dict)
        assert isinstance(mismatch_observation, dict)
        tolerances = mismatch_declaration["tolerances"]
        assert isinstance(tolerances, dict)
        tolerances["tokens"] = {
            "kind": "delta",
            "absolute": 0,
            "relative_ppm": 0,
        }
        reseal(mismatched_tolerance)
        mismatch_observation["declaration_sha256"] = declared_sha(mismatched_tolerance)
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "availability differs from declaration"
        ):
            shadow.validate_envelope(mismatched_tolerance)

        for field, replacement, expected in (
            ("repository_writes", 1, "must be zero"),
            ("mode", "0644", "mode must be '0600'"),
            ("parent_mode", "0755", "parent_mode must be '0700'"),
            ("atomic", False, "atomic must be true"),
        ):
            with self.subTest(field=field):
                cleanup = {
                    "repository_writes": 0,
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
                if field == "repository_writes":
                    cleanup[field] = replacement
                else:
                    external = cleanup["external_result"]
                    assert isinstance(external, dict)
                    external[field] = replacement
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    shadow._validate_cleanup(cleanup)

        invalid_handoff_shape = {
            "repository_writes": 0,
            "external_result": {"used": True},
        }
        with self.assertRaisesRegex(shadow.ShadowRefused, "invalid handoff shape"):
            shadow._validate_cleanup(invalid_handoff_shape)

        with tempfile.TemporaryDirectory() as handoff_name:
            source = envelope()
            handoff = Path(handoff_name)
            target = handoff / "result.json"
            handoff.chmod(0o755)
            with self.assertRaisesRegex(shadow.ShadowRefused, "mode 0700"):
                shadow.write_external_result(
                    source,
                    target=target,
                    expected_declaration_sha256=declared_sha(source),
                )
            handoff.chmod(0o700)
            (handoff / "foreign").write_text("x", encoding="utf-8")
            with self.assertRaisesRegex(shadow.ShadowRefused, "must be empty"):
                shadow.write_external_result(
                    source,
                    target=target,
                    expected_declaration_sha256=declared_sha(source),
                )

    def test_mandatory_external_handoff_is_atomic_private_and_outside_checkout(
        self,
    ) -> None:
        source = envelope(external_result=True)
        with tempfile.TemporaryDirectory() as handoff_name:
            handoff = Path(handoff_name)
            handoff.chmod(0o700)
            target = handoff / "result.json"
            written = shadow.write_external_result(
                source,
                target=target,
                expected_declaration_sha256=declared_sha(source),
            )
            self.assertEqual(written, target)
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600)
            self.assertEqual(
                json.loads(target.read_text(encoding="utf-8")),
                shadow.validate_envelope(source),
            )
            with self.assertRaisesRegex(shadow.ShadowRefused, "already exists"):
                shadow.write_external_result(
                    source,
                    target=target,
                    expected_declaration_sha256=declared_sha(source),
                )
            with self.assertRaisesRegex(shadow.ShadowRefused, "outside the repository"):
                shadow.write_external_result(
                    source,
                    target=Path.cwd() / "tools" / "optimization_shadow.py",
                    expected_declaration_sha256=declared_sha(source),
                )

    def test_handoff_derives_cwd_root_and_refuses_false_or_nested_checkout(
        self,
    ) -> None:
        source = envelope()
        actual_root = shadow._cwd_worktree_root()
        self.assertEqual(actual_root, Path.cwd().resolve())
        with tempfile.TemporaryDirectory() as handoff_name:
            handoff = Path(handoff_name)
            handoff.chmod(0o700)
            nested_checkout = handoff / "nested-checkout"
            nested_checkout.mkdir(mode=0o700)
            nested_checkout.chmod(0o700)
            (nested_checkout / ".git").mkdir()
            with self.assertRaisesRegex(shadow.ShadowRefused, "outside every Git"):
                shadow.write_external_result(
                    source,
                    target=nested_checkout / "result.json",
                    expected_declaration_sha256=declared_sha(source),
                )
            with self.assertRaisesRegex(shadow.ShadowRefused, "outside the repository"):
                shadow.write_external_result(
                    source,
                    target=actual_root / "tools" / "optimization_shadow.py",
                    expected_declaration_sha256=declared_sha(source),
                )

        with tempfile.TemporaryDirectory() as false_root_name:
            with self.assertRaisesRegex(shadow.ShadowRefused, "Git worktree root"):
                shadow._worktree_root(Path(false_root_name))
            with (
                patch.object(sys, "stderr", io.StringIO()),
                self.assertRaises(SystemExit) as false_root_option,
            ):
                shadow.main(
                    [
                        "validate",
                        "--declaration-sha256",
                        declared_sha(source),
                        "--result-target",
                        str(Path(false_root_name) / "result.json"),
                        "--repository-root",
                        false_root_name,
                    ]
                )
        self.assertEqual(false_root_option.exception.code, 2)

    def test_cli_and_atomic_handoff_boundary_failures_are_blocked(self) -> None:
        source = envelope()
        with tempfile.TemporaryDirectory() as handoff_name:
            handoff = Path(handoff_name)
            handoff.chmod(0o700)
            target = handoff / "result.json"

            output_bytes = io.BytesIO()
            output = io.TextIOWrapper(output_bytes, encoding="utf-8")
            with (
                patch.object(sys, "stdin", io.StringIO("{malformed")),
                patch.object(sys, "stdout", output),
            ):
                self.assertEqual(
                    shadow.main(
                        [
                            "validate",
                            "--declaration-sha256",
                            declared_sha(source),
                            "--result-target",
                            str(target),
                        ]
                    ),
                    2,
                )
                output.flush()
            response = json.loads(output_bytes.getvalue())
            self.assertEqual(response["decision"], "blocked")
            self.assertIn("invalid JSON input", response["reason"])
            self.assertFalse(target.exists())

            with self.assertRaisesRegex(shadow.ShadowRefused, "absolute path"):
                shadow.write_external_result(
                    source,
                    target=Path("relative-result.json"),
                    expected_declaration_sha256=declared_sha(source),
                )
            with self.assertRaisesRegex(shadow.ShadowRefused, "cannot be resolved"):
                shadow.write_external_result(
                    source,
                    target=handoff / "missing" / "result.json",
                    expected_declaration_sha256=declared_sha(source),
                )
            with (
                patch.object(os, "link", side_effect=FileExistsError),
                self.assertRaisesRegex(
                    shadow.ShadowRefused, "appeared during atomic handoff"
                ),
            ):
                shadow.write_external_result(
                    source,
                    target=target,
                    expected_declaration_sha256=declared_sha(source),
                )
            self.assertFalse(target.exists())
            self.assertEqual(list(handoff.iterdir()), [])

        with (
            patch.object(sys, "stderr", io.StringIO()),
            self.assertRaises(SystemExit) as missing_arguments,
        ):
            shadow.main(["validate"])
        self.assertEqual(missing_arguments.exception.code, 2)

    def test_cli_is_stdout_json_only_and_requires_matching_handoff_flag(self) -> None:
        source = envelope()
        with tempfile.TemporaryDirectory() as handoff_name:
            handoff = Path(handoff_name)
            handoff.chmod(0o700)
            target = handoff / "result.json"
            output_bytes = io.BytesIO()
            output = io.TextIOWrapper(output_bytes, encoding="utf-8")
            with (
                patch.object(sys, "stdin", io.StringIO(json.dumps(source))),
                patch.object(sys, "stdout", output),
            ):
                self.assertEqual(
                    shadow.main(
                        [
                            "validate",
                            "--declaration-sha256",
                            declared_sha(source),
                            "--result-target",
                            str(target),
                        ]
                    ),
                    0,
                )
                output.flush()
            response = json.loads(output_bytes.getvalue())
            self.assertEqual(response["decision"], "observation")
            self.assertEqual(response["envelope"], source)
            self.assertTrue(target.is_file())

        missing_handoff = envelope(external_result=False)
        with self.assertRaisesRegex(shadow.ShadowRefused, "handoff is mandatory"):
            shadow.validate_envelope(missing_handoff)

    def test_module_confines_subprocess_to_the_protected_b0_proof(self) -> None:
        """Generic envelope handling never gains a shell or free-form runner."""

        source = Path(shadow.__file__).read_text(encoding="utf-8")
        module = ast.parse(source)
        imported = {
            alias.name
            for node in ast.walk(module)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        imported.update(
            node.module
            for node in ast.walk(module)
            if isinstance(node, ast.ImportFrom) and node.module is not None
        )
        self.assertNotIn("shlex", imported)
        self.assertIn("subprocess", imported)

        subprocess_calls: list[tuple[str, ast.Call]] = []
        for function in ast.walk(module):
            if not isinstance(function, ast.FunctionDef):
                continue
            for call in ast.walk(function):
                if not (
                    isinstance(call, ast.Call)
                    and isinstance(call.func, ast.Attribute)
                    and isinstance(call.func.value, ast.Name)
                    and call.func.value.id == "subprocess"
                ):
                    continue
                subprocess_calls.append((function.name, call))

        self.assertEqual(
            [name for name, _call in subprocess_calls], ["_role_d2_run_proof_git"]
        )
        _name, call = subprocess_calls[0]
        self.assertEqual(call.func.attr, "run")
        self.assertIsInstance(call.args[0], ast.Call)
        argv_builder = call.args[0]
        assert isinstance(argv_builder, ast.Call)
        self.assertIsInstance(argv_builder.func, ast.Name)
        assert isinstance(argv_builder.func, ast.Name)
        self.assertEqual(argv_builder.func.id, "_role_d2_proof_bound_git_argv")
        keywords = {keyword.arg: keyword.value for keyword in call.keywords}
        self.assertEqual(
            ast.literal_eval(keywords["shell"]),
            False,
        )
        self.assertEqual(ast.literal_eval(keywords["check"]), False)
        self.assertEqual(ast.literal_eval(keywords["capture_output"]), True)
        self.assertEqual(ast.literal_eval(keywords["timeout"]), 30)
        self.assertIsInstance(keywords["cwd"], ast.Attribute)
        cwd = keywords["cwd"]
        assert isinstance(cwd, ast.Attribute)
        self.assertEqual(cwd.attr, "root")
        self.assertIsInstance(cwd.value, ast.Name)
        assert isinstance(cwd.value, ast.Name)
        self.assertEqual(cwd.value.id, "checkout")
        self.assertIsInstance(keywords["env"], ast.Call)
        environment = keywords["env"]
        assert isinstance(environment, ast.Call)
        self.assertIsInstance(environment.func, ast.Name)
        assert isinstance(environment.func, ast.Name)
        self.assertEqual(environment.func.id, "_role_d2_proof_subprocess_env")
        argv_function = next(
            function
            for function in ast.walk(module)
            if isinstance(function, ast.FunctionDef)
            and function.name == "_role_d2_proof_bound_git_argv"
        )
        trusted_git_calls = [
            nested
            for nested in ast.walk(argv_function)
            if isinstance(nested, ast.Call)
            and isinstance(nested.func, ast.Name)
            and nested.func.id == "_role_d2_trusted_git_executable"
        ]
        self.assertEqual(len(trusted_git_calls), 1)

    def test_script_entrypoint_loads_the_shared_memo_splitter_from_worktree_root(
        self,
    ) -> None:
        completed = subprocess.run(
            [sys.executable, str(Path(shadow.__file__)), "--help"],
            cwd=Path.cwd(),
            capture_output=True,
            check=False,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("optimization-shadow observation", completed.stdout)


class OptimizationShadowCoverageTests(unittest.TestCase):
    """Focused negative seams for the new B0-only validation surface.

    These tests deliberately call the narrow reconciliation helpers with
    already-canonical arm facts.  The arm parser itself has separate mutation
    coverage above; here the point is to prove that its output cannot be
    recombined into an inconsistent pair, comparator, or committed marker.
    """

    def _observation_inputs(
        self, scenario: shadow.ShadowScenario
    ) -> tuple[dict[str, object], dict[str, object], dict[str, object]]:
        source = envelope(scenario.value)
        declaration_value = source["declaration"]
        observation_value = source["observation"]
        assert isinstance(declaration_value, dict)
        assert isinstance(observation_value, dict)
        declaration = shadow._validate_declaration(declaration_value, scenario)
        return source, declaration, observation_value

    def _reconciled_arm(
        self,
        scenario: shadow.ShadowScenario,
        *,
        started: int,
        ended: int,
    ) -> dict[str, object]:
        arm_value: dict[str, object] = {
            "started_monotonic_ns": started,
            "ended_monotonic_ns": ended,
            "result": {
                "exit_code": 0,
                "stderr": {"normalized_sha256": "same"},
            },
            "semantic_projection": {
                "adapter": shadow.SEMANTIC_PROJECTION_ADAPTERS[scenario],
                "projection_sha256": "same",
                "admission_ready": False,
            },
            "counters": counters(),
            "costs": costs(ended - started),
        }
        if scenario is shadow.ShadowScenario.MEMOIZED_READER:
            arm_value.update(
                {
                    "semantic_stdout_b64": "same",
                    "semantic_stdout_sha256": "same",
                }
            )
        if scenario in REVIEW_SCENARIOS:
            arm_value.update(
                {
                    "_review_delivery_input_sha256": "delivery",
                    "_review_source_inventory_sha256": "inventory",
                }
            )
        if scenario is shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE:
            arm_value.update(
                {
                    "_node_binding_sha256": "binding",
                    "_node_output_sha256": "output",
                }
            )
        return arm_value

    def _validate_outer_observation(
        self,
        scenario: shadow.ShadowScenario,
        declaration: dict[str, object],
        observation: dict[str, object],
        control: dict[str, object],
        candidate: dict[str, object],
    ) -> dict[str, object]:
        with patch.object(
            shadow,
            "_validate_arm",
            side_effect=[copy.deepcopy(control), copy.deepcopy(candidate)],
        ):
            return shadow._validate_observation(
                observation,
                scenario,
                declaration,
                repository_root=None,
            )

    def test_observation_reconciliation_refuses_mismatched_pair_facts(self) -> None:
        """Cross-arm checks stay active even when individual arm parsing passed."""

        def run_case(
            scenario: shadow.ShadowScenario,
            mutate: object,
            expected: str,
        ) -> None:
            _source, declaration, observation = self._observation_inputs(scenario)
            control = self._reconciled_arm(scenario, started=12, ended=20)
            candidate = self._reconciled_arm(scenario, started=21, ended=27)
            assert callable(mutate)
            mutate(declaration, observation, control, candidate)
            with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                self._validate_outer_observation(
                    scenario, declaration, observation, control, candidate
                )

        cases: tuple[tuple[shadow.ShadowScenario, object, str], ...] = (
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, observation, _c, _a: observation.update(phase="wrong"),
                "phase must be 'observed'",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, observation, _c, _a: observation.update(
                    index_tree=observation["head_tree"]
                ),
                "must bind the staged seed",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, observation, _c, _a: observation.update(
                    base_clean_before_seed=1
                ),
                "base_clean_before_seed must be a boolean",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, observation, _c, _a: observation.update(base_detached=1),
                "base_detached must be a boolean",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, observation, _c, _a: observation.update(run_number=2),
                "run_number must be exactly one",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, observation, _c, _a: observation.update(
                    ended_monotonic_ns=10
                ),
                "monotonic times do not follow",
            ),
            (
                shadow.ShadowScenario.EXTENDED_REVIEW_ROUTE,
                lambda _d, _o, control, candidate: candidate.update(
                    _review_delivery_input_sha256="other"
                ),
                "same delivery input",
            ),
            (
                shadow.ShadowScenario.REDO_REVIEW_ROUTE,
                lambda _d, _o, control, candidate: candidate.update(
                    _review_source_inventory_sha256="other"
                ),
                "same source inventory",
            ),
            (
                shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE,
                lambda _d, _o, control, candidate: candidate.update(
                    _node_binding_sha256="other"
                ),
                "same checkout/runtime facts",
            ),
            (
                shadow.ShadowScenario.DETERMINISTIC_NODE_REUSE,
                lambda _d, _o, control, candidate: candidate.update(
                    _node_output_sha256="other"
                ),
                "action output facts differ",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, _o, control, _a: control.update(
                    ended_monotonic_ns="not-an-int"
                ),
                "arm monotonic bindings are malformed",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, _o, _c, candidate: candidate.update(started_monotonic_ns=19),
                "overlaps or precedes",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, _o, _c, candidate: candidate.update(
                    semantic_stdout_b64="other"
                ),
                "observer-stripped semantic stdout differs",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, _o, control, _a: control.update(result=[]),
                "arm result binding is malformed",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, _o, control, _a: control.update(
                    result={"exit_code": 0, "stderr": []}
                ),
                "arm output binding is malformed",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, _o, control, _a: control.update(
                    result={
                        "exit_code": 0,
                        "stderr": {"normalized_sha256": "other"},
                    }
                ),
                "normalized stderr differs",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, _o, _c, candidate: candidate.update(
                    result={
                        "exit_code": 1,
                        "stderr": {"normalized_sha256": "same"},
                    }
                ),
                "exit_code differ",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, _o, control, _a: control.update(semantic_projection=[]),
                "semantic projection binding is malformed",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, _o, _c, candidate: candidate.update(
                    semantic_projection={
                        "adapter": shadow.SEMANTIC_PROJECTION_ADAPTERS[
                            shadow.ShadowScenario.MEMOIZED_READER
                        ],
                        "projection_sha256": "other",
                        "admission_ready": False,
                    }
                ),
                "semantic projections differ",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda declaration, _o, _c, _a: declaration.update(tolerances=[]),
                "declaration cost bindings are malformed",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, _o, control, _a: control.update(costs=[]),
                "control arm cost binding is malformed",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda declaration, _o, _c, _a: declaration["tolerances"].update(
                    tokens=[]
                ),
                "declaration cost rule is malformed",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda declaration, _o, _c, _a: declaration["tolerances"].update(
                    coordination={"kind": "unavailable"}
                ),
                "coordination cannot be unavailable",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, _o, control, _a: control["costs"].update(tokens=0),
                "availability differs from declaration",
            ),
            (
                shadow.ShadowScenario.EXECUTED_ROLE_GATE,
                lambda declaration, observation, _c, _a: (
                    declaration["semantic_projection"].update(
                        adapter="role-gate-fixture-v3"
                    ),
                    observation["overhead"]["candidate_attributed"]["counters"].update(
                        actions=1
                    ),
                ),
                "role fixture candidate-attributed overhead",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda declaration, _o, _c, _a: declaration["tolerances"].update(
                    money=[]
                ),
                "declaration cost rule is malformed",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda declaration, _o, _c, _a: declaration["tolerances"].update(
                    coordination={"kind": "unavailable"}
                ),
                "coordination cannot be unavailable",
            ),
            (
                shadow.ShadowScenario.MEMOIZED_READER,
                lambda _d, observation, _c, _a: observation["overhead"][
                    "candidate_attributed"
                ]["costs"].update(money=0),
                "candidate-attributed overhead money availability differs",
            ),
        )
        for scenario, mutate, expected in cases:
            with self.subTest(scenario=scenario.value, expected=expected):
                run_case(scenario, mutate, expected)

    def test_comparator_rejects_reassembled_or_public_evidence(self) -> None:
        """The false-only comparison has its own defensive input boundary."""

        def valid() -> dict[str, object]:
            return shadow.validate_envelope(envelope())

        cases: tuple[tuple[object, str], ...] = (
            (
                lambda value: value.update(declaration=[]),
                "validated envelope bindings are malformed",
            ),
            (
                lambda value: value["declaration"].update(comparison="other"),
                "has no closed cost comparator",
            ),
            (
                lambda value: value["declaration"]["primary_metric"].update(noise=1),
                "strict zero-noise",
            ),
            (
                lambda value: value["observation"].update(arms=[]),
                "comparison bindings are malformed",
            ),
            (
                lambda value: value["observation"]["arms"].update(control=[]),
                "comparison arm bindings are malformed",
            ),
            (
                lambda value: value["observation"]["arms"]["control"].update(
                    primary_evidence=[]
                ),
                "comparison primary bindings are malformed",
            ),
            (
                lambda value: value["observation"]["arms"]["control"].update(costs=[]),
                "comparison cost bindings are malformed",
            ),
            (
                lambda value: value["declaration"]["tolerances"].update(tokens=[]),
                "rule for tokens is malformed",
            ),
            (
                lambda value: value["observation"]["arms"]["candidate"]["costs"].update(
                    tokens=0
                ),
                "tokens availability is malformed",
            ),
            (
                lambda value: value["declaration"]["tolerances"].update(
                    wall_clock_ns={"kind": "other"}
                ),
                "wall_clock_ns rule is malformed",
            ),
            (
                lambda value: value["observation"]["arms"]["candidate"]["costs"].update(
                    wall_clock_ns=-1
                ),
                "wall_clock_ns cost is malformed",
            ),
            (
                lambda value: value["observation"]["arms"]["control"].update(
                    semantic_projection=[]
                ),
                "comparison semantic bindings are malformed",
            ),
            (
                lambda value: value["observation"]["arms"]["control"][
                    "semantic_projection"
                ].update(admission_ready=True),
                "public admission marker",
            ),
        )
        for mutate, expected in cases:
            with self.subTest(expected=expected):
                value = valid()
                assert callable(mutate)
                mutate(value)
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    shadow._compare_validated_envelope(value)

    def test_direct_role_cost_reader_refuses_incomplete_or_reinterpreted_budgets(
        self,
    ) -> None:
        """The protected role seam cannot relax the generic four-budget result."""

        unavailable = {"kind": "unavailable", "status": "unavailable"}
        passed = {"kind": "delta", "passed": True}
        good = {
            "dimensions": {
                "tokens": unavailable,
                "money": unavailable,
                "wall_clock_ns": passed,
                "coordination": passed,
            }
        }
        self.assertTrue(shadow._role_d2_direct_capture_cost_pass(good))
        self.assertFalse(
            shadow._role_d2_direct_capture_cost_pass(
                {
                    "dimensions": {
                        **good["dimensions"],
                        "coordination": {"kind": "delta", "passed": False},
                    }
                }
            )
        )
        cases: tuple[tuple[object, str], ...] = (
            ({}, "dimensions are malformed"),
            ({"dimensions": {}}, "dimensions are incomplete"),
            (
                {"dimensions": {**good["dimensions"], "tokens": []}},
                "dimension is malformed",
            ),
            (
                {
                    "dimensions": {
                        **good["dimensions"],
                        "tokens": {"kind": "unavailable", "status": "other"},
                    }
                },
                "unavailable dimension is malformed",
            ),
        )
        for value, expected in cases:
            with (
                self.subTest(expected=expected),
                self.assertRaisesRegex(shadow.ShadowRefused, expected),
            ):
                shadow._role_d2_direct_capture_cost_pass(value)

    def test_marker_and_inventory_parsers_reject_noncanonical_or_loose_markdown(
        self,
    ) -> None:
        """Only one compact canonical JSON fence is eligible for B0 reading."""

        canonical = shadow.canonical_json_bytes({"one": 1})
        self.assertEqual(shadow._role_d2_canonical_marker(canonical), {"one": 1})
        marker_cases: tuple[tuple[bytes, str], ...] = (
            (b'{"one":1,"one":2}', "duplicate key"),
            (b'{"one":NaN}', "not strict JSON"),
            (b"[]", "must be a JSON object"),
            (b'{ "one": 1 }', "not canonical JSON"),
        )
        for raw, expected in marker_cases:
            with (
                self.subTest(marker=raw),
                self.assertRaisesRegex(shadow.ShadowRefused, expected),
            ):
                shadow._role_d2_canonical_marker(raw)

        role_marker = (
            b"before\n"
            + shadow.OPTIMIZATION_SHADOW_B0_MARKER_BEGIN.encode()
            + b"\n```json\n"
            + canonical
            + b"\n```\n"
            + shadow.OPTIMIZATION_SHADOW_B0_MARKER_END.encode()
            + b"\nafter\n"
        )
        self.assertEqual(
            shadow._role_d2_lifecycle_markdown_marker(role_marker), canonical
        )
        generic_marker = (
            b"before\n"
            + shadow.GENERIC_B0_INVENTORY_MARKER_BEGIN.encode()
            + b"\n```json\n"
            + canonical
            + b"\n```\n"
            + shadow.GENERIC_B0_INVENTORY_MARKER_END.encode()
        )
        self.assertEqual(
            shadow._generic_b0_inventory_lifecycle_markdown_marker(generic_marker),
            canonical,
        )
        for extractor, begin, end, prefix in (
            (
                shadow._role_d2_lifecycle_markdown_marker,
                shadow.OPTIMIZATION_SHADOW_B0_MARKER_BEGIN,
                shadow.OPTIMIZATION_SHADOW_B0_MARKER_END,
                "committed B0 lifecycle",
            ),
            (
                shadow._generic_b0_inventory_lifecycle_markdown_marker,
                shadow.GENERIC_B0_INVENTORY_MARKER_BEGIN,
                shadow.GENERIC_B0_INVENTORY_MARKER_END,
                "committed generic B0 inventory",
            ),
        ):
            malformed = (
                (b"plain markdown", "must occur exactly once"),
                (
                    (begin + "\n```JSON\n{}\n```\n" + end).encode(),
                    "marker fence is malformed",
                ),
                (
                    (begin + "\n```json\n\n```\n" + end).encode(),
                    "marker fence is malformed",
                ),
            )
            for raw, expected in malformed:
                with (
                    self.subTest(prefix=prefix, expected=expected),
                    self.assertRaisesRegex(shadow.ShadowRefused, expected),
                ):
                    extractor(raw)

        inventory = generic_b0_inventory_marker()
        raw_inventory = shadow.canonical_json_bytes(inventory)
        digests, vector = shadow._validate_generic_b0_inventory_marker(raw_inventory)
        self.assertEqual(tuple(digests), shadow.GENERIC_B0_INVENTORY_SCENARIO_IDS)
        self.assertEqual(vector, inventory["vector_sha256"])
        inventory_cases: tuple[tuple[object, str], ...] = (
            (
                lambda value: value.update(schema="other"),
                "inventory schema is not closed",
            ),
            (
                lambda value: value.update(marker="other"),
                "inventory marker is not exact",
            ),
            (
                lambda value: value.update(declarations=[]),
                "exactly seven declarations",
            ),
            (
                lambda value: value["declarations"].__setitem__(
                    1, copy.deepcopy(value["declarations"][0])
                ),
                "duplicate scenario",
            ),
            (
                lambda value: value.update(vector_sha256="0" * 64),
                "does not bind its declarations",
            ),
        )
        for mutate, expected in inventory_cases:
            with self.subTest(expected=expected):
                changed = copy.deepcopy(inventory)
                assert callable(mutate)
                mutate(changed)
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    shadow._validate_generic_b0_inventory_marker(
                        shadow.canonical_json_bytes(changed)
                    )

    def _json_result(self, payload: dict[str, object]) -> dict[str, object]:
        return result(shadow.canonical_json_bytes(payload) + b"\n")

    def test_transport_receipt_reader_rejects_all_closed_binding_mutations(
        self,
    ) -> None:
        """Transport bytes are accepted only from the closed packet receipt."""

        scenario = shadow.ShadowScenario.COMPACT_TRANSPORT
        control_route, candidate_route = shadow.SCENARIO_ROUTES[scenario]
        head = "a" * 40

        def payload_for(route: str) -> dict[str, object]:
            raw, _value = transport_stdout(route, head)
            value = json.loads(raw)
            assert isinstance(value, dict)
            return value

        def extract(route: str, payload: dict[str, object]) -> int:
            return shadow._extract_transport_bytes(
                self._json_result(payload),
                route,
                head,
                "b" * 40,
                "d" * 40,
                "e" * 64,
                None,
                {"adapter": "compact-transport-manifest-v3", "input": None},
                None,
                "transport-fixture",
            )

        self.assertEqual(extract(control_route, payload_for(control_route)), 70)
        self.assertGreater(extract(candidate_route, payload_for(candidate_route)), 0)

        cases: tuple[tuple[str, object, str], ...] = (
            (
                "unknown key",
                lambda payload: payload.update(untrusted=True),
                "not a transport manifest",
            ),
            (
                "route binding",
                lambda payload: payload.update(route="other"),
                "transport bindings are malformed",
            ),
            (
                "decision",
                lambda payload: payload.update(decision="other"),
                "transport decision is not closed",
            ),
            (
                "requests",
                lambda payload: payload.update(requests=[]),
                "transport requests are malformed",
            ),
            (
                "full paths",
                lambda payload: payload.update(full_read_paths=[]),
                "full-read paths are malformed",
            ),
            (
                "protected paths",
                lambda payload: payload.update(protected_reopen_paths=[]),
                "does not retain protected reopen paths",
            ),
            (
                "protocol path",
                lambda payload: payload["protocol"].update(path="other.md"),
                "protocol path is not closed",
            ),
            (
                "control accounting",
                lambda payload: payload["transport_bytes"].update(control_total=0),
                "transport byte accounting is malformed",
            ),
            (
                "full packet accounting",
                lambda payload: payload["transport_bytes"].update(packet=1),
                "full transport bytes are malformed",
            ),
        )
        for name, mutate, expected in cases:
            with self.subTest(name=name):
                payload = payload_for(control_route)
                assert callable(mutate)
                mutate(payload)
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    extract(control_route, payload)

        candidate_cases: tuple[tuple[str, object, str], ...] = (
            (
                "packet digest",
                lambda payload: payload.update(packet_sha256="0" * 64),
                "packet_sha256 does not bind packet",
            ),
            (
                "packet accounting",
                lambda payload: payload["transport_bytes"].update(verification_input=0),
                "compact packet accounting is malformed",
            ),
            (
                "candidate accounting",
                lambda payload: payload["transport_bytes"].update(candidate_total=0),
                "candidate transport byte accounting is malformed",
            ),
        )
        for name, mutate, expected in candidate_cases:
            with self.subTest(name=name):
                payload = payload_for(candidate_route)
                assert callable(mutate)
                mutate(payload)
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    extract(candidate_route, payload)

        index_projection = {
            "adapter": "compact-transport-index-v3",
            "input": {"requests": ["docs/audits/example.md#OP-01"]},
        }
        with self.assertRaisesRegex(shadow.ShadowRefused, "seed declaration"):
            shadow._extract_transport_bytes(
                self._json_result(payload_for(control_route)),
                control_route,
                head,
                "b" * 40,
                "d" * 40,
                "e" * 64,
                None,
                index_projection,
                ROOT,
                "transport-fixture",
            )
        with self.assertRaisesRegex(shadow.ShadowRefused, "trusted repository_root"):
            shadow._extract_transport_bytes(
                self._json_result(payload_for(control_route)),
                control_route,
                head,
                "b" * 40,
                "d" * 40,
                "e" * 64,
                [],
                index_projection,
                None,
                "transport-fixture",
            )
        with (
            patch.object(
                shadow,
                "_load_transport_cost_extractor",
                return_value=lambda _payload, **_kwargs: {},
            ),
            self.assertRaisesRegex(
                shadow.ShadowRefused, "transport primary extraction"
            ),
        ):
            shadow._extract_transport_bytes(
                self._json_result(payload_for(control_route)),
                control_route,
                head,
                "b" * 40,
                "d" * 40,
                "e" * 64,
                [],
                index_projection,
                ROOT,
                "transport-fixture",
            )

    def test_grouped_and_review_receipt_readers_reject_reassembled_payloads(
        self,
    ) -> None:
        """Closed producer receipts reject field-level resealing independently."""

        grouped = shadow.ShadowScenario.GROUPED_PROBES
        grouped_control, _grouped_candidate = shadow.SCENARIO_ROUTES[grouped]

        def grouped_payload() -> dict[str, object]:
            raw = grouped_probe_stdout(grouped_control, 4)
            value = json.loads(raw)
            assert isinstance(value, dict)
            return value

        self.assertEqual(
            shadow._extract_grouped_probe_actions(
                self._json_result(grouped_payload()), grouped_control, "grouped-fixture"
            ),
            4,
        )
        grouped_cases: tuple[tuple[str, object, str], ...] = (
            (
                "schema",
                lambda payload: payload.update(schema_version=2),
                "not a probe-runner JSON payload",
            ),
            (
                "mode",
                lambda payload: payload.update(mode="grouped"),
                "probe mode does not bind",
            ),
            (
                "selection",
                lambda payload: payload["selection"].update(selected_route="other"),
                "probe selection does not bind",
            ),
            (
                "selection digest",
                lambda payload: payload["selection"].update(sha256="0" * 64),
                "selection hash is malformed",
            ),
            (
                "actions",
                lambda payload: payload["counters"].update(command_actions=99),
                "probe action accounting is malformed",
            ),
            (
                "economics",
                lambda payload: payload["economics"].update(
                    observed_command_actions=99
                ),
                "economics does not bind actions",
            ),
        )
        for name, mutate, expected in grouped_cases:
            with self.subTest(grouped=name):
                payload = grouped_payload()
                assert callable(mutate)
                mutate(payload)
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    shadow._extract_grouped_probe_actions(
                        self._json_result(payload), grouped_control, "grouped-fixture"
                    )

        review = shadow.ShadowScenario.EXTENDED_REVIEW_ROUTE
        review_control, _review_candidate = shadow.SCENARIO_ROUTES[review]
        head = "a" * 40
        seed_sha256 = hashlib.sha256(
            static_fixture_seed_bytes(review.value)
        ).hexdigest()

        def review_payload() -> dict[str, object]:
            raw, _value = review_route_stdout(review.value, review_control, head)
            value = json.loads(raw)
            assert isinstance(value, dict)
            return value

        def review_extract(payload: dict[str, object]) -> int:
            value, _delivery, _inventory = shadow._extract_review_route_bytes(
                self._json_result(payload),
                review,
                review_control,
                head,
                seed_sha256,
                "review-fixture",
            )
            return value

        self.assertGreater(review_extract(review_payload()), 0)
        review_cases: tuple[tuple[str, object, str], ...] = (
            (
                "keys",
                lambda payload: payload.pop("reasons"),
                "generalized all-in review delivery receipt",
            ),
            (
                "binding",
                lambda payload: payload.update(consumer="other"),
                "review route bindings are malformed",
            ),
            (
                "routes",
                lambda payload: payload.update(routes=[]),
                "review routes are malformed",
            ),
            (
                "clusters",
                lambda payload: payload["routes"][0].update(clusters=["bad"]),
                "review clusters are malformed",
            ),
            (
                "route bytes",
                lambda payload: payload["route_bytes"].update(C1=1),
                "route byte accounting is malformed",
            ),
            (
                "reopen",
                lambda payload: payload["protected_reopen"].update(paths=[]),
                "protected reopen accounting is malformed",
            ),
            (
                "delivery input",
                lambda payload: payload["delivery_input"].update(
                    full_prefix_bytes_per_brief=99
                ),
                "delivery input does not bind",
            ),
            (
                "delivery digest",
                lambda payload: payload.update(delivery_input_sha256="0" * 64),
                "does not bind delivery_input",
            ),
            (
                "controls",
                lambda payload: payload["delivery_input"].update(control_routes=[]),
                "delivery input does not bind",
            ),
            (
                "control coverage",
                lambda payload: payload["delivery_input"]["control_routes"][0].update(
                    assignments=["C1"]
                ),
                "delivery input does not bind",
            ),
            (
                "briefs",
                lambda payload: payload.update(briefs=[]),
                "review briefs are malformed",
            ),
            (
                "brief cluster",
                lambda payload: payload["briefs"][0].update(cluster="bad"),
                "brief cluster is not closed",
            ),
            (
                "brief sources",
                lambda payload: payload["briefs"][0]["sources"][0].update(
                    path="other.py"
                ),
                "brief sources do not bind routes",
            ),
            (
                "brief coverage",
                lambda payload: payload["briefs"].pop(),
                "briefs do not bind route memberships",
            ),
            (
                "receipt prefix",
                lambda payload: payload["delivery_bytes"].update(
                    full_prefix_bytes_per_brief=0
                ),
                "delivery receipt does not bind",
            ),
            (
                "receipt accounting",
                lambda payload: payload["delivery_bytes"].update(control=0),
                "full all-in delivery accounting is malformed",
            ),
        )
        for name, mutate, expected in review_cases:
            with self.subTest(review=name):
                payload = review_payload()
                assert callable(mutate)
                mutate(payload)
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    review_extract(payload)

    def test_b0_git_helpers_refuse_untrusted_markers_and_checkout_claims(self) -> None:
        """The B0 reader's Git boundary rejects bad paths before a report read."""

        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            missing = parent / "missing"
            missing.mkdir()
            with self.assertRaisesRegex(
                shadow.ShadowRefused, "Git marker is unavailable"
            ):
                shadow._role_d2_proof_git_directory(missing)

            malformed = parent / "malformed"
            malformed.mkdir()
            (malformed / ".git").write_text("not-a-gitdir\n", encoding="utf-8")
            with self.assertRaisesRegex(
                shadow.ShadowRefused, "Git marker is malformed"
            ):
                shadow._role_d2_proof_git_directory(malformed)

            empty = parent / "empty"
            empty.mkdir()
            (empty / ".git").write_text("gitdir: \n", encoding="utf-8")
            with self.assertRaisesRegex(
                shadow.ShadowRefused, "Git marker is malformed"
            ):
                shadow._role_d2_proof_git_directory(empty)

            linked = parent / "linked"
            linked.mkdir()
            git_dir = linked / "actual-git"
            git_dir.mkdir()
            (linked / ".git").write_text("gitdir: actual-git\n", encoding="utf-8")
            self.assertEqual(
                shadow._role_d2_proof_git_directory(linked), git_dir.resolve()
            )

            normal = parent / "normal"
            normal.mkdir()
            normal_git = normal / ".git"
            normal_git.mkdir()
            self.assertEqual(
                shadow._role_d2_proof_git_directory(normal), normal_git.resolve()
            )

            with (
                patch.object(shadow, "ROLE_D2_TRUSTED_GIT_EXECUTABLE", parent / "nope"),
                self.assertRaisesRegex(
                    shadow.ShadowRefused, "executable is unavailable"
                ),
            ):
                shadow._role_d2_trusted_git_executable()
            with (
                patch.object(shadow, "ROLE_D2_TRUSTED_GIT_EXECUTABLE", parent),
                self.assertRaisesRegex(shadow.ShadowRefused, "executable is unsafe"),
            ):
                shadow._role_d2_trusted_git_executable()

            checkout = shadow._RoleD2ProofCheckoutBinding(normal, normal_git)
            with (
                patch.object(shadow.subprocess, "run", side_effect=OSError("no git")),
                self.assertRaisesRegex(
                    shadow.ShadowRefused, "checkout could not be read"
                ),
            ):
                shadow._role_d2_run_proof_git(checkout, "status")

            def completed(
                returncode: int, stdout: bytes = b""
            ) -> subprocess.CompletedProcess[bytes]:
                return subprocess.CompletedProcess([], returncode, stdout=stdout)

            checkout_cases: tuple[
                tuple[list[subprocess.CompletedProcess[bytes]], str], ...
            ] = (
                (
                    [completed(2)],
                    "cannot read committed B0 local core.worktree",
                ),
                (
                    [completed(1), completed(2)],
                    "cannot read committed B0 local core.bare",
                ),
                (
                    [completed(1), completed(0, b"true\n")],
                    "local core.bare is not false",
                ),
                (
                    [
                        completed(1),
                        completed(1),
                        completed(0, b"wrong\n"),
                        completed(0, f"{normal_git}\n".encode()),
                        completed(0, b"false\n"),
                    ],
                    "Git worktree binding is not exact",
                ),
            )
            for responses, expected in checkout_cases:
                with (
                    self.subTest(expected=expected),
                    patch.object(
                        shadow, "_role_d2_proof_git_directory", return_value=normal_git
                    ),
                    patch.object(
                        shadow, "_role_d2_run_proof_git", side_effect=responses
                    ),
                    self.assertRaisesRegex(shadow.ShadowRefused, expected),
                ):
                    shadow._role_d2_proof_checkout_binding(normal)

        for raw, expected in (
            (b"\xff", "is malformed"),
            (b"a" * 40, "is malformed"),
        ):
            with (
                self.subTest(raw=raw),
                self.assertRaisesRegex(shadow.ShadowRefused, expected),
            ):
                shadow._role_d2_git_object_text(raw, "object")
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "closed implementation-report"
        ):
            shadow._role_d2_lifecycle_b0_path("docs/audits/not-a-report.md")
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "vector entry 0 is malformed"
        ):
            shadow.generic_b0_inventory_vector_sha256([("memoized-reader-v3",)])
        with self.assertRaisesRegex(shadow.ShadowRefused, "closed ordered non-role"):
            shadow.generic_b0_inventory_vector_sha256(
                list(
                    reversed(
                        [
                            (scenario, "0" * 64)
                            for scenario in shadow.GENERIC_B0_INVENTORY_SCENARIO_IDS
                        ]
                    )
                )
            )

    def test_direct_capture_arm_matcher_rejects_each_tampered_live_fact(self) -> None:
        """A role envelope cannot be paired with altered direct-capture facts."""

        route = shadow.SCENARIO_ROUTES[shadow.ShadowScenario.EXECUTED_ROLE_GATE][0]
        gate_ids = ("lossless", "markdown-report-reader")
        raw = b"fixture stdout\n"
        arm_value: dict[str, object] = {
            "route": route,
            "argv_sha256": "0" * 64,
            "head": "a" * 40,
            "head_tree": "b" * 40,
            "index_tree": "d" * 40,
            "seed_sha256": "e" * 64,
            "gate_facts": {"ids": list(gate_ids), "launched": len(gate_ids)},
            "result": result(raw, exit_code=1),
            "started_monotonic_ns": 10,
            "ended_monotonic_ns": 15,
            "costs": {
                "tokens": "unavailable",
                "money": "unavailable",
                "wall_clock_ns": 5,
            },
            "primary_evidence": {
                "value": len(gate_ids),
                "raw_sha256": hashlib.sha256(raw).hexdigest(),
            },
            "semantic_projection": {
                "projection_sha256": "1" * 64,
                "admission_ready": False,
            },
            "counters": counters(processes=2, commands=2, actions=2),
        }
        result_value = arm_value["result"]
        assert isinstance(result_value, dict)
        result_value["stderr"] = output_fact(b"fixture stderr\n")
        result_value["result_sha256"] = shadow.result_sha256(result_value)
        stderr = result_value["stderr"]
        assert isinstance(stderr, dict)
        stderr_raw = stderr["raw_b64"]
        assert isinstance(stderr_raw, str)
        facts: dict[str, object] = {
            "root": str(ROOT.resolve()),
            "route": route,
            "head": arm_value["head"],
            "head_tree": arm_value["head_tree"],
            "index_tree": arm_value["index_tree"],
            "seed_sha256": arm_value["seed_sha256"],
            "action_plan_sha256": arm_value["argv_sha256"],
            "gate_ids": gate_ids,
            "argv_sha256": ("a" * 64, "b" * 64),
            "stdout": raw,
            "stderr": base64.b64decode(stderr_raw, validate=True),
            "exit_code": 1,
            "started_monotonic_ns": 10,
            "ended_monotonic_ns": 15,
            "semantic_projection_sha256": "1" * 64,
        }

        def check(arm: dict[str, object], capture: dict[str, object]) -> None:
            shadow._role_d2_direct_capture_arm_matches(
                arm,
                capture,
                trusted_root=ROOT.resolve(),
                expected_route=route,
                label="arm",
            )

        check(copy.deepcopy(arm_value), copy.deepcopy(facts))
        cases: tuple[tuple[str, object, object, str], ...] = (
            (
                "root",
                lambda _arm, capture: capture.update(root="/other"),
                None,
                "belongs to another root",
            ),
            (
                "head",
                lambda arm, _capture: arm.update(head="f" * 40),
                None,
                "head does not match",
            ),
            (
                "route",
                lambda arm, capture: (
                    arm.update(route="candidate-role-aware-v3"),
                    capture.update(route="candidate-role-aware-v3"),
                ),
                None,
                "wrong closed arm route",
            ),
            (
                "plan",
                lambda arm, _capture: arm.update(argv_sha256="f" * 64),
                None,
                "does not match its direct capture action plan",
            ),
            (
                "gates shape",
                lambda _arm, capture: capture.update(gate_ids=[]),
                None,
                "gate facts are malformed",
            ),
            (
                "gates value",
                lambda arm, _capture: arm["gate_facts"].update(launched=1),
                None,
                "gate_facts do not match",
            ),
            (
                "gate terminal",
                lambda arm, capture: (
                    arm["gate_facts"].update(ids=["lossless", "other"]),
                    capture.update(gate_ids=("lossless", "other")),
                ),
                None,
                "did not stop at report reader",
            ),
            (
                "result shape",
                lambda arm, _capture: arm.update(result=[]),
                None,
                "result binding is malformed",
            ),
            (
                "result bytes",
                lambda _arm, capture: capture.update(stdout=b"other"),
                None,
                "result does not match",
            ),
            (
                "timing",
                lambda _arm, capture: capture.update(ended_monotonic_ns=9),
                None,
                "timing does not match",
            ),
            (
                "costs",
                lambda arm, _capture: arm["costs"].update(wall_clock_ns=0),
                None,
                "costs do not match",
            ),
            (
                "primary shape",
                lambda arm, _capture: arm.update(primary_evidence=[]),
                None,
                "primary_evidence binding is malformed",
            ),
            (
                "primary value",
                lambda arm, _capture: arm["primary_evidence"].update(value=0),
                None,
                "primary_evidence does not match",
            ),
            (
                "semantic shape",
                lambda arm, _capture: arm.update(semantic_projection=[]),
                None,
                "semantic_projection binding is malformed",
            ),
            (
                "semantic value",
                lambda arm, _capture: arm["semantic_projection"].update(
                    admission_ready=True
                ),
                None,
                "semantic_projection does not match",
            ),
            (
                "counters",
                lambda arm, _capture: arm["counters"].update(actions=0),
                None,
                "counters do not match",
            ),
            (
                "argv length",
                lambda _arm, capture: capture.update(argv_sha256=("a" * 64,)),
                None,
                "gate facts are malformed",
            ),
        )
        for name, mutate, _unused, expected in cases:
            with self.subTest(name=name):
                changed_arm = copy.deepcopy(arm_value)
                changed_facts = copy.deepcopy(facts)
                assert callable(mutate)
                mutate(changed_arm, changed_facts)
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    check(changed_arm, changed_facts)
