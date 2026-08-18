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
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DOCTOR = ROOT / "brain-memory" / "setup" / "doctor.sh"
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "brain-memory"
CUTOVER = "2026-07-24-1720"


class BrainMemoryContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("jq") is None:
            raise unittest.SkipTest("doctor.sh needs jq")
        if shutil.which("bash") is None:
            raise unittest.SkipTest("doctor.sh needs bash")

    def run_doctor(self, vault: str, *args: str) -> subprocess.CompletedProcess[str]:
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
                        # No agent and no MCP: this run exercises only the
                        # session-quality path.
                        "installed_agents": [],
                        "mcp_configured": False,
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

    # --- the script never learns the version from this repository -----------

    def test_doctor_does_not_hardcode_a_contract_number_for_validation(self) -> None:
        text = DOCTOR.read_text(encoding="utf-8")
        self.assertIn("frontmatter_value \"$manifest\" 'session_contract'", text)
        self.assertIn("session_contract_cutover", text)
        self.assertNotIn("grep -Fqx 'session_contract: 2'", text)

    # --- CR-47: frontmatter is captured once, not re-read per field ---------

    def test_validate_session_reads_frontmatter_once_not_per_field(self) -> None:
        """The read-once rewrite's own contract, stated verbatim in its DoD:
        this construct re-read and re-parsed the note once per required
        field (13 base, 4 more on contract 3) — its absence is what the
        awk-invocation drop (117 -> 17 on the same 5-note fixture, measured
        with the awk-counting shim from the guide's own reading command)
        actually depends on.
        """
        text = DOCTOR.read_text(encoding="utf-8")
        self.assertNotIn('frontmatter_block "$note" | grep', text)
        self.assertIn("block_field_value", text)


if __name__ == "__main__":
    unittest.main()
