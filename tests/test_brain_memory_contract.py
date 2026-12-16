"""Contract tests for the read-only brain-memory session linter.

`doctor.sh` resolves its vault only from a brain-memory `config.json` under the
target home. These tests build a throwaway home whose config points at a fixture
vault and pass it via `--target-home`, so nothing here reads or writes the
operator's real config or the real Obsidian vault.

What the fixtures pin down: the contract number and its cutover come from the
vault's own `AI/Sessions/__manifest.md`, notes stamped before the cutover are
never validated, and post-cutover notes are checked against whatever version the
manifest declares — including a version this linter does not implement, which
must warn instead of failing.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

import yaml

from tests.gate_scope import assertion_subject
from typing import Any, NamedTuple


ROOT = Path(__file__).resolve().parents[1]
DOCTOR = ROOT / "brain-memory" / "setup" / "doctor.sh"
SESSION_QUALITY = ROOT / "brain-memory" / "setup" / "session_quality.py"
PROFILE = ROOT / "brain-memory" / "setup" / "profile.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "brain-memory"
CUTOVER = "2026-07-24-1720"


def isolated_yaml_python() -> str:
    candidates = [Path(sys.executable)]
    for parent in Path(yaml.__file__).resolve().parents:
        candidates.extend((parent / "bin" / "python3", parent / "bin" / "python"))
    for candidate in candidates:
        if (
            candidate.is_file()
            and subprocess.run(
                [
                    str(candidate),
                    "-I",
                    "-c",
                    "import yaml; assert hasattr(yaml, 'SafeLoader')",
                ],
                capture_output=True,
                text=True,
                check=False,
            ).returncode
            == 0
        ):
            return str(candidate)
    raise RuntimeError("tests could not find an isolated PyYAML runtime")


ISOLATED_YAML_PYTHON = isolated_yaml_python()


class BrainMemoryContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("jq") is None:
            raise unittest.SkipTest("doctor.sh needs jq")
        if shutil.which("bash") is None:
            raise unittest.SkipTest("doctor.sh needs bash")

    def run_doctor(
        self, vault: str, *args: str, installed_agents: tuple[str, ...] = ()
    ) -> subprocess.CompletedProcess[str]:
        """Run the session linter against a fixture vault in a throwaway home."""
        vault_root = FIXTURES / vault
        self.assertTrue(vault_root.is_dir(), f"missing fixture vault: {vault_root}")
        with tempfile.TemporaryDirectory() as home:
            config_dir = Path(home) / ".config" / "brain-memory"
            config_dir.mkdir(parents=True)
            (config_dir / "config.json").write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "vault_root": str(vault_root),
                        "installed_agents": list(installed_agents),
                        "mcp_configured": False,
                        "brain_memory_session_quality_python": ISOLATED_YAML_PYTHON,
                    }
                ),
                encoding="utf-8",
            )
            return subprocess.run(
                [
                    "bash",
                    str(DOCTOR),
                    "--target-home",
                    home,
                    "--session-quality",
                    *args,
                ],
                capture_output=True,
                text=True,
                check=False,
            )

    @staticmethod
    def lines(output: str, prefix: str) -> list[str]:
        return [line for line in output.splitlines() if line.startswith(prefix)]

    @staticmethod
    def frontmatter_lines(note: Path) -> list[str]:
        """Lines strictly between the opening and closing `---` delimiters.

        Mirrors doctor.sh's own `frontmatter_block` boundary (the first line
        must be exactly `---`; the block ends at the next line that is
        exactly `---`), so a test can assert a fixture fact — a field is
        genuinely inside frontmatter, not just somewhere in the note —
        independently of running the linter.
        """
        all_lines = note.read_text(encoding="utf-8").splitlines()
        if not all_lines or all_lines[0] != "---":
            return []
        end = all_lines.index("---", 1)
        return all_lines[1:end]

    def assert_unmentioned(self, output: str, stem: str) -> None:
        mentions = [line for line in output.splitlines() if stem in line]
        self.assertEqual(mentions, [], f"{stem} should draw no linter output")

    def assert_failed_with(self, output: str, stem: str, fragment: str) -> None:
        matching = [
            line
            for line in self.lines(output, "FAIL")
            if stem in line and fragment in line
        ]
        self.assertTrue(
            matching,
            f"expected a FAIL for {stem} containing {fragment!r}; got:\n{output}",
        )

    # --- contract 3 vault ---------------------------------------------------

    def test_pre_cutover_note_is_reported_as_historical_not_failed(self) -> None:
        result = self.run_doctor("contract3-vault")
        # The fixture note deliberately lacks `artifacts:` and the routing
        # table — exactly the two real-vault failures the regression produced.
        self.assert_unmentioned(result.stdout, "2026-07-19-0900")
        self.assertIn(f"wpisów sprzed {CUTOVER} jest historycznych", result.stdout)

    def test_valid_post_cutover_v3_note_passes(self) -> None:
        result = self.run_doctor("contract3-vault")
        self.assert_unmentioned(result.stdout, "2026-07-25-1000")

    def test_post_cutover_note_on_the_old_contract_fails(self) -> None:
        result = self.run_doctor("contract3-vault")
        self.assert_failed_with(
            result.stdout, "2026-07-25-1100", "oczekiwany jest session_contract: 3"
        )

    def test_v3_note_without_routing_table_fails(self) -> None:
        result = self.run_doctor("contract3-vault")
        self.assert_failed_with(
            result.stdout, "2026-07-25-1200", "brak ## Routing pamięci"
        )

    def test_disallowed_record_type_delivery_state_pair_fails(self) -> None:
        result = self.run_doctor("contract3-vault")
        self.assert_failed_with(result.stdout, "2026-07-25-1300", "niedozwolona para")

    def test_delivery_record_without_provenance_section_fails(self) -> None:
        result = self.run_doctor("contract3-vault")
        self.assert_failed_with(
            result.stdout, "2026-07-25-1400", "## Stan wykonania i provenance"
        )

    def test_non_empty_artifacts_without_output_section_fails(self) -> None:
        result = self.run_doctor("contract3-vault")
        self.assert_failed_with(result.stdout, "2026-07-25-1500", "## Co powstało")

    def test_contract3_vault_exits_non_zero_and_reads_the_manifest_version(
        self,
    ) -> None:
        result = self.run_doctor("contract3-vault")
        self.assertIn("sesje: manifest deklaruje session_contract: 3", result.stdout)
        self.assertIn(f"okno walidacji kontraktu 3 od {CUTOVER}", result.stdout)
        self.assertEqual(result.returncode, 1)
        # Exactly the five invalid post-cutover notes plus the one still on the
        # old contract fail; a note may raise more than one row (the missing
        # routing table is both a missing heading and a missing row).
        failing = {
            line[len("FAIL sesja ") :][:15]
            for line in self.lines(result.stdout, "FAIL")
        }
        self.assertEqual(
            failing,
            {
                "2026-07-25-1100",
                "2026-07-25-1200",
                "2026-07-25-1300",
                "2026-07-25-1400",
                "2026-07-25-1500",
                "2026-07-25-1600",
            },
        )

    def test_doctor_exact_note_selection_does_not_validate_sibling_receipts(
        self,
    ) -> None:
        selected = "2026-07-25-1000-claude-poprawna-v3.md"
        result = self.run_doctor("contract3-vault", "--note", selected)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"zakres jednego wpisu {selected}", result.stdout)
        self.assert_unmentioned(result.stdout, "2026-07-25-1200")
        result = self.run_doctor(
            "contract3-vault", "--note", selected, installed_agents=("codex",)
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("handler SessionStart", result.stdout)
        full_health = self.run_doctor("contract3-vault", installed_agents=("codex",))
        self.assertEqual(
            full_health.returncode, 1, full_health.stdout + full_health.stderr
        )
        self.assertIn("FAIL handler SessionStart", full_health.stdout)
        result = self.run_doctor("contract3-vault", "--note", "missing.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("existing session basename", result.stdout)

    def test_since_narrows_the_window_above_the_cutover(self) -> None:
        result = self.run_doctor("contract3-vault", "--since", "2026-07-25-1150")
        self.assertIn("okno walidacji kontraktu 3 od 2026-07-25-1150", result.stdout)
        # Now historical relative to the narrowed window.
        self.assert_unmentioned(result.stdout, "2026-07-25-1100")
        # Still inside the window.
        self.assert_failed_with(
            result.stdout, "2026-07-25-1200", "brak ## Routing pamięci"
        )

    # --- other declared contracts -------------------------------------------

    def test_vault_on_contract_2_is_validated_against_2(self) -> None:
        result = self.run_doctor("contract2-vault")
        self.assertIn("sesje: manifest deklaruje session_contract: 2", result.stdout)
        self.assertEqual(self.lines(result.stdout, "FAIL"), [])
        self.assertEqual(result.returncode, 0)

    def test_unmatched_session_filenames_draw_a_warning_not_silent_zero(
        self,
    ) -> None:
        """CR-46: a conforming note named outside the glob must not vanish.

        `notatka-poza-glob.md` in the fixture is content-conforming but its
        filename never matches `????-??-??-????-*.md`, so the sweep still
        reports "sprawdzono 0 wpisów" — the point is that it must now also
        WARN about the skip, naming the count, and that count must exclude
        `__manifest.md` (a depth-1 *.md that never matches the glob either,
        in this fixture and in the real vault).
        """
        result = self.run_doctor("unmatched-notes-vault")
        self.assertIn("sesje: sprawdzono 0 wpisów", result.stdout)
        skip_warnings = [
            line for line in self.lines(result.stdout, "WARN") if "pominięto" in line
        ]
        self.assertTrue(
            skip_warnings,
            f"expected a WARN naming skipped *.md files; got:\n{result.stdout}",
        )
        # Exactly 1, not 2: the count must exclude __manifest.md, which sits
        # in the same directory and never matches the glob either.
        for line in skip_warnings:
            with self.subTest(line=line):
                self.assertIn("pominięto 1 plik", line)
        self.assertEqual(self.lines(result.stdout, "FAIL"), [])
        self.assertEqual(result.returncode, 0)

    def test_unknown_contract_warns_and_skips_instead_of_failing(self) -> None:
        result = self.run_doctor("unknown-contract-vault")
        warnings = [
            line
            for line in self.lines(result.stdout, "WARN")
            if "session_contract: 99" in line
        ]
        self.assertTrue(
            warnings, f"expected a warning naming 99; got:\n{result.stdout}"
        )
        self.assertEqual(self.lines(result.stdout, "FAIL"), [])
        self.assertEqual(result.returncode, 0)

    # --- required-field validation respects frontmatter boundaries -----------

    def test_required_field_in_body_but_not_frontmatter_fails(self) -> None:
        """Verify that required-field checks are scoped to frontmatter only.

        A note whose body contains 'outcome: done' but whose frontmatter lacks
        the outcome field should fail the linter (not pass due to a body match).
        """
        result = self.run_doctor("contract3-vault")
        self.assert_failed_with(
            result.stdout, "2026-07-25-1600", "brak lub niepoprawne pole"
        )

    def test_required_field_in_frontmatter_passes(self) -> None:
        """Pin the positive direction by name, mirroring the negative test above.

        `2026-07-25-1000-claude-poprawna-v3.md` carries `outcome: done` inside
        its frontmatter block, not merely somewhere in the note. Assert both
        halves: the field is genuinely in frontmatter, and the linter draws no
        output for the note — so this direction is pinned explicitly instead
        of being inherited incidentally from test_valid_post_cutover_v3_note_passes.
        """
        note = (
            FIXTURES
            / "contract3-vault"
            / "AI"
            / "Sessions"
            / "2026-07-25-1000-claude-poprawna-v3.md"
        )
        self.assertIn("outcome: done", self.frontmatter_lines(note))
        result = self.run_doctor("contract3-vault")
        self.assert_unmentioned(result.stdout, "2026-07-25-1000")

    # --- the doctor delegates structured parsing to the shared reader -------

    @assertion_subject("prose-contract")
    def test_doctor_does_not_hardcode_a_contract_number_for_validation(self) -> None:
        text = DOCTOR.read_text(encoding="utf-8")
        self.assertIn('"$SESSION_QUALITY_PY" validate', text)
        self.assertNotIn("BASE_REQUIRED_FIELDS", text)
        self.assertNotIn("frontmatter_value", text)

    # --- CR-47: one YAML parse owns every field ------------------------------

    @assertion_subject("prose-contract")
    def test_validate_session_reads_frontmatter_once_not_per_field(self) -> None:
        """The read-once rewrite's own contract, stated verbatim in its DoD:
        this construct re-read and re-parsed the note once per required
        field (13 base, 4 more on contract 3) — its absence is what the
        awk-invocation drop (117 -> 17 on the same 5-note fixture, measured
        with the awk-counting shim from the guide's own reading command)
        actually depends on.
        """
        doctor = DOCTOR.read_text(encoding="utf-8")
        reader = SESSION_QUALITY.read_text(encoding="utf-8")
        self.assertNotIn("frontmatter_block", doctor)
        self.assertIn("yaml.load(block, Loader=UniqueKeySafeLoader)", reader)
        self.assertEqual(
            reader.count("yaml.load(block, Loader=UniqueKeySafeLoader)"), 1
        )


class SessionQualityBehaviourTests(unittest.TestCase):
    """Behavioral controls for the public structured reader and retriever."""

    MANIFEST = """---
type: ai-memory
session_contract: 3
session_contract_cutover: 2026-01-01-0000
---
"""

    @staticmethod
    def note(
        *,
        topic: str = "fixture answer",
        provenance: list[str] | None = None,
        block_lists: bool = False,
        supersedes: list[str] | None = None,
        reused_refs: list[str] | None = None,
        reuse_effect: str | None = None,
    ) -> str:
        def rendered(values: list[str]) -> str:
            if block_lists and values:
                return "\n" + "\n".join(f"  - {json.dumps(value)}" for value in values)
            return json.dumps(values)

        fields = [
            "type: ai-session",
            "session_contract: 3",
            'date: "2026-09-10"',
            'occurred_at: "2026-09-10T12:00:00+02:00"',
            'recorded_at: "2026-09-10T12:00:00+02:00"',
            "tool: codex",
            "capture: manual",
            f"topic: {json.dumps(topic)}",
            "outcome: done",
            "record_type: verification",
            "delivery_state: verified",
            f"semantic_summary: {json.dumps(topic + ' current evidence')}",
            f"retrieval: {rendered(topic.split())}",
            "artifacts: []",
            "source_refs: []",
            f"provenance_refs: {rendered(provenance or [])}",
            "canonical_files: []",
            "decision_ids: []",
        ]
        if supersedes is not None:
            fields.append(f"supersedes: {rendered(supersedes)}")
        if reused_refs is not None:
            fields.append(f"reused_refs: {rendered(reused_refs)}")
        if reuse_effect is not None:
            fields.append(f"reuse_effect: {json.dumps(reuse_effect)}")
        return (
            "---\n"
            + "\n".join(fields)
            + "\n---\n\n## Cel\nTest.\n\n## Co ustalono\n- Wynik.\n\n"
            "## Stan wykonania i provenance\n\n| Rola | Ref | Stan | Co |\n"
            "|---|---|---|---|\n| verify | fixture | verified | test |\n\n"
            "## Routing pamięci\n\n| Element | Typ | Miejsce | Akcja |\n"
            "|---|---|---|---|\n| fixture | fakt | session-only | zachowano |\n"
        )

    def make_vault(self, root: Path, notes: dict[str, str]) -> Path:
        vault = root / "vault"
        sessions = vault / "AI" / "Sessions"
        sessions.mkdir(parents=True)
        (vault / "AI" / "__manifest.md").write_text("# fixture\n", encoding="utf-8")
        (sessions / "__manifest.md").write_text(self.MANIFEST, encoding="utf-8")
        for name, text in notes.items():
            (sessions / name).write_text(text, encoding="utf-8")
        return vault

    def run_cli(
        self, command: str, vault: Path | None = None, *args: str
    ) -> tuple[subprocess.CompletedProcess[str], dict[str, Any]]:
        argv = ["python3", str(SESSION_QUALITY), command]
        if vault is not None:
            argv.extend(("--vault", str(vault)))
        argv.extend(args)
        result = subprocess.run(argv, capture_output=True, text=True, check=False)
        return result, json.loads(result.stdout)

    @staticmethod
    def git_repo(root: Path) -> tuple[Path, str]:
        repo = root / "repo"
        repo.mkdir()
        subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
        subprocess.run(
            ["git", "-C", str(repo), "config", "user.email", "fixture@example.invalid"],
            check=True,
        )
        subprocess.run(
            ["git", "-C", str(repo), "config", "user.name", "Fixture"], check=True
        )
        (repo / "docs").mkdir()
        (repo / "docs" / "report.md").write_text("# report\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "docs/report.md"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-qm", "fixture"], check=True)
        commit = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        return repo, commit

    def test_block_and_flow_yaml_parse_but_malformed_duplicate_and_bad_types_refuse(
        self,
    ) -> None:
        cases = {
            "flow": (self.note(), 0, 0),
            "block": (self.note(block_lists=True), 0, 0),
            "malformed": (
                self.note().replace('topic: "fixture answer"', "topic: [broken"),
                1,
                1,
            ),
            "duplicate": (
                self.note().replace(
                    'topic: "fixture answer"', "topic: first\ntopic: second"
                ),
                1,
                1,
            ),
            "bad-type": (
                self.note().replace(
                    'retrieval: ["fixture", "answer"]', "retrieval: fixture"
                ),
                1,
                0,
            ),
        }
        for label, (text, expected_exit, yaml_errors) in cases.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                vault = self.make_vault(
                    Path(directory), {"2026-09-10-1200-codex-fixture.md": text}
                )
                result, payload = self.run_cli("validate", vault)
                self.assertEqual(
                    result.returncode, expected_exit, result.stdout + result.stderr
                )
                counts = payload.get("counts", {})
                self.assertEqual(counts.get("yaml_errors", 0), yaml_errors)
                if label == "duplicate":
                    self.assertIn("duplicate key", result.stdout)
                if label == "bad-type":
                    self.assertIn("invalid-field", result.stdout)

    def test_exact_note_check_ignores_other_notes_but_refuses_bad_selection(
        self,
    ) -> None:
        good = "2026-09-10-1200-codex-good.md"
        bad = "2026-09-10-1201-codex-bad.md"
        old = "2025-12-01-1200-codex-old.md"
        broken = "---\ntopic: [broken\n---\n"
        with tempfile.TemporaryDirectory() as directory:
            vault = self.make_vault(
                Path(directory), {good: self.note(), bad: broken, old: broken}
            )
            result, payload = self.run_cli("validate", vault, "--note", good)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(payload["counts"]["session_files"], 1)
            self.assertNotIn(bad, result.stdout)
            self.assertNotIn(old, result.stdout)
            for name in (bad, old, "2026-09-10-1202-codex-missing.md", "../" + good):
                with self.subTest(name=name):
                    result, payload = self.run_cli("validate", vault, "--note", name)
                    self.assertEqual(
                        result.returncode, 1, result.stdout + result.stderr
                    )
                    self.assertIn(payload["status"], {"invalid", "blocked"})
            result, payload = self.run_cli("validate", vault)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertEqual(payload["counts"]["yaml_errors"], 2)

            (vault / "AI/Sessions" / bad).write_text(
                "---\ntopic: !!map [abc]\n---\n", encoding="utf-8"
            )
            result, payload = self.run_cli("validate", vault, "--note", bad)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertEqual(payload["counts"]["yaml_errors"], 1)
            self.assertIn(bad, result.stdout)
            self.assertIn("YAML mapping tag requires a mapping node", result.stdout)

    def test_since_retains_historical_yaml_diagnostics_without_failing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            vault = self.make_vault(
                Path(directory),
                {"2026-09-10-1200-codex-bad.md": "---\ntopic: [broken\n---\n"},
            )
            result, payload = self.run_cli(
                "validate", vault, "--since", "2099-01-01-0000"
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(payload["counts"]["yaml_errors"], 1)
            self.assertEqual(payload["counts"]["historical"], 1)
            self.assertEqual(payload["status"], "warning")
            self.assertTrue(
                all(issue["severity"] == "warn" for issue in payload["issues"])
            )

    def test_local_report_and_commit_are_verified_and_broken_evidence_is_distinct(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo, commit = self.git_repo(root)
            valid = f"verify:repo:fixture@{commit}:docs/report.md"
            vault = self.make_vault(
                root,
                {"2026-09-10-1200-codex-valid.md": self.note(provenance=[valid])},
            )
            result, payload = self.run_cli(
                "validate", vault, "--repo-root", f"fixture={repo}"
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            detail = payload["notes"][0]
            self.assertEqual(detail["provenance"]["state"], "supported")
            self.assertEqual(detail["effective_delivery_state"], "verified")

            (vault / "AI/Sessions/2026-09-10-1200-codex-valid.md").write_text(
                self.note(provenance=[f"change:repo:fixture@{commit}:docs"]),
                encoding="utf-8",
            )
            tree_change, tree_payload = self.run_cli(
                "validate", vault, "--repo-root", f"fixture={repo}"
            )
            self.assertEqual(tree_change.returncode, 0, tree_change.stdout)
            tree_detail = tree_payload["notes"][0]
            self.assertEqual(tree_detail["provenance"]["state"], "supported")
            self.assertEqual(
                tree_detail["provenance"]["refs"][0]["object_type"], "tree"
            )
            self.assertEqual(
                tree_detail["effective_delivery_state"], "verified-unresolved"
            )

            cases = {
                "missing-report": f"report:repo:fixture@{commit}:docs/missing.md",
                "invalid-git-object": f"report:repo:fixture@{'f' * 40}:docs/report.md",
            }
            for expected, reference in cases.items():
                with self.subTest(expected=expected):
                    (vault / "AI/Sessions/2026-09-10-1200-codex-valid.md").write_text(
                        self.note(provenance=[reference]), encoding="utf-8"
                    )
                    broken, broken_payload = self.run_cli(
                        "validate", vault, "--repo-root", f"fixture={repo}"
                    )
                    self.assertEqual(broken.returncode, 1, broken.stdout)
                    self.assertIn(expected, broken.stdout)
                    self.assertEqual(broken_payload["status"], "invalid")

    def test_doctor_through_an_installed_skill_symlink_reads_the_toolkit_repository(
        self,
    ) -> None:
        commit = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        name = "2026-09-10-1200-codex-installed.md"
        reference = f"change:repo:claude-skills@{commit}:brain-memory/setup/doctor.sh"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            vault = self.make_vault(root, {name: self.note(provenance=[reference])})
            skills = root / "skills"
            skills.mkdir()
            (skills / "brain-memory").symlink_to(ROOT / "brain-memory")
            config_dir = root / "home" / ".config" / "brain-memory"
            config_dir.mkdir(parents=True)
            (config_dir / "config.json").write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "vault_root": str(vault),
                        "installed_agents": [],
                        "mcp_configured": False,
                        "brain_memory_session_quality_python": ISOLATED_YAML_PYTHON,
                    }
                ),
                encoding="utf-8",
            )
            result = subprocess.run(
                [
                    "bash",
                    str(skills / "brain-memory" / "setup" / "doctor.sh"),
                    "--target-home",
                    str(root / "home"),
                    "--session-quality",
                    "--note",
                    name,
                ],
                capture_output=True,
                text=True,
                check=False,
            )
        failures = [
            line for line in result.stdout.splitlines() if line.startswith("FAIL")
        ]
        self.assertEqual(failures, [], result.stdout + result.stderr)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_object_existence_is_not_verified_delivery_without_a_verify_path(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / "repo"
            repo.mkdir()
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(repo),
                    "config",
                    "user.email",
                    "fixture@example.invalid",
                ],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(repo), "config", "user.name", "Fixture"], check=True
            )
            subprocess.run(
                ["git", "-C", str(repo), "commit", "--allow-empty", "-qm", "empty"],
                check=True,
            )
            commit = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
            vault = self.make_vault(
                root,
                {
                    "2026-09-10-1200-codex-control.md": self.note(
                        provenance=[f"verify:repo:control@{commit}"]
                    )
                },
            )
            missing_path, _ = self.run_cli(
                "validate", vault, "--repo-root", f"control={repo}"
            )
            self.assertEqual(missing_path.returncode, 1, missing_path.stdout)
            self.assertIn("missing-report-path", missing_path.stdout)

            (vault / "AI/Sessions/2026-09-10-1200-codex-control.md").write_text(
                self.note(provenance=[f"change:repo:control@{commit}"]),
                encoding="utf-8",
            )
            change_only, payload = self.run_cli(
                "validate", vault, "--repo-root", f"control={repo}"
            )
            self.assertEqual(change_only.returncode, 0, change_only.stdout)
            detail = payload["notes"][0]
            self.assertEqual(detail["provenance"]["state"], "supported")
            self.assertEqual(detail["delivery_binding"]["state"], "unresolved")
            self.assertEqual(detail["effective_delivery_state"], "verified-unresolved")

            (vault / "AI/Working-Agreement.md").write_text(
                "# local note\n", encoding="utf-8"
            )
            (vault / "AI/Sessions/2026-09-10-1200-codex-control.md").write_text(
                self.note(provenance=["vault:AI/Working-Agreement.md"]),
                encoding="utf-8",
            )
            vault_only, vault_payload = self.run_cli("validate", vault)
            self.assertEqual(vault_only.returncode, 0, vault_only.stdout)
            vault_detail = vault_payload["notes"][0]
            self.assertEqual(vault_detail["provenance"]["state"], "supported")
            self.assertEqual(vault_detail["delivery_binding"]["state"], "unresolved")
            self.assertEqual(
                vault_detail["effective_delivery_state"], "verified-unresolved"
            )

    def test_unavailable_repository_is_unresolved_not_verified(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _, commit = self.git_repo(root)
            vault = self.make_vault(
                root,
                {
                    "2026-09-10-1200-codex-unresolved.md": self.note(
                        provenance=[f"report:repo:elsewhere@{commit}:docs/report.md"]
                    )
                },
            )
            result, payload = self.run_cli("validate", vault)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            detail = payload["notes"][0]
            self.assertEqual(detail["provenance"]["state"], "unresolved")
            self.assertEqual(detail["effective_delivery_state"], "verified-unresolved")
            self.assertEqual(
                detail["provenance"]["refs"][0]["status"], "unresolved-repository"
            )
            missing_vault, missing_payload = self.run_cli(
                "validate", root / "does-not-exist"
            )
            self.assertEqual(missing_vault.returncode, 1)
            self.assertEqual(missing_payload["issues"][0]["code"], "vault-unavailable")

    def test_yaml_constructor_traversal_and_shell_ref_never_execute_or_escape(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo, commit = self.git_repo(root)
            sentinel = root / "executed"
            constructor = self.note().replace(
                'topic: "fixture answer"',
                f'topic: !!python/object/apply:os.system ["touch {sentinel}"]',
            )
            cases = {
                "constructor": constructor,
                "unsafe-path": self.note(
                    provenance=[f"report:repo:fixture@{commit}:../outside.md"]
                ),
                "unsafe-revision": self.note(
                    provenance=[
                        f"report:repo:fixture@$(touch${{IFS}}{sentinel}):docs/report.md"
                    ]
                ),
            }
            for label, text in cases.items():
                with self.subTest(label=label):
                    vault = self.make_vault(
                        root / label,
                        {"2026-09-10-1200-codex-hostile.md": text},
                    )
                    result, _ = self.run_cli(
                        "validate", vault, "--repo-root", f"fixture={repo}"
                    )
                    self.assertEqual(
                        result.returncode, 1, result.stdout + result.stderr
                    )
                    self.assertFalse(sentinel.exists())
            vault = self.make_vault(
                root / "symlink",
                {
                    "2026-09-10-1200-codex-hostile.md": self.note(
                        provenance=["vault:AI/outside-link.md"]
                    )
                },
            )
            (vault / "AI/outside-link.md").symlink_to(repo / "docs/report.md")
            escaped, _ = self.run_cli("validate", vault)
            self.assertEqual(escaped.returncode, 1, escaped.stdout + escaped.stderr)
            self.assertIn("unsafe-path", escaped.stdout)

    def test_bounded_retrieval_excludes_superseded_and_labels_unresolved(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo, commit = self.git_repo(root)
            old_name = "2026-06-01-1200-codex-release-answer.md"
            old_ref = f"AI/Sessions/{old_name}"
            notes = {
                old_name: self.note(
                    topic="permanent release gate answer",
                    provenance=[f"verify:repo:fixture@{commit}:docs/report.md"],
                ),
                "2026-09-10-1200-codex-current-answer.md": self.note(
                    topic="corrected current answer",
                    provenance=[f"verify:repo:fixture@{commit}:docs/report.md"],
                    supersedes=[old_ref],
                ),
                "2026-09-10-1300-codex-unresolved-answer.md": self.note(
                    topic="unavailable evidence answer",
                    provenance=[f"report:repo:missing@{commit}:docs/report.md"],
                ),
            }
            vault = self.make_vault(root, notes)
            (vault / "AI/Sessions/__index.md").write_text(
                "---\nkind: session-index\nnotes: 1\ngenerated: 2026-06-01\n---\nlarge body not read\n",
                encoding="utf-8",
            )
            (vault / "AI/Current-State.md").write_text(
                "---\nupdated: 2026-09-10\nsnapshot_date: 2026-08-02\n---\n",
                encoding="utf-8",
            )
            result, payload = self.run_cli(
                "retrieve",
                vault,
                "--query",
                "permanent release gate",
                "--max-results",
                "1",
                "--max-bytes",
                "4096",
                "--repo-root",
                f"fixture={repo}",
                # The fixture notes are dated; freshness is not this test's subject.
                "--stale-days",
                "3650",
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(len(payload["active_answers"]), 1)
            self.assertEqual(
                payload["active_answers"][0]["answer_status"], "current-supported"
            )
            self.assertEqual(
                payload["active_answers"][0]["match_route"], "supersession"
            )
            self.assertEqual(
                [item["ref"] for item in payload["excluded_superseded"]],
                [f"vault:{old_ref}"],
            )
            self.assertEqual(payload["index"]["state"], "stale")
            self.assertEqual(payload["index"]["note_drift"], 2)
            self.assertFalse(payload["index"]["body_read"])
            self.assertLessEqual(payload["limits"]["returned_content_bytes"], 4096)

            _, unresolved = self.run_cli(
                "retrieve",
                vault,
                "--query",
                "unavailable evidence",
                "--max-results",
                "1",
                "--stale-days",
                "3650",
            )
            self.assertEqual(
                unresolved["active_answers"][0]["answer_status"],
                "current-unresolved",
            )

    def test_retrieval_budget_counts_actual_answer_objects_and_oversized_metadata(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            notes = {
                "2026-09-10-1200-codex-large-topic.md": self.note(
                    topic="budgetprobe " + "x" * 10_000
                ),
                "2026-09-10-1300-codex-large-summary.md": self.note(
                    topic="budgetprobe summary"
                ).replace(
                    'semantic_summary: "budgetprobe summary current evidence"',
                    "semantic_summary: " + json.dumps('zażółć \\"\n' * 1000),
                ),
            }
            vault = self.make_vault(Path(directory), notes)
            for budget in (256, 4096, 12000):
                with self.subTest(budget=budget):
                    result, payload = self.run_cli(
                        "retrieve",
                        vault,
                        "--query",
                        "budgetprobe",
                        "--max-bytes",
                        str(budget),
                    )
                    self.assertEqual(
                        result.returncode, 0, result.stdout + result.stderr
                    )
                    answers = payload["active_answers"] + payload["excluded_superseded"]
                    actual = sum(
                        len(
                            json.dumps(
                                item, ensure_ascii=False, separators=(",", ":")
                            ).encode()
                        )
                        for item in answers
                    )
                    self.assertLessEqual(actual, budget)
                    self.assertEqual(
                        payload["limits"]["returned_content_bytes"], actual
                    )
                    self.assertEqual(payload["matches"], 2)
                    self.assertEqual(
                        len(answers) + payload["limits"]["omitted_by_content_budget"], 2
                    )
                    if budget == 256:
                        self.assertEqual(answers, [])
                    else:
                        self.assertTrue(answers)
                        self.assertTrue(answers[0]["summary"])

    def test_optional_reuse_is_checked_only_when_declared(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = "2026-09-10-1200-codex-first.md"
            first_ref = f"vault:AI/Sessions/{first}"
            notes = {
                first: self.note(),
                "2026-09-10-1300-codex-reuse.md": self.note(
                    topic="reuse answer",
                    reused_refs=[first_ref],
                    reuse_effect="Prevented a repeat of the earlier mistake.",
                ),
            }
            vault = self.make_vault(root, notes)
            result, payload = self.run_cli("validate", vault)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            states = {item["ref"]: item["reuse"]["state"] for item in payload["notes"]}
            self.assertEqual(states[first_ref], "absent")
            self.assertEqual(
                states["vault:AI/Sessions/2026-09-10-1300-codex-reuse.md"],
                "evidence-backed",
            )

            invalid_notes = (
                self.note(topic="reuse answer", reused_refs=[first_ref]),
                self.note(topic="reuse answer", reused_refs=[], reuse_effect="filler"),
            )
            for invalid_note in invalid_notes:
                (vault / "AI/Sessions/2026-09-10-1300-codex-reuse.md").write_text(
                    invalid_note,
                    encoding="utf-8",
                )
                invalid, _ = self.run_cli("validate", vault)
                self.assertEqual(invalid.returncode, 1, invalid.stdout)
                self.assertIn("invalid-reuse-evidence", invalid.stdout)

    def test_fixed_temporary_benchmark_measures_all_three_outcomes(self) -> None:
        result, payload = self.run_cli("benchmark")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(payload["status"], "ok")
        self.assertTrue(all(payload["measures"].values()), payload["measures"])
        self.assertTrue(payload["temporary_inputs_removed_on_exit"])


class SessionIndexRefreshTests(unittest.TestCase):
    def setUp(self) -> None:
        fixture = tempfile.TemporaryDirectory()
        self.addCleanup(fixture.cleanup)
        self.vault = Path(fixture.name)
        self.sessions = self.vault / "AI/Sessions"
        self.sessions.mkdir(parents=True)
        self.index = self.sessions / "__index.md"

    def refresh(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                ISOLATED_YAML_PYTHON,
                str(SESSION_QUALITY),
                "refresh-index",
                "--vault",
                str(self.vault),
                *args,
            ],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_clusters_order_and_exact_malformed_names_from_frontmatter_alone(
        self,
    ) -> None:
        metadata = {
            "2026-12-16-1000-codex-first.md": b"{date: 2026-12-16, topic: Group, retrieval: [Wrong]}\n",
            "2026-12-16-1100-codex-second.md": b'date: 2026-12-16\nretrieval: [Group, Wrong]\nsemantic_summary: "A|B\\nC"\n',
            "2026-12-16-1200-codex-slug-more.md": b"date: 2026-12-15\nretrieval: [false, Wrong]\n",
            "other.md": b"topic: false\nretrieval: []\n",
            "recent-topic.md": b"topic: Recent\n",
            "2026-12-16-1400-codex-broken.md": b"foo: [unclosed\n",
            "unsafe.md": b"topic: !!python/object:test {}\n",
            "duplicate.md": b"topic: A\ntopic: B\n",
            "not-mapping.md": b"[topic]\n",
            "bad-date.md": b"date: 2026-13-25\n",
            "bad-timestamp.md": b"topic: !!timestamp test\n",
            "bad-bool.md": b"topic: !!bool not-a-bool\n",
            "bad-int.md": b"topic: !!int ''\n",
            "2026-12-16-1000-codex-bad-map-seq.md": b"topic: !!map [abc]\n",
            "2026-12-16-1001-codex-bad-map-nested.md": b"topic: !!map [{foo: true}]\n",
            "2026-12-16-1002-codex-bad-map-empty-seq.md": b"topic: !!map []\n",
            "2026-12-16-1003-codex-bad-map-empty-scalar.md": b'topic: !!map ""\n',
        }
        for name, fields in metadata.items():
            (self.sessions / name).write_bytes(b"---\n" + fields + b"---\n\xffBODY")
        for name in ("__manifest.md", "ignored.txt", "nested/extra.md"):
            path = self.sessions / name
            path.parent.mkdir(exist_ok=True)
            path.write_text("ignored", encoding="utf-8")
        result = self.refresh("--json", "--recent-limit", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["notes"], len(metadata))
        self.assertEqual(set(report["malformed"]), set(list(metadata)[5:]))
        index = self.index.read_text(encoding="utf-8")
        header, *sections = index.split("\n## ")
        self.assertEqual(
            yaml.safe_load(header.split("---")[1])["generated_by"], "memory-curate"
        )
        tables = {}
        for section in sections:
            heading, *lines = section.splitlines()
            rows = [line.split(" | ") for line in lines if line.startswith("| ")][2:]
            tables[heading] = {row[0].removeprefix("| "): row for row in rows}
            self.assertEqual(len(tables[heading]), len(rows))
        self.assertEqual(len(sections), len(tables))
        self.assertEqual(
            set(tables), {"Group", "slug", "&#82;ecent", "Nieprzypisane", "Recent"}
        )
        first, second, slug = list(metadata)[:3]
        self.assertEqual(list(tables["Recent"]), [second, first])
        self.assertEqual(list(tables["Group"]), [second, first])
        self.assertEqual(tables["Group"][second][3], "A&#124;B C")
        self.assertEqual(list(tables["slug"]), [slug])
        self.assertEqual(list(tables["&#82;ecent"]), ["recent-topic.md"])
        self.assertEqual(
            set(tables["Nieprzypisane"]), {*report["malformed"], "other.md"}
        )
        before = self.index.read_bytes()
        (self.sessions / next(iter(metadata))).write_bytes(
            b"---\n" + next(iter(metadata.values())) + b"---\nDIFFERENT BODY"
        )
        repeat = self.refresh("--recent-limit", "2")
        self.assertEqual(repeat.returncode, 0, repeat.stderr)
        for name in report["malformed"]:
            self.assertIn(name, repeat.stdout)
        self.assertEqual(self.index.read_bytes(), before)

    def test_stale_boundary_and_doctor_match_direct_cli(self) -> None:
        malformed = {
            "note-00.md": "!!timestamp test",
            "note-01.md": "!!bool not-a-bool",
            "2026-12-16-1000-codex-bad-map-seq.md": "!!map [abc]",
            "2026-12-16-1001-codex-bad-map-nested.md": "!!map [{foo: true}]",
            "2026-12-16-1002-codex-bad-map-empty-seq.md": "!!map []",
            "2026-12-16-1003-codex-bad-map-empty-scalar.md": '!!map ""',
        }
        valid = {f"note-{number:02}.md": "A" for number in range(6, 25)}
        valid["note-06.md"] = "!!map {}"
        valid["note-07.md"] = "!!map {foo: true}"
        for name, topic in (malformed | valid).items():
            (self.sessions / name).write_text(
                f"---\ntopic: {topic}\n---\n", encoding="utf-8"
            )
        self.assertEqual(self.refresh("--if-stale", "--dry-run").returncode, 0)
        self.assertFalse(self.index.exists())
        self.index.write_text("---\nnotes: 1\n---\nold", encoding="utf-8")
        self.assertEqual(
            json.loads(self.refresh("--if-stale", "--json").stdout)["status"], "skipped"
        )
        self.assertTrue(self.index.read_text(encoding="utf-8").endswith("old"))
        refreshed = self.refresh("--if-stale", "--lag-threshold", "24", "--json")
        report = json.loads(refreshed.stdout)
        self.assertEqual(report["status"], "written")
        self.assertEqual(set(report["malformed"]), set(malformed))
        self.index.write_text("---\nnotes: 0\n---\nold", encoding="utf-8")
        direct = self.refresh("--if-stale")
        self.assertEqual(direct.returncode, 0, direct.stderr)
        expected = self.index.read_bytes()
        self.index.unlink()
        config = self.vault / "home/.config/plumbrule/config.json"
        config.parent.mkdir(parents=True)
        config.write_text(
            json.dumps(
                {
                    "brain_memory_session_quality_python": ISOLATED_YAML_PYTHON,
                    "brain_memory": {
                        "schema_version": 1,
                        "vault_root": str(self.vault),
                        "profile": "brain_vault_http",
                        "brain_vault_http": {"url": "https://example.test/mcp"},
                    },
                }
            ),
            encoding="utf-8",
        )
        doctor = subprocess.run(
            [
                "bash",
                str(DOCTOR),
                "--target-home",
                str(self.vault / "home"),
                "--refresh-index",
                "--if-stale",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(doctor.returncode, 0, doctor.stdout + doctor.stderr)
        self.assertEqual(self.index.read_bytes(), expected)
        self.assertEqual(doctor.stdout.split(";", 1)[0], "Index: written")
        for name in malformed:
            self.assertIn(name, doctor.stdout)

    def test_failed_replace_preserves_old_index_and_allows_retry(self) -> None:
        import runpy
        from unittest.mock import patch

        note = self.sessions / "note.md"
        note.write_text("---\ntopic: A\n---\nbody", encoding="utf-8")
        self.index.write_bytes(b"old index")
        refresh_index = runpy.run_path(str(SESSION_QUALITY))["refresh_index"]
        arguments = {
            "if_stale": False,
            "lag_threshold": 25,
            "recent_limit": 25,
            "dry_run": False,
        }
        with (
            patch("os.replace", side_effect=OSError("failed replacement")),
            self.assertRaisesRegex(OSError, "failed replacement"),
        ):
            refresh_index(self.vault, **arguments)
        self.assertEqual(self.index.read_bytes(), b"old index")
        self.assertEqual(set(self.sessions.iterdir()), {note, self.index})
        self.assertEqual(refresh_index(self.vault, **arguments)["status"], "written")
        self.assertTrue(note.read_bytes().endswith(b"body"))


class BrainMemoryProfileContractTests(unittest.TestCase):
    """Executable coverage for the two explicit machine-local profiles."""

    SERVER = "/Users/example/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py"

    def make_profile(self, profile: str) -> dict[str, object]:
        common: dict[str, object] = {
            "schema_version": 1,
            "vault_root": str((FIXTURES / "setup-vault").resolve()),
            "profile": profile,
        }
        if profile == "local_stdio":
            common["local_stdio"] = {
                "command": "/usr/local/bin/python3",
                "args": [self.SERVER],
                "env": {
                    "OPENCLAW_MCP_REMOTE_OPENCLAW": "/usr/local/bin/openclaw",
                    "OPENCLAW_MCP_DEFAULT_AGENT": "main",
                    "OPENCLAW_MCP_CANONICAL_AGENT": "main",
                    "OPENCLAW_MCP_ARTIFACT_CORPORA": "impl-guides,audits",
                    "OPENCLAW_MCP_TIMEOUT_SEC": "150",
                },
                "timeout": 150,
            }
        else:
            common["remote_ssh"] = {
                "user": "botmateusz",
                "host": "macbook-bot-mateusz",
                "options": [
                    "BatchMode=yes",
                    "StrictHostKeyChecking=yes",
                    "ConnectTimeout=10",
                ],
                "command": (
                    "OPENCLAW_MCP_REMOTE_OPENCLAW=/usr/local/bin/openclaw "
                    "OPENCLAW_MCP_DEFAULT_AGENT=main /usr/local/bin/python3 "
                    + self.SERVER
                ),
            }
        return common

    def run_profile(
        self, config: dict[str, object], *args: str
    ) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps({"brain_memory": config}), encoding="utf-8")
            return subprocess.run(
                ["python3", str(PROFILE), *args, "--config", str(path)],
                capture_output=True,
                text=True,
                check=False,
            )

    def test_http_url_and_settings_are_validated_before_rendering(self) -> None:
        good_urls = (
            "http://127.0.0.1:8767/mcp",
            "http://localhost:65535/mcp",
            "https://mac-mini-bot.tail59dda3.ts.net:8767/mcp",
            "https://example.test/mcp",
            "https://[::1]:443/api%20mcp",
        )
        for url in good_urls:
            config = self.make_http_profile(url)
            for client in ("claude", "codex"):
                with self.subTest(url=url, client=client):
                    result = self.run_profile(config, "render", "--client", client)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    expected = {"url": url}
                    if client == "claude":
                        expected["type"] = "http"
                    self.assertEqual(json.loads(result.stdout), expected)
        default = self.run_profile(self.make_http_profile(good_urls[0]), "resolve")
        self.assertEqual(
            json.loads(default.stdout)["endpoint"],
            {"url": good_urls[0], "mcp_name": "brain-vault", "timeout": 30},
        )
        bad_urls = (
            "http://127.0.0.2:8767/mcp",
            "http://localhost/mcp",
            "http://localhost:0/mcp",
            "http://localhost:65536/mcp",
            "https://a:-1/mcp",
            "https://a:/mcp",
            "https://a:hi/mcp",
            "https:///mcp",
            "https://a",
            "https://a..b/mcp",
            "https://-bad/mcp",
            "https://%61/mcp",
            "https://[::1]suffix/mcp",
            "https://a/mcp<",
            "https://a/mcp%",
            "ftp://a/mcp",
            "https://u@a/mcp",
            "https://a/mcp?",
            "https://a/mcp#",
            "https://a/mcp\t",
            "https://a/mcp\x7f",
            " https://a/mcp",
        )
        for url in bad_urls:
            with self.subTest(url=url):
                result = self.run_profile(self.make_http_profile(url), "resolve")
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        for timeout in (5, 120, 4, 121, True, 5.5, "30"):
            with self.subTest(timeout=timeout):
                result = self.run_profile(
                    self.make_http_profile(good_urls[0], timeout=timeout), "resolve"
                )
                self.assertEqual(
                    result.returncode, 0 if timeout in (5, 120) else 2, result.stderr
                )
        for extras in ({"mcp_name": "openclaw_memory"}, {"unknown": True}):
            self.assertEqual(
                self.run_profile(
                    self.make_http_profile(good_urls[0], **extras), "resolve"
                ).returncode,
                2,
            )
        mixed = self.make_http_profile(good_urls[0])
        mixed["remote_ssh"] = self.make_profile("remote_ssh")["remote_ssh"]
        self.assertEqual(self.run_profile(mixed, "resolve").returncode, 2)

    def make_http_profile(self, url: str, **endpoint: object) -> dict[str, object]:
        return {
            "schema_version": 1,
            "vault_root": str(FIXTURES / "setup-vault"),
            "profile": "brain_vault_http",
            "brain_vault_http": {"url": url, **endpoint},
        }

    def test_http_client_readers_reject_drift_and_wrong_transport(self) -> None:
        url = "http://localhost:8767/mcp"
        profile = self.make_http_profile(url)
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "registration"
            for client, good, drift, wrong in (
                (
                    "claude",
                    json.dumps(
                        {"mcpServers": {"brain-vault": {"type": "http", "url": url}}}
                    ),
                    json.dumps(
                        {
                            "mcpServers": {
                                "brain-vault": {"type": "http", "url": url + "/other"}
                            }
                        }
                    ),
                    json.dumps(
                        {
                            "mcpServers": {
                                "brain-vault": {
                                    "type": "stdio",
                                    "url": url,
                                    "command": "python",
                                }
                            }
                        }
                    ),
                ),
                (
                    "codex",
                    f'[mcp_servers.brain-vault]\nurl = "{url}"',
                    f'[mcp_servers.brain-vault]\nurl = "{url}/other"',
                    f'[mcp_servers.brain-vault]\nurl = "{url}"\ncommand = "python"',
                ),
            ):
                for contents, expected in ((good, 0), (drift, 2), (wrong, 2)):
                    with self.subTest(client=client, expected=expected):
                        file.write_text(contents, encoding="utf-8")
                        result = self.run_profile(
                            profile,
                            "validate-file",
                            "--client",
                            client,
                            "--file",
                            str(file),
                        )
                        self.assertEqual(
                            result.returncode, expected, result.stdout + result.stderr
                        )

    def test_local_profile_renders_exact_stdio_without_ssh(self) -> None:
        result = self.run_profile(
            self.make_profile("local_stdio"), "render", "--client", "claude"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        rendered = json.loads(result.stdout)
        self.assertEqual(rendered["command"], "/usr/local/bin/python3")
        self.assertEqual(rendered["args"], [self.SERVER])
        self.assertEqual(rendered["env"]["OPENCLAW_MCP_DEFAULT_AGENT"], "main")
        self.assertEqual(rendered["env"]["OPENCLAW_MCP_TIMEOUT_SEC"], "150")

    def test_remote_profile_renders_strict_ssh_for_both_clients(self) -> None:
        for client in ("codex", "claude"):
            with self.subTest(client=client):
                result = self.run_profile(
                    self.make_profile("remote_ssh"), "render", "--client", client
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                rendered = json.loads(result.stdout)
                self.assertEqual(rendered["command"], "ssh")
                self.assertEqual(
                    rendered["args"][:6],
                    [
                        "-o",
                        "BatchMode=yes",
                        "-o",
                        "StrictHostKeyChecking=yes",
                        "-o",
                        "ConnectTimeout=10",
                    ],
                )
                self.assertEqual(rendered["args"][-2], "botmateusz@macbook-bot-mateusz")
                self.assertIn("OPENCLAW_MCP_DEFAULT_AGENT=main", rendered["args"][-1])

    def test_profile_rejects_missing_mixed_and_altered_fields(self) -> None:
        cases = []
        missing = self.make_profile("local_stdio")
        del missing["local_stdio"]
        cases.append(missing)
        mixed = self.make_profile("local_stdio")
        mixed["remote_ssh"] = self.make_profile("remote_ssh")["remote_ssh"]
        cases.append(mixed)
        altered = self.make_profile("local_stdio")
        altered["local_stdio"]["timeout"] = 60  # type: ignore[index]
        cases.append(altered)
        for config in cases:
            with self.subTest(config=config):
                result = self.run_profile(config, "resolve")
                self.assertEqual(result.returncode, 2)
                self.assertIn("Błąd profilu:", result.stderr)

    def test_local_doctor_does_not_invoke_ssh_and_legacy_changes_are_ignored(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            config_dir = home / ".config" / "plumbrule"
            config_dir.mkdir(parents=True)
            config = {
                "skills_root": str(ROOT),
                "unrelated": {"keep": True},
                "installed_agents": [],
                "mcp_configured": True,
                "brain_memory": self.make_profile("local_stdio"),
            }
            (config_dir / "config.json").write_text(
                json.dumps(config), encoding="utf-8"
            )
            legacy = home / ".config" / "brain-memory"
            legacy.mkdir()
            (legacy / "config.json").write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "vault_root": "/tmp/changed-legacy",
                        "installed_agents": [],
                        "mcp_configured": True,
                    }
                ),
                encoding="utf-8",
            )
            ssh_log = home / "ssh-called"
            ssh = home / "ssh"
            ssh.write_text(f"#!/bin/sh\ntouch '{ssh_log}'\nexit 1\n", encoding="utf-8")
            ssh.chmod(0o700)
            env = dict(os.environ)
            env["PATH"] = f"{home}:{env.get('PATH', '')}"
            result = subprocess.run(
                ["bash", str(DOCTOR), "--target-home", str(home)],
                capture_output=True,
                text=True,
                check=False,
                env=env,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("local stdio", result.stdout)
            self.assertFalse(ssh_log.exists(), "local_stdio must never invoke SSH")
            resolved = json.loads(
                (config_dir / "config.json").read_text(encoding="utf-8")
            )
            self.assertEqual(
                resolved["brain_memory"]["vault_root"],
                str((FIXTURES / "setup-vault").resolve()),
            )
            self.assertEqual(resolved["skills_root"], str(ROOT))
            self.assertEqual(resolved["unrelated"], {"keep": True})

    # --- namespaceless shared config -------------------------------------
    #
    # `~/.config/plumbrule/config.json` is shared: `session-learnings` keeps
    # `skills_root` there. So on a host that never migrated brain-memory the
    # file still exists, and a guard keyed on *existence* skipped the legacy
    # fallback and handed a namespaceless file to `profile.py resolve`, which
    # correctly refused - aborting the doctor before a single check printed.
    # These tests drive isolated fixture homes only; nothing reads or writes
    # the operator's real `$HOME/.config`.

    def build_home(
        self,
        base: Path,
        *,
        shared: dict[str, object] | str | None,
        legacy: bool,
    ) -> Path:
        home = base / "home"
        home.mkdir()
        if shared is not None:
            shared_dir = home / ".config" / "plumbrule"
            shared_dir.mkdir(parents=True)
            text = shared if isinstance(shared, str) else json.dumps(shared)
            (shared_dir / "config.json").write_text(text, encoding="utf-8")
        if legacy:
            legacy_dir = home / ".config" / "brain-memory"
            legacy_dir.mkdir(parents=True)
            (legacy_dir / "config.json").write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "vault_root": str((FIXTURES / "setup-vault").resolve()),
                        "installed_agents": [],
                        "mcp_configured": False,
                        "brain_memory_session_quality_python": ISOLATED_YAML_PYTHON,
                    }
                ),
                encoding="utf-8",
            )
        return home

    def doctor_on_home(
        self, home: Path, decoy: Path
    ) -> subprocess.CompletedProcess[str]:
        env = {
            key: value
            for key, value in os.environ.items()
            if key not in {"BRAIN_MEMORY_TARGET_HOME", "XDG_CONFIG_HOME"}
        }
        env["HOME"] = str(decoy)
        return subprocess.run(
            ["bash", str(DOCTOR), "--target-home", str(home)],
            capture_output=True,
            text=True,
            check=False,
            env=env,
        )

    @staticmethod
    def tree_of(root: Path) -> dict[str, bytes | None]:
        return {
            str(path.relative_to(root)): (path.read_bytes() if path.is_file() else None)
            for path in sorted(root.rglob("*"))
        }

    def test_doctor_falls_back_to_legacy_when_the_shared_config_has_no_namespace(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            decoy = base / "decoy"
            decoy.mkdir()
            home = self.build_home(base, shared={"skills_root": str(ROOT)}, legacy=True)
            before = self.tree_of(decoy)
            result = self.doctor_on_home(home, decoy)
            vault = str((FIXTURES / "setup-vault").resolve())
            self.assertIn(f"vault: {vault}", result.stdout, result.stdout)
            self.assertIn("szablon sesji", result.stdout, result.stdout)
            self.assertNotIn("niepoprawny profil", result.stdout + result.stderr)
            self.assertEqual(self.tree_of(decoy), before)

    def test_doctor_names_the_shared_config_state_it_actually_found(self) -> None:
        vault = str((FIXTURES / "setup-vault").resolve())
        cases: dict[str, dict[str, object] | str | None] = {
            "absent": None,
            "namespaceless": {"skills_root": str(ROOT)},
            "corrupt": "{ this is not json",
        }
        messages: dict[str, str] = {}
        for state, shared in cases.items():
            with self.subTest(state=state), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                decoy = base / "decoy"
                decoy.mkdir()
                home = self.build_home(base, shared=shared, legacy=False)
                before = self.tree_of(decoy)
                result = self.doctor_on_home(home, decoy)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertNotIn(vault, result.stdout)
                messages[state] = result.stdout
                self.assertEqual(self.tree_of(decoy), before)

        shared_path = "/.config/plumbrule/config.json"
        # The namespaceless message must name the shared file as *present*; the
        # single old message asserted it was missing when it was not.
        self.assertIn(shared_path, messages["namespaceless"])
        self.assertIn("istnieje", messages["namespaceless"])
        self.assertIn("brak pliku konfiguracji", messages["absent"])
        self.assertNotIn("brak pliku konfiguracji", messages["namespaceless"])
        self.assertNotIn("istnieje", messages["absent"])
        # Each state is distinguishable from the other two: no message text is
        # reused for a state it does not describe. Paths differ per temp dir,
        # so compare the wording around them.
        for state, text in messages.items():
            for other, other_text in messages.items():
                if other == state:
                    continue
                with self.subTest(state=state, other=other):
                    line = text.splitlines()[0].split(shared_path)[-1]
                    other_line = other_text.splitlines()[0].split(shared_path)[-1]
                    self.assertNotEqual(line, other_line)

    def test_the_fallback_guard_no_longer_keys_on_file_existence(self) -> None:
        # The source finding's own observable, read against the working tree.
        doctor = DOCTOR.read_text(encoding="utf-8")
        self.assertEqual(
            len(re.findall(r"if \[ ! -f ..CONFIG. \]", doctor)),
            0,
            "the legacy fallback must not key on the shared file's existence",
        )
        self.assertIn(".brain_memory != null", doctor)
        # The observable alone is a text reading. What the finding was about is
        # the consequence: a namespaceless shared config reaching
        # `profile.py resolve`, which refuses and aborts the run before a
        # single check prints. Drive isolated fixture homes for both shapes of
        # that host - with and without a legacy config - and read the refusal's
        # own line. Neither shape may produce it.
        for legacy in (True, False):
            with (
                self.subTest(legacy=legacy),
                tempfile.TemporaryDirectory() as directory,
            ):
                base = Path(directory)
                decoy = base / "decoy"
                decoy.mkdir()
                home = self.build_home(
                    base, shared={"skills_root": str(ROOT)}, legacy=legacy
                )
                before = self.tree_of(decoy)
                result = self.doctor_on_home(home, decoy)
                self.assertNotIn(
                    "niepoprawny profil",
                    result.stdout + result.stderr,
                    result.stdout + result.stderr,
                )
                self.assertEqual(self.tree_of(decoy), before)

    def test_setup_merges_only_namespace_and_dry_run_isolated_home(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            home = base / "home"
            home.mkdir()
            (home / ".config" / "plumbrule").mkdir(parents=True)
            (home / ".config" / "plumbrule" / "config.json").write_text(
                json.dumps({"skills_root": str(ROOT), "unrelated": {"keep": 1}}),
                encoding="utf-8",
            )
            bin_dir = base / "bin"
            bin_dir.mkdir()
            claude = bin_dir / "claude"
            claude.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            claude.chmod(0o700)
            env = dict(os.environ)
            env["HOME"] = str(base / "decoy")
            env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
            env["BRAIN_MEMORY_PYTHON"] = ISOLATED_YAML_PYTHON
            env.pop("XDG_CONFIG_HOME", None)
            server = "/Users/example/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py"
            command = [
                "bash",
                str(ROOT / "brain-memory/setup/setup.sh"),
                "--vault",
                str((FIXTURES / "setup-vault").resolve()),
                "--agents",
                "claude",
                "--profile",
                "local_stdio",
                "--local-server",
                server,
                "--skip-mcp",
                "--target-home",
                str(home),
                "--apply",
            ]
            result = subprocess.run(command, capture_output=True, text=True, env=env)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            shared = json.loads((home / ".config/plumbrule/config.json").read_text())
            self.assertEqual(shared["skills_root"], str(ROOT))
            self.assertEqual(shared["unrelated"], {"keep": 1})
            self.assertEqual(shared["brain_memory"]["profile"], "local_stdio")

            legacy = home / ".config/brain-memory/config.json"
            legacy.parent.mkdir(parents=True)
            legacy.write_text(
                json.dumps({"vault_root": "/tmp/legacy"}), encoding="utf-8"
            )
            self.assertEqual(
                json.loads((home / ".config/plumbrule/config.json").read_text())[
                    "brain_memory"
                ]["vault_root"],
                str((FIXTURES / "setup-vault").resolve()),
            )

            dry_home = base / "dry-home"
            dry_home.mkdir()
            dry = subprocess.run(
                [*command[:-1], "--dry-run", "--target-home", str(dry_home)],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
            self.assertEqual(list(dry_home.rglob("*")), [])


class RoutingRow(NamedTuple):
    owner_profile: bool
    sections: list[str]


class AgreementRead(NamedTuple):
    mode: str
    body: str
    read: list[str]
    skipped: list[str]


class StartupRoutingContractTests(unittest.TestCase):
    """The task-selective startup read, executed rather than merely asserted.

    Nothing in this repository reads the operator's vault, so the contract these
    tests defend lives in two documents: the startup routing table in
    `brain-memory/SKILL.md` and the bounded read in `references/memory-schema.md`.
    `read_agreement` below is not a hard-coded copy of that policy — it parses the
    table, the bound and the over-bound directive out of those two documents and
    applies them to a synthetic vault built in a throwaway directory. Reverting
    the schema to a headings-only over-bound read therefore reddens the section
    tests, not only the wording test.
    """

    SECTION_KEYS = ("universal", "code", "ui", "vault", "communication", "openclaw")

    @staticmethod
    def skill_text() -> str:
        return (ROOT / "brain-memory" / "SKILL.md").read_text(encoding="utf-8")

    @staticmethod
    def schema_text() -> str:
        return (ROOT / "references" / "memory-schema.md").read_text(encoding="utf-8")

    def routing_table(self) -> dict[str, RoutingRow]:
        """Parse the startup routing table out of `brain-memory/SKILL.md`."""
        rows: dict[str, RoutingRow] = {}
        inside = False
        for line in self.skill_text().splitlines():
            if line.startswith("### "):
                inside = line.strip() == "### Startup routing table"
                continue
            if not inside or not line.startswith("|"):
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) != 3:
                continue
            task_class = cells[0].strip("`")
            if task_class == "Task class" or set(cells[0]) <= set("-: "):
                continue
            rows[task_class] = RoutingRow(
                owner_profile=cells[1].lower() == "yes",
                sections=[
                    part.strip().strip("`")
                    for part in cells[2].split(",")
                    if part.strip()
                ],
            )
        return rows

    def bound(self) -> int:
        match = re.search(r"up to ([\d,]+) B", self.schema_text())
        self.assertIsNotNone(match, "the schema no longer states the bound")
        assert match is not None
        return int(match.group(1).replace(",", ""))

    def headroom(self) -> int:
        match = re.search(r"Minimum headroom: ([\d,]+) B", self.schema_text())
        self.assertIsNotNone(match, "the schema no longer states the headroom rule")
        assert match is not None
        return int(match.group(1).replace(",", ""))

    def over_bound_directive(self) -> str:
        for paragraph in self.schema_text().split("\n\n"):
            if "Over the bound," in paragraph:
                return paragraph
        return ""

    def schema_selects_sections(self) -> bool:
        directive = self.over_bound_directive()
        return "read the sections" in directive and "universal section" in directive

    @staticmethod
    def split_sections(text: str) -> tuple[str, list[tuple[str, str]]]:
        preamble: list[str] = []
        sections: list[tuple[str, list[str]]] = []
        for line in text.splitlines():
            if line.startswith("## "):
                sections.append((line, []))
            elif sections:
                sections[-1][1].append(line)
            else:
                preamble.append(line)
        return "\n".join(preamble), [
            (heading, "\n".join(body)) for heading, body in sections
        ]

    def read_agreement(self, vault: Path, task_class: str) -> AgreementRead:
        """Apply the two documents' startup read to a synthetic vault."""
        raw = (vault / "AI" / "Working-Agreement.md").read_text(encoding="utf-8")
        if len(raw.encode("utf-8")) <= self.bound():
            return AgreementRead("full", raw, ["<whole file>"], [])
        preamble, sections = self.split_sections(raw)
        if not self.schema_selects_sections():
            return AgreementRead(
                "headings-only",
                "\n".join(heading for heading, _ in sections),
                [],
                [heading for heading, _ in sections],
            )
        row = self.routing_table().get(task_class)
        keywords = row.sections if row is not None else ["universal"]
        body = [preamble]
        read: list[str] = []
        skipped: list[str] = []
        for heading, section_body in sections:
            if any(keyword in heading.lower() for keyword in keywords):
                read.append(heading)
                body.append(heading)
                body.append(section_body)
            else:
                skipped.append(heading)
        return AgreementRead("section-aware", "\n".join(body), read, skipped)

    def build_vault(self, directory: str, agreement_bytes: int) -> Path:
        """Write a synthetic vault whose agreement has the requested size."""
        vault = Path(directory) / "brain"
        (vault / "AI").mkdir(parents=True)
        parts = ["Preamble: the rules that apply to every session.\n"]
        parts.extend(
            f"## {key.capitalize()} rules\n\nBODY-{key.upper()}\n"
            for key in self.SECTION_KEYS
        )
        text = "\n".join(parts)
        padding = agreement_bytes - len(text.encode("utf-8"))
        if padding > 0:
            text += "\n" + ("p" * (padding - 1))
        (vault / "AI" / "Working-Agreement.md").write_text(text, encoding="utf-8")
        self.assertGreaterEqual(len(text.encode("utf-8")), agreement_bytes)
        return vault

    def test_over_bound_agreement_yields_the_selected_sections_not_headings_only(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            vault = self.build_vault(directory, 45_000)
            result = self.read_agreement(vault, "code")
        self.assertEqual(result.mode, "section-aware")
        self.assertIn("BODY-UNIVERSAL", result.body)
        self.assertIn("BODY-CODE", result.body)
        self.assertNotIn("BODY-UI", result.body)
        self.assertNotIn("BODY-COMMUNICATION", result.body)

    def test_over_bound_read_names_every_skipped_section(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            vault = self.build_vault(directory, 45_000)
            result = self.read_agreement(vault, "code")
        self.assertEqual(result.read, ["## Universal rules", "## Code rules"])
        self.assertEqual(
            set(result.skipped),
            {
                "## Ui rules",
                "## Vault rules",
                "## Communication rules",
                "## Openclaw rules",
            },
        )

    def test_under_bound_agreement_is_read_whole_on_every_task_class(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            vault = self.build_vault(directory, 10_000)
            for task_class in [*self.routing_table(), "handover"]:
                with self.subTest(task_class=task_class):
                    result = self.read_agreement(vault, task_class)
                    self.assertEqual(result.mode, "full")
                    for key in self.SECTION_KEYS:
                        self.assertIn(f"BODY-{key.upper()}", result.body)

    def test_over_bound_read_of_an_unmatched_task_class_keeps_the_universal_section(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            vault = self.build_vault(directory, 45_000)
            result = self.read_agreement(vault, "no-such-task-class")
        self.assertEqual(result.mode, "section-aware")
        self.assertEqual(result.read, ["## Universal rules"])
        self.assertIn("BODY-UNIVERSAL", result.body)
        self.assertTrue(result.skipped, "a selective read must name what it skipped")

    def test_the_schema_no_longer_makes_headings_only_the_over_bound_read(self) -> None:
        directive = self.over_bound_directive()
        self.assertTrue(directive, "the schema states no over-bound behaviour")
        self.assertTrue(self.schema_selects_sections(), directive)
        # IV-29: `skipped` anywhere in the paragraph was satisfied by the em-dash
        # rationale that explains why naming skipped sections matters, so the
        # obligation itself could be deleted without reddening.  Assert inside the
        # imperative clause that precedes that rationale.
        imperative = directive.split("—")[0]
        self.assertIn(
            "skipped",
            imperative,
            "the directive's own imperative clause must require naming the skipped "
            "sections; the rationale that follows the em dash does not discharge "
            f"that obligation. Got: {imperative}",
        )
        self.assertNotIn("headings only", self.schema_text())

    def test_the_schema_states_one_bound_and_the_minimum_headroom_rule(self) -> None:
        self.assertEqual(self.bound(), 40_000)
        self.assertEqual(self.schema_text().count("40,000"), 1)
        self.assertEqual(self.headroom(), 8_192)
        headroom_paragraph = next(
            paragraph
            for paragraph in self.schema_text().split("\n\n")
            if "Minimum headroom:" in paragraph
        )
        self.assertIn("report it by name", headroom_paragraph)

    def test_the_routing_table_makes_the_owner_profile_conditional(self) -> None:
        table = self.routing_table()
        self.assertTrue(table, "the startup routing table is missing")
        self.assertEqual(
            {name for name, row in table.items() if row.owner_profile},
            {"people", "company", "communication"},
        )
        for name, row in table.items():
            with self.subTest(task_class=name):
                self.assertEqual(row.sections[0], "universal")
        self.assertNotIn(
            "**Core** — `AI/Working-Agreement.md` and `AI/Owner-Profile.md`. Always",
            self.skill_text(),
        )


if __name__ == "__main__":
    unittest.main()


class ReceiptProfileContractTests(unittest.TestCase):
    """The thin/durable receipt profile, executed rather than merely asserted.

    Nothing here reads the operator's vault: every case writes a synthetic vault
    into a throwaway directory, points a throwaway home at it, and runs the real
    `doctor.sh --session-quality` against it. The budgets are parsed out of
    `brain-memory/SKILL.md`, `session-wrap-up/SKILL.md` and `doctor.sh` rather
    than restated here, so the two writers and the linter cannot drift apart
    without reddening a test.
    """

    MANIFEST = """---
type: ai-memory
scope: sessions-index
updated: 2026-07-24
maintainer: fixture
audience: llm
session_contract: 3
session_contract_cutover: 2026-07-24-1720
---

# AI/Sessions/ — fixture profilowy
"""

    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("jq") is None:
            raise unittest.SkipTest("doctor.sh needs jq")
        if shutil.which("bash") is None:
            raise unittest.SkipTest("doctor.sh needs bash")

    @staticmethod
    def skill_text(skill: str) -> str:
        return (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")

    @staticmethod
    def doctor_text() -> str:
        return DOCTOR.read_text(encoding="utf-8")

    def documented_budgets(self, text: str) -> dict[str, int]:
        """Parse the profile budget rows out of a skill's own table."""
        budgets: dict[str, int] = {}
        for line in text.splitlines():
            if not line.startswith("|"):
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) != 4:
                continue
            name = cells[0].strip("`")
            match = re.fullmatch(r"([\d,]+) B", cells[3])
            if name in {"thin", "durable"} and match is not None:
                budgets[name] = int(match.group(1).replace(",", ""))
        return budgets

    def selection_rule(self, text: str) -> list[str]:
        """The `durable` selection bullets, in order, exactly as written."""
        rule: list[str] = []
        inside = False
        for line in text.splitlines():
            if "and `thin` otherwise:" in line:
                inside = True
                continue
            if inside:
                if line.startswith("- "):
                    rule.append(line[2:].strip())
                elif rule:
                    break
        return rule

    def note(
        self,
        *,
        profile: str | None,
        padding: int = 0,
        extra_body: str = "",
    ) -> str:
        """A contract-3 note that the structural half of the linter accepts."""
        head = [
            "---",
            "type: ai-session",
            "session_contract: 3",
            "date: 2026-07-26",
            "occurred_at: 2026-07-26T09:00:00+02:00",
            "recorded_at: 2026-07-26T09:00:00+02:00",
            "tool: claude",
            "capture: manual",
            "topic: fixture profilowy",
            "outcome: done",
            "record_type: audit",
            "delivery_state: not-applicable",
            'semantic_summary: "fixture; dowod: linter; granica: dane testowe"',
            "retrieval: [fixture, profil, budzet]",
            "artifacts: []",
            "source_refs: [vault:AI/Sessions/__manifest.md]",
            "provenance_refs: []",
            "canonical_files: []",
            "decision_ids: []",
        ]
        if profile is not None:
            head.insert(3, f"receipt_profile: {profile}")
        body = [
            "---",
            "",
            "# Fixture profilowy",
            "",
            "## Cel",
            "Dac linterowi wpis o znanym profilu i znanym rozmiarze.",
            "",
            "## Co ustalono",
            "- Profil jest dyscyplina nad sekcjami i rozmiarem.",
            "",
            "## Routing pamięci",
            "",
            "| Element | Typ | Miejsce kanoniczne | Akcja |",
            "|---|---|---|---|",
            "| wynik profilu | fakt | session-only: fixture testowa | zweryfikowano |",
        ]
        text = "\n".join([*head, *body]) + "\n"
        if extra_body:
            text += extra_body
        if padding > 0:
            text += "\n" + ("p" * padding) + "\n"
        return text

    def delivery_note(self, record_type: str, delivery_state: str) -> str:
        text = self.note(
            profile=None,
            extra_body="\n## Stan wykonania i provenance\n\n",
        )
        return text.replace(
            "record_type: audit\n", f"record_type: {record_type}\n", 1
        ).replace(
            "delivery_state: not-applicable\n",
            f"delivery_state: {delivery_state}\n",
            1,
        )

    def lint(self, notes: dict[str, str]) -> subprocess.CompletedProcess[str]:
        """Write a synthetic vault holding `notes`, then run the real linter."""
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            sessions = base / "brain" / "AI" / "Sessions"
            sessions.mkdir(parents=True)
            (base / "brain" / "AI" / "__manifest.md").write_text(
                "# AI/ — fixture profilowy\n", encoding="utf-8"
            )
            (sessions / "__manifest.md").write_text(self.MANIFEST, encoding="utf-8")
            for name, text in notes.items():
                (sessions / name).write_text(text, encoding="utf-8")
            home = base / "home"
            config_dir = home / ".config" / "brain-memory"
            config_dir.mkdir(parents=True)
            (config_dir / "config.json").write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "vault_root": str(base / "brain"),
                        "installed_agents": [],
                        "mcp_configured": False,
                        "brain_memory_session_quality_python": ISOLATED_YAML_PYTHON,
                    }
                ),
                encoding="utf-8",
            )
            return subprocess.run(
                ["bash", str(DOCTOR), "--target-home", str(home), "--session-quality"],
                capture_output=True,
                text=True,
                check=False,
            )

    @staticmethod
    def warnings_about(output: str, note_name: str) -> list[str]:
        return [
            line
            for line in output.splitlines()
            if line.startswith("WARN") and note_name in line
        ]

    # --- the proportionality warning ----------------------------------------

    def test_over_budget_thin_receipt_warns_and_names_the_note_and_the_budget(
        self,
    ) -> None:
        budget = self.documented_budgets(self.skill_text("brain-memory"))["thin"]
        name = "2026-07-26-0900-claude-gruby-thin.md"
        result = self.lint({name: self.note(profile="thin", padding=2 * budget)})
        warnings = [
            line
            for line in self.warnings_about(result.stdout, name)
            if str(budget) in line
        ]
        self.assertTrue(
            warnings,
            f"expected a budget WARN naming {name} and {budget}; got:\n{result.stdout}",
        )

    def test_thin_receipt_within_budget_draws_no_proportionality_warning(self) -> None:
        name = "2026-07-26-0900-claude-chudy.md"
        note = self.note(profile="thin")
        budget = self.documented_budgets(self.skill_text("brain-memory"))["thin"]
        self.assertLessEqual(
            len(note.encode("utf-8")),
            budget,
            "the thin budget must be reachable by a contract-complete receipt",
        )
        result = self.lint({name: note})
        self.assertEqual(self.warnings_about(result.stdout, name), [], result.stdout)

    def test_a_short_durable_receipt_is_never_warned_about(self) -> None:
        name = "2026-07-26-0900-claude-krotki-durable.md"
        result = self.lint({name: self.note(profile="durable")})
        self.assertEqual(self.warnings_about(result.stdout, name), [], result.stdout)

    def test_a_backlog_dump_warns_and_removing_the_table_clears_it(self) -> None:
        backlog = "\n".join(
            [
                "",
                "## Otwarte findingi",
                "",
                "| Ref | Severity |",
                "|---|---|",
                "| `OP-01` | medium |",
                "| `OP-02` | medium |",
                "| `IV-03` | low |",
                "| `docs/audits/vault-review-report-v1.md#VAULT-03` | medium |",
                "",
            ]
        )
        name = "2026-07-26-0900-claude-backlog.md"
        with_dump = self.lint({name: self.note(profile="durable", extra_body=backlog)})
        self.assertTrue(
            [
                line
                for line in self.warnings_about(with_dump.stdout, name)
                if "backlog" in line
            ],
            with_dump.stdout,
        )
        without = self.lint({name: self.note(profile="durable")})
        self.assertEqual(self.warnings_about(without.stdout, name), [], without.stdout)

    def test_three_refs_are_not_a_backlog_dump(self) -> None:
        """A thin receipt may carry up to three refs, so three rows must pass."""
        refs = "\n".join(
            [
                "",
                "## Referencje",
                "",
                "| Ref | Rola |",
                "|---|---|",
                "| `OP-01` | zrodlo |",
                "| `OP-02` | zrodlo |",
                "| `IV-03` | zrodlo |",
                "",
            ]
        )
        name = "2026-07-26-0900-claude-trzy-refy.md"
        result = self.lint({name: self.note(profile="thin", extra_body=refs)})
        self.assertEqual(self.warnings_about(result.stdout, name), [], result.stdout)

    def test_an_unknown_profile_warns_instead_of_silently_skipping_the_budget(
        self,
    ) -> None:
        name = "2026-07-26-0900-claude-nieznany-profil.md"
        result = self.lint({name: self.note(profile="routine", padding=40_000)})
        self.assertTrue(
            [
                line
                for line in self.warnings_about(result.stdout, name)
                if "routine" in line
            ],
            result.stdout,
        )

    def test_a_note_declaring_no_profile_is_not_measured_against_one(self) -> None:
        name = "2026-07-26-0900-claude-bez-profilu.md"
        result = self.lint({name: self.note(profile=None, padding=40_000)})
        self.assertEqual(self.warnings_about(result.stdout, name), [], result.stdout)

    def test_one_session_that_implemented_and_verified_is_a_legal_pair(self) -> None:
        for record_type, delivery_state in (
            ("implementation", "verified"),
            ("configuration", "deployed"),
        ):
            with self.subTest(record_type=record_type, delivery_state=delivery_state):
                name = f"2026-07-26-0900-claude-{record_type}-{delivery_state}.md"
                result = self.lint(
                    {name: self.delivery_note(record_type, delivery_state)}
                )
                self.assertEqual(self.failures_about(result.stdout, name), [])

    def test_a_pair_the_table_still_refuses_fails_by_name(self) -> None:
        for record_type, delivery_state in (
            ("implementation-report", "verified"),
            ("verification", "deployed"),
            ("decision", "planned"),
        ):
            with self.subTest(record_type=record_type, delivery_state=delivery_state):
                name = f"2026-07-26-0900-claude-{record_type}-{delivery_state}.md"
                result = self.lint(
                    {name: self.delivery_note(record_type, delivery_state)}
                )
                self.assertEqual(
                    self.failures_about(result.stdout, name),
                    [
                        f"FAIL sesja {name}: niedozwolona para record_type: "
                        f"{record_type} / delivery_state: {delivery_state}"
                    ],
                )

    def test_a_thin_and_a_durable_note_keep_the_pre_existing_exit_status(self) -> None:
        budget = self.documented_budgets(self.skill_text("brain-memory"))["thin"]
        thin = "2026-07-26-0900-claude-gruby-thin.md"
        durable = "2026-07-26-1000-claude-durable.md"
        result = self.lint(
            {
                thin: self.note(profile="thin", padding=2 * budget),
                durable: self.note(profile="durable"),
            }
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            [line for line in result.stdout.splitlines() if line.startswith("FAIL")],
            [],
            result.stdout,
        )
        self.assertEqual(len(self.warnings_about(result.stdout, thin)), 1)
        self.assertEqual(self.warnings_about(result.stdout, durable), [])

    def test_a_pre_cutover_note_is_never_measured_against_a_profile(self) -> None:
        """The contract binds only notes from the cutover; so does the profile."""
        name = "2026-07-01-0900-claude-historyczny-thin.md"
        result = self.lint({name: self.note(profile="thin", padding=40_000)})
        self.assertEqual(self.warnings_about(result.stdout, name), [], result.stdout)
        self.assertEqual(
            [line for line in result.stdout.splitlines() if line.startswith("FAIL")],
            [],
            result.stdout,
        )

    def failures_about(self, output: str, note_name: str) -> list[str]:
        return [
            line
            for line in output.splitlines()
            if line.startswith("FAIL") and note_name in line
        ]

    # Two independent mechanisms guard this bullet — the heading must be there
    # and the table under it must carry a row — and each one is asserted through
    # the message only it emits. A single "Routing pamięci appears in some FAIL"
    # assertion passes on a mutant that deletes either check, because the other
    # one then produces a FAIL naming the same section: measured, both arms of
    # the card walk left it green.

    def test_a_thin_receipt_still_owes_its_routing_section(self) -> None:
        """No profile drops a section the vault's own contract requires."""
        name = "2026-07-26-0900-claude-thin-bez-routingu.md"
        stripped = self.note(profile="thin").split("## Routing pamięci")[0]
        result = self.lint({name: stripped})
        self.assertTrue(
            [
                line
                for line in self.failures_about(result.stdout, name)
                if line.endswith("brak ## Routing pamięci")
            ],
            result.stdout,
        )

    def test_a_thin_receipt_owes_a_non_empty_routing_table(self) -> None:
        """The section may route nothing, but it is never an empty heading."""
        name = "2026-07-26-0900-claude-thin-pusty-routing.md"
        emptied = (
            self.note(profile="thin").split("## Routing pamięci")[0]
            + "## Routing pamięci\n\nBrak wyroutowanych elementów.\n"
        )
        result = self.lint({name: emptied})
        self.assertTrue(
            [
                line
                for line in self.failures_about(result.stdout, name)
                if "nie ma tabeli" in line
            ],
            result.stdout,
        )

    # --- the two writers and the linter cannot disagree ---------------------

    def test_both_skills_state_the_same_profiles_selection_rule_and_budgets(
        self,
    ) -> None:
        brain = self.skill_text("brain-memory")
        wrapup = self.skill_text("session-wrap-up")
        budgets = self.documented_budgets(brain)
        self.assertEqual(set(budgets), {"thin", "durable"}, budgets)
        self.assertLess(budgets["thin"], budgets["durable"])
        self.assertEqual(self.documented_budgets(wrapup), budgets)
        rule = self.selection_rule(brain)
        self.assertGreaterEqual(len(rule), 3, rule)
        self.assertEqual(self.selection_rule(wrapup), rule)
        for text in (brain, wrapup):
            self.assertIn("receipt_profile: thin", text)
            self.assertIn("receipt_profile: durable", text)

    def test_the_linter_budgets_match_the_budgets_both_skills_publish(self) -> None:
        documented = self.documented_budgets(self.skill_text("brain-memory"))
        reader = SESSION_QUALITY.read_text(encoding="utf-8")
        block = re.search(r"PROFILE_BUDGETS = \{([^\n]+)\}", reader)
        self.assertIsNotNone(block, "session_quality.py carries no profile budget")
        assert block is not None
        implemented = {
            name: int(value.replace("_", ""))
            for name, value in re.findall(r'"(\w+)": ([\d_]+)', block.group(1))
        }
        self.assertEqual(implemented, documented)

    @assertion_subject("prose-contract")
    def test_the_profile_adds_no_record_type_or_delivery_state_value(self) -> None:
        reader = SESSION_QUALITY.read_text(encoding="utf-8")
        for vocabulary in ("record_type", "delivery_state"):
            with self.subTest(vocabulary=vocabulary):
                self.assertIn(f'"{vocabulary}"', reader)
        for profile in ("thin", "durable"):
            self.assertNotRegex(
                reader, rf'"(?:record_type|delivery_state)": [^\n]*{profile}'
            )

    @assertion_subject("prose-contract")
    def test_both_skills_apply_profiles_only_to_qualifying_tasks(self) -> None:
        for skill in ("brain-memory", "session-wrap-up"):
            with self.subTest(skill=skill):
                text = " ".join(self.skill_text(skill).split())
                self.assertIn(
                    "Each qualifying top-level task gets exactly one receipt.", text
                )
                self.assertIn(
                    "If the task does not pass the qualification gate, write no "
                    "receipt and select no profile.",
                    text,
                )
                self.assertIn(
                    "Purely executional changes whose result and context are "
                    "recoverable from the artifacts produce no note.",
                    text,
                )


LOCAL_PYTHON = Path("/usr/local/bin/python3")

# A stub MCP server standing in for the endpoint the profile points at. It
# answers one newline-delimited JSON-RPC request per line and reports whatever
# identity the fixture gives it, which is how a corpus mismatch is produced
# without touching the config: `profile.py` validates the declared agent and
# corpora by exact equality, so only the server's own answer can disagree.
HEALTHY_STUB = """import json, sys
AGENT = {agent!r}
CORPORA = {corpora!r}
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    request = json.loads(line)
    if request.get("method") == "initialize":
        result = {{"protocolVersion": "2024-11-05", "serverInfo": {{"name": "stub"}}}}
    elif request.get("params", {{}}).get("name") == "memory_status":
        status = json.dumps({{"agent": AGENT, "corpora": CORPORA}})
        result = {{"content": [{{"type": "text", "text": status}}]}}
    else:
        result = {{"content": [{{"type": "text", "text": "1 trafienie"}}]}}
    sys.stdout.write(
        json.dumps({{"jsonrpc": "2.0", "id": request.get("id"), "result": result}}) + "\\n"
    )
    sys.stdout.flush()
"""

HANGING_STUB = "import time\ntime.sleep(120)\n"

MALFORMED_STUB = "import sys\nsys.stdout.write('nie-json\\n')\n"


class BrainMemorySemanticLayerTests(unittest.TestCase):
    """Registration, transport, readiness, corpus and query as five verdicts.

    Registration and transport only ever said whether a client is configured and
    whether the host answers. Server readiness, canonical identity and query
    health had no verdict at all, so "registered but the index is empty" and
    "host unreachable" read the same. Each fixture below stands the endpoint up
    as a stub `ssh_memory_server.py` inside a throwaway home; nothing here reads
    the operator's config, the real vault, or the network.
    """

    SERVER_NAME = "ssh_memory_server.py"

    @classmethod
    def setUpClass(cls) -> None:
        for tool in ("jq", "bash"):
            if shutil.which(tool) is None:
                raise unittest.SkipTest(f"doctor.sh needs {tool}")
        if not LOCAL_PYTHON.exists():
            raise unittest.SkipTest(
                "the local_stdio profile pins /usr/local/bin/python3 as its command"
            )

    def run_doctor(
        self, stub: str | None, *, mcp_configured: bool = True
    ) -> tuple[subprocess.CompletedProcess[str], float, Path]:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            server = home / self.SERVER_NAME
            server.write_text(stub if stub is not None else "", encoding="utf-8")
            config_dir = home / ".config" / "plumbrule"
            config_dir.mkdir(parents=True)
            config = {
                "installed_agents": [],
                "mcp_configured": mcp_configured,
                "brain_memory": {
                    "schema_version": 1,
                    "vault_root": str((FIXTURES / "setup-vault").resolve()),
                    "profile": "local_stdio",
                    "local_stdio": {
                        "command": str(LOCAL_PYTHON),
                        "args": [str(server)],
                        "env": {
                            "OPENCLAW_MCP_REMOTE_OPENCLAW": "/usr/local/bin/openclaw",
                            "OPENCLAW_MCP_DEFAULT_AGENT": "main",
                            "OPENCLAW_MCP_CANONICAL_AGENT": "main",
                            "OPENCLAW_MCP_ARTIFACT_CORPORA": "impl-guides,audits",
                            "OPENCLAW_MCP_TIMEOUT_SEC": "150",
                        },
                        "timeout": 150,
                    },
                },
            }
            (config_dir / "config.json").write_text(
                json.dumps(config), encoding="utf-8"
            )
            ssh_log = home / "ssh-called"
            ssh = home / "ssh"
            ssh.write_text(f"#!/bin/sh\ntouch '{ssh_log}'\nexit 1\n", encoding="utf-8")
            ssh.chmod(0o700)
            env = dict(os.environ)
            env["PATH"] = f"{home}:{env.get('PATH', '')}"
            started = time.monotonic()
            result = subprocess.run(
                ["bash", str(DOCTOR), "--target-home", str(home)],
                capture_output=True,
                text=True,
                check=False,
                env=env,
            )
            return result, time.monotonic() - started, ssh_log

    @staticmethod
    def verdicts(output: str, label: str) -> list[str]:
        return [line for line in output.splitlines() if f"MCP {label}:" in line]

    def assert_one_verdict(self, output: str, label: str, prefix: str) -> str:
        lines = self.verdicts(output, label)
        self.assertEqual(len(lines), 1, f"{label}: {output}")
        self.assertTrue(lines[0].startswith(prefix), lines[0])
        return lines[0]

    def test_a_healthy_server_prints_one_verdict_line_per_layer(self) -> None:
        result, _, ssh_log = self.run_doctor(
            HEALTHY_STUB.format(agent="main", corpora="impl-guides,audits")
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for label in ("rejestracja", "transport", "gotowość", "korpus", "zapytanie"):
            with self.subTest(layer=label):
                self.assertEqual(len(self.verdicts(result.stdout, label)), 1)
        for label in ("gotowość", "korpus", "zapytanie"):
            with self.subTest(layer=label):
                self.assert_one_verdict(result.stdout, label, "OK")
        self.assertFalse(ssh_log.exists(), "local_stdio must never invoke SSH")

    def test_a_hanging_server_is_bounded_and_warns_instead_of_hanging(self) -> None:
        result, elapsed, _ = self.run_doctor(HANGING_STUB)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        # The client's own call timeout is 150 s. A diagnostic that could wait
        # that long per layer is what this bound exists to prevent, so the whole
        # three-layer run must finish far inside a single client timeout.
        self.assertLess(elapsed, 60.0, result.stdout)
        for label in ("gotowość", "korpus", "zapytanie"):
            with self.subTest(layer=label):
                line = self.assert_one_verdict(result.stdout, label, "WARN")
                self.assertIn("brak odpowiedzi w ciągu", line)

    def test_a_corpus_mismatch_warns_while_readiness_and_query_still_pass(
        self,
    ) -> None:
        result, _, _ = self.run_doctor(
            HEALTHY_STUB.format(agent="executor", corpora="notes")
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assert_one_verdict(result.stdout, "gotowość", "OK")
        self.assert_one_verdict(result.stdout, "zapytanie", "OK")
        line = self.assert_one_verdict(result.stdout, "korpus", "WARN")
        self.assertIn("agent main", line)
        self.assertIn("korpus impl-guides", line)

    def test_malformed_output_is_a_parse_warning_not_a_readiness_pass(self) -> None:
        result, _, _ = self.run_doctor(MALFORMED_STUB)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for label in ("gotowość", "korpus", "zapytanie"):
            with self.subTest(layer=label):
                line = self.assert_one_verdict(result.stdout, label, "WARN")
                self.assertIn("błąd parsowania", line)

    def test_every_semantic_layer_failing_still_exits_zero(self) -> None:
        result, _, _ = self.run_doctor(HANGING_STUB)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("lokalna konfiguracja jest spójna", result.stdout)

    def test_an_unconfigured_mcp_skips_each_layer_explicitly(self) -> None:
        result, _, _ = self.run_doctor(None, mcp_configured=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for label in ("gotowość", "korpus", "zapytanie"):
            with self.subTest(layer=label):
                line = self.assert_one_verdict(result.stdout, label, "WARN")
                self.assertIn("brak zadeklarowanej konfiguracji MCP", line)

    def test_the_bound_is_not_gnu_timeout(self) -> None:
        # macOS ships neither `timeout` nor `gtimeout`, so a bound spelled with
        # either is a bound that silently does not run here.
        for script in (DOCTOR, DOCTOR.parent / "lib.sh"):
            with self.subTest(script=script.name):
                text = script.read_text(encoding="utf-8")
                code = "\n".join(
                    line
                    for line in text.splitlines()
                    if not line.lstrip().startswith("#")
                )
                self.assertIsNone(re.search(r"(?<![\w.-])g?timeout\b", code), script)

    def test_the_client_call_timeout_constants_are_untouched(self) -> None:
        profile = PROFILE.read_text(encoding="utf-8")
        self.assertIn("DEFAULT_TIMEOUT = 150", profile)
        self.assertIn('"OPENCLAW_MCP_TIMEOUT_SEC": "150"', profile)


class EvergreenMeasureTests(unittest.TestCase):
    @staticmethod
    def bash_blocks() -> tuple[str, str, str]:
        skill = (ROOT / "brain-memory" / "SKILL.md").read_text(encoding="utf-8")
        section = skill.split(
            "### The evergreen files: one vintage, no inline history", 1
        )[1].split("\n### ", 1)[0]
        blocks = re.findall(r"```bash\n(.*?)\n\s*```", section, re.DOTALL)
        return blocks[0], blocks[1], blocks[2]

    def run_measure(
        self, pattern: str, measure: str
    ) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as directory:
            core = Path(directory) / "core.md"
            core.write_text(
                "---\n"
                "updated: 2026-11-04\n"
                "---\n"
                "## ISO 2026-11-01\n"
                "## 2.11.2026\n"
                "## 3 listopada 2026\n"
                "## Dateless heading\n"
                "A dated paragraph: 2026-11-05.\n",
                encoding="utf-8",
            )
            return subprocess.run(
                ["bash", "-c", f'{pattern}\nf="$1"\n{measure}', "bash", str(core)],
                capture_output=True,
                text=True,
                check=False,
                env={**os.environ, "LC_ALL": "C"},
            )

    def test_inline_history_counts_all_heading_notations(self) -> None:
        pattern, _, inline_history = self.bash_blocks()
        result = self.run_measure(pattern, inline_history)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "3")

    def test_vintages_count_updated_and_all_heading_notations(self) -> None:
        pattern, vintages, _ = self.bash_blocks()
        result = self.run_measure(pattern, vintages)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "4")
