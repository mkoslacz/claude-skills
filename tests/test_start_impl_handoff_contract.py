"""Contract coverage for the bounded worker handoff accepted before merge."""

from __future__ import annotations

import copy
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = REPOSITORY_ROOT / "start-impl" / "tools" / "execution_contract.py"
HANDOFF_CLI = REPOSITORY_ROOT / "start-impl" / "tools" / "workstream_handoff.py"
DISPATCH = REPOSITORY_ROOT / "references" / "start-impl-dispatch.md"


def load_contract() -> Any:
    """Load the skill-local contract exactly as its companion CLIs do."""

    spec = importlib.util.spec_from_file_location(
        "start_impl_handoff_contract_test", CONTRACT_PATH
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


CONTRACT = load_contract()


def digest(letter: str) -> str:
    return f"sha256:{letter * 64}"


def ref_set() -> list[dict[str, str]]:
    return [
        {
            "repo_id": "repo_fixture",
            "component": "fixture",
            "head": digest("a"),
            "tree": f"tree:{digest('b')}",
            "content_digest": digest("c"),
        }
    ]


def policy() -> dict[str, object]:
    base_ref_set = ref_set()
    return {
        "schema": CONTRACT.WORKSTREAM_HANDOFF_POLICY_SCHEMA,
        "guide": {
            "artifact_id": "art_audit_v7_handoff_contract_20260730",
            "digest": digest("d"),
        },
        "base": {"git_commit": "e" * 40, "ref_set": base_ref_set},
        "cards": [
            {
                "id": "IMPL-7",
                "owned_scope": [
                    "references/start-impl-dispatch.md",
                    "start-impl/SKILL.md",
                    "start-impl/tools/execution_contract.py",
                    "start-impl/tools/workstream_handoff.py",
                    "tests/test_lineage_v4_routing_contract.py",
                    "tests/test_start_impl_execution_contract.py",
                    "tests/test_start_impl_handoff_contract.py",
                ],
                "cross_file_scope": [
                    {
                        "path": "README.md",
                        "required_sentence": "Document the bounded handoff validator.",
                    }
                ],
                "required_evidence": ["targeted_test"],
            },
            {
                "id": "IMPL-8",
                "owned_scope": ["tests/another_workstream.py"],
                "cross_file_scope": [],
                "required_evidence": ["targeted_test"],
            },
        ],
        "declared_exclusions": [".review-lineage"],
    }


def handoff() -> dict[str, object]:
    declared_policy = policy()
    base = declared_policy["base"]
    assert isinstance(base, dict)
    base_ref_set = base["ref_set"]
    assert isinstance(base_ref_set, list)
    return {
        "schema": CONTRACT.WORKSTREAM_HANDOFF_SCHEMA,
        "guide": copy.deepcopy(declared_policy["guide"]),
        "cards": ["IMPL-7"],
        "base_evidence": {
            "git_commit": "e" * 40,
            "ref_set_digest": CONTRACT.sha256_digest(base_ref_set),
            "status": "BASE_OK",
        },
        "owned_scope": [
            "references/start-impl-dispatch.md",
            "start-impl/SKILL.md",
            "start-impl/tools/execution_contract.py",
            "start-impl/tools/workstream_handoff.py",
            "tests/test_lineage_v4_routing_contract.py",
            "tests/test_start_impl_execution_contract.py",
            "tests/test_start_impl_handoff_contract.py",
        ],
        "cross_file_scope": [
            {
                "path": "README.md",
                "required_sentence": "Document the bounded handoff validator.",
            }
        ],
        "ownership_result": {"status": "clean", "collisions": []},
        "required_evidence": [
            {
                "card_id": "IMPL-7",
                "kind": "targeted_test",
                "output": "Ran 1 test in 0.001s; OK",
            }
        ],
        "declared_exclusions": [".review-lineage"],
    }


def changed_files() -> list[str]:
    return [
        "references/start-impl-dispatch.md",
        "start-impl/SKILL.md",
        "start-impl/tools/execution_contract.py",
        "start-impl/tools/workstream_handoff.py",
        "tests/test_lineage_v4_routing_contract.py",
        "tests/test_start_impl_execution_contract.py",
        "tests/test_start_impl_handoff_contract.py",
    ]


class WorkstreamHandoffContractTests(unittest.TestCase):
    """The handoff is structural, strict, bounded, and pre-merge only."""

    def assert_refused(self, candidate: dict[str, object], category: str) -> None:
        with self.assertRaisesRegex(CONTRACT.ContractError, re.escape(category)):
            CONTRACT.validate_workstream_handoff(policy(), candidate, changed_files())

    def test_valid_handoff_is_accepted_without_rewriting_it(self) -> None:
        candidate = handoff()
        result = CONTRACT.validate_workstream_handoff(policy(), candidate, changed_files())
        self.assertEqual("accepted", result["status"])
        self.assertEqual(candidate["guide"], result["guide"])
        self.assertEqual(changed_files(), result["changed_files"])
        self.assertIn("does not write lineage or merge", result["authority_boundary"])

    def test_cli_accepts_the_record_at_the_existing_merge_preparation_gate(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            paths = {
                "policy": temporary_path / "policy.json",
                "handoff": temporary_path / "handoff.json",
                "changed": temporary_path / "changed-files.json",
            }
            paths["policy"].write_text(json.dumps(policy()), encoding="utf-8")
            paths["handoff"].write_text(json.dumps(handoff()), encoding="utf-8")
            paths["changed"].write_text(json.dumps(changed_files()), encoding="utf-8")
            completed = subprocess.run(
                [
                    "python3",
                    str(HANDOFF_CLI),
                    "--policy",
                    str(paths["policy"]),
                    "--handoff",
                    str(paths["handoff"]),
                    "--changed-files",
                    str(paths["changed"]),
                ],
                text=True,
                capture_output=True,
                check=False,
            )
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)
        self.assertEqual("accepted", json.loads(completed.stdout)["status"])
        dispatch = DISPATCH.read_text(encoding="utf-8")
        gate = dispatch.index("**Handoff record gate — before merge coordination.**")
        ancestry = dispatch.index("**Before each pick, verify the commit's base.**")
        cherry_pick = dispatch.index("git cherry-pick <reported-protection-tag>")
        self.assertLess(gate, ancestry)
        self.assertLess(ancestry, cherry_pick)
        self.assertIn("start-impl/tools/workstream_handoff.py", dispatch[gate:ancestry])

    def test_malformed_record_is_refused_without_normalization(self) -> None:
        candidate = handoff()
        candidate["owned_scope"] = list(reversed(changed_files()))
        self.assert_refused(candidate, "handoff.owned_scope: malformed")

    def test_stale_base_is_refused_at_the_base_evidence_field(self) -> None:
        candidate = handoff()
        evidence = candidate["base_evidence"]
        assert isinstance(evidence, dict)
        evidence["status"] = "BASE_STALE"
        self.assert_refused(candidate, "handoff.base_evidence.status: stale_base")

    def test_unknown_card_is_refused_at_the_card_field(self) -> None:
        candidate = handoff()
        candidate["cards"] = ["IMPL-9"]
        self.assert_refused(candidate, "handoff.cards[0]: unknown_card")

    def test_undeclared_file_is_refused_from_the_actual_commit_file_list(self) -> None:
        files = sorted(changed_files() + ["unplanned.py"])
        with self.assertRaisesRegex(CONTRACT.ContractError, "undeclared_file"):
            CONTRACT.validate_workstream_handoff(policy(), handoff(), files)

    def test_missing_cross_file_is_refused_with_a_retry_diagnostic(self) -> None:
        candidate = handoff()
        candidate["cross_file_scope"] = []
        self.assert_refused(candidate, "handoff.cross_file_scope: missing_cross_file")

    def test_ordinary_ownership_collision_is_refused(self) -> None:
        files = sorted(changed_files() + ["tests/another_workstream.py"])
        with self.assertRaisesRegex(CONTRACT.ContractError, "ownership_collision"):
            CONTRACT.validate_workstream_handoff(policy(), handoff(), files)

    def test_out_of_scope_deferred_file_is_refused(self) -> None:
        files = sorted(changed_files() + ["README.md"])
        with self.assertRaisesRegex(CONTRACT.ContractError, "out_of_scope"):
            CONTRACT.validate_workstream_handoff(policy(), handoff(), files)

    def test_missing_required_evidence_is_refused(self) -> None:
        candidate = handoff()
        candidate["required_evidence"] = [
            {
                "card_id": "IMPL-7",
                "kind": "other_check",
                "output": "A different check passed.",
            }
        ]
        self.assert_refused(candidate, "handoff.required_evidence: missing_evidence")

    def test_minimal_build_import_restoration_remains_the_existing_exception(self) -> None:
        candidate = handoff()
        candidate["ownership_result"] = {
            "status": "build_import_restoration",
            "collisions": [
                {
                    "path": "tests/another_workstream.py",
                    "failure_kind": "import",
                    "failure": "ImportError: removed helper",
                    "edit": "Restore one compatibility import.",
                }
            ],
        }
        files = sorted(changed_files() + ["tests/another_workstream.py"])
        result = CONTRACT.validate_workstream_handoff(policy(), candidate, files)
        self.assertEqual("accepted", result["status"])

    def test_excluded_lineage_file_is_refused_even_if_it_is_reported(self) -> None:
        files = sorted(changed_files() + [".review-lineage/events.jsonl"])
        with self.assertRaisesRegex(CONTRACT.ContractError, "excluded_file"):
            CONTRACT.validate_workstream_handoff(policy(), handoff(), files)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
