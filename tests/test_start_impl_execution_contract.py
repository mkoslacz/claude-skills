"""Focused executable contracts for the phased start-impl kernel."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from tools.skill_payload_budget import analyse


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = REPOSITORY_ROOT / "start-impl" / "tools" / "execution_contract.py"
RECEIPT_CLI = REPOSITORY_ROOT / "start-impl" / "tools" / "quality_gate_receipt.py"
MANIFEST_CLI = REPOSITORY_ROOT / "start-impl" / "tools" / "round_manifest.py"
FIXTURE = REPOSITORY_ROOT / "references" / "start-impl-worker-brief-fixture.json"
POLICY = REPOSITORY_ROOT / "references" / "skill-byte-budget-exceptions.json"
KERNEL = REPOSITORY_ROOT / "start-impl" / "SKILL.md"
PHASES = (
    REPOSITORY_ROOT / "references" / "start-impl-routing.md",
    REPOSITORY_ROOT / "references" / "start-impl-dispatch.md",
    REPOSITORY_ROOT / "references" / "start-impl-execution.md",
    REPOSITORY_ROOT / "references" / "start-impl-finalization.md",
)


def load_contract() -> Any:
    """Load the hyphenated skill-local module as the checker does."""

    spec = importlib.util.spec_from_file_location(
        "start_impl_contract_test", CONTRACT_PATH
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


CONTRACT = load_contract()


def digest(letter: str) -> str:
    """Return a valid, deterministic SHA-256 spelling for fixtures."""

    return f"sha256:{letter * 64}"


def ref_set(letter: str = "a") -> list[dict[str, str]]:
    """Build a one-component exact reference set."""

    head = digest(letter)
    return [
        {
            "repo_id": "repo_fixture",
            "component": "fixture",
            "head": head,
            "tree": f"tree:{head}",
            "content_digest": head,
        }
    ]


def quality_request() -> dict[str, object]:
    """Return one complete receipt identity with no implicit host state."""

    return {
        "snapshot_ref_set": ref_set("a"),
        "argv": ["python3", "-m", "unittest", "tests.test_fixture"],
        "toolchain": {"python": "3.13.0"},
        "environment": {"PYTHONPYCACHEPREFIX": "/private/tmp/cache"},
        "exit_state": "passed",
        "log_digest": digest("b"),
        "duration_ms": 1234,
        "changed_surface": ["tests/test_fixture.py"],
        "cross_cutting_reason": None,
    }


def manifest_request() -> dict[str, object]:
    """Return a deliberately serialised plan over two repository-ready streams."""

    return {
        "guide_digest": digest("c"),
        "base_ref_set": ref_set("d"),
        "workstreams": [
            {
                "id": "A",
                "cards": ["IMPL-1"],
                "ownership": ["alpha.py"],
                "depends_on": [],
            },
            {
                "id": "B",
                "cards": ["IMPL-2"],
                "ownership": ["beta.py"],
                "depends_on": [],
            },
            {
                "id": "C",
                "cards": ["IMPL-3"],
                "ownership": ["charlie.py"],
                "depends_on": ["A", "B"],
            },
        ],
        "planned_ready_layer": ["A"],
        "expected_launch_count": 1,
    }


class QualityReceiptContractTests(unittest.TestCase):
    """Every identity input is matched before a receipt is reused."""

    def test_reuse_refuses_tree_argv_environment_and_log_mismatches(self) -> None:
        expected = CONTRACT.compile_quality_receipt(quality_request())
        changes = {
            "snapshot_ref_set": ref_set("e"),
            "argv": ["python3", "-m", "unittest", "tests.other"],
            "environment": {"PYTHONPYCACHEPREFIX": "/private/tmp/other"},
            "log_digest": digest("f"),
        }
        for field, replacement in changes.items():
            with self.subTest(field=field):
                request = quality_request()
                request[field] = replacement
                decision = CONTRACT.compare_quality_receipts(
                    expected, CONTRACT.compile_quality_receipt(request)
                )
                self.assertEqual("refused", decision["reuse"])
                self.assertIn(field, decision["mismatches"])

    def test_every_identity_field_is_exact_match_material(self) -> None:
        expected = CONTRACT.compile_quality_receipt(quality_request())
        for field, replacement in {
            "exit_state": "failed",
            "duration_ms": 1235,
            "changed_surface": ["tests/other.py"],
            "cross_cutting_reason": "shared runtime boundary",
        }.items():
            with self.subTest(field=field):
                request = quality_request()
                request[field] = replacement
                decision = CONTRACT.compare_quality_receipts(
                    expected, CONTRACT.compile_quality_receipt(request)
                )
                self.assertEqual("refused", decision["reuse"])
                self.assertIn(field, decision["mismatches"])

    def test_receipt_cli_requires_an_output_outside_the_repository(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            root.mkdir()
            request_path = Path(temporary) / "request.json"
            request_path.write_text(json.dumps(quality_request()), encoding="utf-8")
            inside = root / "quality-receipt.json"
            refused = subprocess.run(
                [
                    "python3",
                    str(RECEIPT_CLI),
                    "--root",
                    str(root),
                    "--request",
                    str(request_path),
                    "--output",
                    str(inside),
                ],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(2, refused.returncode)
            self.assertIn("outside the repository", refused.stdout)

            output = Path(temporary) / "quality-receipt.json"
            recorded = subprocess.run(
                [
                    "python3",
                    str(RECEIPT_CLI),
                    "--root",
                    str(root),
                    "--request",
                    str(request_path),
                    "--output",
                    str(output),
                ],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(0, recorded.returncode, recorded.stdout + recorded.stderr)
            self.assertTrue(output.is_file())


class RoundManifestContractTests(unittest.TestCase):
    """The manifest derives readiness without pretending to dispatch workers."""

    def test_serialised_ready_layer_is_a_planning_deviation_not_host_facts(
        self,
    ) -> None:
        manifest = CONTRACT.compile_round_manifest(manifest_request())
        self.assertEqual(["A", "B"], manifest["ready_layer"])
        self.assertEqual(2, manifest["expected_launch_count"])
        deviation = manifest["plan_vs_derived"]
        self.assertEqual("deviation", deviation["status"])
        self.assertEqual(
            "planned_ready_layer_serialised", deviation["deviations"][0]["kind"]
        )
        rendered = json.dumps(manifest)
        for forbidden in ("dispatch", "queue", "wait", "started", "completed"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, rendered)

    def test_manifest_cli_never_changes_a_lineage_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            events = root / ".review-lineage" / "v4" / "events"
            events.mkdir(parents=True)
            event = events / "evt_before.json"
            event.write_text('{"event_id":"evt_before"}\n', encoding="utf-8")
            before = event.read_bytes()
            request_path = Path(temporary) / "round.json"
            output_path = Path(temporary) / "manifest.json"
            request_path.write_text(json.dumps(manifest_request()), encoding="utf-8")
            result = subprocess.run(
                [
                    "python3",
                    str(MANIFEST_CLI),
                    "--request",
                    str(request_path),
                    "--output",
                    str(output_path),
                ],
                cwd=root,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual(before, event.read_bytes())
            self.assertEqual([event], list(events.iterdir()))


class WorkerBriefContractTests(unittest.TestCase):
    """The compiler makes the relevant material small and refusal-capable."""

    def fixture_request(self) -> dict[str, object]:
        return json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_compiled_brief_has_only_minimal_dispatch_material(self) -> None:
        brief = CONTRACT.compile_worker_brief(self.fixture_request())
        self.assertEqual(
            {
                "schema",
                "attempt",
                "cards",
                "ownership",
                "exact_base",
                "quality_ladder",
                "ledger_prohibition",
                "relevant_evidence",
                "output_contract",
                "safeguards",
                "execution_branch",
            },
            set(brief),
        )
        rendered = json.dumps(brief)
        self.assertNotIn("source_report", rendered)
        self.assertNotIn("full_guide", rendered)
        self.assertGreater(CONTRACT.worker_brief_bytes(brief), 0)

    def test_compiler_rejects_whole_guide_and_missing_test_evidence(self) -> None:
        request = self.fixture_request()
        request["guide"] = "not permitted"
        with self.assertRaisesRegex(CONTRACT.ContractError, "unknown field"):
            CONTRACT.compile_worker_brief(request)

        request = self.fixture_request()
        request["quality_plan"]["targeted_card_tests"] = []
        with self.assertRaisesRegex(CONTRACT.ContractError, "at least 1"):
            CONTRACT.compile_worker_brief(request)

    def test_golden_execution_branches_preserve_each_refusal_boundary(self) -> None:
        scenarios = (
            ("parallel", {"round_shape": "parallel"}, True, "Parallel round"),
            ("dirty", {"base_state": "dirty"}, False, "Refuse launch"),
            ("deferred", {"cross_file_state": "deferred"}, True, "Defer unsafe"),
            ("failed", {"prior_work_state": "failed"}, True, "Prior failure"),
            ("reworked", {"prior_work_state": "reworked"}, True, "Reworked output"),
            (
                "integration",
                {"integration_state": "integrating"},
                True,
                "Integration is",
            ),
            (
                "verification",
                {"integration_state": "verification"},
                True,
                "Verification is",
            ),
            ("graphless", {"mode": "graphless"}, True, "Graphless execution"),
        )
        for name, update, permitted, expected_note in scenarios:
            with self.subTest(branch=name):
                request = self.fixture_request()
                request["execution"].update(update)
                if name == "graphless":
                    request.pop("attempt")
                brief = CONTRACT.compile_worker_brief(request)
                branch = brief["execution_branch"]
                self.assertEqual(permitted, branch["launch_permitted"])
                self.assertTrue(
                    any(expected_note in note for note in branch["notes"]),
                    branch["notes"],
                )
                self.assertIn(
                    "Do not write .review-lineage or claim verification.",
                    brief["safeguards"],
                )
                if name == "graphless":
                    self.assertIsNone(brief["attempt"])


class KernelAndBudgetContractTests(unittest.TestCase):
    """The small kernel is discoverable and the live checker measures its brief."""

    def test_kernel_fits_and_every_phase_reference_exists(self) -> None:
        self.assertLessEqual(KERNEL.stat().st_size, 35_000)
        content = KERNEL.read_text(encoding="utf-8")
        for phase in PHASES:
            with self.subTest(phase=phase.name):
                self.assertTrue(phase.is_file())
                self.assertIn(f"references/{phase.name}", content)
        policy = json.loads(POLICY.read_text(encoding="utf-8"))
        self.assertEqual([], policy["exceptions"])

    def test_dynamic_budget_checker_uses_the_real_compiled_fixture(self) -> None:
        report = analyse(REPOSITORY_ROOT)
        profile = next(
            item for item in report.profiles if item.path == "start-impl/SKILL.md"
        )
        fixture_brief = CONTRACT.compile_worker_brief(
            json.loads(FIXTURE.read_text(encoding="utf-8"))
        )
        self.assertTrue(report.passes, report.violations)
        self.assertLessEqual(profile.raw_bytes, report.hard_cap_bytes)
        self.assertEqual(
            CONTRACT.worker_brief_bytes(fixture_brief), profile.compiled_brief_bytes
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
