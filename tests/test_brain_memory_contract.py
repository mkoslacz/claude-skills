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

    def test_vault_on_retired_contract_2_warns_and_is_not_validated(self) -> None:
        result = self.run_doctor("contract2-vault")
        self.assertEqual(
            [
                line
                for line in self.lines(result.stdout, "WARN")
                if "session_contract: 2" in line
            ],
            [
                "WARN sesje: manifest deklaruje session_contract: 2, którego ten "
                "linter nie zna; pomijam walidację"
            ],
        )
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

    def test_the_skip_warning_names_the_first_files_and_counts_the_rest(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            sessions = Path(directory) / "AI/Sessions"
            shutil.copytree(FIXTURES / "unmatched-notes-vault/AI/Sessions", sessions)
            for number in range(1, 8):
                (sessions / f"luzna-{number}.md").write_text("x", encoding="utf-8")
            result = subprocess.run(
                [
                    ISOLATED_YAML_PYTHON,
                    str(SESSION_QUALITY),
                    "validate",
                    "--vault",
                    directory,
                    "--format",
                    "doctor",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(
            [line for line in result.stdout.splitlines() if "pominięto" in line],
            [
                "WARN sesje: pominięto 8 plik(ów) *.md niepasujących do wzorca nazwy "
                "sesji (bez __manifest.md): luzna-1.md, luzna-2.md, luzna-3.md, "
                "luzna-4.md, luzna-5.md i 3 więcej"
            ],
        )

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
    """Behavioral controls for the public structured reader."""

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


class SessionContract4Tests(unittest.TestCase):
    """Format 4: a short required set, checked through the public doctor."""

    NAME = "2026-12-24-2000-claude-przyklad.md"
    MANIFEST = (
        "---\nsession_contract: 4\nsession_contract_cutover: 2026-12-24-0000\n---\n"
    )
    NOTE = """---
type: ai-session
session_contract: 4
occurred_at: 2026-12-24T19:00:00+01:00
tool: claude
topic: wymyślony przykład
outcome: done
delivery_state: not-applicable
semantic_summary: "Wymyślone streszczenie wymyślonej pracy."
retrieval: [wymyślony system, wymyślona zmiana, wymyślony wynik]
artifacts: ["vault:AI/Rules/Core.md", "repo:nieznane@0000000:docs/brak.md"]
supersedes: []
---

## Cel
Przykład.

## Co ustalono
- Wynik.

## Dowody i źródła
- Wymyślona próba: zielona.
"""

    @classmethod
    def setUpClass(cls) -> None:
        for tool in ("jq", "bash"):
            if shutil.which(tool) is None:
                raise unittest.SkipTest(f"doctor.sh needs {tool}")

    def run_lint(
        self,
        text: str,
        *args: str,
        single: bool = True,
        manifest: str = MANIFEST,
        name: str = NAME,
    ) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            sessions = base / "vault/AI/Sessions"
            sessions.mkdir(parents=True)
            (base / "vault/AI/Rules").mkdir()
            for path in ("AI/__manifest.md", "AI/Rules/Core.md"):
                (base / "vault" / path).write_text("# przykład\n", encoding="utf-8")
            (sessions / "__manifest.md").write_text(manifest, encoding="utf-8")
            (sessions / name).write_text(text, encoding="utf-8")
            config = base / "home/.config/brain-memory/config.json"
            config.parent.mkdir(parents=True)
            config.write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "vault_root": str(base / "vault"),
                        "installed_agents": [],
                        "mcp_configured": False,
                        "brain_memory_session_quality_python": ISOLATED_YAML_PYTHON,
                    }
                ),
                encoding="utf-8",
            )
            command = ["bash", str(DOCTOR), "--target-home", str(base / "home")]
            command.append("--session-quality")
            if single:
                command.extend(("--note", name))
            return subprocess.run(
                [*command, *args], capture_output=True, text=True, check=False
            )

    def lint(
        self,
        text: str,
        *,
        single: bool = True,
        manifest: str = MANIFEST,
        name: str = NAME,
    ) -> tuple[int, list[str], list[str]]:
        """Return the exit status and the FAIL and WARN lines for one note."""
        result = self.run_lint(text, single=single, manifest=manifest, name=name)
        lines = result.stdout.splitlines()
        return (
            result.returncode,
            [line for line in lines if line.startswith("FAIL")],
            [line for line in lines if line.startswith("WARN") and name in line],
        )

    def changed(self, old: str, new: str) -> str:
        self.assertEqual(self.NOTE.count(old), 1, old)
        return self.NOTE.replace(old, new)

    def test_the_control_note_passes_without_the_sections_format_4_dropped(
        self,
    ) -> None:
        # It has artifacts but no "Co powstało", no tables, no `review_after`, and
        # its `repo:` ref names a repository this check does not know.
        for single in (True, False):
            with self.subTest(single=single):
                self.assertEqual(self.lint(self.NOTE, single=single), (0, [], []))

    def test_each_planted_defect_fails_on_its_own(self) -> None:
        prefix = f"FAIL sesja {self.NAME}: "
        summary = 'semantic_summary: "Wymyślone streszczenie wymyślonej pracy."\n'
        cases = {
            "yaml": (
                self.changed("topic: wymyślony", "topic: [wymyślony"),
                "niepoprawny YAML: ",
            ),
            "summary": (
                self.changed(summary, ""),
                "brak lub niepoprawne pole semantic_summary ",
            ),
            "occurred-at": (
                self.changed("occurred_at: 2026-12-24T19:00:00+01:00\n", ""),
                "brak lub niepoprawne pole occurred_at ",
            ),
            "tool": (
                self.changed("tool: claude", "tool: notatnik"),
                "brak lub niepoprawne pole tool ",
            ),
            "findings-section": (
                self.changed("## Co ustalono\n", ""),
                "brak ## Co ustalono",
            ),
            "vault-path": (
                self.changed("AI/Rules/Core.md", "AI/Rules/Brak.md"),
                "artifacts: nie ma pliku vault:AI/Rules/Brak.md",
            ),
            "old-format": (
                self.changed("session_contract: 4", "session_contract: 3"),
                "oczekiwany jest session_contract: 4 ",
            ),
        }
        for label, (text, message) in cases.items():
            with self.subTest(label=label):
                status, failures, _ = self.lint(text)
                self.assertEqual(status, 1)
                self.assertEqual(
                    [line[: len(prefix + message)] for line in failures],
                    [prefix + message],
                )

    def test_every_required_field_and_section_is_required(self) -> None:
        for field in (
            "type",
            "occurred_at",
            "tool",
            "topic",
            "outcome",
            "delivery_state",
            "semantic_summary",
            "retrieval",
        ):
            with self.subTest(field=field):
                empty = re.sub(rf"(?m)^{field}: .*$", f"{field}: []", self.NOTE)
                self.assertEqual(self.lint(empty)[0], 1)
        self.assertEqual(self.lint(self.changed("## Cel\n", ""))[0], 1)

    def test_a_note_without_its_evidence_section_fails(self) -> None:
        for heading in ("## Dowody i źródła\n", "## Cel\n"):
            with self.subTest(heading=heading):
                self.assertEqual(
                    self.lint(self.changed(heading, "")),
                    (1, [f"FAIL sesja {self.NAME}: brak {heading.strip()}"], []),
                )

    def test_an_empty_evidence_section_fails(self) -> None:
        evidence = "- Wymyślona próba: zielona.\n"
        failure = (
            f"FAIL sesja {self.NAME}: ## Dowody i źródła jest puste; "
            "podaj dowód albo napisz, dlaczego go nie ma"
        )
        for text in ("", "\n- \n", "\n## Otwarte\n- Kto i kiedy.\n"):
            with self.subTest(text=text):
                self.assertEqual(
                    self.lint(self.changed(evidence, text)), (1, [failure], [])
                )
        stated = self.changed(evidence, "Dowodu nie ma, bo to przykład.\n")
        self.assertEqual(self.lint(stated), (0, [], []))

    def test_retrieval_needs_three_phrases(self) -> None:
        phrases = "[wymyślony system, wymyślona zmiana, wymyślony wynik]"
        for value in ("[jedna, druga]", "[jedna, druga, '']", "jedna druga trzecia"):
            with self.subTest(value=value):
                self.assertEqual(
                    self.lint(self.changed(phrases, value)),
                    (
                        1,
                        [
                            f"FAIL sesja {self.NAME}: brak lub niepoprawne pole "
                            "retrieval (oczekiwano list of at least 3 strings)"
                        ],
                        [],
                    ),
                )

    def test_an_older_note_is_checked_by_its_own_format(self) -> None:
        """An added line must not ask for a rewrite into the vault's newer format."""
        older = "2026-12-20-1000-claude-starsza.md"
        source = FIXTURES / "contract3-vault/AI/Sessions"
        valid = (source / "2026-07-25-1000-claude-poprawna-v3.md").read_text("utf-8")
        broken = (source / "2026-07-25-1200-codex-bez-routingu.md").read_text("utf-8")
        retired = self.changed("session_contract: 4", "session_contract: 2")
        undeclared = self.changed("session_contract: 4\n", "")
        self.assertEqual(self.lint(valid, name=older), (0, [], []))
        status, failures, _ = self.lint(broken, name=older)
        self.assertEqual(status, 1)
        self.assertEqual(
            failures.count(f"FAIL sesja {older}: brak ## Routing pamięci"), 1
        )
        self.assertEqual(self.lint(self.NOTE, name=older), (0, [], []))
        self.assertEqual(
            self.lint(self.changed("## Cel\n", ""), name=older),
            (1, [f"FAIL sesja {older}: brak ## Cel"], []),
        )
        for text, declared in ((retired, 2), (undeclared, None)):
            with self.subTest(declared=declared):
                self.assertEqual(
                    self.lint(text, name=older),
                    (
                        0,
                        [],
                        [
                            f"WARN sesja {older}: starszy wpis deklaruje "
                            f"session_contract: {declared}, którego ten linter nie "
                            "sprawdza"
                        ],
                    ),
                )

    def test_only_a_note_from_before_a_valid_cutover_keeps_its_own_format(
        self,
    ) -> None:
        valid = (
            FIXTURES
            / "contract3-vault/AI/Sessions/2026-07-25-1000-claude-poprawna-v3.md"
        ).read_text("utf-8")
        undated = self.MANIFEST.replace("2026-12-24-0000", "jutro")
        for name, manifest, window in (
            (self.NAME, self.MANIFEST, "2026-12-24-0000"),
            ("2026-12-20-1000-claude-starsza.md", undated, None),
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    self.lint(valid, name=name, manifest=manifest)[:2],
                    (
                        1,
                        [
                            f"FAIL sesja {name}: oczekiwany jest session_contract: 4 "
                            f"(window={window}, note={name})"
                        ],
                    ),
                )

    def test_a_repo_ref_must_resolve_in_a_repository_the_check_knows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo, commit = SessionQualityBehaviourTests.git_repo(root)
            sessions = root / "vault/AI/Sessions"
            sessions.mkdir(parents=True)
            (sessions / "__manifest.md").write_text(self.MANIFEST, encoding="utf-8")
            invented = "f" * 40
            cases = {
                f"repo:fixture@{commit}:docs/report.md": None,
                f"repo:fixture@{commit}:docs/": None,
                f"repo:fixture@{commit}": None,
                f"change:repo:fixture@{commit}:docs/report.md": None,
                f"repo:fixture@{invented}:docs/report.md": "invalid-git-object",
                f"change:repo:fixture@{invented}": "invalid-git-object",
                f"repo:fixture@{commit}:docs/brak.md": "missing-path",
                f"repo:fixture@{commit}:../poza.md": "unsafe-path",
                f"repo:nieznane@{invented}:docs/brak.md": None,
                "repo:fixture:docs/bez-commita.md": None,
                "host:wymyslony:/tmp/plik.md": None,
            }
            for field in ("artifacts", "supersedes"):
                for ref, code in cases.items():
                    text = re.sub(rf"(?m)^{field}: .*$", "", self.NOTE).replace(
                        "retrieval:", f"{field}: [{json.dumps(ref)}]\nretrieval:"
                    )
                    text = text.replace('"vault:AI/Rules/Core.md", ', "")
                    (sessions / self.NAME).write_text(text, encoding="utf-8")
                    for single in (True, False):
                        with self.subTest(field=field, ref=ref, single=single):
                            result = subprocess.run(
                                [
                                    ISOLATED_YAML_PYTHON,
                                    str(SESSION_QUALITY),
                                    "validate",
                                    "--vault",
                                    str(root / "vault"),
                                    "--repo-root",
                                    f"fixture={repo}",
                                    *(("--note", self.NAME) if single else ()),
                                ],
                                capture_output=True,
                                text=True,
                                check=False,
                            )
                            severity = "fail" if single else "warn"
                            self.assertEqual(
                                [
                                    (issue["severity"], issue["code"], issue["message"])
                                    for issue in json.loads(result.stdout)["issues"]
                                ],
                                []
                                if code is None
                                else [
                                    (
                                        severity,
                                        "invalid-repo-ref",
                                        f"{field}: nie znaleziono commita albo pliku "
                                        f"({code}): {ref}",
                                    )
                                ],
                            )
                            self.assertEqual(
                                result.returncode, int(single and code is not None)
                            )

    def test_the_doctor_checks_refs_into_the_toolkit_repository(self) -> None:
        text = self.changed("repo:nieznane@0000000", f"repo:claude-skills@{'f' * 40}")
        self.assertEqual(self.lint(text)[0], 1)

    def test_format_4_ignores_a_receipt_profile(self) -> None:
        text = self.changed("tool: claude", "tool: claude\nreceipt_profile: thin")
        self.assertEqual(self.lint(text + "p" * 13_000 + "\n"), (0, [], []))

    def test_a_missing_vault_file_only_warns_in_a_whole_vault_review(self) -> None:
        for field, old, new in (
            ("artifacts", "AI/Rules/Core.md", "AI/Rules/Brak.md"),
            ("supersedes", "supersedes: []", "supersedes: [vault:AI/Rules/Brak.md]"),
        ):
            message = f"sesja {self.NAME}: {field}: nie ma pliku vault:AI/Rules/Brak.md"
            text = self.changed(old, new)
            with self.subTest(field=field):
                self.assertEqual(self.lint(text), (1, [f"FAIL {message}"], []))
                self.assertEqual(
                    self.lint(text, single=False), (0, [], [f"WARN {message}"])
                )

    def test_a_vault_ref_may_name_a_directory_but_never_leave_the_vault(self) -> None:
        self.assertEqual(
            self.lint(self.changed("AI/Rules/Core.md", "AI/Rules/")), (0, [], [])
        )
        self.assertEqual(
            self.lint(self.changed("AI/Rules/Core.md", "../home"))[1],
            [f"FAIL sesja {self.NAME}: artifacts: nie ma pliku vault:../home"],
        )

    def test_an_impossible_cutover_is_treated_like_a_malformed_one(self) -> None:
        defective = self.changed("tool: claude", "tool: notatnik")
        for cutover in ("jutro", "2026-12-24-2460", "2026-13-01-0000"):
            manifest = self.MANIFEST.replace("2026-12-24-0000", cutover)
            with self.subTest(cutover=cutover):
                output = self.run_lint(defective, single=False, manifest=manifest)
                self.assertEqual(output.returncode, 1, output.stdout)
                self.assertEqual(
                    [
                        line
                        for line in output.stdout.splitlines()
                        if "session_contract_cutover" in line
                    ],
                    [
                        "WARN sesje: niepoprawny session_contract_cutover: "
                        f"{cutover}; traktuję jak brak"
                    ],
                )
                self.assertEqual(
                    sum("pole tool " in line for line in output.stdout.splitlines()), 1
                )

    def test_an_impossible_since_is_refused(self) -> None:
        output = self.run_lint(self.NOTE, "--since", "2026-12-24-2460", single=False)
        self.assertEqual(output.returncode, 1, output.stdout)
        self.assertEqual(
            output.stderr, "error: --since must be a valid YYYY-MM-DD-HHMM\n"
        )

    def test_antigravity_is_a_known_tool_in_format_4_only(self) -> None:
        text = self.changed("tool: claude", "tool: antigravity")
        self.assertEqual(self.lint(text), (0, [], []))
        older = text.replace("session_contract: 4", "session_contract: 3")
        _, failures, _ = self.lint(
            older, manifest=self.MANIFEST.replace("contract: 4", "contract: 3")
        )
        self.assertEqual(sum("pole tool " in line for line in failures), 1, failures)

    def test_a_preference_without_a_rules_file_only_warns(self) -> None:
        text = self.NOTE + "- Preferencja: krótkie notatki.\n"
        self.assertEqual(
            self.lint(text),
            (
                0,
                [],
                [
                    f"WARN sesja {self.NAME}: wygląda na preferencję/korektę bez "
                    "śladu routingu do AI/Rules/"
                ],
            ),
        )
        self.assertEqual(self.lint(text + "- Zapis: AI/Rules/Core.md.\n"), (0, [], []))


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
    rules: list[str]


