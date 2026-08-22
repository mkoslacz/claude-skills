from __future__ import annotations

import ast
import base64
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools import optimization_shadow as shadow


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


def arm(
    identity: str,
    route: str,
    *,
    started: int,
    ended: int,
    ids: list[str],
    head: str,
    head_tree: str,
    index_tree: str,
    seed_sha256: str,
    argv_sha256: str,
    raw: bytes = b"same\n",
    semantic: dict[str, str] | None = None,
) -> dict[str, object]:
    return {
        "identity": identity,
        "route": route,
        "argv_sha256": argv_sha256,
        "head": head,
        "head_tree": head_tree,
        "index_tree": index_tree,
        "seed_sha256": seed_sha256,
        "gate_facts": gate_facts(ids),
        **(semantic if semantic is not None else semantic_parity()),
        "started_monotonic_ns": started,
        "ended_monotonic_ns": ended,
        "result": result(raw),
        "counters": counters(processes=len(ids), commands=len(ids), actions=len(ids)),
        "costs": costs(ended - started),
    }


def envelope(
    scenario: str = shadow.ShadowScenario.MEMOIZED_READER.value,
    *,
    external_result: bool = True,
) -> dict[str, object]:
    control_route, candidate_route = EXPECTED_SCENARIO_ROUTES[scenario]
    route = {"control": control_route, "candidate": candidate_route}
    route["sha256"] = shadow.route_sha256(route["control"], route["candidate"])
    argv_sha256 = {
        "control": hashlib.sha256(b"control-argv").hexdigest(),
        "candidate": hashlib.sha256(b"candidate-argv").hexdigest(),
    }
    declaration: dict[str, object] = {
        "phase": "prospective",
        "shadow_id": "shadow-run-v3",
        "revision": "D2-TEST-v3",
        "route": route,
        "head": "a" * 40,
        "head_tree": "b" * 40,
        # The clean detached base tree and the deliberately staged seed differ.
        "index_tree": "d" * 40,
        "seed_sha256": "c" * 64,
        "base_clean_before_seed": True,
        "base_detached": True,
        "argv_sha256": argv_sha256,
        "primary_dimension": "wall_clock_ns",
        "tolerances": {
            "tokens": "unavailable",
            "money": "unavailable",
            "wall_clock_ns": 1,
            "coordination": 0,
        },
        "noise": {
            "tokens": "unavailable",
            "money": "unavailable",
            "wall_clock_ns": 0,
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
    observation: dict[str, object] = {
        "phase": "observed",
        "scenario": scenario,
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
        "started_monotonic_ns": 11,
        "ended_monotonic_ns": 40,
        "arms": {
            "control": arm(
                "control",
                route["control"],
                started=12,
                ended=20,
                ids=ids,
                head=declaration["head"],  # type: ignore[arg-type]
                head_tree=declaration["head_tree"],  # type: ignore[arg-type]
                index_tree=declaration["index_tree"],  # type: ignore[arg-type]
                seed_sha256=declaration["seed_sha256"],  # type: ignore[arg-type]
                argv_sha256=argv_sha256["control"],
            ),
            "candidate": arm(
                "candidate",
                route["candidate"],
                started=21,
                ended=27,
                ids=candidate_ids,
                head=declaration["head"],  # type: ignore[arg-type]
                head_tree=declaration["head_tree"],  # type: ignore[arg-type]
                index_tree=declaration["index_tree"],  # type: ignore[arg-type]
                seed_sha256=declaration["seed_sha256"],  # type: ignore[arg-type]
                argv_sha256=argv_sha256["candidate"],
                raw=b"same\r\n",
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
        self.assertNotEqual(declaration["head_tree"], declaration["index_tree"])
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        candidate_result = candidate["result"]
        assert isinstance(candidate_result, dict)
        stdout = candidate_result["stdout"]
        assert isinstance(stdout, dict)
        self.assertEqual(stdout["raw_b64"], "c2FtZQ0K")
        self.assertEqual(
            stdout["normalized_b64"],
            "c2FtZQo=",
        )

    def test_staged_index_seed_is_accepted_but_clean_head_or_changed_seed_refuses(
        self,
    ) -> None:
        source = envelope()
        declaration = source["declaration"]
        assert isinstance(declaration, dict)
        self.assertNotEqual(
            declaration["head_tree"],
            declaration["index_tree"],
        )
        shadow.validate_envelope(source)

        no_seed = envelope()
        declaration = no_seed["declaration"]
        observation = no_seed["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(observation, dict)
        declaration["index_tree"] = declaration["head_tree"]
        reseal(no_seed)
        observation["index_tree"] = declaration["index_tree"]
        observation["declaration_sha256"] = declaration["declaration_sha256"]
        with self.assertRaisesRegex(shadow.ShadowRefused, "staged seed"):
            shadow.validate_envelope(no_seed)

        changed_seed = envelope()
        changed_observation = changed_seed["observation"]
        assert isinstance(changed_observation, dict)
        changed_observation["index_tree"] = "e" * 40
        with self.assertRaisesRegex(shadow.ShadowRefused, "prospective binding"):
            shadow.validate_envelope(changed_seed)

    def test_binding_and_result_mutations_refuse_individually(self) -> None:
        changes: dict[str, tuple[object, str]] = {
            "unknown scenario": ("unknown-v3", "closed V3 scenario"),
            "post-result declaration digest": ("0" * 64, "prospective binding"),
            "second run": (2, "run_number"),
            "dirty base": (False, "base_clean_before_seed"),
            "changed staged index": ("e" * 40, "prospective binding"),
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
                    declaration["base_clean_before_seed"] = replacement
                    reseal(source)
                    observation["base_clean_before_seed"] = replacement
                    observation["declaration_sha256"] = declaration[
                        "declaration_sha256"
                    ]
                else:
                    observation["index_tree"] = replacement
                with self.assertRaisesRegex(shadow.ShadowRefused, expected):
                    shadow.validate_envelope(source)

    def test_closed_route_pair_and_unavailable_primary_refuse(self) -> None:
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

        unavailable_primary = envelope()
        unavailable_declaration = unavailable_primary["declaration"]
        unavailable_observation = unavailable_primary["observation"]
        assert isinstance(unavailable_declaration, dict)
        assert isinstance(unavailable_observation, dict)
        unavailable_declaration["primary_dimension"] = "tokens"
        reseal(unavailable_primary)
        unavailable_observation["declaration_sha256"] = unavailable_declaration[
            "declaration_sha256"
        ]
        with self.assertRaisesRegex(shadow.ShadowRefused, "cannot be unavailable"):
            shadow.validate_envelope(unavailable_primary)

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
        candidate["result"] = result(b"different\n")
        with self.assertRaisesRegex(shadow.ShadowRefused, "normalized stdout differs"):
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
        candidate["result"] = result(b"candidate ran a smaller fixed gate set\n")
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
        exit_candidate["result"] = result(exit_code=1)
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

        asymmetric = envelope()
        asymmetric_declaration = asymmetric["declaration"]
        asymmetric_observation = asymmetric["observation"]
        assert isinstance(asymmetric_declaration, dict)
        assert isinstance(asymmetric_observation, dict)
        tolerances = asymmetric_declaration["tolerances"]
        assert isinstance(tolerances, dict)
        tolerances["tokens"] = 0
        reseal(asymmetric)
        asymmetric_observation["declaration_sha256"] = declared_sha(asymmetric)
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "availability is inconsistent"
        ):
            shadow.validate_envelope(asymmetric)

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
