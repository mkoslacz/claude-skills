"""Contract coverage for the protected, brief-derived pre-merge handoff gate."""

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
WORKER_BRIEF_CLI = REPOSITORY_ROOT / "start-impl" / "tools" / "worker_brief.py"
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


def worker_request(
    *,
    base_commit: str = "e" * 40,
    ownership: list[str] | None = None,
    cross_file_scope: list[dict[str, str]] | None = None,
) -> dict[str, object]:
    return {
        "schema_version": 1,
        "guide": {
            "artifact_id": "art_audit_v7_handoff_contract_20260730",
            "digest": digest("d"),
        },
        "workstream_id": "F",
        "attempt": {
            "attempt_id": "attempt_audit_v7_handoff_contract_20260730",
            "case_ids": ["case_e14a7b859b6d91f8e21b3477"],
            "hypothesis_id": "hyp_7d9ab6314777daf7",
            "hypothesis_digest": digest("7"),
            "approach_digest": digest("5"),
        },
        "cards": [
            {
                "id": "IMPL-7",
                "title": "Validate bounded workstream handoffs before merge coordination",
                "instructions": ["Validate the actual protected worker commit."],
            }
        ],
        "ownership": ownership or ["owned.py"],
        "exact_base": {"git_commit": base_commit, "ref_set": ref_set()},
        "quality_plan": {
            "targeted_card_tests": ["python3 -m unittest tests.test_fixture"],
            "affected_surface_gate": ["python3 -m unittest tests.test_fixture"],
            "cross_runtime_global_gate": ["python3 -m unittest discover -s tests -t ."],
        },
        "ledger_prohibition": {
            "may_write": False,
            "rule": "Workers do not write .review-lineage.",
        },
        "relevant_evidence": [
            {"kind": "baseline", "value": "fixture baseline was green"}
        ],
        "output_contract": {"additional_required": []},
        "handoff_requirements": {
            "cross_file_scope": cross_file_scope or [],
            "required_evidence": ["targeted_test"],
            "declared_exclusions": [".review-lineage"],
        },
        "execution": {
            "mode": "graph",
            "round_shape": "parallel",
            "base_state": "clean",
            "cross_file_state": "deferred" if cross_file_scope else "none",
            "prior_work_state": "new",
            "integration_state": "candidate",
        },
    }


def worker_brief(**kwargs: object) -> dict[str, object]:
    return CONTRACT.compile_worker_brief(worker_request(**kwargs))


def handoff(brief: dict[str, object]) -> dict[str, object]:
    policy = CONTRACT.derive_workstream_handoff_policy(brief)
    base = policy["base"]
    assert isinstance(base, dict)
    cards = policy["cards"]
    scope = policy["owned_scope"]
    cross_file_scope = policy["cross_file_scope"]
    evidence_kinds = policy["required_evidence"]
    exclusions = policy["declared_exclusions"]
    assert isinstance(cards, list)
    assert isinstance(scope, list)
    assert isinstance(cross_file_scope, list)
    assert isinstance(evidence_kinds, list)
    assert isinstance(exclusions, list)
    return {
        "schema": CONTRACT.WORKSTREAM_HANDOFF_SCHEMA,
        "worker_brief_digest": policy["worker_brief_digest"],
        "guide": copy.deepcopy(policy["guide"]),
        "cards": cards,
        "base_evidence": {
            "git_commit": base["git_commit"],
            "ref_set_digest": base["ref_set_digest"],
            "status": "BASE_OK",
        },
        "owned_scope": scope,
        "cross_file_scope": cross_file_scope,
        "ownership_result": {"status": "clean", "collisions": []},
        "required_evidence": [
            {
                "card_id": card_id,
                "kind": kind,
                "output": "Ran 1 test in 0.001s; OK",
            }
            for card_id in cards
            for kind in evidence_kinds
        ],
        "declared_exclusions": exclusions,
    }


def git(repository: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *arguments],
        cwd=repository,
        text=True,
        capture_output=True,
        check=True,
    )


def create_repository(
    temporary: Path, *, unexpected_file: bool = False
) -> tuple[Path, str, str]:
    repository = temporary / "repository"
    repository.mkdir()
    git(repository, "init", "-q", "-b", "main")
    git(repository, "config", "user.email", "contract@example.test")
    git(repository, "config", "user.name", "Contract Test")
    (repository / "owned.py").write_text("base\n", encoding="utf-8")
    git(repository, "add", "owned.py")
    git(repository, "commit", "-qm", "base")
    base = git(repository, "rev-parse", "HEAD").stdout.strip()
    (repository / "owned.py").write_text("changed\n", encoding="utf-8")
    if unexpected_file:
        (repository / "outside.py").write_text("unexpected\n", encoding="utf-8")
    git(repository, "add", ".")
    git(repository, "commit", "-qm", "agent")
    commit = git(repository, "rev-parse", "HEAD").stdout.strip()
    git(repository, "tag", f"impl-save/F-{commit}", "HEAD")
    return repository, base, commit