class StartupRoutingContractTests(unittest.TestCase):
    """The startup read: which rule files a task opens, and when the profile is read."""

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
                rules=re.findall(r"`(\w+)`", cells[2]),
            )
        return rows

    def test_the_routing_table_makes_the_owner_profile_conditional(self) -> None:
        table = self.routing_table()
        self.assertEqual(
            {name for name, row in table.items() if row.owner_profile},
            {"people", "company", "communication"},
        )

    def test_the_routing_table_opens_the_core_rules_and_one_topic_file(self) -> None:
        self.assertEqual(
            {name: row.rules for name, row in self.routing_table().items()},
            {
                "code": ["Core", "Code"],
                "ui": ["Core", "Design"],
                "report": ["Core", "Reports"],
                "vault": ["Core"],
                "people": ["Core"],
                "company": ["Core"],
                "communication": ["Core"],
            },
        )

    @assertion_subject("prose-contract")
    def test_the_schema_reads_the_rule_files_and_not_the_whole_agreement(self) -> None:
        schema = self.schema_text()
        self.assertIn("<vault_root>/AI/Rules/", schema)
        self.assertNotIn("Working-Agreement", schema)


if __name__ == "__main__":
    unittest.main()


class ReceiptProfileContractTests(unittest.TestCase):
    """The thin/durable receipt profile, executed rather than merely asserted.

    Nothing here reads the operator's vault: every case writes a synthetic vault
    into a throwaway directory, points a throwaway home at it, and runs the real
    `doctor.sh --session-quality` against it. Only format 3 notes have a declared
    profile and a budget; the two skills no longer name either.
    """

    BUDGETS = {"thin": 2_500, "durable": 12_000}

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

    def selection_rule(self, text: str) -> list[str]:
        """The bullets that ask for a full note, in order, exactly as written."""
        rule: list[str] = []
        inside = False
        for line in text.splitlines():
            if "a short one otherwise:" in line:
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
        budget = self.BUDGETS["thin"]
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
        budget = self.BUDGETS["thin"]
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
        budget = self.BUDGETS["thin"]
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

    @assertion_subject("prose-contract")
    def test_both_skills_state_the_same_rule_for_a_full_note_and_no_limit(
        self,
    ) -> None:
        brain = self.skill_text("brain-memory")
        wrapup = self.skill_text("session-wrap-up")
        rule = self.selection_rule(brain)
        self.assertGreaterEqual(len(rule), 3, rule)
        self.assertEqual(self.selection_rule(wrapup), rule)
        for text in (brain, wrapup):
            self.assertNotIn("receipt_profile", text)
            self.assertIn("a note has no size limit", " ".join(text.split()))

    def test_a_format_3_note_keeps_both_budgets(self) -> None:
        for profile, budget in self.BUDGETS.items():
            with self.subTest(profile=profile):
                name = f"2026-07-26-0900-claude-{profile}.md"
                result = self.lint({name: self.note(profile=profile, padding=budget)})
                self.assertEqual(
                    [
                        line.split(" B,")[0]
                        for line in self.warnings_about(result.stdout, name)
                    ],
                    [f"WARN sesja {name}: profil {profile} ma budżet {budget}"],
                )

    @assertion_subject("prose-contract")
    def test_the_skill_asks_what_a_decision_covers_and_what_it_rejected(self) -> None:
        text = " ".join(self.skill_text("brain-memory").split())
        self.assertIn(
            "Record a decision with its reason, what was rejected, whom and what it "
            "applies to, and when to revisit it",
            text,
        )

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
    def test_both_skills_write_one_note_and_only_for_qualifying_tasks(self) -> None:
        for skill in ("brain-memory", "session-wrap-up"):
            with self.subTest(skill=skill):
                text = " ".join(self.skill_text(skill).split())
                self.assertIn(
                    "Each qualifying top-level task gets exactly one receipt.", text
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
