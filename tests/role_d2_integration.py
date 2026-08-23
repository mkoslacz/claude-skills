"""Mandatory, non-discover direct-capture integration for the role D2 fixture.

This target intentionally does not start with ``test_``.  It launches the
actual full and candidate dispatcher arms in one disposable fixture checkout,
so it is mandatory for a role-capture change but not part of the fast default
unittest discovery command:

    python3 -m unittest -v tests.role_d2_integration

It is producer-protocol regression coverage only.  It commits one disposable
fixture-only Markdown B0 marker before staging either arm; it creates no
durable lifecycle report, external handoff, admission record, selector change,
or default cutover.
"""

from __future__ import annotations

import base64
import copy
import hashlib
import json
import os
import pickle
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tests import test_optimization_shadow as fixtures
from tools import lifecycle_gate_dispatch as dispatch
from tools import optimization_shadow as shadow


def _fact_string(facts: dict[str, object], key: str) -> str:
    value = facts[key]
    assert isinstance(value, str)
    return value


def _fact_bytes(facts: dict[str, object], key: str) -> bytes:
    value = facts[key]
    assert isinstance(value, bytes)
    return value


def _fact_gate_ids(facts: dict[str, object]) -> list[str]:
    value = facts["gate_ids"]
    assert isinstance(value, tuple)
    assert all(isinstance(item, str) for item in value)
    return list(value)


def _role_envelope_from_direct_captures(
    root: Path,
    seed_raw: bytes,
    control_facts: dict[str, object],
    candidate_facts: dict[str, object],
) -> dict[str, object]:
    """Copy direct pipe facts into generic JSON, which remains false-only."""

    data = fixtures.envelope(shadow.ShadowScenario.EXECUTED_ROLE_GATE.value)
    marker = fixtures.role_fixture_committed_b0_marker(seed_raw)
    marker_declaration = marker["declaration"]
    assert isinstance(marker_declaration, dict)
    data["declaration"] = copy.deepcopy(marker_declaration)
    declaration = data["declaration"]
    observation = data["observation"]
    assert isinstance(declaration, dict)
    assert isinstance(observation, dict)
    seed_sha256 = hashlib.sha256(seed_raw).hexdigest()
    seed_manifest = json.loads(seed_raw)
    assert isinstance(seed_manifest, dict)
    seed_entries = seed_manifest["entries"]
    assert isinstance(seed_entries, list)
    observation["declaration_sha256"] = declaration["declaration_sha256"]
    observation["seed_sha256"] = seed_sha256
    observation["head"] = _fact_string(control_facts, "head")
    observation["head_tree"] = _fact_string(control_facts, "head_tree")
    observation["index_tree"] = _fact_string(control_facts, "index_tree")
    observation["started_monotonic_ns"] = control_facts["started_monotonic_ns"]
    observation["ended_monotonic_ns"] = candidate_facts["ended_monotonic_ns"]
    arms = observation["arms"]
    assert isinstance(arms, dict)
    for identity, facts in (
        ("control", control_facts),
        ("candidate", candidate_facts),
    ):
        arm = arms[identity]
        assert isinstance(arm, dict)
        raw = _fact_bytes(facts, "stdout")
        stderr = _fact_bytes(facts, "stderr")
        exit_code = facts["exit_code"]
        assert isinstance(exit_code, int)
        gate_ids = _fact_gate_ids(facts)
        arm["route"] = _fact_string(facts, "route")
        arm["argv_sha256"] = _fact_string(facts, "action_plan_sha256")
        arm["head"] = _fact_string(facts, "head")
        arm["head_tree"] = _fact_string(facts, "head_tree")
        arm["index_tree"] = _fact_string(facts, "index_tree")
        arm["seed_sha256"] = seed_sha256
        arm["gate_facts"] = fixtures.gate_facts(gate_ids)
        arm["result"] = fixtures.result(raw, exit_code=exit_code)
        arm_result = arm["result"]
        assert isinstance(arm_result, dict)
        arm_result["stderr"] = fixtures.output_fact(stderr)
        arm_result["result_sha256"] = shadow.result_sha256(arm_result)
        arm["primary_evidence"] = fixtures.primary_evidence(
            shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
            len(gate_ids),
            raw,
        )
        started = facts["started_monotonic_ns"]
        ended = facts["ended_monotonic_ns"]
        assert isinstance(started, int)
        assert isinstance(ended, int)
        arm["started_monotonic_ns"] = started
        arm["ended_monotonic_ns"] = ended
        arm["costs"] = fixtures.costs(ended - started)
        arm["semantic_projection"] = fixtures.semantic_projection_receipt(
            shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
            raw,
            route=_fact_string(facts, "route"),
            head=_fact_string(facts, "head"),
            head_tree=_fact_string(facts, "head_tree"),
            index_tree=_fact_string(facts, "index_tree"),
            seed_sha256=seed_sha256,
            exit_code=exit_code,
            adapter="role-gate-fixture-v3",
            seed_entries=seed_entries,
            repository_root=root,
            stderr=stderr,
        )
        arm["counters"] = fixtures.counters(
            processes=len(gate_ids),
            commands=len(gate_ids),
            actions=len(gate_ids),
        )
    return data