def write_cli_inputs(
    temporary: Path, brief: dict[str, object], candidate: dict[str, object]
) -> tuple[Path, Path]:
    brief_path = temporary / "canonical-worker-brief.json"
    handoff_path = temporary / "worker-handoff.json"
    brief_path.write_text(CONTRACT.canonical_json(brief) + "\n", encoding="utf-8")
    handoff_path.write_text(json.dumps(candidate), encoding="utf-8")
    return brief_path, handoff_path


def run_gate(
    repository: Path, brief_path: Path, handoff_path: Path, protected_ref: str
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "python3",
            str(HANDOFF_CLI),
            "--repository",
            str(repository),
            "--worker-brief",
            str(brief_path),
            "--handoff",
            str(handoff_path),
            "--protected-ref",
            protected_ref,
        ],
        text=True,
        capture_output=True,
        check=False,
    )


class WorkstreamHandoffContractTests(unittest.TestCase):
    """The handoff is brief-derived, protected, strict, and pre-merge only."""

    def assert_refused(
        self,
        brief: dict[str, object],
        candidate: dict[str, object],
        files: list[str],
        category: str,
    ) -> None:
        with self.assertRaisesRegex(CONTRACT.ContractError, re.escape(category)):
            CONTRACT.validate_workstream_handoff(brief, candidate, files)

    def test_valid_handoff_is_derived_from_the_canonical_worker_brief(self) -> None:
        brief = worker_brief()
        candidate = handoff(brief)
        result = CONTRACT.validate_workstream_handoff(brief, candidate, ["owned.py"])
        self.assertEqual("accepted", result["status"])
        self.assertEqual(
            candidate["worker_brief_digest"], result["worker_brief_digest"]
        )
        self.assertIn(
            "canonical worker brief determines policy", result["authority_boundary"]
        )

    def test_worker_brief_cli_writes_the_canonical_digest_source(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository = temporary_path / "repository"
            repository.mkdir()
            request_path = temporary_path / "request.json"
            output_path = temporary_path / "canonical-worker-brief.json"
            request_path.write_text(json.dumps(worker_request()), encoding="utf-8")
            completed = subprocess.run(
                [
                    "python3",
                    str(WORKER_BRIEF_CLI),
                    "--root",
                    str(repository),
                    "--request",
                    str(request_path),
                    "--output",
                    str(output_path),
                ],
                text=True,
                capture_output=True,
                check=False,
            )
            rendered = output_path.read_text(encoding="utf-8")
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)
        parsed = json.loads(rendered)
        self.assertEqual(CONTRACT.canonical_json(parsed) + "\n", rendered)
        self.assertEqual(
            CONTRACT.sha256_digest(parsed),
            CONTRACT.derive_workstream_handoff_policy(parsed)["worker_brief_digest"],
        )

    def test_handoff_cannot_substitute_a_parallel_policy_for_its_brief(self) -> None:
        brief = worker_brief()
        candidate = handoff(brief)
        candidate["worker_brief_digest"] = digest("f")
        self.assert_refused(
            brief,
            candidate,
            ["owned.py"],
            "handoff.worker_brief_digest: brief_mismatch",
        )

    def test_handoff_scope_must_match_the_compiled_brief_not_a_caller_policy(
        self,
    ) -> None:
        brief = worker_brief(ownership=["alpha.py", "owned.py"])
        candidate = handoff(brief)
        candidate["owned_scope"] = ["owned.py"]
        self.assert_refused(
            brief,
            candidate,
            ["owned.py"],
            "handoff.owned_scope: out_of_scope",
        )

    def test_missing_cross_file_is_refused_from_brief_requirements(self) -> None:
        cross_file_scope = [
            {"path": "README.md", "required_sentence": "Document the handoff gate."}
        ]
        brief = worker_brief(cross_file_scope=cross_file_scope)
        candidate = handoff(brief)
        candidate["cross_file_scope"] = []
        self.assert_refused(
            brief,
            candidate,
            ["owned.py"],
            "handoff.cross_file_scope: missing_cross_file",
        )

    def test_missing_required_evidence_is_refused(self) -> None:
        brief = worker_brief()
        candidate = handoff(brief)
        candidate["required_evidence"] = [
            {
                "card_id": "IMPL-7",
                "kind": "other_check",
                "output": "A different check passed.",
            }
        ]
        self.assert_refused(
            brief,
            candidate,
            ["owned.py"],
            "handoff.required_evidence: missing_evidence",
        )

    def test_cli_accepts_only_a_protected_commit_and_uses_its_actual_diff(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, base, commit = create_repository(temporary_path)
            brief = worker_brief(base_commit=base)
            candidate = handoff(brief)
            brief_path, handoff_path = write_cli_inputs(
                temporary_path, brief, candidate
            )
            completed = run_gate(
                repository,
                brief_path,
                handoff_path,
                f"refs/tags/impl-save/F-{commit}",
            )
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)
        accepted = json.loads(completed.stdout)
        self.assertEqual("accepted", accepted["status"])
        self.assertEqual(commit, accepted["protected_commit"])
        self.assertEqual(["owned.py"], accepted["changed_files"])

    def test_cli_rejects_an_unreported_extra_file_from_a_real_protected_commit(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, base, commit = create_repository(
                temporary_path, unexpected_file=True
            )
            brief = worker_brief(base_commit=base)
            candidate = handoff(brief)
            brief_path, handoff_path = write_cli_inputs(
                temporary_path, brief, candidate
            )
            completed = run_gate(
                repository,
                brief_path,
                handoff_path,
                f"refs/tags/impl-save/F-{commit}",
            )
        self.assertEqual(2, completed.returncode)
        self.assertIn("ownership_collision", completed.stdout)
        self.assertIn("outside.py", completed.stdout)

    def test_cli_rejects_a_protected_commit_that_is_not_descended_from_the_same_brief_base(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository = temporary_path / "repository"
            repository.mkdir()
            git(repository, "init", "-q", "-b", "main")
            git(repository, "config", "user.email", "contract@example.test")
            git(repository, "config", "user.name", "Contract Test")
            (repository / "seed.py").write_text("seed\n", encoding="utf-8")
            git(repository, "add", "seed.py")
            git(repository, "commit", "-qm", "seed")
            git(repository, "checkout", "-qb", "expected")
            (repository / "expected.py").write_text("expected\n", encoding="utf-8")
            git(repository, "add", "expected.py")
            git(repository, "commit", "-qm", "expected base")
            expected_base = git(repository, "rev-parse", "HEAD").stdout.strip()
            git(repository, "checkout", "-q", "main")
            (repository / "owned.py").write_text("agent\n", encoding="utf-8")
            git(repository, "add", "owned.py")
            git(repository, "commit", "-qm", "agent")
            commit = git(repository, "rev-parse", "HEAD").stdout.strip()
            git(repository, "tag", f"impl-save/F-{commit}", "HEAD")
            brief = worker_brief(base_commit=expected_base)
            candidate = handoff(brief)
            brief_path, handoff_path = write_cli_inputs(
                temporary_path, brief, candidate
            )
            completed = run_gate(
                repository,
                brief_path,
                handoff_path,
                f"refs/tags/impl-save/F-{commit}",
            )
        self.assertEqual(2, completed.returncode)
        self.assertIn("stale_base", completed.stdout)

    def test_cli_refuses_an_unprotected_full_commit_hash(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, base, commit = create_repository(temporary_path)
            git(repository, "tag", "-d", f"impl-save/F-{commit}")
            brief = worker_brief(base_commit=base)
            candidate = handoff(brief)
            brief_path, handoff_path = write_cli_inputs(
                temporary_path, brief, candidate
            )
            completed = run_gate(repository, brief_path, handoff_path, commit)
        self.assertEqual(2, completed.returncode)
        self.assertIn("unprotected_commit", completed.stdout)

    def test_gate_documentation_has_no_caller_policy_or_changed_file_acceptance_path(
        self,
    ) -> None:
        dispatch = DISPATCH.read_text(encoding="utf-8")
        gate = dispatch.index("**Handoff record gate — before merge coordination.**")
        ancestry = dispatch.index("**Before each pick, verify the commit's base.**")
        cherry_pick = dispatch.index("git cherry-pick <reported-protection-tag>")
        gate_text = dispatch[gate:ancestry]
        self.assertLess(gate, ancestry)
        self.assertLess(ancestry, cherry_pick)
        self.assertIn("--repository", gate_text)
        self.assertIn("--worker-brief", gate_text)
        self.assertIn("--protected-ref", gate_text)
        self.assertNotIn("--policy", gate_text)
        self.assertNotIn("--changed-files", gate_text)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
