"""Focused executable contracts for the phased start-impl kernel."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from typing import Any
from unittest.mock import patch

from lineage import (
    GraphError,
    append_guide_bound_attempt,
    append_integration_event,
    append_lifecycle_event,
    register_finalized_artifact,
)
from lineage.linter import lint
from lineage.schema import attempt_progress_evidence_digest
from lineage.snapshot import file_digest
from tests.lineage_test_support import LedgerHarness
from tools.skill_payload_budget import START_IMPL_KERNEL_CAP_BYTES, analyse


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = REPOSITORY_ROOT / "start-impl" / "tools" / "execution_contract.py"
RECEIPT_CLI = REPOSITORY_ROOT / "start-impl" / "tools" / "quality_gate_receipt.py"
MANIFEST_CLI = REPOSITORY_ROOT / "start-impl" / "tools" / "round_manifest.py"
WORKER_BRIEF_CLI = REPOSITORY_ROOT / "start-impl" / "tools" / "worker_brief.py"
ATTEMPT_DISPATCH_PATH = REPOSITORY_ROOT / "start-impl" / "tools" / "attempt_dispatch.py"
FIXTURE = REPOSITORY_ROOT / "references" / "start-impl-worker-brief-fixture.json"
POLICY = REPOSITORY_ROOT / "references" / "skill-byte-budget-exceptions.json"
KERNEL = REPOSITORY_ROOT / "start-impl" / "SKILL.md"
DISPATCH = REPOSITORY_ROOT / "references" / "start-impl-dispatch.md"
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


def load_attempt_dispatch() -> Any:
    """Load the adapter with its sibling executable contract on sys.path."""

    tool_directory = str(ATTEMPT_DISPATCH_PATH.parent)
    sys.path.insert(0, tool_directory)
    try:
        spec = importlib.util.spec_from_file_location(
            "start_impl_attempt_dispatch_test", ATTEMPT_DISPATCH_PATH
        )
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(tool_directory)


CONTRACT = load_contract()
ATTEMPT_DISPATCH = load_attempt_dispatch()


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


def ref_set_many(count: int) -> list[dict[str, str]]:
    """Build a valid ref set whose cardinality is the variable under test."""

    head = digest("a")
    return [
        {
            "repo_id": "repo_fixture",
            "component": f"fixture_{index}",
            "head": head,
            "tree": f"tree:{head}",
            "content_digest": head,
        }
        for index in range(count)
    ]


def git_ref_set(*, git_tree: bool = False) -> list[dict[str, str]]:
    """Build one legal V4 ref set whose Git head is distinct from its content."""

    return [
        {
            "repo_id": "repo_fixture",
            "component": "git_component",
            "head": f"git:{'a' * 40}",
            "tree": (f"git-tree:{'b' * 40}" if git_tree else f"tree:sha256:{'b' * 64}"),
            "content_digest": digest("c"),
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

    def test_v4_git_ref_sets_are_accepted_without_false_head_coupling(self) -> None:
        """V4 permits a Git head with independent immutable tree/content facts."""

        quality = quality_request()
        quality["snapshot_ref_set"] = git_ref_set()
        receipt = CONTRACT.compile_quality_receipt(quality)
        identity = receipt["identity"]
        assert isinstance(identity, dict)
        self.assertEqual(git_ref_set(), identity["snapshot_ref_set"])

        manifest = manifest_request()
        manifest["base_ref_set"] = git_ref_set(git_tree=True)
        compiled_manifest = CONTRACT.compile_round_manifest(manifest)
        self.assertEqual(git_ref_set(git_tree=True), compiled_manifest["base_ref_set"])

        worker = json.loads(FIXTURE.read_text(encoding="utf-8"))
        worker["exact_base"]["ref_set"] = git_ref_set()
        compiled_worker = CONTRACT.compile_worker_brief(worker)
        worker_base = compiled_worker["exact_base"]
        assert isinstance(worker_base, dict)
        self.assertEqual(git_ref_set(), worker_base["ref_set"])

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

    def test_receipt_cli_refuses_an_external_hard_link_to_repository_content(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            root.mkdir()
            protected = root / "protected.json"
            protected.write_text('{"unchanged": true}\n', encoding="utf-8")
            output = Path(temporary) / "receipt.json"
            os.link(protected, output)
            request_path = Path(temporary) / "request.json"
            request_path.write_text(json.dumps(quality_request()), encoding="utf-8")

            refused = subprocess.run(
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

            self.assertEqual(2, refused.returncode)
            self.assertIn("will not be overwritten", refused.stdout)
            self.assertEqual(
                '{"unchanged": true}\n', protected.read_text(encoding="utf-8")
            )

    def test_quality_receipt_refuses_every_bounded_input(self) -> None:
        """Receipt identity remains concise before sorting, hashing, or reuse."""

        cases: tuple[tuple[str, object, str], ...] = (
            ("ref set", ("snapshot_ref_set", ref_set_many(33)), "exceeds 32"),
            ("argv items", ("argv", [str(index) for index in range(33)]), "exceeds 32"),
            ("argv token", ("argv", ["x" * 1_001]), "exceeds 1000"),
            (
                "argv aggregate",
                ("argv", [f"{index:02d}{'x' * 998}" for index in range(9)]),
                "exceeds 8000",
            ),
            (
                "toolchain items",
                ("toolchain", {f"tool{index}": "x" for index in range(33)}),
                "exceeds 32",
            ),
            (
                "environment value",
                ("environment", {"PATH": "x" * 1_001}),
                "exceeds 1000",
            ),
            (
                "environment aggregate",
                (
                    "environment",
                    {f"key{index}": "x" * 950 for index in range(9)},
                ),
                "exceeds 8000",
            ),
            (
                "changed surface items",
                (
                    "changed_surface",
                    [f"src/file_{index}.py" for index in range(129)],
                ),
                "exceeds 128",
            ),
            (
                "changed surface path",
                ("changed_surface", ["x" * 513]),
                "exceeds 512",
            ),
            (
                "changed surface aggregate",
                (
                    "changed_surface",
                    [f"{index:03d}-{'x' * 124}.py" for index in range(128)],
                ),
                "exceeds 16000",
            ),
            (
                "cross-cutting reason",
                ("cross_cutting_reason", "x" * 2_001),
                "exceeds 2000",
            ),
            (
                "duration",
                ("duration_ms", CONTRACT.MAX_DURATION_MS + 1),
                "no greater",
            ),
        )
        for name, change, expected in cases:
            with self.subTest(bound=name):
                field, value = change
                request = quality_request()
                request[field] = value
                with self.assertRaisesRegex(CONTRACT.ContractError, expected):
                    CONTRACT.compile_quality_receipt(request)

        normalized_collision = quality_request()
        normalized_collision["environment"] = {"é": "one", "e\u0301": "two"}
        with self.assertRaisesRegex(CONTRACT.ContractError, "repeats normalized key"):
            CONTRACT.compile_quality_receipt(normalized_collision)

    def test_cli_refuses_an_oversized_json_input_before_any_output(self) -> None:
        """Every compiler shares the file-size limit and leaves no output behind."""

        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            root = temporary_path / "repo"
            root.mkdir()
            request = temporary_path / "oversized.json"
            request.write_bytes(b"x" * (CONTRACT.MAX_JSON_INPUT_BYTES + 1))
            invocations = (
                ("receipt", RECEIPT_CLI),
                ("manifest", MANIFEST_CLI),
                ("brief", WORKER_BRIEF_CLI),
            )
            for name, cli in invocations:
                with self.subTest(cli=name):
                    output = temporary_path / f"{name}.json"
                    result = subprocess.run(
                        [
                            "python3",
                            str(cli),
                            "--root",
                            str(root),
                            "--request",
                            str(request),
                            "--output",
                            str(output),
                        ],
                        text=True,
                        capture_output=True,
                        check=False,
                    )
                    self.assertEqual(2, result.returncode)
                    self.assertIn("JSON input exceeds", result.stdout)
                    self.assertFalse(output.exists())


class CompilerOutputSafetyTests(unittest.TestCase):
    """Every explicit compiler output must be a fresh external filesystem entry."""

    def test_prepared_output_refuses_a_parent_swapped_to_repository_symlink(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            root = temporary_path / "repo"
            root.mkdir()
            outside = temporary_path / "outside"
            outside.mkdir()
            target = CONTRACT.prepare_external_output(root, outside / "receipt.json")

            moved = temporary_path / "outside-before-swap"
            outside.rename(moved)
            os.symlink(root, outside, target_is_directory=True)

            with self.assertRaisesRegex(CONTRACT.ContractError, "output parent"):
                CONTRACT.write_prepared_json(target, {"safe": True})
            self.assertFalse((root / "receipt.json").exists())
            self.assertFalse((moved / "receipt.json").exists())

    def test_each_output_cli_refuses_an_external_hard_link_to_repository_content(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            root = temporary_path / "repo"
            root.mkdir()
            protected = root / "protected.json"
            protected.write_text('{"unchanged": true}\n', encoding="utf-8")
            request_paths = {
                "receipt": temporary_path / "receipt-request.json",
                "manifest": temporary_path / "manifest-request.json",
                "brief": temporary_path / "brief-request.json",
            }
            request_paths["receipt"].write_text(
                json.dumps(quality_request()), encoding="utf-8"
            )
            request_paths["manifest"].write_text(
                json.dumps(manifest_request()), encoding="utf-8"
            )
            request_paths["brief"].write_text(
                FIXTURE.read_text(encoding="utf-8"), encoding="utf-8"
            )
            invocations = (
                (
                    "receipt",
                    RECEIPT_CLI,
                    ["--request", str(request_paths["receipt"])],
                ),
                (
                    "manifest",
                    MANIFEST_CLI,
                    ["--request", str(request_paths["manifest"])],
                ),
                (
                    "brief",
                    WORKER_BRIEF_CLI,
                    ["--request", str(request_paths["brief"])],
                ),
            )

            for label, cli, request_args in invocations:
                with self.subTest(compiler=label):
                    output = temporary_path / f"{label}.json"
                    os.link(protected, output)
                    refused = subprocess.run(
                        [
                            "python3",
                            str(cli),
                            "--root",
                            str(root),
                            *request_args,
                            "--output",
                            str(output),
                        ],
                        text=True,
                        capture_output=True,
                        check=False,
                    )
                    self.assertEqual(2, refused.returncode)
                    self.assertIn("will not be overwritten", refused.stdout)
                    self.assertEqual(
                        '{"unchanged": true}\n',
                        protected.read_text(encoding="utf-8"),
                    )


class RoundManifestContractTests(unittest.TestCase):
    """The manifest derives readiness without pretending to dispatch workers."""

    @staticmethod
    def stream(
        identifier: str,
        *,
        cards: list[str] | None = None,
        ownership: list[str] | None = None,
        depends_on: list[str] | None = None,
    ) -> dict[str, object]:
        """Build one small, otherwise-valid manifest workstream."""

        return {
            "id": identifier,
            "cards": cards or ["IMPL-1"],
            "ownership": ownership or [f"src/{identifier}.py"],
            "depends_on": depends_on or [],
        }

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
        authority = manifest["authority_boundary"]
        assert isinstance(authority, dict)
        self.assertIn("caller_asserted", authority["completed_workstreams"])
        self.assertIn("compiler-derived", authority["ready_layer"])
        rendered = json.dumps(manifest)
        self.assertIn('"compiler_derived"', rendered)
        self.assertNotIn('"repository_derived"', rendered)
        for forbidden in (
            '"host_dispatch"',
            '"queue"',
            '"wait"',
            '"started"',
            '"completed"',
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, rendered)

    def test_caller_asserted_completed_workstreams_unlock_the_next_ready_layer(
        self,
    ) -> None:
        request = manifest_request()
        request["completed_workstreams"] = ["A", "B"]
        request["planned_ready_layer"] = ["C"]
        request["expected_launch_count"] = 1

        manifest = CONTRACT.compile_round_manifest(request)

        self.assertEqual(["A", "B"], manifest["completed_workstreams"])
        self.assertEqual(["C"], manifest["ready_layer"])
        self.assertEqual(["C"], manifest["remaining_workstreams"])
        self.assertEqual("match", manifest["plan_vs_derived"]["status"])
        self.assertIn(
            "does not read lineage",
            manifest["authority_boundary"]["completed_workstreams"],
        )

    def test_manifest_refuses_invalid_completion_and_nested_ownership(self) -> None:
        request = manifest_request()
        request["completed_workstreams"] = ["C"]
        with self.assertRaisesRegex(CONTRACT.ContractError, "dependency-closed"):
            CONTRACT.compile_round_manifest(request)

        request = manifest_request()
        request["workstreams"][0]["ownership"] = ["pkg"]
        request["workstreams"][1]["ownership"] = ["pkg/file.py"]
        with self.assertRaisesRegex(CONTRACT.ContractError, "ownership collision"):
            CONTRACT.compile_round_manifest(request)

    def test_manifest_refuses_every_bounded_graph_input_before_derivation(
        self,
    ) -> None:
        """DAG and ownership checks remain bounded before pairwise work begins."""

        def with_streams(streams: list[dict[str, object]]) -> dict[str, object]:
            return {
                "guide_digest": digest("c"),
                "base_ref_set": ref_set("d"),
                "workstreams": streams,
                "planned_ready_layer": [streams[0]["id"]],
                "expected_launch_count": 1,
            }

        too_many_streams = [
            self.stream(f"W{index}", cards=[f"IMPL-{index + 1}"]) for index in range(33)
        ]
        with self.assertRaisesRegex(CONTRACT.ContractError, "workstreams exceeds 32"):
            CONTRACT.compile_round_manifest(with_streams(too_many_streams))

        too_many_cards = with_streams(
            [self.stream("W0", cards=[f"IMPL-{index + 1}" for index in range(17)])]
        )
        with self.assertRaisesRegex(CONTRACT.ContractError, "cards exceeds 16"):
            CONTRACT.compile_round_manifest(too_many_cards)

        global_cards: list[dict[str, object]] = []
        next_card = 1
        for index in range(9):
            card_count = 16 if index < 8 else 1
            global_cards.append(
                self.stream(
                    f"W{index}",
                    cards=[
                        f"IMPL-{number}"
                        for number in range(next_card, next_card + card_count)
                    ],
                )
            )
            next_card += card_count
        with self.assertRaisesRegex(CONTRACT.ContractError, "cards exceed 128"):
            CONTRACT.compile_round_manifest(with_streams(global_cards))

        too_many_ownership = with_streams(
            [
                self.stream(
                    "W0",
                    ownership=[f"src/file_{index}.py" for index in range(128)],
                ),
                self.stream("W1", cards=["IMPL-2"]),
            ]
        )
        with self.assertRaisesRegex(CONTRACT.ContractError, "ownership exceeds 128"):
            CONTRACT.compile_round_manifest(too_many_ownership)

        ownership_path = with_streams([self.stream("W0", ownership=["x" * 513])])
        with self.assertRaisesRegex(CONTRACT.ContractError, "ownership.*exceeds 512"):
            CONTRACT.compile_round_manifest(ownership_path)

        ownership_aggregate = with_streams(
            [
                self.stream(
                    "W0",
                    ownership=[
                        f"src/{index:03d}-{'x' * 121}.py" for index in range(128)
                    ],
                )
            ]
        )
        with self.assertRaisesRegex(CONTRACT.ContractError, "ownership exceeds 16000"):
            CONTRACT.compile_round_manifest(ownership_aggregate)

        dependencies = with_streams(
            [self.stream("W0", depends_on=[f"W{index}" for index in range(1, 33)])]
        )
        with self.assertRaisesRegex(CONTRACT.ContractError, "depends_on exceeds 31"):
            CONTRACT.compile_round_manifest(dependencies)

        for field in ("planned_ready_layer", "completed_workstreams"):
            with self.subTest(bound=field):
                request = with_streams([self.stream("W0")])
                request[field] = [f"W{index}" for index in range(33)]
                with self.assertRaisesRegex(
                    CONTRACT.ContractError, f"{field} exceeds 32"
                ):
                    CONTRACT.compile_round_manifest(request)

        invalid_identifier = with_streams([self.stream("lowercase")])
        with self.assertRaisesRegex(CONTRACT.ContractError, "uppercase letter"):
            CONTRACT.compile_round_manifest(invalid_identifier)

        impossible_launch_count = with_streams([self.stream("W0")])
        impossible_launch_count["expected_launch_count"] = 2
        with self.assertRaisesRegex(CONTRACT.ContractError, "no greater"):
            CONTRACT.compile_round_manifest(impossible_launch_count)

    def test_ref_set_bound_is_shared_by_receipt_manifest_and_worker_base(self) -> None:
        """One canonical ref-set limit applies to every compiler identity path."""

        receipt = quality_request()
        receipt["snapshot_ref_set"] = ref_set_many(33)
        with self.assertRaisesRegex(CONTRACT.ContractError, "exceeds 32"):
            CONTRACT.compile_quality_receipt(receipt)

        manifest = manifest_request()
        manifest["base_ref_set"] = ref_set_many(33)
        with self.assertRaisesRegex(CONTRACT.ContractError, "exceeds 32"):
            CONTRACT.compile_round_manifest(manifest)

        worker = json.loads(FIXTURE.read_text(encoding="utf-8"))
        worker["exact_base"]["ref_set"] = ref_set_many(33)
        with self.assertRaisesRegex(CONTRACT.ContractError, "exceeds 32"):
            CONTRACT.compile_worker_brief(worker)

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

            refused = subprocess.run(
                [
                    "python3",
                    str(MANIFEST_CLI),
                    "--root",
                    str(root),
                    "--request",
                    str(request_path),
                    "--output",
                    str(events / "evt_after.json"),
                ],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(2, refused.returncode)
            self.assertIn("outside the repository", refused.stdout)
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
                "guide",
                "attempt",
                "cards",
                "ownership",
                "exact_base",
                "quality_ladder",
                "ledger_prohibition",
                "relevant_evidence",
                "output_contract",
                "handoff_contract",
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
        request["untrusted_guide"] = "not permitted"
        with self.assertRaisesRegex(CONTRACT.ContractError, "unknown field"):
            CONTRACT.compile_worker_brief(request)

        request = self.fixture_request()
        request["quality_plan"]["targeted_card_tests"] = []
        with self.assertRaisesRegex(CONTRACT.ContractError, "at least 1"):
            CONTRACT.compile_worker_brief(request)

    def test_compiler_refuses_missing_or_forged_attempt_header_statements(self) -> None:
        request = self.fixture_request()
        attempt = request["attempt"]
        assert isinstance(attempt, dict)
        attempt.pop("approach")
        with self.assertRaisesRegex(CONTRACT.ContractError, "missing required field"):
            CONTRACT.compile_worker_brief(request)

        request = self.fixture_request()
        attempt = request["attempt"]
        assert isinstance(attempt, dict)
        attempt["hypothesis"] = "A different hypothesis."
        with self.assertRaisesRegex(
            CONTRACT.ContractError, "hypothesis_digest must match"
        ):
            CONTRACT.compile_worker_brief(request)

        request = self.fixture_request()
        attempt = request["attempt"]
        assert isinstance(attempt, dict)
        attempt["hypothesis_id"] = "hyp_aaaaaaaaaaaaaaaa"
        with self.assertRaisesRegex(
            CONTRACT.ContractError, "hypothesis_id must derive"
        ):
            CONTRACT.compile_worker_brief(request)

        request = self.fixture_request()
        attempt = request["attempt"]
        assert isinstance(attempt, dict)
        attempt["approach"] = "A different capability approach."
        with self.assertRaisesRegex(
            CONTRACT.ContractError, "approach_digest must match"
        ):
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
                if name in {"failed", "reworked"}:
                    request["relevant_evidence"].append(
                        {
                            "kind": "prior_attempt",
                            "value": "prior attempt required a different route",
                        }
                    )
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

    def test_brief_owns_base_verification_commit_and_report_protocol(self) -> None:
        brief = CONTRACT.compile_worker_brief(self.fixture_request())
        exact_base = brief["exact_base"]
        output = brief["output_contract"]
        assert isinstance(exact_base, dict)
        assert isinstance(output, dict)
        verification = exact_base["verification"]
        assert isinstance(verification, dict)
        self.assertEqual(
            [
                "git rev-parse HEAD",
                'test -z "$(git status --porcelain)" || { echo BASE_DIRTY; exit 1; }',
                "git merge-base --is-ancestor a798670 HEAD && echo BASE_OK || { echo BASE_STALE; exit 1; }",
            ],
            verification["before_writing_commands"],
        )
        self.assertIn("BASE_DIRTY", verification["clean_worktree_rule"])
        self.assertIn("orchestrator_asserted", exact_base["provenance"])
        self.assertEqual(
            ["git merge --ff-only a798670", "git checkout a798670"],
            verification["if_stale_without_own_commits"],
        )
        self.assertIn("git reset --hard", verification["prohibition"])
        self.assertEqual("A", output["workstream"]["id"])
        self.assertEqual(
            "impl-save/A-<commit hash>", output["commit"]["protection_tag_template"]
        )
        self.assertEqual(
            'git tag "impl-save/A-$(git rev-parse HEAD)" HEAD',
            output["commit"]["tag_command"],
        )
        self.assertIn("Never use git tag -f", output["commit"]["existing_tag_rule"])
        self.assertIn(
            "Started from base: {the commit the agent verified BASE_OK against}",
            output["report"]["required_fields"],
        )
        self.assertIn(
            "Protection tag: {derived tag name, or an equal existing tag}",
            output["report"]["required_fields"],
        )
        self.assertIn(
            "Ownership collision: {file I do not own + the minimal edit I applied + what it broke, or none}",
            output["report"]["required_fields"],
        )
        self.assertIn(
            "Never overwrite or delete an impl-save tag; stop and report a tag collision.",
            brief["safeguards"],
        )

    def test_base_verification_commands_fail_closed_for_dirty_and_stale_worktrees(
        self,
    ) -> None:
        """The generated shell checks must not turn a refusal into a green echo."""

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)

            def git(*arguments: str) -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    ["git", *arguments],
                    cwd=root,
                    text=True,
                    capture_output=True,
                    check=True,
                )

            git("init", "-q", "-b", "main")
            git("config", "user.email", "contract@example.test")
            git("config", "user.name", "Contract Test")
            (root / "base.txt").write_text("base\n", encoding="utf-8")
            git("add", "base.txt")
            git("commit", "-qm", "base")
            git("checkout", "-qb", "expected")
            (root / "expected.txt").write_text("expected\n", encoding="utf-8")
            git("add", "expected.txt")
            git("commit", "-qm", "expected")
            expected_commit = git("rev-parse", "HEAD").stdout.strip()
            git("checkout", "-q", "main")
            (root / "actual.txt").write_text("actual\n", encoding="utf-8")
            git("add", "actual.txt")
            git("commit", "-qm", "actual")

            request = self.fixture_request()
            exact_base = request["exact_base"]
            assert isinstance(exact_base, dict)
            exact_base["git_commit"] = expected_commit
            compiled = CONTRACT.compile_worker_brief(request)
            compiled_base = compiled["exact_base"]
            assert isinstance(compiled_base, dict)
            verification = compiled_base["verification"]
            assert isinstance(verification, dict)
            commands = verification["before_writing_commands"]
            assert isinstance(commands, list)

            clean_status = subprocess.run(
                ["sh", "-c", commands[1]],
                cwd=root,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(0, clean_status.returncode, clean_status.stdout)

            stale_base = subprocess.run(
                ["sh", "-c", commands[2]],
                cwd=root,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(0, stale_base.returncode)
            self.assertIn("BASE_STALE", stale_base.stdout)

            (root / "dirty.txt").write_text("dirty\n", encoding="utf-8")
            dirty_base = subprocess.run(
                ["sh", "-c", commands[1]],
                cwd=root,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(0, dirty_base.returncode)
            self.assertIn("BASE_DIRTY", dirty_base.stdout)

    def test_graphless_attempt_and_prior_history_are_structurally_refused(self) -> None:
        graphless = self.fixture_request()
        graphless["execution"]["mode"] = "graphless"
        graphless["attempt"] = None
        with self.assertRaisesRegex(
            CONTRACT.ContractError, "must not carry an attempt"
        ):
            CONTRACT.compile_worker_brief(graphless)

        stale_history = self.fixture_request()
        stale_history["execution"]["prior_work_state"] = "failed"
        with self.assertRaisesRegex(CONTRACT.ContractError, "prior_attempt evidence"):
            CONTRACT.compile_worker_brief(stale_history)

    def test_worker_brief_refuses_bounded_headers_cards_and_schema_version(
        self,
    ) -> None:
        """Brief-only fields are bounded before they can inflate the payload."""

        cases: tuple[tuple[str, str, str, object, str], ...] = (
            (
                "workstream id",
                "request",
                "workstream_id",
                "lowercase",
                "uppercase letter",
            ),
            ("attempt id", "attempt", "attempt_id", "x" * 257, "exceeds 256"),
            (
                "attempt cases",
                "attempt",
                "case_ids",
                [f"case_{index}" for index in range(17)],
                "exceeds 16",
            ),
            (
                "hypothesis id",
                "attempt",
                "hypothesis_id",
                "x" * 257,
                "exceeds 256",
            ),
        )
        for name, target, field, value, expected in cases:
            with self.subTest(bound=name):
                request = self.fixture_request()
                if target == "request":
                    request[field] = value
                else:
                    attempt = request["attempt"]
                    assert isinstance(attempt, dict)
                    attempt[field] = value
                with self.assertRaisesRegex(CONTRACT.ContractError, expected):
                    CONTRACT.compile_worker_brief(request)

        request = self.fixture_request()
        request["cards"] = [
            {
                "id": f"IMPL-{index + 1}",
                "title": "bounded card",
                "instructions": ["run its targeted test"],
            }
            for index in range(17)
        ]
        with self.assertRaisesRegex(CONTRACT.ContractError, "cards exceeds 16"):
            CONTRACT.compile_worker_brief(request)

        request = self.fixture_request()
        request["schema_version"] = True
        with self.assertRaisesRegex(
            CONTRACT.ContractError, "unsupported schema_version"
        ):
            CONTRACT.compile_worker_brief(request)

    def test_multi_card_brief_exposes_one_shared_worker_rung_only(self) -> None:
        """A worker with two cards never receives a full suite per card."""

        request = self.fixture_request()
        cards = request["cards"]
        assert isinstance(cards, list)
        cards.append(
            {
                "id": "IMPL-2",
                "title": "second bounded card",
                "instructions": ["exercise the second focused behavior"],
            }
        )
        quality_plan = request["quality_plan"]
        assert isinstance(quality_plan, dict)
        quality_plan["targeted_card_tests"] = [
            "python3 -m unittest tests.test_fixture tests.test_second_fixture"
        ]

        brief = CONTRACT.compile_worker_brief(request)
        cards_out = brief["cards"]
        ladder = brief["quality_ladder"]
        assert isinstance(cards_out, list)
        assert isinstance(ladder, dict)
        self.assertEqual(["IMPL-1", "IMPL-2"], [card["id"] for card in cards_out])
        self.assertEqual(
            ["python3 -m unittest tests.test_fixture tests.test_second_fixture"],
            ladder["card"],
        )
        self.assertEqual(["card"], ladder["worker_runnable_rungs"])
        self.assertEqual(
            ["after_merged_workstream", "finalization_or_cross_cutting_boundary"],
            ladder["orchestrator_only_rungs"],
        )

    def test_standard_json_and_markdown_dispatches_keep_every_required_field(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            request = self.fixture_request()
            request_path = Path(temporary) / "worker-request.json"
            request_path.write_text(json.dumps(request), encoding="utf-8")
            expected = CONTRACT.compile_worker_brief(request)
            standard = subprocess.run(
                [
                    "python3",
                    str(WORKER_BRIEF_CLI),
                    "--root",
                    str(REPOSITORY_ROOT),
                    "--request",
                    str(request_path),
                    "--format",
                    "json",
                ],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(0, standard.returncode, standard.stdout + standard.stderr)
            self.assertEqual(expected, json.loads(standard.stdout))
            self.assertEqual(
                CONTRACT.worker_brief_bytes(expected),
                len(standard.stdout.strip().encode("utf-8")),
            )

            graphless = self.fixture_request()
            graphless["execution"]["mode"] = "graphless"
            graphless.pop("attempt")
            request_path.write_text(json.dumps(graphless), encoding="utf-8")
            rendered = subprocess.run(
                [
                    "python3",
                    str(WORKER_BRIEF_CLI),
                    "--root",
                    str(REPOSITORY_ROOT),
                    "--request",
                    str(request_path),
                    "--format",
                    "markdown",
                ],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(0, rendered.returncode, rendered.stdout + rendered.stderr)
            for required in (
                "Graphless: no attempt",
                "Implement only the owned fixture path.",
                "tests/test_fixture.py",
                "python3 -m unittest tests.test_fixture",
                "Workers do not write .review-lineage.",
                "fixture baseline was green",
                "Do not write .review-lineage or claim verification.",
                "Run only card-targeted tests; merged and final gates are orchestrator work.",
                "actual targeted-test output",
                "git status --porcelain",
                "git merge-base --is-ancestor a798670 HEAD",
                'git tag "impl-save/A-$(git rev-parse HEAD)" HEAD',
                "Never use git tag -f",
                "Started from base: {the commit the agent verified BASE_OK against}",
                "start-impl/worker-brief/v1",
            ):
                with self.subTest(required=required):
                    self.assertIn(required, rendered.stdout)

    def test_worker_brief_refuses_repository_output_and_oversized_allowed_fields(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            request_path = Path(temporary) / "worker-request.json"
            request_path.write_text(
                json.dumps(self.fixture_request()), encoding="utf-8"
            )
            inside = REPOSITORY_ROOT / ".review-lineage" / "worker-brief.json"
            refused = subprocess.run(
                [
                    "python3",
                    str(WORKER_BRIEF_CLI),
                    "--root",
                    str(REPOSITORY_ROOT),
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
            self.assertFalse(inside.exists())

        request = self.fixture_request()
        request["output_contract"]["additional_required"] = ["x" * 1_001]
        with self.assertRaisesRegex(CONTRACT.ContractError, "exceeds 1000"):
            CONTRACT.compile_worker_brief(request)

        request = self.fixture_request()
        request["output_contract"]["additional_required"] = [
            f"{index}:{'x' * 898}" for index in range(5)
        ]
        with self.assertRaisesRegex(CONTRACT.ContractError, "exceeds 4000"):
            CONTRACT.compile_worker_brief(request)


class GuideBoundAttemptDispatchTests(unittest.TestCase):
    """One source header must be the only input for an attempt and its brief."""

    def worker_template(self) -> tuple[dict[str, object], dict[str, object]]:
        request = json.loads(FIXTURE.read_text(encoding="utf-8"))
        attempt = request.pop("attempt")
        request.pop("guide")
        request.pop("workstream_id")
        assert isinstance(attempt, dict)
        return request, attempt

    def dispatch_request(self, guide_digest: str) -> dict[str, object]:
        worker_template, attempt = self.worker_template()
        exact_base = worker_template["exact_base"]
        assert isinstance(exact_base, dict)
        ref_set = exact_base["ref_set"]
        return {
            "guide_digest": guide_digest,
            "case_ids": attempt["case_ids"],
            "expected_graph_heads": ["evt_fixture_frontier"],
            "event": {
                "event_id": "evt_fixture_attempt",
                "project": {
                    "project_id": "prj_fixture",
                    "project_key": "fixture/project",
                },
                "scope": [{"repo_id": "repo_fixture", "component": "fixture"}],
                "payload": {
                    "guide_artifact_id": "art_fixture_guide",
                    "base_ref_set": ref_set,
                    "head_ref_set": ref_set,
                    "expected_head_set": ref_set,
                },
            },
            "worker_brief": worker_template,
        }

    def guide(self, *, strategy_kind: str) -> str:
        if strategy_kind == "approach":
            attempt_id = "attempt_payload_fixture"
            hypothesis = "The fixture validates one bounded delivery approach."
            strategy = "Compile the fixture worker brief from the declared capability approach."
            strategy_label = "Approach"
            strategy_digest_label = "Approach digest"
        else:
            attempt_id = "attempt_defect_fixture"
            hypothesis = "The fixture isolates the root cause before repair."
            strategy = "The defect comes from an unbound attempt header."
            strategy_label = "Root cause"
            strategy_digest_label = "Root cause digest"
        hypothesis_digest = CONTRACT.sha256_digest({"hypothesis": hypothesis})
        hypothesis_id = "hyp_" + hypothesis_digest.removeprefix("sha256:")[:16]
        strategy_digest = CONTRACT.sha256_digest({strategy_kind: strategy})
        return "\n".join(
            [
                "# Fixture guide",
                "",
                "## Workstream A — Fixture dispatch",
                "",
                f"**Attempt:** {attempt_id}",
                f"**Hypothesis ID:** {hypothesis_id} — {hypothesis_digest}",
                f"**{strategy_digest_label}:** {strategy_digest}",
                "",
                f"**Hypothesis:** {hypothesis}",
                "",
                f"**{strategy_label}:** {strategy}",
                "",
                "### IMPL-1: Fixture card",
                "",
            ]
        )

    def test_capability_and_defect_headers_feed_one_event_and_brief(self) -> None:
        for strategy_kind, event_digest_field in (
            ("approach", "approach_digest"),
            ("root_cause", "root_cause_digest"),
        ):
            with (
                self.subTest(strategy_kind=strategy_kind),
                tempfile.TemporaryDirectory() as temporary,
            ):
                guide = Path(temporary) / "guide.md"
                guide.write_text(
                    self.guide(strategy_kind=strategy_kind), encoding="utf-8"
                )
                request = self.dispatch_request(file_digest(guide))
                prepared = ATTEMPT_DISPATCH.prepare_attempt_dispatch(
                    guide, "A", request
                )
                header = prepared["header"]
                event = prepared["event"]
                brief = prepared["worker_brief"]
                assert isinstance(header, dict)
                assert isinstance(event, dict)
                assert isinstance(brief, dict)
                payload = event["payload"]
                attempt = brief["attempt"]
                assert isinstance(payload, dict)
                assert isinstance(attempt, dict)
                self.assertEqual(header["attempt_id"], payload["attempt_id"])
                self.assertEqual(header["hypothesis_id"], payload["hypothesis_id"])
                self.assertEqual(
                    header["hypothesis_digest"], payload["hypothesis_digest"]
                )
                self.assertEqual(header["strategy_digest"], payload[event_digest_field])
                self.assertEqual(
                    "attempt-progress/v1", payload["evidence_digest_contract"]
                )
                self.assertEqual(header["hypothesis"], attempt["hypothesis"])
                self.assertEqual(header["strategy_digest"], attempt[event_digest_field])
                self.assertEqual(header["strategy"], attempt[strategy_kind])
                self.assertNotIn("evidence_digest_contract", attempt)
                self.assertEqual(
                    {
                        "artifact_id": "art_fixture_guide",
                        "digest": file_digest(guide),
                    },
                    brief["guide"],
                )

    def test_dispatch_request_cannot_supply_its_own_evidence_contract(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            guide = Path(temporary) / "guide.md"
            guide.write_text(self.guide(strategy_kind="root_cause"), encoding="utf-8")
            request = self.dispatch_request(file_digest(guide))
            event = request["event"]
            assert isinstance(event, dict)
            payload = event["payload"]
            assert isinstance(payload, dict)
            payload["evidence_digest_contract"] = "attempt-progress/v1"
            with self.assertRaisesRegex(
                ATTEMPT_DISPATCH.ContractError,
                "event.payload has unknown field",
            ):
                ATTEMPT_DISPATCH.prepare_attempt_dispatch(guide, "A", request)

    def test_dispatch_derives_guide_identity_instead_of_accepting_a_template_value(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            guide = Path(temporary) / "guide.md"
            guide.write_text(self.guide(strategy_kind="approach"), encoding="utf-8")
            request = self.dispatch_request(file_digest(guide))
            worker_template = request["worker_brief"]
            assert isinstance(worker_template, dict)
            worker_template["guide"] = {
                "artifact_id": "art_caller_selected_guide",
                "digest": digest("f"),
            }
            with self.assertRaisesRegex(
                ATTEMPT_DISPATCH.ContractError,
                "must not supply guide, attempt or workstream_id",
            ):
                ATTEMPT_DISPATCH.prepare_attempt_dispatch(guide, "A", request)

    def test_registered_audit_and_flow_headers_bind_their_exact_bytes(self) -> None:
        fixtures = (
            {
                "path": REPOSITORY_ROOT
                / "docs/impl-guides/audit-remediation-art_audit_v7_remediation_plan_20260730.md",
                "digest": "sha256:a490d2dcae713634ab72548686e2c4e8b150b38404799850e5bf81654ea2d992",
                "attempt_id": "attempt_audit_v7_terminal_contract_20260730",
                "hypothesis_id": "hyp_e19b0374f1fb83f7",
                "strategy_kind": "root_cause",
                "strategy_digest": "sha256:5733cadb97c15faaeb364c83a7585243093c27a487e5f79043a6abcfb429064c",
            },
            {
                "path": REPOSITORY_ROOT
                / "docs/impl-guides/flow-throughput-art_flow_throughput_plan_20260730_r2.md",
                "digest": "sha256:92478cbff3a44bf7b1e39137204d386339f0584ef00510c14383796f7ce9e91f",
                "attempt_id": "attempt_flow_throughput_g_host_delivery",
                "hypothesis_id": "hyp_57b1588a21672fd1",
                "strategy_kind": "approach",
                "strategy_digest": "sha256:e2312eb36b697aaf3f0e50f9072eb3510b19563c3910f6d44584de53a6dbe7dc",
            },
        )
        for fixture in fixtures:
            with self.subTest(path=fixture["path"]):
                guide = fixture["path"]
                digest = fixture["digest"]
                assert isinstance(guide, Path)
                assert isinstance(digest, str)
                self.assertEqual(digest, file_digest(guide))
                prepared = ATTEMPT_DISPATCH.prepare_attempt_dispatch(
                    guide, "G", self.dispatch_request(digest)
                )
                header = prepared["header"]
                assert isinstance(header, dict)
                for field in (
                    "attempt_id",
                    "hypothesis_id",
                    "strategy_kind",
                    "strategy_digest",
                ):
                    self.assertEqual(fixture[field], header[field])

    def test_header_parser_rejects_noncanonical_token_presentations(self) -> None:
        valid = self.guide(strategy_kind="approach")
        hypothesis = "The fixture validates one bounded delivery approach."
        hypothesis_digest = CONTRACT.sha256_digest({"hypothesis": hypothesis})
        hypothesis_id = "hyp_" + hypothesis_digest.removeprefix("sha256:")[:16]
        strategy = (
            "Compile the fixture worker brief from the declared capability approach."
        )
        strategy_digest = CONTRACT.sha256_digest({"approach": strategy})
        hypothesis_line = f"**Hypothesis ID:** {hypothesis_id} — {hypothesis_digest}"
        cases = (
            (
                "malformed code span",
                valid.replace(
                    "**Attempt:** attempt_payload_fixture",
                    "**Attempt:** `attempt_payload_fixture",
                ),
                "INVALID:Attempt",
            ),
            (
                "whitespace around token",
                valid.replace(
                    "**Attempt:** attempt_payload_fixture",
                    "**Attempt:**  attempt_payload_fixture",
                ),
                "INVALID:Attempt",
            ),
            (
                "multiple code spans",
                valid.replace(
                    "**Attempt:** attempt_payload_fixture",
                    "**Attempt:** `attempt_payload_fixture` `extra`",
                ),
                "INVALID:Attempt",
            ),
            (
                "nonadjacent identity continuation",
                valid.replace(
                    hypothesis_line,
                    "\n".join(
                        (
                            f"**Hypothesis ID:** `{hypothesis_id}` —",
                            "",
                            f"`{hypothesis_digest}`",
                        )
                    ),
                ),
                "INVALID:Hypothesis ID",
            ),
            (
                "bare identity continuation",
                valid.replace(
                    hypothesis_line,
                    "\n".join(
                        (
                            f"**Hypothesis ID:** {hypothesis_id} —",
                            f"`{hypothesis_digest}`",
                        )
                    ),
                ),
                "INVALID:Hypothesis ID",
            ),
            (
                "bare strategy continuation",
                valid.replace(
                    f"**Approach digest:** {strategy_digest}",
                    "\n".join(
                        (
                            "**Approach digest:**",
                            strategy_digest,
                        )
                    ),
                ),
                "INVALID:Approach digest",
            ),
            (
                "duplicate field",
                valid.replace(
                    f"**Approach:** {strategy}",
                    "\n".join(
                        (
                            f"**Approach:** {strategy}",
                            f"**Approach:** {strategy}",
                        )
                    ),
                ),
                "DUPLICATE:Approach",
            ),
            (
                "mixed strategy",
                valid.replace(
                    "### IMPL-1: Fixture card",
                    "\n".join(
                        (
                            "**Root cause digest:** sha256:" + "0" * 64,
                            "",
                            "**Root cause:** This competing strategy is forbidden.",
                            "",
                            "### IMPL-1: Fixture card",
                        )
                    ),
                ),
                "MIXED_STRATEGY",
            ),
        )
        for name, content, reason in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temporary:
                guide = Path(temporary) / "guide.md"
                guide.write_text(content, encoding="utf-8")
                with self.assertRaisesRegex(ATTEMPT_DISPATCH.ContractError, reason):
                    ATTEMPT_DISPATCH.prepare_attempt_dispatch(
                        guide, "A", self.dispatch_request(file_digest(guide))
                    )

    def test_cli_writes_external_brief_only_after_the_attempt_succeeds(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            guide = directory / "guide.md"
            request_path = directory / "request.json"
            output = directory / "worker-brief.json"
            guide.write_text(self.guide(strategy_kind="approach"), encoding="utf-8")
            request_path.write_text(
                json.dumps(self.dispatch_request(file_digest(guide))), encoding="utf-8"
            )
            arguments = [
                "--root",
                str(REPOSITORY_ROOT),
                "--guide-file",
                str(guide),
                "--workstream",
                "A",
                "--request",
                str(request_path),
                "--output",
                str(output),
            ]

            with (
                patch.object(
                    ATTEMPT_DISPATCH,
                    "append_guide_bound_attempt",
                    side_effect=ATTEMPT_DISPATCH.GraphError("TEST_WRITE_REFUSAL"),
                ),
                redirect_stdout(StringIO()) as refused_stdout,
            ):
                self.assertEqual(2, ATTEMPT_DISPATCH.main(arguments))
            self.assertFalse(output.exists())
            self.assertEqual(
                {"reason": "TEST_WRITE_REFUSAL", "status": "refused"},
                json.loads(refused_stdout.getvalue()),
            )

            calls: list[tuple[object, ...]] = []

            def writer(*args: object) -> dict[str, object]:
                self.assertFalse(output.exists())
                calls.append(args)
                return {"event_id": "evt_fixture_attempt"}

            with (
                patch.object(
                    ATTEMPT_DISPATCH, "append_guide_bound_attempt", side_effect=writer
                ),
                redirect_stdout(StringIO()) as success_stdout,
            ):
                self.assertEqual(0, ATTEMPT_DISPATCH.main(arguments))
            self.assertEqual(1, len(calls))
            self.assertTrue(output.is_file())
            rendered_brief = output.read_text(encoding="utf-8")
            self.assertEqual(
                json.loads(success_stdout.getvalue()),
                json.loads(rendered_brief),
            )
            self.assertEqual(
                CONTRACT.canonical_json(json.loads(rendered_brief)) + "\n",
                rendered_brief,
            )

    def test_cli_refuses_preexisting_external_output_before_attempt_append(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            guide = directory / "guide.md"
            request_path = directory / "request.json"
            output = directory / "worker-brief.json"
            existing_bytes = b"do-not-overwrite\x00"
            guide.write_text(self.guide(strategy_kind="approach"), encoding="utf-8")
            request_path.write_text(
                json.dumps(self.dispatch_request(file_digest(guide))), encoding="utf-8"
            )
            output.write_bytes(existing_bytes)
            calls: list[tuple[object, ...]] = []

            def writer(*args: object) -> dict[str, object]:
                calls.append(args)
                return {"event_id": "evt_should_not_exist"}

            arguments = [
                "--root",
                str(REPOSITORY_ROOT),
                "--guide-file",
                str(guide),
                "--workstream",
                "A",
                "--request",
                str(request_path),
                "--output",
                str(output),
            ]
            with (
                patch.object(
                    ATTEMPT_DISPATCH, "append_guide_bound_attempt", side_effect=writer
                ),
                redirect_stdout(StringIO()) as refused_stdout,
            ):
                self.assertEqual(2, ATTEMPT_DISPATCH.main(arguments))

            self.assertEqual([], calls)
            self.assertEqual(existing_bytes, output.read_bytes())
            refusal = json.loads(refused_stdout.getvalue())
            self.assertEqual("refused", refusal["status"])
            self.assertIn("output file already exists", refusal["reason"])

    def test_malformed_or_mutated_header_never_calls_attempt_started_writer(
        self,
    ) -> None:
        calls: list[tuple[object, ...]] = []

        def writer(*args: object) -> dict[str, object]:
            calls.append(args)
            return {"event_id": "evt_should_not_exist"}

        with tempfile.TemporaryDirectory() as temporary:
            guide = Path(temporary) / "guide.md"
            valid = self.guide(strategy_kind="approach")
            guide.write_text(valid, encoding="utf-8")
            original_digest = file_digest(guide)
            guide.write_text(valid + "\n", encoding="utf-8")
            with self.assertRaisesRegex(
                ATTEMPT_DISPATCH.ContractError, "BYTES_MISMATCH"
            ):
                ATTEMPT_DISPATCH.dispatch_attempt(
                    REPOSITORY_ROOT,
                    guide,
                    "A",
                    self.dispatch_request(original_digest),
                    writer=writer,
                )
            self.assertEqual([], calls)

            malformed = valid.replace(
                "**Approach digest:** "
                + CONTRACT.sha256_digest(
                    {
                        "approach": "Compile the fixture worker brief from the declared capability approach."
                    }
                ),
                "**Approach digest:** sha256:" + "0" * 64,
            )
            guide.write_text(malformed, encoding="utf-8")
            with self.assertRaisesRegex(
                ATTEMPT_DISPATCH.ContractError, "DIGEST_MISMATCH:approach"
            ):
                ATTEMPT_DISPATCH.dispatch_attempt(
                    REPOSITORY_ROOT,
                    guide,
                    "A",
                    self.dispatch_request(file_digest(guide)),
                    writer=writer,
                )
            self.assertEqual([], calls)


class GuideBoundAttemptEvidenceChainE2ETests(unittest.TestCase):
    """The dispatcher, lifecycle writer, and integration writer share one proof."""

    def test_real_guide_dispatch_progress_and_integration_bind_v1_evidence(
        self,
    ) -> None:
        harness = LedgerHarness()
        self.addCleanup(harness.close)

        def guide_and_request(
            *,
            prefix: str,
            case_id: str,
            attempt_id: str,
            event_id: str,
        ) -> tuple[Path, dict[str, object]]:
            hypothesis = f"The {prefix} fixture binds the guide bytes to one attempt."
            root_cause = (
                f"The {prefix} fixture needs the dedicated writer to bind its evidence."
            )
            hypothesis_digest = CONTRACT.sha256_digest({"hypothesis": hypothesis})
            root_cause_digest = CONTRACT.sha256_digest({"root_cause": root_cause})
            hypothesis_id = "hyp_" + hypothesis_digest.removeprefix("sha256:")[:16]
            guide = harness.root / f"{prefix}.md"
            guide.write_text(
                "\n".join(
                    (
                        "# Proof-integrity E2E fixture",
                        "",
                        "## Workstream A — Evidence chain",
                        "",
                        f"**Attempt:** {attempt_id}",
                        f"**Hypothesis ID:** {hypothesis_id} — {hypothesis_digest}",
                        f"**Root cause digest:** {root_cause_digest}",
                        "",
                        f"**Hypothesis:** {hypothesis}",
                        "",
                        f"**Root cause:** {root_cause}",
                        "",
                        "### IMPL-1: Bind the fixture",
                        "",
                    )
                ),
                encoding="utf-8",
            )
            guide_artifact_id = harness.guide(
                prefix,
                harness.base_refs,
                case_ids=[case_id],
                content_digest=file_digest(guide),
            )
            worker_template = json.loads(FIXTURE.read_text(encoding="utf-8"))
            worker_template.pop("attempt")
            worker_template.pop("guide")
            worker_template.pop("workstream_id")
            exact_base = worker_template["exact_base"]
            assert isinstance(exact_base, dict)
            exact_base["ref_set"] = harness.base_refs
            return guide, {
                "guide_digest": file_digest(guide),
                "case_ids": [case_id],
                "expected_graph_heads": list(harness.heads),
                "event": {
                    "event_id": event_id,
                    "project": harness.project,
                    "scope": harness.scope(harness.base_refs),
                    "payload": {
                        "guide_artifact_id": guide_artifact_id,
                        "base_ref_set": harness.base_refs,
                        "head_ref_set": harness.base_refs,
                        "expected_head_set": harness.base_refs,
                    },
                },
                "worker_brief": worker_template,
            }

        def graph_state() -> tuple[tuple[str, ...], int, object]:
            graph = harness.graph
            event_count = len(
                list(
                    (harness.root / ".review-lineage" / "v4" / "events").glob("*.json")
                )
            )
            return (
                graph.heads,
                event_count,
                json.loads(json.dumps(graph.attempts, sort_keys=True)),
            )

        def assert_unchanged(before: tuple[tuple[str, ...], int, object]) -> None:
            self.assertEqual(before, graph_state())

        legacy_case = "case-proof-integrity-e2e-legacy"
        harness.open_case(legacy_case)
        legacy_guide = harness.guide(
            "proof-integrity-e2e-legacy", harness.base_refs, case_ids=[legacy_case]
        )
        harness.start_attempt(
            "attempt-proof-integrity-e2e-legacy",
            legacy_guide,
            [legacy_case],
            harness.base_refs,
        )
        harness.progress_attempt(
            "attempt-proof-integrity-e2e-legacy", harness.base_refs
        )
        legacy_progress = harness.graph.attempts["attempt-proof-integrity-e2e-legacy"]
        self.assertEqual("legacy", legacy_progress["evidence_digest_contract"])
        self.assertNotIn("evidence", legacy_progress["progress_history"][-1])

        missing_case = "case-proof-integrity-e2e-missing-marker"
        harness.open_case(missing_case)
        missing_guide, missing_request = guide_and_request(
            prefix="proof-integrity-e2e-missing-marker",
            case_id=missing_case,
            attempt_id="attempt-proof-integrity-e2e-missing-marker",
            event_id="evt-proof-integrity-e2e-missing-marker-attempt",
        )
        chain_case = "case-proof-integrity-e2e-chain"
        chain_attempt = "attempt-proof-integrity-e2e-chain"
        harness.open_case(chain_case)
        chain_guide, chain_request = guide_and_request(
            prefix="proof-integrity-e2e-chain",
            case_id=chain_case,
            attempt_id=chain_attempt,
            event_id="evt-proof-integrity-e2e-chain-attempt",
        )

        with tempfile.TemporaryDirectory() as external:
            external_root = Path(external)
            request_path = external_root / "chain-request.json"
            output_path = external_root / "chain-worker-brief.json"
            request_path.write_text(json.dumps(chain_request), encoding="utf-8")
            with redirect_stdout(StringIO()) as dispatch_stdout:
                self.assertEqual(
                    0,
                    ATTEMPT_DISPATCH.main(
                        [
                            "--root",
                            str(harness.root),
                            "--guide-file",
                            str(chain_guide),
                            "--workstream",
                            "A",
                            "--request",
                            str(request_path),
                            "--output",
                            str(output_path),
                        ]
                    ),
                    dispatch_stdout.getvalue(),
                )
            self.assertEqual(
                json.loads(dispatch_stdout.getvalue()),
                json.loads(output_path.read_text(encoding="utf-8")),
            )
            chain = harness.graph.attempts[chain_attempt]
            self.assertEqual("attempt-progress/v1", chain["evidence_digest_contract"])

            missing_request["expected_graph_heads"] = list(harness.heads)
            missing_prepared = ATTEMPT_DISPATCH.prepare_attempt_dispatch(
                missing_guide, "A", missing_request
            )
            missing_event = json.loads(json.dumps(missing_prepared["event"]))
            missing_payload = missing_event["payload"]
            assert isinstance(missing_payload, dict)
            missing_payload.pop("evidence_digest_contract")
            before_missing_marker = graph_state()
            with self.assertRaisesRegex(
                GraphError, "ATTEMPT_EVIDENCE_DIGEST_CONTRACT_REQUIRED"
            ):
                append_guide_bound_attempt(
                    harness.root,
                    missing_event,
                    harness.heads,
                    missing_guide,
                    "A",
                )
            assert_unchanged(before_missing_marker)

            evidence = "real guide-bound dispatcher and writer completed"
            wrong_progress_event = harness.raw_event(
                "evt-proof-integrity-e2e-wrong-progress",
                "attempt_progressed",
                {
                    "attempt_id": chain_attempt,
                    "case_ids": [chain_case],
                    "work_state": "implemented",
                    "result_ref_set": harness.base_refs,
                    "evidence_state": "unverified",
                    "evidence": evidence + " altered",
                    "evidence_digest": attempt_progress_evidence_digest(
                        chain_attempt, "implemented", evidence
                    ),
                },
                scope=harness.scope(harness.base_refs),
            )
            before_wrong_digest = graph_state()
            with self.assertRaisesRegex(
                GraphError, "ATTEMPT_PROGRESS_EVIDENCE_DIGEST_MISMATCH"
            ):
                append_lifecycle_event(
                    harness.root, wrong_progress_event, harness.heads
                )
            assert_unchanged(before_wrong_digest)

            progress_digest = attempt_progress_evidence_digest(
                chain_attempt, "implemented", evidence
            )
            append_lifecycle_event(
                harness.root,
                harness.raw_event(
                    "evt-proof-integrity-e2e-progress",
                    "attempt_progressed",
                    {
                        "attempt_id": chain_attempt,
                        "case_ids": [chain_case],
                        "work_state": "implemented",
                        "result_ref_set": harness.base_refs,
                        "evidence_state": "unverified",
                        "evidence": evidence,
                        "evidence_digest": progress_digest,
                    },
                    scope=harness.scope(harness.base_refs),
                ),
                harness.heads,
            )
            progress = harness.graph.attempts[chain_attempt]["progress_history"][-1]
            self.assertEqual(evidence, progress["evidence"])
            self.assertEqual(progress_digest, progress["evidence_digest"])

            receipt = external_root / "proof-integrity-e2e-receipt.md"
            receipt.write_text("# proof-integrity e2e receipt\n", encoding="utf-8")
            receipt_digest = file_digest(receipt)
            proof_run_id = "run-proof-integrity-e2e-integration"
            proof_artifact_id = "artifact-proof-integrity-e2e-integration"
            append_lifecycle_event(
                harness.root,
                harness.raw_event(
                    "evt-proof-integrity-e2e-integration-run",
                    "run_recorded",
                    {
                        "run_id": proof_run_id,
                        "run_type": "integration",
                        "ref_set": harness.base_refs,
                        "input_artifact_ids": [],
                        "status": "completed",
                    },
                    scope=harness.scope(harness.base_refs),
                ),
                harness.heads,
            )
            repository = harness.graph.repositories[harness.primary_repo_id]
            register_finalized_artifact(
                harness.root,
                harness.raw_event(
                    "evt-proof-integrity-e2e-integration-artifact",
                    "artifact_registered",
                    {
                        "artifact_id": proof_artifact_id,
                        "artifact_type": "integration_receipt",
                        "document_ref": (
                            f"repo:{repository['repo_key']}@"
                            f"{harness.base_refs[0]['head']}:"
                            "docs/proof-integrity-e2e-receipt.md"
                        ),
                        "content_digest": receipt_digest,
                        "ref_set": harness.base_refs,
                        "run_id": proof_run_id,
                        "based_on": [],
                    },
                    scope=harness.scope(harness.base_refs),
                ),
                harness.heads,
                receipt,
            )
            integrated = append_integration_event(
                harness.root,
                harness.raw_event(
                    "evt-proof-integrity-e2e-integration",
                    "integration_recorded",
                    {
                        "operation": "merge",
                        "expected_head_set": harness.base_refs,
                        "result_ref_set": harness.base_refs,
                        "attempt_ids": [chain_attempt],
                        "attempt_source_ref_sets": [
                            {
                                "attempt_id": chain_attempt,
                                "result_ref_set": harness.base_refs,
                                "progress_evidence_digest": progress_digest,
                            }
                        ],
                        "case_ids": [chain_case],
                        "integration_proof_run_id": proof_run_id,
                        "integration_proof_artifact_id": proof_artifact_id,
                        "integration_proof_digest": receipt_digest,
                    },
                    scope=harness.scope(harness.base_refs),
                ),
                harness.heads,
                receipt,
            )
            payload = integrated["payload"]
            assert isinstance(payload, dict)
            attempt_sources = payload["attempt_source_ref_sets"]
            assert isinstance(attempt_sources, list)
            self.assertEqual(
                progress_digest, attempt_sources[0]["progress_evidence_digest"]
            )
            chain = harness.graph.attempts[chain_attempt]
            self.assertEqual("merged", chain["integration_state"])
            self.assertEqual(
                receipt_digest, chain["integration_records"][-1]["proof_digest"]
            )
            self.assertEqual("complete", lint(harness.root)["status"])


class KernelAndBudgetContractTests(unittest.TestCase):
    """The small kernel is discoverable and the live checker measures its brief."""

    def test_kernel_fits_and_every_phase_reference_exists(self) -> None:
        self.assertLessEqual(KERNEL.stat().st_size, START_IMPL_KERNEL_CAP_BYTES)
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
        self.assertLessEqual(profile.raw_bytes, START_IMPL_KERNEL_CAP_BYTES)
        self.assertEqual(
            CONTRACT.worker_brief_bytes(fixture_brief), profile.compiled_brief_bytes
        )

    def test_dispatch_uses_compiled_contracts_and_never_the_full_worker_prompt(
        self,
    ) -> None:
        content = DISPATCH.read_text(encoding="utf-8")
        for required in (
            "round_manifest.py --root .",
            "attempt_dispatch.py --root .",
            "quality_gate_receipt.py",
            "exact canonical JSON stdout",
        ):
            with self.subTest(required=required):
                self.assertIn(required, content)
        for forbidden in (
            "- Path to the impl-guide file",
            "- Path to the source report for original context",
            '- The full "How to implement a card" section below',
            "Run the full test suite to catch cross-workstream conflicts.",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, content)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