def _replace_role_arm_output(
    envelope: dict[str, object],
    *,
    identity: str,
    raw: bytes,
    stderr: bytes,
    exit_code: int,
    root: Path,
    seed_raw: bytes,
) -> None:
    """Keep a mutation generically valid so direct matching must reject it."""

    declaration = envelope["declaration"]
    observation = envelope["observation"]
    assert isinstance(declaration, dict)
    assert isinstance(observation, dict)
    arms = observation["arms"]
    assert isinstance(arms, dict)
    arm = arms[identity]
    assert isinstance(arm, dict)
    gate_facts = arm["gate_facts"]
    assert isinstance(gate_facts, dict)
    gate_ids = gate_facts["ids"]
    assert isinstance(gate_ids, list)
    arm["result"] = fixtures.result(raw, exit_code=exit_code)
    arm_result = arm["result"]
    assert isinstance(arm_result, dict)
    arm_result["stderr"] = fixtures.output_fact(stderr)
    arm_result["result_sha256"] = shadow.result_sha256(arm_result)
    arm["primary_evidence"] = fixtures.primary_evidence(
        shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
        len(gate_ids),
        raw,
    )
    seed_manifest = json.loads(seed_raw)
    assert isinstance(seed_manifest, dict)
    seed_entries = seed_manifest["entries"]
    assert isinstance(seed_entries, list)
    arm["semantic_projection"] = fixtures.semantic_projection_receipt(
        shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
        raw,
        route=arm["route"],
        head=arm["head"],
        head_tree=arm["head_tree"],
        index_tree=arm["index_tree"],
        seed_sha256=declaration["seed_sha256"],
        exit_code=exit_code,
        adapter="role-gate-fixture-v3",
        seed_entries=seed_entries,
        repository_root=root,
        stderr=stderr,
    )


