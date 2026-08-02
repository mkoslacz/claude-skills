"""Focused executable contracts for the phased start-impl kernel."""

from __future__ import annotations

import copy
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from lineage.model import Graph
from tools.skill_payload_budget import START_IMPL_KERNEL_CAP_BYTES, analyse


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = REPOSITORY_ROOT / "start-impl" / "tools" / "execution_contract.py"
RECEIPT_CLI = REPOSITORY_ROOT / "start-impl" / "tools" / "quality_gate_receipt.py"
MANIFEST_CLI = REPOSITORY_ROOT / "start-impl" / "tools" / "round_manifest.py"
ROUND_MANIFEST_PATH = MANIFEST_CLI
WORKER_BRIEF_CLI = REPOSITORY_ROOT / "start-impl" / "tools" / "worker_brief.py"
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


def classify_attempt_dispatch_references(text: str) -> list[int]:
    """Return line numbers for the deleted dispatch route in live prose."""

    return [
        line_number
        for line_number, line in enumerate(text.splitlines(), start=1)
        if "attempt_dispatch.py" in line
    ]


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


def load_round_manifest() -> Any:
    """Load the graph-aware CLI adapter without touching a repository graph."""

    spec = importlib.util.spec_from_file_location(
        "start_impl_round_manifest_test", ROUND_MANIFEST_PATH
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


ROUND_MANIFEST = load_round_manifest()


def load_worker_brief_adapter() -> Any:
    """Load the CLI transport adapter without resolving a real graph."""

    spec = importlib.util.spec_from_file_location(
        "start_impl_worker_brief_adapter_test", WORKER_BRIEF_CLI
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


WORKER_BRIEF_ADAPTER = load_worker_brief_adapter()


def digest(letter: str) -> str:
    """Return a valid, deterministic SHA-256 spelling for fixtures."""

    return f"sha256:{letter * 64}"


def guide_record_declaration(
    card_id: str,
    ordinal: int,
    text: str,
    key: str,
) -> dict[str, object]:
    """Build one full source-derived marker declaration for a worker fixture."""

    return {
        "card_id": card_id,
        "ordinal": ordinal,
        "text": text,
        "text_fingerprint": "sha256:"
        + hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "key": key,
    }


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
        "legacy_v1": True,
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

    def test_legacy_v1_manifest_without_guide_or_marker_set_stays_valid(self) -> None:
        """A historical non-source-bound v1 manifest remains consumable unchanged."""

        request = manifest_request()
        request["planned_ready_layer"] = ["A", "B"]
        request["expected_launch_count"] = 2
        legacy = CONTRACT.compile_round_manifest(request)
        self.assertNotIn("guide", legacy)
        self.assertNotIn("record_required", legacy)
        self.assertEqual(legacy, CONTRACT.validate_compiled_round_manifest(legacy))

    def test_manifest_without_guide_or_legacy_opt_out_is_refused(self) -> None:
        """An omitted guide never silently erases record obligations."""

        request = manifest_request()
        del request["legacy_v1"]
        with self.assertRaisesRegex(CONTRACT.ContractError, "guide_binding_required"):
            CONTRACT.compile_round_manifest(request)
        request["legacy_v1"] = True
        request["planned_ready_layer"] = ["A", "B"]
        request["expected_launch_count"] = 2
        compiled = CONTRACT.compile_round_manifest(request)
        self.assertEqual(compiled, CONTRACT.validate_compiled_round_manifest(compiled))

    def test_record_evidence_refuses_byte_identical_output_under_two_keys(
        self,
    ) -> None:
        """Wrong output under the right key: one capture cannot serve two records."""

        def entry(card_id: str, key: str, body: str) -> dict[str, str]:
            fenced = (
                f"<!-- start-impl-record-evidence: {card_id}/{key} -->\n"
                "```text\n"
                f"{body}\n"
                "```"
            )
            return {"card_id": card_id, "key": key, "fenced_output": fenced}

        same = "Ran 26 tests in 86.523s\nOK"
        with self.assertRaisesRegex(CONTRACT.ContractError, "duplicate_record_output"):
            CONTRACT._handoff_record_evidence(
                [
                    entry("IMPL-1", "first_record", same),
                    entry("IMPL-3", "second_record", same),
                ]
            )
        distinct = CONTRACT._handoff_record_evidence(
            [
                entry("IMPL-1", "first_record", same),
                entry("IMPL-3", "second_record", "local 49 / origin 49"),
            ]
        )
        self.assertEqual(2, len(distinct))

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
                "legacy_v1": True,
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

    def test_source_bound_manifest_parses_only_selected_dod_markers(self) -> None:
        """Prose, fences and orchestrator markers cannot become worker evidence."""

        guide = b"""\
**(record-required)** This prose is not a DoD item.

### IMPL-1: First card

#### Definition of Done

- [ ] An ordinary checkbox.
- [ ] **(record-required)** Capture alpha
  across wrapped source lines.
- [ ] **(orchestrator-only)** Run the main-checkout command.

```markdown
### IMPL-9: Example only
#### Definition of Done
- [ ] **(record-required)** This must stay ignored.
```

### IMPL-2: Second card

#### Definition of Done

- [ ] **(orchestrator-confirms)** Confirm a live state.
- [ ] **(record-required)** Capture beta.
"""
        alpha = "Capture alpha across wrapped source lines."
        beta = "Capture beta."
        guide_digest = "sha256:" + hashlib.sha256(guide).hexdigest()
        request = {
            "guide_digest": guide_digest,
            "guide": {
                "artifact_id": "art_source_bound_fixture",
                "digest": guide_digest,
                "source_ref": f"git:{'a' * 40}:docs/guide.md",
            },
            "base_ref_set": ref_set("d"),
            "workstreams": [
                self.stream("A", cards=["IMPL-1"], ownership=["alpha.py"]),
                self.stream("B", cards=["IMPL-2"], ownership=["beta.py"]),
            ],
            "planned_ready_layer": ["A", "B"],
            "expected_launch_count": 2,
            "record_required": [
                guide_record_declaration("IMPL-1", 2, alpha, "guide_marker_dod_02"),
                guide_record_declaration("IMPL-2", 2, beta, "guide_marker_dod_02"),
            ],
        }

        # The same ordinal in two cards must become distinct, deterministic keys.
        for declaration in request["record_required"]:
            assert isinstance(declaration, dict)
            card_id = declaration["card_id"]
            fingerprint = declaration["text_fingerprint"]
            assert isinstance(card_id, str)
            assert isinstance(fingerprint, str)
            declaration["key"] = (
                f"guide_marker_{card_id.casefold().replace('-', '_')}_dod_02_"
                f"{fingerprint.removeprefix('sha256:')[:12]}"
            )

        manifest = CONTRACT.compile_round_manifest(request, guide_bytes=guide)
        expected = request["record_required"]
        self.assertEqual(expected, manifest["record_required"])
        self.assertEqual(2, len({item["key"] for item in expected}))
        self.assertNotIn("This prose", json.dumps(manifest))
        self.assertNotIn("Example only", json.dumps(manifest))
        full = CONTRACT.parse_guide_record_required(guide, ["IMPL-1", "IMPL-2"])
        partial = CONTRACT.parse_guide_record_required(guide, ["IMPL-1"])
        self.assertEqual(
            [item for item in full if item["card_id"] == "IMPL-1"], partial
        )
        self.assertTrue(partial[0]["key"].startswith("guide_marker_impl_1_dod_02_"))

        reordered = b"""\
### IMPL-2: Second card

#### Definition of Done

- [ ] **(orchestrator-confirms)** Confirm a live state.
- [ ] **(record-required)** Capture beta.

### IMPL-1: First card

#### Definition of Done

- [ ] An ordinary checkbox.
- [ ] **(record-required)** Capture alpha
  across wrapped source lines.
- [ ] **(orchestrator-only)** Run the main-checkout command.
"""
        reordered_digest = "sha256:" + hashlib.sha256(reordered).hexdigest()
        reordered_request = json.loads(json.dumps(request))
        reordered_request["guide_digest"] = reordered_digest
        reordered_source = reordered_request["guide"]
        assert isinstance(reordered_source, dict)
        reordered_source["digest"] = reordered_digest
        self.assertEqual(
            expected,
            CONTRACT.compile_round_manifest(reordered_request, guide_bytes=reordered)[
                "record_required"
            ],
        )

    def test_source_bound_manifest_reconciles_every_declaration_and_empty_set(
        self,
    ) -> None:
        """Missing and stale marker declarations fail before a worker brief exists."""

        guide = b"""\
### IMPL-1: Source card

#### Definition of Done

- [ ] One ordinary item.
- [ ] **(record-required)** Capture the immutable mapping.
"""
        guide_digest = "sha256:" + hashlib.sha256(guide).hexdigest()
        good = guide_record_declaration(
            "IMPL-1",
            2,
            "Capture the immutable mapping.",
            "guide_marker_dod_02",
        )

        def request(declarations: list[dict[str, object]]) -> dict[str, object]:
            return {
                "guide_digest": guide_digest,
                "guide": {
                    "artifact_id": "art_source_bound_fixture",
                    "digest": guide_digest,
                    "source_ref": f"git:{'b' * 40}:docs/guide.md",
                },
                "base_ref_set": ref_set("d"),
                "workstreams": [self.stream("A", cards=["IMPL-1"])],
                "planned_ready_layer": ["A"],
                "expected_launch_count": 1,
                "record_required": declarations,
            }

        self.assertEqual(
            [good],
            CONTRACT.compile_round_manifest(request([good]), guide_bytes=guide)[
                "record_required"
            ],
        )
        cases: list[tuple[str, list[dict[str, object]], str]] = [
            ("missing", [], "missing declaration"),
            ("duplicate", [good, good], "duplicate declaration"),
            (
                "orphan",
                [
                    guide_record_declaration(
                        "IMPL-1", 7, "An unrelated record.", "orphan_record"
                    )
                ],
                "orphan declaration",
            ),
            (
                "wrong card",
                [
                    guide_record_declaration(
                        "IMPL-2",
                        2,
                        "Capture the immutable mapping.",
                        "wrong_card_record",
                    )
                ],
                "wrong-card declaration",
            ),
            (
                "wrong ordinal",
                [
                    guide_record_declaration(
                        "IMPL-1",
                        1,
                        "Capture the immutable mapping.",
                        "wrong_ordinal_record",
                    )
                ],
                "wrong-ordinal declaration",
            ),
            (
                "text drift",
                [
                    guide_record_declaration(
                        "IMPL-1", 2, "Capture different text.", "guide_marker_dod_02"
                    )
                ],
                "text-drift declaration",
            ),
            (
                "fingerprint drift",
                [
                    {
                        **guide_record_declaration(
                            "IMPL-1",
                            2,
                            "Capture the immutable mapping.",
                            "guide_marker_dod_02",
                        ),
                        "text_fingerprint": "sha256:" + "f" * 64,
                    }
                ],
                "text-fingerprint-drift declaration",
            ),
            (
                "key drift",
                [
                    guide_record_declaration(
                        "IMPL-1",
                        2,
                        "Capture the immutable mapping.",
                        "drifted_key_name",
                    )
                ],
                "key-drift declaration",
            ),
        ]
        for name, declarations, reason in cases:
            with (
                self.subTest(reason=name),
                self.assertRaisesRegex(CONTRACT.ContractError, reason),
            ):
                CONTRACT.compile_round_manifest(
                    request(declarations), guide_bytes=guide
                )

        empty_guide = guide.replace(b"**(record-required)** ", b"")
        empty_digest = "sha256:" + hashlib.sha256(empty_guide).hexdigest()
        empty_request = request([])
        empty_request["guide_digest"] = empty_digest
        source = empty_request["guide"]
        assert isinstance(source, dict)
        source["digest"] = empty_digest
        self.assertEqual(
            [],
            CONTRACT.compile_round_manifest(empty_request, guide_bytes=empty_guide)[
                "record_required"
            ],
        )

    def test_source_parser_refuses_duplicate_selected_card_headings(self) -> None:
        """A repeated IMPL heading cannot make one marker declaration ambiguous."""

        duplicate = b"""\
### IMPL-1: First appearance

#### Definition of Done

- [ ] **(record-required)** Capture the first row.

### IMPL-1: Repeated appearance

#### Definition of Done

- [ ] **(record-required)** Capture the second row.
"""
        with self.assertRaisesRegex(
            CONTRACT.ContractError, "duplicate card heading IMPL-1"
        ):
            CONTRACT.parse_guide_record_required(duplicate, ["IMPL-1"])

    def test_exact_bound_guide_derives_bootstrap_marker_after_implementation(
        self,
    ) -> None:
        """The post-change parser, not the bootstrap declaration, derives IMPL-2/7."""

        source_ref = (
            "git:34e131a4a947373ac81c9e637e66d5cadf81fb65:"
            "docs/impl-guides/pointer-contracts-art_pointer_hygiene_contract_plan_20260801.md"
        )
        shown = subprocess.run(
            ["git", "show", source_ref.removeprefix("git:")],
            cwd=REPOSITORY_ROOT,
            capture_output=True,
            check=True,
        ).stdout
        guide_digest = "sha256:" + hashlib.sha256(shown).hexdigest()
        self.assertEqual(
            "sha256:6f94f2623c9eefdac1d4231dfa09b388056128c8c92b66f24180e3fb327cd5cd",
            guide_digest,
        )
        matrix_text = (
            "Paste the derived guide-marker → compiled-key → report-block matrix "
            "for this guide and one negative omission control."
        )
        declaration = guide_record_declaration(
            "IMPL-2", 7, matrix_text, "guide_marker_dod_07"
        )
        request = {
            "guide_digest": guide_digest,
            "guide": {
                "artifact_id": "art_pointer_hygiene_contract_plan_20260801",
                "digest": guide_digest,
                "source_ref": source_ref,
            },
            "base_ref_set": ref_set("d"),
            "workstreams": [self.stream("A", cards=["IMPL-2"])],
            "planned_ready_layer": ["A"],
            "expected_launch_count": 1,
            "record_required": [declaration],
        }
        manifest = CONTRACT.compile_round_manifest(request, guide_bytes=shown)
        self.assertEqual([declaration], manifest["record_required"])
        self.assertEqual(source_ref, manifest["guide"]["source_ref"])

    def test_graph_resolver_reads_only_effective_bound_git_bytes(self) -> None:
        """The CLI adapter derives the source ref from an artifact binding, not input."""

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
            guide_path = root / "docs" / "guide.md"
            guide_path.parent.mkdir()
            bound = (
                b"### IMPL-1: Bound guide\n\n#### Definition of Done\n\n- [ ] done\n"
            )
            guide_path.write_bytes(bound)
            git("add", "docs/guide.md")
            git("commit", "-qm", "bound guide")
            commit = git("rev-parse", "HEAD").stdout.strip()
            tree = git("rev-parse", "HEAD^{tree}").stdout.strip()
            # A matching dirty worktree must not replace the committed blob.
            guide_path.write_text(
                "unbound working-tree replacement\n", encoding="utf-8"
            )
            bound_digest = "sha256:" + hashlib.sha256(bound).hexdigest()
            document_ref = f"repo:github.com/fixture/guide@git:{commit}:docs/guide.md"
            document_ref_set = [
                {
                    "repo_id": "repo_fixture",
                    "component": "toolkit",
                    "head": f"git:{commit}",
                    "tree": f"git-tree:{tree}",
                    "content_digest": digest("d"),
                }
            ]
            graph = Graph(events={}, topological_order=[], heads=())
            graph.repositories = {
                "repo_fixture": {"repo_key": "github.com/fixture/guide"}
            }
            graph.artifacts = {
                "art_bound_guide": {
                    "artifact_type": "guide",
                    "run_id": "run_bound_guide",
                    "ref_set": document_ref_set,
                    "content_digest": bound_digest,
                    "document_ref": document_ref,
                    "document_ref_set": document_ref_set,
                }
            }
            graph.artifact_bindings = {
                "art_bound_guide": {
                    "original_binding": {
                        "document_ref": document_ref,
                        "document_ref_set": document_ref_set,
                    },
                    "effective_binding": {
                        "document_ref": document_ref,
                        "document_ref_set": document_ref_set,
                    },
                    "original_document_ref_set_explicit": True,
                    "correction_event_ids": [],
                }
            }
            request = {
                "guide": {
                    "artifact_id": "art_bound_guide",
                    "digest": bound_digest,
                }
            }
            with patch.object(ROUND_MANIFEST, "load_graph", return_value=graph):
                resolved_request, resolved_bytes = (
                    ROUND_MANIFEST.source_bound_guide_request(root, request)
                )
            self.assertEqual(bound, resolved_bytes)
            self.assertEqual(
                f"git:{commit}:docs/guide.md",
                resolved_request["guide"]["source_ref"],
            )
            self.assertNotIn("source_ref", request["guide"])

            compiled_manifest = {"guide": resolved_request["guide"]}
            with patch.object(ROUND_MANIFEST, "load_graph", return_value=graph):
                self.assertEqual(
                    bound,
                    ROUND_MANIFEST.source_bound_compiled_manifest_guide_bytes(
                        root, compiled_manifest
                    ),
                )
            changed_binding = {
                "guide": {
                    **resolved_request["guide"],
                    "source_ref": f"git:{'f' * 40}:docs/guide.md",
                }
            }
            with (
                patch.object(ROUND_MANIFEST, "load_graph", return_value=graph),
                self.assertRaisesRegex(ROUND_MANIFEST.ContractError, "binding changed"),
            ):
                ROUND_MANIFEST.source_bound_compiled_manifest_guide_bytes(
                    root, changed_binding
                )

            mismatched = {
                "guide": {
                    "artifact_id": "art_bound_guide",
                    "digest": digest("e"),
                }
            }
            with (
                patch.object(ROUND_MANIFEST, "load_graph", return_value=graph),
                self.assertRaisesRegex(ROUND_MANIFEST.ContractError, "digest_mismatch"),
            ):
                ROUND_MANIFEST.source_bound_guide_request(root, mismatched)

    def test_source_parser_and_reconciliation_calls_are_mutation_guarded(self) -> None:
        """Deleting either source-derived guard leaves this focused suite red."""

        implementation = CONTRACT_PATH.read_text(encoding="utf-8")
        start = implementation.index("def compile_round_manifest(")
        end = implementation.index("def validate_compiled_round_manifest(")
        compiler = implementation[start:end]
        self.assertIn("parse_guide_record_required(", compiler)
        self.assertIn("reconcile_guide_record_required(", compiler)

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

    def test_compiler_refuses_missing_or_forged_attempt_statements(self) -> None:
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

    def test_compiler_binds_record_required_items_to_stable_report_keys(self) -> None:
        """Guide compilation, not worker prose, owns every required record key."""

        request = self.fixture_request()
        cards = request["cards"]
        assert isinstance(cards, list)
        card = cards[0]
        assert isinstance(card, dict)
        card["record_required"] = ["negative_scan"]
        card["ownership"] = ["tests/test_fixture.py"]
        request["guide_record_required"] = [
            guide_record_declaration(
                "IMPL-1", 1, "Capture the fixture negative scan.", "negative_scan"
            )
        ]

        brief = CONTRACT.compile_worker_brief(request)
        handoff = brief["handoff_contract"]
        output = brief["output_contract"]
        assert isinstance(handoff, dict)
        assert isinstance(output, dict)
        report = output["report"]
        assert isinstance(report, dict)
        expected = [{"card_id": "IMPL-1", "key": "negative_scan"}]
        self.assertEqual(expected, handoff["record_required"])
        self.assertEqual(expected, report["record_required"])
        self.assertIn("start-impl-record-evidence", report["record_evidence_fence"])

        duplicate = self.fixture_request()
        duplicate_cards = duplicate["cards"]
        assert isinstance(duplicate_cards, list)
        duplicate_card = duplicate_cards[0]
        assert isinstance(duplicate_card, dict)
        duplicate_card["record_required"] = ["negative_scan"]
        duplicate_cards.append(
            {
                "id": "IMPL-2",
                "title": "second record-required item",
                "instructions": ["exercise a separate card"],
                "record_required": ["negative_scan"],
            }
        )
        duplicate["guide_record_required"] = [
            guide_record_declaration(
                "IMPL-1", 1, "Capture the fixture negative scan.", "negative_scan"
            ),
            guide_record_declaration(
                "IMPL-2", 1, "Capture the second fixture scan.", "negative_scan"
            ),
        ]
        with self.assertRaisesRegex(CONTRACT.ContractError, "globally unique"):
            CONTRACT.compile_worker_brief(duplicate)

        out_of_scope = self.fixture_request()
        out_of_scope_cards = out_of_scope["cards"]
        assert isinstance(out_of_scope_cards, list)
        out_of_scope_card = out_of_scope_cards[0]
        assert isinstance(out_of_scope_card, dict)
        out_of_scope_card["ownership"] = ["outside.py"]
        with self.assertRaisesRegex(CONTRACT.ContractError, "out_of_scope"):
            CONTRACT.compile_worker_brief(out_of_scope)

    def test_worker_brief_derives_marker_map_from_source_bound_manifest(self) -> None:
        """The CLI adapter, rather than a caller, carries manifest markers forward."""

        guide = b"""\
### IMPL-1: Source-bound card

#### Definition of Done

- [ ] **(record-required)** Preserve the source mapping.
"""
        guide_digest = "sha256:" + hashlib.sha256(guide).hexdigest()
        declaration = guide_record_declaration(
            "IMPL-1",
            1,
            "Preserve the source mapping.",
            "guide_marker_dod_01",
        )
        manifest = CONTRACT.compile_round_manifest(
            {
                "guide_digest": guide_digest,
                "guide": {
                    "artifact_id": "art_source_bound_worker_fixture",
                    "digest": guide_digest,
                    "source_ref": f"git:{'c' * 40}:docs/guide.md",
                },
                "base_ref_set": ref_set("d"),
                "workstreams": [
                    {
                        "id": "A",
                        "cards": ["IMPL-1"],
                        "ownership": ["tests/test_fixture.py"],
                        "depends_on": [],
                    }
                ],
                "planned_ready_layer": ["A"],
                "expected_launch_count": 1,
                "record_required": [declaration],
            },
            guide_bytes=guide,
        )
        request = self.fixture_request()
        request["guide"] = {
            "artifact_id": "art_source_bound_worker_fixture",
            "digest": guide_digest,
        }
        cards = request["cards"]
        assert isinstance(cards, list)
        card = cards[0]
        assert isinstance(card, dict)
        card.pop("record_required", None)
        resolved = {"guide": copy.deepcopy(manifest["guide"])}
        with patch.object(
            WORKER_BRIEF_ADAPTER,
            "source_bound_guide_request",
            return_value=(resolved, guide),
        ):
            derived = WORKER_BRIEF_ADAPTER.request_with_derived_guide_record_required(
                REPOSITORY_ROOT, request, manifest
            )
        brief = CONTRACT.compile_worker_brief(derived)
        self.assertNotIn("record_required", card)
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            request_path = temporary_path / "worker-request.json"
            manifest_path = temporary_path / "round-manifest.json"
            request_path.write_text(json.dumps(request), encoding="utf-8")
            manifest_path.write_text(
                CONTRACT.canonical_json(manifest), encoding="utf-8"
            )
            captured = io.StringIO()
            with (
                patch.object(
                    WORKER_BRIEF_ADAPTER,
                    "source_bound_guide_request",
                    return_value=(resolved, guide),
                ),
                contextlib.redirect_stdout(captured),
            ):
                status = WORKER_BRIEF_ADAPTER.main(
                    [
                        "--root",
                        str(REPOSITORY_ROOT),
                        "--request",
                        str(request_path),
                        "--round-manifest",
                        str(manifest_path),
                    ]
                )
        self.assertEqual(0, status)
        self.assertEqual(brief, json.loads(captured.getvalue()))
        expected = [{"card_id": "IMPL-1", "key": "guide_marker_dod_01"}]
        handoff = brief["handoff_contract"]
        output = brief["output_contract"]
        assert isinstance(handoff, dict)
        assert isinstance(output, dict)
        report = output["report"]
        assert isinstance(report, dict)
        self.assertEqual(expected, handoff["record_required"])
        self.assertEqual(expected, report["record_required"])
        derived_cards = derived["cards"]
        assert isinstance(derived_cards, list)
        self.assertEqual(["guide_marker_dod_01"], derived_cards[0]["record_required"])
        self.assertEqual([declaration], derived["guide_record_required"])

        policy = CONTRACT.derive_workstream_handoff_policy(brief)
        base = policy["base"]
        assert isinstance(base, dict)
        candidate = {
            "schema": CONTRACT.WORKSTREAM_HANDOFF_SCHEMA,
            "worker_brief_digest": policy["worker_brief_digest"],
            "guide": copy.deepcopy(policy["guide"]),
            "cards": policy["cards"],
            "base_evidence": {
                "git_commit": base["git_commit"],
                "ref_set_digest": base["ref_set_digest"],
                "status": "BASE_OK",
            },
            "owned_scope": policy["owned_scope"],
            "cross_file_scope": policy["cross_file_scope"],
            "ownership_result": {"status": "clean", "collisions": []},
            "required_evidence": [
                {
                    "card_id": "IMPL-1",
                    "kind": "targeted_test",
                    "output": "Ran 1 test in 0.001s; OK",
                }
            ],
            "record_evidence": [
                {
                    "card_id": "IMPL-1",
                    "key": "guide_marker_dod_01",
                    "fenced_output": "\n".join(
                        [
                            "<!-- start-impl-record-evidence: "
                            "IMPL-1/guide_marker_dod_01 -->",
                            "```text",
                            "Manifest-derived marker reached the handoff gate.",
                            "```",
                        ]
                    ),
                }
            ],
            "declared_exclusions": policy["declared_exclusions"],
        }
        accepted = CONTRACT.validate_workstream_handoff(
            brief, candidate, ["tests/test_fixture.py"]
        )
        self.assertEqual("accepted", accepted["status"])
        self.assertEqual(candidate["record_evidence"], accepted["record_evidence"])

        manual = self.fixture_request()
        manual["guide"] = request["guide"]
        manual["guide_record_required"] = [declaration]
        with self.assertRaisesRegex(
            WORKER_BRIEF_ADAPTER.ContractError, "must not be supplied"
        ):
            WORKER_BRIEF_ADAPTER.request_with_derived_guide_record_required(
                REPOSITORY_ROOT, manual, manifest
            )

        forged = self.fixture_request()
        forged["guide"] = request["guide"]
        forged_cards = forged["cards"]
        assert isinstance(forged_cards, list)
        forged_card = forged_cards[0]
        assert isinstance(forged_card, dict)
        forged_card["record_required"] = ["forged_marker"]
        with (
            patch.object(
                WORKER_BRIEF_ADAPTER,
                "source_bound_guide_request",
                return_value=(resolved, guide),
            ),
            self.assertRaisesRegex(WORKER_BRIEF_ADAPTER.ContractError, "must match"),
        ):
            WORKER_BRIEF_ADAPTER.request_with_derived_guide_record_required(
                REPOSITORY_ROOT, forged, manifest
            )

    def test_worker_brief_cli_refuses_unbound_manual_marker_bypass(self) -> None:
        """The public dispatcher cannot accept marker fields without a manifest."""

        declaration = guide_record_declaration(
            "IMPL-1", 1, "Capture a forged manual row.", "forged_marker"
        )
        with tempfile.TemporaryDirectory() as temporary:
            request_path = Path(temporary) / "worker-request.json"
            cases = (
                (
                    "manual mapping",
                    lambda request: request.__setitem__(
                        "guide_record_required", [declaration]
                    ),
                    "guide_record_required requires --round-manifest",
                ),
                (
                    "manual card key",
                    lambda request: request["cards"][0].__setitem__(
                        "record_required", ["forged_marker"]
                    ),
                    "record_required requires --round-manifest",
                ),
            )
            for name, mutate, reason in cases:
                with self.subTest(bypass=name):
                    request = self.fixture_request()
                    mutate(request)
                    request_path.write_text(json.dumps(request), encoding="utf-8")
                    completed = subprocess.run(
                        [
                            "python3",
                            str(WORKER_BRIEF_CLI),
                            "--root",
                            str(REPOSITORY_ROOT),
                            "--request",
                            str(request_path),
                        ],
                        text=True,
                        capture_output=True,
                        check=False,
                    )
                    self.assertEqual(
                        2, completed.returncode, completed.stdout + completed.stderr
                    )
                    self.assertIn(reason, completed.stdout)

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
            "lineage-v4.py append --root .",
            "worker_brief.py",
            "quality_gate_receipt.py",
            "canonical JSON stdout",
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

    def test_attempt_dispatch_absence_guard_is_non_vacuous(self) -> None:
        self.assertEqual(
            [2],
            classify_attempt_dispatch_references("current\nattempt_dispatch.py\n"),
        )
        hits = {
            path.relative_to(
                REPOSITORY_ROOT
            ).as_posix(): classify_attempt_dispatch_references(
                path.read_text(encoding="utf-8")
            )
            for path in sorted(
                (
                    *REPOSITORY_ROOT.glob("*/SKILL.md"),
                    *REPOSITORY_ROOT.joinpath("references").glob("*.md"),
                ),
                key=lambda candidate: candidate.as_posix(),
            )
        }
        self.assertEqual({}, {path: lines for path, lines in hits.items() if lines})


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
