"""Contract coverage for the protected, brief-derived pre-merge handoff gate."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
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


def guide_record_declaration(
    card_id: str,
    ordinal: int,
    text: str,
    key: str,
) -> dict[str, object]:
    """Build one exact row emitted by the source-bound manifest compiler."""

    return {
        "card_id": card_id,
        "ordinal": ordinal,
        "text": text,
        "text_fingerprint": "sha256:"
        + hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "key": key,
    }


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
    hypothesis = "The fixture validates a protected workstream handoff."
    approach = "Bind the protected commit to the canonical worker brief."
    hypothesis_digest = CONTRACT.sha256_digest({"hypothesis": hypothesis})
    owned_paths = ownership or ["owned.py"]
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
            "hypothesis_id": "hyp_" + hypothesis_digest.removeprefix("sha256:")[:16],
            "hypothesis_digest": hypothesis_digest,
            "hypothesis": hypothesis,
            "approach_digest": CONTRACT.sha256_digest({"approach": approach}),
            "approach": approach,
        },
        "cards": [
            {
                "id": "IMPL-7",
                "title": "Validate bounded workstream handoffs before merge coordination",
                "instructions": ["Validate the actual protected worker commit."],
                "ownership": owned_paths,
            }
        ],
        "ownership": owned_paths,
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
    cards = policy["cards"]
    scope = policy["owned_scope"]
    cross_file_scope = policy["cross_file_scope"]
    evidence_kinds = policy["required_evidence"]
    exclusions = policy["declared_exclusions"]
    assert isinstance(base, dict)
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


def fenced_record(card_id: str, key: str, body: str, *, fence: str = "```") -> str:
    """Return one byte-preserved record-required report block for a test handoff."""

    return "\n".join(
        [
            f"<!-- start-impl-record-evidence: {card_id}/{key} -->",
            f"{fence}text",
            body,
            fence,
        ]
    )


def record_required_brief(*, base_commit: str = "e" * 40) -> dict[str, object]:
    """Build a single-card brief with one guide-compiled record obligation."""

    request = worker_request(base_commit=base_commit)
    cards = request["cards"]
    assert isinstance(cards, list)
    card = cards[0]
    assert isinstance(card, dict)
    card["record_required"] = ["negative_scan"]
    request["guide_record_required"] = [
        guide_record_declaration(
            "IMPL-7", 1, "Capture the fixture negative scan.", "negative_scan"
        )
    ]
    return CONTRACT.compile_worker_brief(request)


def record_evidence(
    card_id: str, key: str, body: str, *, fence: str = "```"
) -> dict[str, str]:
    return {
        "card_id": card_id,
        "key": key,
        "fenced_output": fenced_record(card_id, key, body, fence=fence),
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
    temporary: Path,
    *,
    unexpected_file: bool = False,
    owned_path: str = "owned.py",
    repository_name: str = "repository",
    content_marker: str = "",
) -> tuple[Path, str, str]:
    repository = temporary / repository_name
    repository.mkdir()
    git(repository, "init", "-q", "-b", "main")
    git(repository, "config", "user.email", "contract@example.test")
    git(repository, "config", "user.name", "Contract Test")
    owned_file = repository / owned_path
    owned_file.parent.mkdir(parents=True, exist_ok=True)
    owned_file.write_text(f"base {content_marker}\n", encoding="utf-8")
    git(repository, "add", owned_path)
    git(repository, "commit", "-qm", "base")
    base = git(repository, "rev-parse", "HEAD").stdout.strip()
    (repository / owned_path).write_text(
        f"changed {content_marker}\n", encoding="utf-8"
    )
    if unexpected_file:
        (repository / "outside.py").write_text("unexpected\n", encoding="utf-8")
    git(repository, "add", ".")
    git(repository, "commit", "-qm", "agent")
    commit = git(repository, "rev-parse", "HEAD").stdout.strip()
    git(repository, "tag", f"impl-save/F-{commit}", "HEAD")
    return repository, base, commit


def create_replacement_repository(temporary: Path) -> tuple[Path, str, str]:
    """Create a local replacement ref that tries to hide one changed file."""

    repository, base, commit = create_repository(
        temporary, unexpected_file=True, repository_name="replacement"
    )
    git(repository, "checkout", "-qb", "synthetic", base)
    (repository / "outside.py").write_text("unexpected\n", encoding="utf-8")
    git(repository, "add", "outside.py")
    git(repository, "commit", "-qm", "synthetic base")
    synthetic = git(repository, "rev-parse", "HEAD").stdout.strip()
    git(repository, "checkout", "-q", "main")
    git(repository, "replace", base, synthetic)
    return repository, base, commit


def create_graft_repository(temporary: Path) -> tuple[Path, str, str]:
    """Create an orphan commit whose local graft falsely supplies a parent."""

    repository = temporary / "grafts"
    repository.mkdir()
    git(repository, "init", "-q", "-b", "main")
    git(repository, "config", "user.email", "contract@example.test")
    git(repository, "config", "user.name", "Contract Test")
    (repository / "owned.py").write_text("base\n", encoding="utf-8")
    git(repository, "add", "owned.py")
    git(repository, "commit", "-qm", "base")
    base = git(repository, "rev-parse", "HEAD").stdout.strip()
    git(repository, "checkout", "--orphan", "orphan")
    git(repository, "rm", "-rf", ".")
    (repository / "owned.py").write_text("changed\n", encoding="utf-8")
    git(repository, "add", "owned.py")
    git(repository, "commit", "-qm", "orphan agent")
    commit = git(repository, "rev-parse", "HEAD").stdout.strip()
    git(repository, "tag", f"impl-save/F-{commit}", "HEAD")
    (repository / ".git" / "info" / "grafts").write_text(
        f"{commit} {base}\n", encoding="utf-8"
    )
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
    repository: Path,
    brief_path: Path,
    handoff_path: Path,
    protected_ref: str,
    *,
    environment: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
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
        env=environment,
    )


class WorkstreamHandoffContractTests(unittest.TestCase):
    """The handoff is canonical-brief-derived, protected and pre-merge only."""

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

    def test_serial_diagnostic_preserves_the_legacy_ownership_refusal_envelope(
        self,
    ) -> None:
        """Serial contamination only changes the earlier reason, never the reject set."""

        brief = worker_brief()

        def old_ownership_loop_rejects(files: list[str]) -> bool:
            return any(path != "owned.py" for path in files)

        def actual_reason(
            files: list[str], *, protected_commit_count: int
        ) -> str | None:
            if not files:
                # A clean workstream has no protected worker commit to hand off;
                # this truth-table row tests the ownership predicate only.
                return None
            try:
                CONTRACT.validate_workstream_handoff(
                    brief,
                    handoff(brief),
                    files,
                    protected_range_commit_count=protected_commit_count,
                )
            except CONTRACT.ContractError as error:
                return str(error)
            return None

        cases = (
            ("clean", [], 1, False, None),
            ("owned", ["owned.py"], 1, False, None),
            ("serial owned", ["owned.py"], 2, False, None),
            ("foreign", ["foreign.py"], 1, True, "ownership_collision"),
            (
                "serially contaminated",
                ["foreign.py", "owned.py"],
                2,
                True,
                "serial_base_contamination",
            ),
            # The most specific refusal reports first: an excluded or deferred
            # path on a multi-commit range names its real violation instead of
            # being masked by the serial diagnosis.
            (
                "excluded on a serial range",
                [".review-lineage/pending.json", "foreign.py"],
                2,
                True,
                "excluded_file",
            ),
        )
        for name, files, commit_count, expected_reject, expected_reason in cases:
            with self.subTest(row=name):
                reason = actual_reason(files, protected_commit_count=commit_count)
                self.assertEqual(expected_reject, old_ownership_loop_rejects(files))
                self.assertEqual(expected_reject, reason is not None)
                if expected_reason is not None:
                    assert reason is not None
                    self.assertIn(expected_reason, reason)

    def test_field_level_refusals_cover_malformed_stale_cards_scope_and_evidence(
        self,
    ) -> None:
        cases: list[tuple[str, Any, str]] = [
            (
                "malformed schema",
                lambda candidate: candidate.__setitem__("schema", "handoff/v0"),
                "handoff.schema: malformed",
            ),
            (
                "stale base",
                lambda candidate: candidate["base_evidence"].__setitem__(
                    "status", "BASE_STALE"
                ),
                "handoff.base_evidence.status: stale_base",
            ),
            (
                "unknown card",
                lambda candidate: candidate.__setitem__("cards", ["IMPL-99"]),
                "handoff.cards: unknown_card",
            ),
            (
                "dropped ownership",
                lambda candidate: candidate.__setitem__("owned_scope", ["other.py"]),
                "handoff.owned_scope: out_of_scope",
            ),
            (
                "missing evidence",
                lambda candidate: candidate.__setitem__(
                    "required_evidence",
                    [
                        {
                            "card_id": "IMPL-7",
                            "kind": "other_check",
                            "output": "A different check passed.",
                        }
                    ],
                ),
                "handoff.required_evidence: missing_evidence",
            ),
            (
                "wrong guide",
                lambda candidate: candidate["guide"].__setitem__("digest", digest("e")),
                "handoff.guide: out_of_scope",
            ),
        ]
        for name, mutate, reason in cases:
            with self.subTest(name=name):
                brief = worker_brief()
                candidate = handoff(brief)
                mutate(candidate)
                self.assert_refused(brief, candidate, ["owned.py"], reason)

    def test_record_required_evidence_is_fenced_exact_and_preserved(self) -> None:
        """A negative result is evidence, but an unchecked-looking conclusion is not."""

        brief = record_required_brief()
        candidate = handoff(brief)
        preserved = record_evidence(
            "IMPL-7",
            "negative_scan",
            "Scanned tests/ for stale records; found none.\n```python\nassert True\n```",
            fence="````",
        )
        candidate["record_evidence"] = [preserved]
        accepted = CONTRACT.validate_workstream_handoff(brief, candidate, ["owned.py"])
        self.assertEqual([preserved], accepted["record_evidence"])

        cases: list[tuple[str, dict[str, object], str]] = []

        missing = handoff(brief)
        cases.append(("missing", missing, "missing_record_evidence"))

        empty = handoff(brief)
        empty["record_evidence"] = [record_evidence("IMPL-7", "negative_scan", "   ")]
        cases.append(("empty", empty, "empty_record_evidence"))

        duplicate = handoff(brief)
        duplicate["record_evidence"] = [preserved, preserved]
        cases.append(("duplicate", duplicate, "duplicate_record_key"))

        orphan = handoff(brief)
        orphan["record_evidence"] = [
            preserved,
            record_evidence("IMPL-7", "orphan_scan", "This key is not in the guide."),
        ]
        cases.append(("orphan", orphan, "orphan_record_evidence"))

        wrong_card = handoff(brief)
        wrong_card["record_evidence"] = [
            {
                "card_id": "IMPL-7",
                "key": "negative_scan",
                "fenced_output": fenced_record(
                    "IMPL-8", "negative_scan", "Marker names another card."
                ),
            }
        ]
        cases.append(("wrong card", wrong_card, "wrong_card_record_key"))

        for name, malformed, reason in cases:
            with self.subTest(name=name):
                self.assert_refused(brief, malformed, ["owned.py"], reason)

    def test_record_evidence_mutations_fail_at_worker_and_merge_gates(self) -> None:
        """Removing either record gate leaves a direct or protected-commit refusal red."""

        direct_brief = record_required_brief()
        bare_conclusion = handoff(direct_brief)
        self.assert_refused(
            direct_brief,
            bare_conclusion,
            ["owned.py"],
            "missing_record_evidence",
        )

        tampered_brief = record_required_brief()
        handoff_contract = tampered_brief["handoff_contract"]
        assert isinstance(handoff_contract, dict)
        handoff_contract["record_required"] = []
        with self.assertRaisesRegex(CONTRACT.ContractError, "must exactly match"):
            CONTRACT.derive_workstream_handoff_policy(tampered_brief)

        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, base, commit = create_repository(temporary_path)
            merge_brief = record_required_brief(base_commit=base)
            merge_candidate = handoff(merge_brief)
            brief_path, handoff_path = write_cli_inputs(
                temporary_path, merge_brief, merge_candidate
            )
            completed = run_gate(
                repository,
                brief_path,
                handoff_path,
                f"refs/tags/impl-save/F-{commit}",
            )
        self.assertEqual(2, completed.returncode)
        self.assertIn("missing_record_evidence", completed.stdout)

    def test_file_attribution_uses_diff_rows_not_card_scope(self) -> None:
        """Five cards cannot claim absent files; shared, deleted and renamed files stay visible."""

        with tempfile.TemporaryDirectory() as temporary:
            repository = Path(temporary) / "attribution"
            repository.mkdir()
            git(repository, "init", "-q", "-b", "main")
            git(repository, "config", "user.email", "contract@example.test")
            git(repository, "config", "user.name", "Contract Test")
            for path in (
                "alpha.py",
                "beta.py",
                "shared.py",
                "renamed-old.py",
                "removed.py",
                "untouched.py",
            ):
                (repository / path).write_text("base\n", encoding="utf-8")
            git(repository, "add", ".")
            git(repository, "commit", "-qm", "base")
            base = git(repository, "rev-parse", "HEAD").stdout.strip()

            (repository / "alpha.py").write_text("changed\n", encoding="utf-8")
            (repository / "beta.py").write_text("changed\n", encoding="utf-8")
            (repository / "shared.py").write_text("changed\n", encoding="utf-8")
            git(repository, "mv", "renamed-old.py", "renamed-new.py")
            (repository / "removed.py").unlink()
            (repository / "unclaimed.py").write_text("new\n", encoding="utf-8")
            bookkeeping = repository / ".review-lineage" / "v4" / "events"
            bookkeeping.mkdir(parents=True)
            (bookkeeping / "evt.json").write_text("legacy\n", encoding="utf-8")
            git(repository, "add", "-A")
            git(repository, "commit", "-qm", "agent")
            result = git(repository, "rev-parse", "HEAD").stdout.strip()
            raw_diff = subprocess.run(
                [
                    "git",
                    "diff",
                    "--no-ext-diff",
                    "--name-only",
                    "-z",
                    "--no-renames",
                    base,
                    result,
                ],
                cwd=repository,
                capture_output=True,
                check=True,
            ).stdout
            changed = sorted(
                entry.decode("utf-8") for entry in raw_diff[:-1].split(b"\x00") if entry
            )

        matrix = CONTRACT.derive_attempt_file_attribution(
            "attempt_attribution_fixture",
            changed,
            [
                {"card_id": "IMPL-1", "ownership": ["alpha.py", "shared.py"]},
                {"card_id": "IMPL-2", "ownership": ["beta.py", "shared.py"]},
                {
                    "card_id": "IMPL-3",
                    "ownership": ["renamed-new.py", "renamed-old.py"],
                },
                {"card_id": "IMPL-4", "ownership": ["removed.py"]},
                {"card_id": "IMPL-5", "ownership": ["untouched.py"]},
            ],
            owned_scope=[
                "alpha.py",
                "beta.py",
                "removed.py",
                "renamed-new.py",
                "renamed-old.py",
                "shared.py",
                "unclaimed.py",
                "untouched.py",
            ],
            approved_restoration_files=[],
        )
        self.assertEqual(CONTRACT.ATTEMPT_FILE_ATTRIBUTION_SCHEMA, matrix["schema"])
        self.assertEqual(
            [
                {"card_id": "IMPL-1", "files": ["alpha.py", "shared.py"]},
                {"card_id": "IMPL-2", "files": ["beta.py", "shared.py"]},
                {
                    "card_id": "IMPL-3",
                    "files": ["renamed-new.py", "renamed-old.py"],
                },
                {"card_id": "IMPL-4", "files": ["removed.py"]},
                {"card_id": "IMPL-5", "files": []},
            ],
            matrix["card_rows"],
        )
        self.assertEqual(
            [{"path": "shared.py", "card_ids": ["IMPL-1", "IMPL-2"]}],
            matrix["shared_files"],
        )
        self.assertEqual(["unclaimed.py"], matrix["unclaimed_files"])
        self.assertEqual([], matrix["approved_restoration_files"])
        self.assertEqual(
            [".review-lineage/v4/events/evt.json"],
            matrix["excluded_graph_bookkeeping_files"],
        )

    def test_cross_file_and_ownership_restoration_boundaries_are_strict(self) -> None:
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

        brief = worker_brief()
        candidate = handoff(brief)
        candidate["ownership_result"] = {
            "status": "build_import_restoration",
            "collisions": [
                {
                    "path": "bootstrap.py",
                    "failure_kind": "import",
                    "failure": "Import failed after the owned edit.",
                    "edit": "Restore the missing import only.",
                }
            ],
        }
        accepted = CONTRACT.validate_workstream_handoff(
            brief, candidate, ["bootstrap.py", "owned.py"]
        )
        self.assertEqual("accepted", accepted["status"])

        candidate["ownership_result"] = {"status": "clean", "collisions": []}
        self.assert_refused(
            brief,
            candidate,
            ["bootstrap.py", "owned.py"],
            "changed_files[0]: ownership_collision",
        )

        candidate = handoff(brief)
        candidate["ownership_result"] = {
            "status": "build_import_restoration",
            "collisions": [
                {
                    "path": "bootstrap.py",
                    "failure_kind": "format",
                    "failure": "Style differs.",
                    "edit": "Change formatting.",
                }
            ],
        }
        self.assert_refused(
            brief,
            candidate,
            ["bootstrap.py", "owned.py"],
            "ownership_collision: must be build or import",
        )

    def test_raw_git_path_spelling_is_not_normalized_before_scope_comparison(
        self,
    ) -> None:
        brief = worker_brief(ownership=["é.py"])
        candidate = handoff(brief)
        self.assert_refused(
            brief,
            candidate,
            ["e\u0301.py"],
            "changed_files[0]: ownership_collision",
        )

    def test_real_git_gate_accepts_only_an_explicit_protected_tag_and_actual_diff(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, base, commit = create_repository(temporary_path)
            brief = worker_brief(base_commit=base)
            candidate = handoff(brief)
            brief_path, handoff_path = write_cli_inputs(
                temporary_path, brief, candidate
            )
            before = git(repository, "status", "--porcelain").stdout
            completed = run_gate(
                repository,
                brief_path,
                handoff_path,
                f"refs/tags/impl-save/F-{commit}",
            )
            after = git(repository, "status", "--porcelain").stdout
            raw_commit = run_gate(repository, brief_path, handoff_path, commit)
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)
        self.assertEqual(before, after)
        accepted = json.loads(completed.stdout)
        self.assertEqual("accepted", accepted["status"])
        self.assertEqual(commit, accepted["protected_commit"])
        self.assertEqual(["owned.py"], accepted["changed_files"])
        attribution = accepted["file_attribution"]
        self.assertEqual(
            CONTRACT.ATTEMPT_FILE_ATTRIBUTION_SCHEMA, attribution["schema"]
        )
        self.assertEqual(
            [{"card_id": "IMPL-7", "files": ["owned.py"]}],
            attribution["card_rows"],
        )
        self.assertEqual([], attribution["unclaimed_files"])
        self.assertEqual(2, raw_commit.returncode)
        self.assertIn("explicit refs/tags", raw_commit.stdout)

    def test_real_git_gate_refuses_extra_file_stale_base_and_noncanonical_brief(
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
            extra = run_gate(
                repository, brief_path, handoff_path, f"refs/tags/impl-save/F-{commit}"
            )
            brief_path.write_text(json.dumps(brief, indent=2), encoding="utf-8")
            noncanonical = run_gate(
                repository, brief_path, handoff_path, f"refs/tags/impl-save/F-{commit}"
            )

        self.assertEqual(2, extra.returncode)
        self.assertIn("ownership_collision", extra.stdout)
        self.assertIn("outside.py", extra.stdout)
        self.assertEqual(2, noncanonical.returncode)
        self.assertIn("brief_mismatch", noncanonical.stdout)

        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, _base, commit = create_repository(temporary_path)
            other = temporary_path / "other"
            other.mkdir()
            git(other, "init", "-q", "-b", "main")
            git(other, "config", "user.email", "contract@example.test")
            git(other, "config", "user.name", "Contract Test")
            (other / "seed.py").write_text("seed\n", encoding="utf-8")
            git(other, "add", "seed.py")
            git(other, "commit", "-qm", "unrelated base")
            unrelated = git(other, "rev-parse", "HEAD").stdout.strip()
            brief = worker_brief(base_commit=unrelated)
            candidate = handoff(brief)
            brief_path, handoff_path = write_cli_inputs(
                temporary_path, brief, candidate
            )
            stale = run_gate(
                repository, brief_path, handoff_path, f"refs/tags/impl-save/F-{commit}"
            )
        self.assertEqual(2, stale.returncode)
        self.assertIn("stale_base", stale.stdout)

    def test_real_git_gate_refuses_a_serial_foreign_delta_before_ownership(
        self,
    ) -> None:
        """A second worker cannot inherit a sibling's diff from the common base."""

        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, base, _own_commit = create_repository(temporary_path)
            git(repository, "checkout", "-q", "-B", "serial", base)
            (repository / "foreign.py").write_text("sibling work\n", encoding="utf-8")
            git(repository, "add", "foreign.py")
            git(repository, "commit", "-qm", "sibling worker")
            (repository / "owned.py").write_text("current worker\n", encoding="utf-8")
            git(repository, "add", "owned.py")
            git(repository, "commit", "-qm", "serial worker")
            commit = git(repository, "rev-parse", "HEAD").stdout.strip()
            git(repository, "tag", f"impl-save/F-{commit}", commit)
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
        self.assertEqual(
            {
                "status": "refused",
                "reason": (
                    "repository.diff: serial_base_contamination: protected commit "
                    "spans 2 commits from the canonical worker-brief base and its "
                    "base-to-result diff contains foreign.py outside canonical worker "
                    "ownership; re-run the worker on an isolated ref from the exact "
                    "canonical worker-brief base. Do not reclassify foreign paths as "
                    "unclaimed_files."
                ),
            },
            json.loads(completed.stdout),
        )

    def test_real_git_gate_accepts_an_isolated_sibling_ref(self) -> None:
        """A sibling branch's foreign work is not part of this worker's range."""

        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, base, commit = create_repository(temporary_path)
            git(repository, "checkout", "-qb", "foreign-sibling", base)
            (repository / "foreign.py").write_text("sibling work\n", encoding="utf-8")
            git(repository, "add", "foreign.py")
            git(repository, "commit", "-qm", "sibling worker")
            git(repository, "checkout", "-q", "main")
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
        self.assertEqual("accepted", json.loads(completed.stdout)["status"])

    def test_real_git_gate_keeps_an_owned_unclaimed_file_visible(self) -> None:
        """Unclaimed is legal only inside the workstream, never a foreign-diff escape."""

        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, base, _first_commit = create_repository(
                temporary_path,
                owned_path="owned/card.py",
            )
            (repository / "owned" / "unclaimed.py").write_text(
                "owned but no card\n", encoding="utf-8"
            )
            git(repository, "add", "owned/unclaimed.py")
            git(repository, "commit", "-qm", "owned unclaimed work")
            commit = git(repository, "rev-parse", "HEAD").stdout.strip()
            git(repository, "tag", f"impl-save/F-{commit}", commit)
            request = worker_request(base_commit=base, ownership=["owned"])
            cards = request["cards"]
            assert isinstance(cards, list)
            card = cards[0]
            assert isinstance(card, dict)
            card["ownership"] = ["owned/card.py"]
            brief = CONTRACT.compile_worker_brief(request)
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
        attribution = json.loads(completed.stdout)["file_attribution"]
        self.assertEqual(["owned/unclaimed.py"], attribution["unclaimed_files"])
        self.assertEqual(
            [{"card_id": "IMPL-7", "files": ["owned/card.py"]}],
            attribution["card_rows"],
        )

    def test_real_git_gate_accepts_legal_multi_commit_owned_work(self) -> None:
        """The topology guard permits a worker's own multi-commit range."""

        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, base, _first_commit = create_repository(temporary_path)
            (repository / "owned.py").write_text(
                "second owned change\n", encoding="utf-8"
            )
            git(repository, "add", "owned.py")
            git(repository, "commit", "-qm", "second owned change")
            commit = git(repository, "rev-parse", "HEAD").stdout.strip()
            git(repository, "tag", f"impl-save/F-{commit}", commit)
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
        self.assertEqual("accepted", json.loads(completed.stdout)["status"])

    def test_real_git_gate_accepts_serial_valid_import_restoration(self) -> None:
        """A documented import restoration remains visible but is not unclaimed."""

        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, base, _first_commit = create_repository(temporary_path)
            (repository / "bootstrap.py").write_text(
                "restored import\n", encoding="utf-8"
            )
            git(repository, "add", "bootstrap.py")
            git(repository, "commit", "-qm", "restore required import")
            commit = git(repository, "rev-parse", "HEAD").stdout.strip()
            git(repository, "tag", f"impl-save/F-{commit}", commit)
            brief = worker_brief(base_commit=base)
            candidate = handoff(brief)
            candidate["ownership_result"] = {
                "status": "build_import_restoration",
                "collisions": [
                    {
                        "path": "bootstrap.py",
                        "failure_kind": "import",
                        "failure": "The owned change requires this import module.",
                        "edit": "Restore the missing import module only.",
                    }
                ],
            }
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
        attribution = json.loads(completed.stdout)["file_attribution"]
        self.assertEqual([], attribution["unclaimed_files"])
        self.assertEqual(["bootstrap.py"], attribution["approved_restoration_files"])
        reconciliation = attribution["reconciliation"]
        self.assertEqual(["owned.py"], reconciliation["claimed_files"])
        self.assertEqual([], reconciliation["unclaimed_files"])
        self.assertEqual(["bootstrap.py"], reconciliation["approved_restoration_files"])

    def test_worker_brief_cli_writes_the_canonical_digest_source(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            repository = directory / "repository"
            repository.mkdir()
            request_path = directory / "request.json"
            output_path = directory / "canonical-worker-brief.json"
            request_path.write_text(json.dumps(worker_request()), encoding="utf-8")
            completed = subprocess.run(
                [
                    sys.executable,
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

    def test_gate_ignores_poisoned_git_environment_and_path(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            attacker, base, commit = create_repository(
                temporary_path, repository_name="attacker"
            )
            target, _, _ = create_repository(
                temporary_path,
                repository_name="target",
                content_marker="target",
            )
            brief = worker_brief(base_commit=base)
            candidate = handoff(brief)
            brief_path, handoff_path = write_cli_inputs(
                temporary_path, brief, candidate
            )
            poisoned_bin = temporary_path / "poisoned-bin"
            poisoned_bin.mkdir()
            fake_git = poisoned_bin / "git"
            fake_git.write_text("#!/bin/sh\nexit 71\n", encoding="utf-8")
            fake_git.chmod(0o755)
            environment = os.environ.copy()
            environment.update(
                {
                    "PATH": str(poisoned_bin),
                    "GIT_DIR": str(attacker / ".git"),
                    "GIT_WORK_TREE": str(attacker),
                    "GIT_OBJECT_DIRECTORY": str(attacker / ".git" / "objects"),
                }
            )
            completed = run_gate(
                target,
                brief_path,
                handoff_path,
                f"refs/tags/impl-save/F-{commit}",
                environment=environment,
            )
        self.assertEqual(2, completed.returncode)
        self.assertIn("protected_ref: unavailable", completed.stdout)

    def test_gate_ignores_local_replacements_and_grafts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, base, commit = create_replacement_repository(temporary_path)
            brief = worker_brief(base_commit=base)
            candidate = handoff(brief)
            brief_path, handoff_path = write_cli_inputs(
                temporary_path, brief, candidate
            )
            replacement = run_gate(
                repository,
                brief_path,
                handoff_path,
                f"refs/tags/impl-save/F-{commit}",
            )
        self.assertEqual(2, replacement.returncode)
        self.assertIn("ownership_collision", replacement.stdout)
        self.assertIn("outside.py", replacement.stdout)

        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            repository, base, commit = create_graft_repository(temporary_path)
            self.assertEqual(
                0,
                git(repository, "merge-base", "--is-ancestor", base, commit).returncode,
            )
            brief = worker_brief(base_commit=base)
            candidate = handoff(brief)
            brief_path, handoff_path = write_cli_inputs(
                temporary_path, brief, candidate
            )
            graft = run_gate(
                repository,
                brief_path,
                handoff_path,
                f"refs/tags/impl-save/F-{commit}",
            )
        self.assertEqual(2, graft.returncode)
        self.assertIn("stale_base", graft.stdout)

    def test_gate_refuses_gitfile_symlink_and_commondir_indirection(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            source, base, commit = create_repository(
                temporary_path, repository_name="source"
            )
            brief = worker_brief(base_commit=base)
            candidate = handoff(brief)
            brief_path, handoff_path = write_cli_inputs(
                temporary_path, brief, candidate
            )
            cases: list[tuple[str, Path, str]] = []
            gitfile = temporary_path / "gitfile"
            gitfile.mkdir()
            (gitfile / ".git").write_text(
                f"gitdir: {source / '.git'}\n", encoding="utf-8"
            )
            cases.append(("gitfile", gitfile, "gitfile_unsupported"))
            symlink = temporary_path / "symlink"
            symlink.mkdir()
            (symlink / ".git").symlink_to(source / ".git", target_is_directory=True)
            cases.append(("symlink", symlink, "must not be a symlink"))
            common, _, _ = create_repository(temporary_path, repository_name="common")
            (common / ".git" / "commondir").write_text(
                str(source / ".git"), encoding="utf-8"
            )
            cases.append(("commondir", common, "common_git_dir_unsupported"))
            for name, repository, reason in cases:
                with self.subTest(name=name):
                    completed = run_gate(
                        repository,
                        brief_path,
                        handoff_path,
                        f"refs/tags/impl-save/F-{commit}",
                    )
                    self.assertEqual(2, completed.returncode)
                    self.assertIn(reason, completed.stdout)

    def test_gate_documentation_places_the_read_only_gate_before_coordination(
        self,
    ) -> None:
        dispatch = DISPATCH.read_text(encoding="utf-8")
        gate = dispatch.index("**Handoff record gate — before merge coordination.**")
        ancestry = dispatch.index("**Before each pick, verify the commit's base.**")
        gate_text = dispatch[gate:ancestry]
        self.assertLess(gate, ancestry)
        self.assertIn("--repository", gate_text)
        self.assertIn("--worker-brief", gate_text)
        self.assertIn("--protected-ref", gate_text)
        self.assertNotIn("--policy", gate_text)
        self.assertNotIn("--changed-files", gate_text)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