class RoleD2DirectCaptureIntegrationTests(unittest.TestCase):
    def test_actual_cli_pair_is_issuer_bound_and_non_reconstructible(self) -> None:
        directory, root, seed_raw = fixtures.role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        report_head = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD^{commit}"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        proof = shadow.issue_role_d2_committed_b0_proof(
            root,
            report_head,
            report_path=fixtures.ROLE_D2_FIXTURE_B0_REPORT_PATH,
        )
        poisoned_python = tempfile.TemporaryDirectory()
        self.addCleanup(poisoned_python.cleanup)
        poison_root = Path(poisoned_python.name)
        poison_marker = poison_root / "ambient-python-path-ran"
        (poison_root / "sitecustomize.py").write_text(
            "from pathlib import Path\n"
            f"Path({str(poison_marker)!r}).write_text('ran', encoding='utf-8')\n"
            "raise SystemExit(73)\n",
            encoding="utf-8",
        )
        with patch.dict(
            os.environ,
            {
                "PYTHONHOME": str(poison_root / "home"),
                "PYTHONPATH": str(poison_root),
            },
            clear=False,
        ):
            control = dispatch.capture_role_d2_fixture(root, "full-staged-v2")
            candidate = dispatch.capture_role_d2_fixture(
                root, "candidate-role-aware-v3"
            )
        self.assertFalse(poison_marker.exists())
        control_facts = dispatch.role_d2_direct_capture_facts(control)
        candidate_facts = dispatch.role_d2_direct_capture_facts(candidate)
        self.assertEqual(len(_fact_gate_ids(control_facts)), 6)
        self.assertEqual(len(_fact_gate_ids(candidate_facts)), 5)

        source = _role_envelope_from_direct_captures(
            root, seed_raw, control_facts, candidate_facts
        )
        expected_declaration = fixtures.declared_sha(source)
        with self.assertRaises(TypeError):
            shadow.compare_role_d2_direct_captures(  # type: ignore[call-arg]
                source,
                control_capture=control,
                candidate_capture=candidate,
                repository_root=root,
            )
        with self.assertRaisesRegex(shadow.ShadowRefused, "protected-verifier-issued"):
            shadow.compare_role_d2_direct_captures(
                source,
                control_capture=control,
                candidate_capture=candidate,
                committed_b0_proof={"declaration_sha256": expected_declaration},
                repository_root=root,
            )
        generic = shadow.compare_envelope(
            source,
            expected_declaration_sha256=expected_declaration,
            repository_root=root,
        )
        self.assertEqual(generic["decision"], "preliminary")
        self.assertTrue(generic["mechanical_match"])
        semantic = generic["semantic_projection"]
        assert isinstance(semantic, dict)
        self.assertFalse(semantic["admission_ready"])

        forged_json = json.loads(
            json.dumps(
                {
                    "control": {
                        key: (
                            base64.b64encode(value).decode("ascii")
                            if isinstance(value, bytes)
                            else value
                        )
                        for key, value in control_facts.items()
                    }
                }
            )
        )
        with self.assertRaisesRegex(shadow.ShadowRefused, "direct role capture"):
            shadow.compare_role_d2_direct_captures(
                source,
                control_capture=forged_json,
                candidate_capture=candidate,
                committed_b0_proof=proof,
                repository_root=root,
            )
        with self.assertRaisesRegex(TypeError, "cannot be serialized"):
            pickle.dumps(control)
        with self.assertRaisesRegex(TypeError, "cannot be serialized"):
            pickle.dumps(proof)
        reconstructed_proof = object.__new__(shadow.CommittedB0DeclarationProof)
        with self.assertRaisesRegex(shadow.ShadowRefused, "protected-verifier-issued"):
            shadow._committed_b0_proof_state(reconstructed_proof)

        # A new proof produced after both actual launches cannot reseal their
        # committed declaration retroactively; the direct pair remains usable
        # because this is a pre-decision refusal.
        late_proof = shadow.issue_role_d2_committed_b0_proof(
            root,
            report_head,
            report_path=fixtures.ROLE_D2_FIXTURE_B0_REPORT_PATH,
        )
        with self.assertRaisesRegex(shadow.ShadowRefused, "not issued before capture"):
            shadow.compare_role_d2_direct_captures(
                source,
                control_capture=control,
                candidate_capture=candidate,
                committed_b0_proof=late_proof,
                repository_root=root,
            )

        # The issuer reopens the report through both index and worktree at
        # claim time, so even its original marker cannot be modified in place
        # between capture and admission.
        report_path = root / fixtures.ROLE_D2_FIXTURE_B0_REPORT_PATH
        report_raw = report_path.read_bytes()
        report_path.write_bytes(report_raw + b"\n")
        try:
            with self.assertRaisesRegex(
                shadow.ShadowRefused, "differs from its literal"
            ):
                shadow.compare_role_d2_direct_captures(
                    source,
                    control_capture=control,
                    candidate_capture=candidate,
                    committed_b0_proof=proof,
                    repository_root=root,
                )
        finally:
            report_path.write_bytes(report_raw)

        raw_mutation = copy.deepcopy(source)
        control_raw = _fact_bytes(control_facts, "stdout")
        observer_offset = control_raw.index(b"optimization-observer-v3 ")
        altered_raw = b'{"forged":"ordinary"}\n' + control_raw[observer_offset:]
        _replace_role_arm_output(
            raw_mutation,
            identity="control",
            raw=altered_raw,
            stderr=_fact_bytes(control_facts, "stderr"),
            exit_code=1,
            root=root,
            seed_raw=seed_raw,
        )
        self.assertEqual(
            shadow.validate_envelope(raw_mutation, repository_root=root)["scenario"],
            shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "does not match its direct capture"
        ):
            shadow.compare_role_d2_direct_captures(
                raw_mutation,
                control_capture=control,
                candidate_capture=candidate,
                committed_b0_proof=proof,
                repository_root=root,
            )

        timing_mutation = self._mutate_timing_and_cost(source)
        self.assertEqual(
            shadow.validate_envelope(timing_mutation, repository_root=root)["scenario"],
            shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
        )
        with self.assertRaisesRegex(shadow.ShadowRefused, "timing does not match"):
            shadow.compare_role_d2_direct_captures(
                timing_mutation,
                control_capture=control,
                candidate_capture=candidate,
                committed_b0_proof=proof,
                repository_root=root,
            )

        overhead_mutation = self._mutate_candidate_overhead(source)
        self.assertEqual(
            shadow.validate_envelope(overhead_mutation, repository_root=root)[
                "scenario"
            ],
            shadow.ShadowScenario.EXECUTED_ROLE_GATE.value,
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "candidate-attributed overhead does not match"
        ):
            shadow.compare_role_d2_direct_captures(
                overhead_mutation,
                control_capture=control,
                candidate_capture=candidate,
                committed_b0_proof=proof,
                repository_root=root,
            )

        stderr_mutation = copy.deepcopy(source)
        _replace_role_arm_output(
            stderr_mutation,
            identity="candidate",
            raw=_fact_bytes(candidate_facts, "stdout"),
            stderr=_fact_bytes(candidate_facts, "stderr")
            + b"extra unchanged failure context\n",
            exit_code=1,
            root=root,
            seed_raw=seed_raw,
        )
        with self.assertRaisesRegex(
            shadow.ShadowRefused, "does not match its direct capture"
        ):
            shadow.compare_role_d2_direct_captures(
                stderr_mutation,
                control_capture=control,
                candidate_capture=candidate,
                committed_b0_proof=proof,
                repository_root=root,
            )

        with self.assertRaisesRegex(
            shadow.ShadowRefused, "committed B0 proof action plans differ from capture"
        ):
            shadow.compare_role_d2_direct_captures(
                source,
                control_capture=candidate,
                candidate_capture=control,
                committed_b0_proof=proof,
                repository_root=root,
            )

        for name, mutated, pattern in (
            (
                "index",
                self._mutate_index(source),
                "checkout does not match",
            ),
            (
                "action",
                self._mutate_action(source),
                "committed B0 declaration",
            ),
            (
                "counter",
                self._mutate_counter(source),
                "must equal the observed",
            ),
        ):
            with (
                self.subTest(mutation=name),
                self.assertRaisesRegex(shadow.ShadowRefused, pattern),
            ):
                shadow.compare_role_d2_direct_captures(
                    mutated,
                    control_capture=control,
                    candidate_capture=candidate,
                    committed_b0_proof=proof,
                    repository_root=root,
                )

        protected = shadow.compare_role_d2_direct_captures(
            source,
            control_capture=control,
            candidate_capture=candidate,
            committed_b0_proof=proof,
            repository_root=root,
        )
        self.assertEqual(protected["decision"], "mechanically-eligible")
        self.assertTrue(protected["same_process_capture"])
        protected_generic = protected["generic_comparison"]
        assert isinstance(protected_generic, dict)
        self.assertEqual(protected_generic["decision"], "preliminary")
        self.assertTrue(protected_generic["mechanical_match"])
        dimensions = protected_generic["dimensions"]
        assert isinstance(dimensions, dict)
        wall_clock = dimensions["wall_clock_ns"]
        assert isinstance(wall_clock, dict)
        self.assertTrue(wall_clock["passed"])
        with self.assertRaisesRegex(shadow.ShadowRefused, "already been consumed"):
            shadow.compare_role_d2_direct_captures(
                source,
                control_capture=control,
                candidate_capture=candidate,
                committed_b0_proof=proof,
                repository_root=root,
            )

    @staticmethod
    def _mutate_index(source: dict[str, object]) -> dict[str, object]:
        mutated = copy.deepcopy(source)
        observation = mutated["observation"]
        assert isinstance(observation, dict)
        observation["index_tree"] = "f" * 40
        arms = observation["arms"]
        assert isinstance(arms, dict)
        for arm in arms.values():
            assert isinstance(arm, dict)
            arm["index_tree"] = "f" * 40
        return mutated

    @staticmethod
    def _mutate_action(source: dict[str, object]) -> dict[str, object]:
        mutated = copy.deepcopy(source)
        declaration = mutated["declaration"]
        observation = mutated["observation"]
        assert isinstance(declaration, dict)
        assert isinstance(observation, dict)
        argv = declaration["argv_sha256"]
        assert isinstance(argv, dict)
        argv["candidate"] = "0" * 64
        fixtures.reseal(mutated)
        observation["declaration_sha256"] = declaration["declaration_sha256"]
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        candidate["argv_sha256"] = "0" * 64
        return mutated

    @staticmethod
    def _mutate_counter(source: dict[str, object]) -> dict[str, object]:
        mutated = copy.deepcopy(source)
        observation = mutated["observation"]
        assert isinstance(observation, dict)
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        candidate["counters"] = fixtures.counters()
        return mutated

    @staticmethod
    def _mutate_timing_and_cost(source: dict[str, object]) -> dict[str, object]:
        mutated = copy.deepcopy(source)
        observation = mutated["observation"]
        assert isinstance(observation, dict)
        arms = observation["arms"]
        assert isinstance(arms, dict)
        candidate = arms["candidate"]
        assert isinstance(candidate, dict)
        started = candidate["started_monotonic_ns"]
        ended = candidate["ended_monotonic_ns"]
        assert isinstance(started, int)
        assert isinstance(ended, int)
        candidate["started_monotonic_ns"] = started + 1
        candidate["ended_monotonic_ns"] = ended + 1
        costs = candidate["costs"]
        assert isinstance(costs, dict)
        costs["wall_clock_ns"] = ended - started
        observation["ended_monotonic_ns"] = ended + 1
        return mutated

    @staticmethod
    def _mutate_candidate_overhead(source: dict[str, object]) -> dict[str, object]:
        mutated = copy.deepcopy(source)
        observation = mutated["observation"]
        assert isinstance(observation, dict)
        overhead = observation["overhead"]
        assert isinstance(overhead, dict)
        candidate_attributed = overhead["candidate_attributed"]
        assert isinstance(candidate_attributed, dict)
        costs = candidate_attributed["costs"]
        assert isinstance(costs, dict)
        costs["wall_clock_ns"] = 1
        return mutated
