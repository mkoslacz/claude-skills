from __future__ import annotations

import ast
import base64
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools import lifecycle_gate_dispatch as dispatch
from tools import node_gate_evidence as node_evidence
from tools import optimization_shadow as shadow
from tools import review_route_plan as planner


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
        "coordination": 0,
    }


def gate_facts(ids: list[str]) -> dict[str, object]:
    return {
        "ids": ids,
        "ids_sha256": shadow.gate_ids_sha256(ids),
        "launched": len(ids),
    }


def semantic_parity(value: dict[str, object] | None = None) -> dict[str, str]:
    canonical = shadow.canonical_json_bytes(
        value if value is not None else {"defects": ["same"], "exit_code": 0}
    )
    return {
        "semantic_parity_b64": base64.b64encode(canonical).decode("ascii"),
        "semantic_parity_sha256": hashlib.sha256(canonical).hexdigest(),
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


def primary_evidence(scenario: str, value: int, raw: bytes) -> dict[str, object]:
    metric, extractor = shadow.PRIMARY_METRIC_SPECS[shadow.ShadowScenario(scenario)]
    return {
        "id": metric,
        "evidence_extractor": extractor,
        "value": value,
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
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
    ids: list[str], *, ordinary: bytes = b'{"dispatcher":"ordinary-plan"}\n'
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
        exit_codes=tuple(0 for _ in gates),
    )
    return (
        ordinary
        + dispatch._executed_gate_observer_line(transcript).encode("utf-8")
        + b"\n"
    )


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
    consumer = {
        shadow.ShadowScenario.EXTENDED_REVIEW_ROUTE.value: "extended",
        shadow.ShadowScenario.REDO_REVIEW_ROUTE.value: "redo",
        shadow.ShadowScenario.LATEST_REVIEW_ROUTE.value: "latest",
    }[scenario]
    candidate = route == EXPECTED_SCENARIO_ROUTES[scenario][1]
    clusters = ["C1"] if candidate else list(shadow.REVIEW_CLUSTERS)
    row = {
        "byte_count": 10,
        "clusters": clusters,
        "path": "src/example.py",
        "sha256": _hash("review-source"),
    }
    route_bytes = {
        cluster: (10 if cluster in clusters else 0)
        for cluster in shadow.REVIEW_CLUSTERS
    }
    delivery_input: dict[str, object] = {
        "full_prefix_bytes_per_brief": prefix_per_brief,
        "control_routes": [
            {
                "path": "src/example.py",
                "assignments": list(shadow.REVIEW_CLUSTERS),
            }
        ],
    }
    delivery_input_sha256 = hashlib.sha256(
        shadow.canonical_json_bytes(delivery_input)
    ).hexdigest()
    payload: dict[str, object] = {
        "briefs": [
            {
                "cluster": cluster,
                "sources": [{"path": row["path"], "sha256": row["sha256"]}],
            }
            for cluster in clusters
        ],
        "consumer": consumer,
        "decision": "routed" if candidate else "full",
        "delivery_input": delivery_input,
        "delivery_input_sha256": delivery_input_sha256,
        "expected_head": head,
        "observed_head": head,
        "protected_reopen": {"bytes": 10, "paths": ["src/example.py"]},
        "reasons": [],
        "requested_route": route,
        "route_bytes": route_bytes,
        "routes": [row],
        "schema": shadow.REVIEW_ROUTE_SCHEMA,
        "selected_route": route,
    }
    prompt = sum(route_bytes.values())
    brief_count = len(clusters)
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
    return hashlib.sha256(deterministic_seed_bytes()).hexdigest()


def node_seed_entries() -> list[dict[str, str]]:
    return [
        {
            "path": SEED_PATH,
            "action": "replace",
            "expected_base_sha256": hashlib.sha256(SEED_BASE_BYTES).hexdigest(),
            "staged_b64": frozen_bytes(SEED_STAGED_BYTES)[0],
            "staged_sha256": hashlib.sha256(SEED_STAGED_BYTES).hexdigest(),
        }
    ]


def node_binding(
    head: str, head_tree: str, index_tree: str, seed_sha256: str
) -> dict[str, object]:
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
                    "path": SEED_PATH,
                    "expected_base_sha256": hashlib.sha256(SEED_BASE_BYTES).hexdigest(),
                    "staged_sha256": hashlib.sha256(SEED_STAGED_BYTES).hexdigest(),
                    "worktree_sha256": hashlib.sha256(SEED_STAGED_BYTES).hexdigest(),
                }
            ],
        },
        "staged_paths": [SEED_PATH],
        "tracked_worktree_diff": [],
        "untracked_paths": [],
        "report_stage": "before-report-staging",
        "verified_base": head,
        "subject_paths": ["design-prototype/tools/local.js"],
        "subject_digests": {"design-prototype/tools/local.js": "e" * 64},
        "committed_subject_diff": [],
        "tracked_subject_diff": [],
        "staged_subject_paths": [],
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
    consumers = ["consumer-a", "consumer-b"]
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
    return node_evidence.action_plan_sha256(route, ["consumer-a", "consumer-b"])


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
    semantic: dict[str, str] | None = None,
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
        **(semantic if semantic is not None else semantic_parity()),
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
) -> None:
    """Reseal a raw-producer mutation without changing its measured value.

    The mutation tests use this to prove that merely resealing the raw stream,
    its result digest, and its raw SHA receipt cannot make a caller-selected
    primary value pass.  The helper intentionally leaves semantic parity alone:
    these are extractor-boundary tests, not a parity shortcut.
    """

    arm_value["result"] = result(raw)
    arm_value["primary_evidence"] = primary_evidence(
        scenario,
        primary_value,
        raw,
    )
    if scenario == shadow.ShadowScenario.MEMOIZED_READER.value:
        arm_value.update(memo_semantic_stdout(raw))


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
    source_b64, source_sha256 = frozen_bytes(
        b"docs/audits/default-optimization-admission.md#OP-01"
    )
    assertion_b64, assertion_sha256 = frozen_bytes(
        b"semantic parity and declared primary reduction"
    )
    seed_b64, seed_sha256 = frozen_bytes(deterministic_seed_bytes())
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
        "tolerances": {
            "tokens": "unavailable",
            "money": "unavailable",
            "wall_clock_ns": 1,
            "coordination": 0,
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
        "overhead": {"counters": counters(), "costs": costs(0)},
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
                self.assertEqual(
                    shadow.validate_envelope(envelope(scenario))["scenario"], scenario
                )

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
            shadow.ShadowRefused, "does not match the code-extracted raw evidence"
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
            shadow.ShadowRefused, "do not bind the same delivery input"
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
            ("non-full control route", "not canonical full coverage"),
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

    def test_live_review_planner_receipts_bind_grouped_briefs_and_inventory(
        self,
    ) -> None:
        """Accept only the frozen B4 producer shape, including its shared inventory.

        Two sources deliberately share C3.  The real producer must issue one
        candidate brief containing both sources, rather than inflating prefix
        cost by source membership.  B0 then rejects an otherwise internally
        consistent candidate receipt whose source digest differs from control.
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
                    self.assertEqual(
                        shadow.validate_envelope(source)["scenario"], scenario
                    )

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
                        shadow.ShadowRefused, "do not bind the same source inventory"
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
        candidate["result"] = result(different_stdout)
        candidate["primary_evidence"] = primary_evidence(
            shadow.ShadowScenario.MEMOIZED_READER.value,
            1,
            different_stdout,
        )
        candidate.update(memo_semantic_stdout(different_stdout))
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

        with self.assertRaisesRegex(shadow.ShadowRefused, "availability of costs"):
            shadow._validate_dimension_map(
                costs(1),
                "availability",
                costs={
                    "tokens": 1,
                    "money": "unavailable",
                    "wall_clock_ns": 1,
                    "coordination": 0,
                },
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

        invalid_semantic = base64.b64encode(b"not json").decode("ascii")
        with self.assertRaisesRegex(shadow.ShadowRefused, "not canonical JSON"):
            shadow._validate_semantic_parity(
                invalid_semantic,
                hashlib.sha256(b"not json").hexdigest(),
                "arm",
            )

        semantic_array = shadow.canonical_json_bytes(["not-an-object"])
        with self.assertRaisesRegex(shadow.ShadowRefused, "JSON object"):
            shadow._validate_semantic_parity(
                base64.b64encode(semantic_array).decode("ascii"),
                hashlib.sha256(semantic_array).hexdigest(),
                "arm",
            )

        noncanonical_semantic = b'{"z":1,"a":2}'
        with self.assertRaisesRegex(shadow.ShadowRefused, "canonical JSON"):
            shadow._validate_semantic_parity(
                base64.b64encode(noncanonical_semantic).decode("ascii"),
                hashlib.sha256(noncanonical_semantic).hexdigest(),
                "arm",
            )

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

        semantic_digest = semantic_parity()
        semantic_digest["semantic_parity_sha256"] = "0" * 64
        with self.assertRaisesRegex(shadow.ShadowRefused, "does not bind semantic"):
            shadow._validate_semantic_parity(
                semantic_digest["semantic_parity_b64"],
                semantic_digest["semantic_parity_sha256"],
                "arm",
            )

        invalid_exit = result()
        invalid_exit["exit_code"] = 256
        with self.assertRaisesRegex(shadow.ShadowRefused, "-255 through 255"):
            shadow._validate_result(invalid_exit, "result")

        unbound_result = result()
        unbound_result["result_sha256"] = "0" * 64
        with self.assertRaisesRegex(shadow.ShadowRefused, "does not bind the result"):
            shadow._validate_result(unbound_result, "result")

    def test_role_logs_can_differ_only_when_the_canonical_semantic_fact_matches(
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
        candidate["result"] = result(candidate_raw)
        candidate["primary_evidence"] = primary_evidence(
            shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
            1,
            candidate_raw,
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
        mismatch_candidate.update(
            semantic_parity({"defects": ["missing"], "exit_code": 0})
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "semantic parity facts differ"
        ):
            shadow.validate_envelope(mismatch)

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
        exit_candidate["result"] = result(memo_stdout(1), exit_code=1)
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
        with self.assertRaisesRegex(shadow.ShadowRefused, "committed B0 declaration"):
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
                mutate(changed)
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
                changed_payload["consumers"] = ["consumer-a", "consumer-z"]
                actions = changed_payload["actions"]
                assert isinstance(actions, dict)
                consumers = actions["consumers"]
                assert isinstance(consumers, list)
                consumers[1]["id"] = "consumer-z"
            changed_raw = shadow.canonical_json_bytes(changed_payload) + b"\n"
            replace_arm_raw(
                changed_control,
                scenario=scenario,
                raw=changed_raw,
                primary_value=4,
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
        tolerances["tokens"] = 0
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

    def test_module_has_no_command_execution_import(self) -> None:
        source = Path(shadow.__file__).read_text(encoding="utf-8")
        imports = ast.parse(source)
        imported = {
            alias.name
            for node in ast.walk(imports)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        imported.update(
            node.module
            for node in ast.walk(imports)
            if isinstance(node, ast.ImportFrom) and node.module is not None
        )
        self.assertNotIn("subprocess", imported)
        self.assertNotIn("shlex", imported)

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
