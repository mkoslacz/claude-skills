"""Regression coverage for the local-only brain-memory receipt boundary."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SETUP = REPO_ROOT / "brain-memory" / "setup" / "setup.sh"
DOCTOR = REPO_ROOT / "brain-memory" / "setup" / "doctor.sh"

DIRECT_RECEIPT_POLICY = (
    "Codex and Claude Code write a qualifying V3 receipt directly to the configured local "
    "`<vault_root>/AI/Sessions/`; OpenClaw, `openclaw_memory`, admission slots, and "
    "bot-host availability are never prerequisites for that write."
)


class BrainMemoryLocalOnlyTests(unittest.TestCase):
    maxDiff = None

    def run_command(
        self, command: list[str], *, env: dict[str, str], input_text: str | None = None
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            command,
            cwd=REPO_ROOT,
            env=env,
            input=input_text,
            text=True,
            capture_output=True,
            check=False,
            timeout=30,
        )

    def make_fake_executable(self, path: Path, body: str) -> None:
        path.write_text(body, encoding="utf-8")
        path.chmod(0o755)

    def write_minimal_vault(self, vault: Path) -> None:
        sessions = vault / "AI" / "Sessions"
        sessions.mkdir(parents=True)
        (vault / "AI" / "__manifest.md").write_text("# test vault\n", encoding="utf-8")
        (sessions / "__manifest.md").write_text(
            "---\n"
            "session_contract: 3\n"
            "session_contract_cutover: 2026-07-26-1200\n"
            "---\n"
            "# session manifest\n",
            encoding="utf-8",
        )

    def write_valid_v3_receipt(self, vault: Path) -> None:
        (vault / "AI" / "Sessions" / "2026-07-26-1200-codex-local-only.md").write_text(
            "---\n"
            "type: ai-session\n"
            "session_contract: 3\n"
            "date: 2026-07-26\n"
            "occurred_at: 2026-07-26T12:00:00+02:00\n"
            "recorded_at: 2026-07-26T12:00:00+02:00\n"
            "tool: codex\n"
            "capture: manual\n"
            "topic: local-only receipt boundary\n"
            "outcome: done\n"
            "record_type: configuration\n"
            "delivery_state: verified\n"
            'semantic_summary: "Local V3 receipt was written without an OpenClaw dependency."\n'
            "retrieval: [local vault, direct receipt, admission independence]\n"
            "artifacts: []\n"
            "source_refs: [repo:test@abc123:brain-memory]\n"
            "provenance_refs: [verify:test:local-only]\n"
            "canonical_files: [repo:test]\n"
            "decision_ids: []\n"
            "---\n\n"
            "# Lokalny receipt\n\n"
            "## Cel\n\n"
            "Sprawdzić lokalny zapis bez OpenClaw.\n\n"
            "## Co ustalono\n\n"
            "Receipt V3 nie wymaga MCP ani hosta bota.\n\n"
            "## Stan wykonania i provenance\n\n"
            "| Rola | Dokładna referencja | Stan / granica | Co i dlaczego |\n"
            "|---|---|---|---|\n"
            "| verify | `test:local-only` | verified, not deployed | Test lokalnego kontraktu |\n\n"
            "## Routing pamięci\n\n"
            "| Element | Typ | Miejsce kanoniczne albo powód `session-only` | Akcja wykonana | Dowód / źródło | Weryfikacja |\n"
            "|---|---|---|---|---|---|\n"
            "| Granica local-only | lekcja | `repo:test` | zaktualizowano | test | n/d |\n",
            encoding="utf-8",
        )

    def test_local_only_bootstrap_hooks_and_receipt_lint(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            home = root / "home"
            vault = root / "vault"
            bin_dir = root / "bin"
            marker = root / "network-called"
            bin_dir.mkdir()
            self.write_minimal_vault(vault)

            self.make_fake_executable(bin_dir / "codex", "#!/bin/sh\nexit 0\n")
            self.make_fake_executable(bin_dir / "claude", "#!/bin/sh\nexit 0\n")
            network_probe = (
                '#!/bin/sh\n: > "$BRAIN_MEMORY_TEST_NETWORK_MARKER"\nexit 97\n'
            )
            self.make_fake_executable(bin_dir / "ssh", network_probe)
            self.make_fake_executable(bin_dir / "ssh-keygen", network_probe)

            env = os.environ.copy()
            env.pop("XDG_CONFIG_HOME", None)
            env["HOME"] = str(home)
            env["PATH"] = f"{bin_dir}{os.pathsep}{env['PATH']}"
            env["BRAIN_MEMORY_CODEX_BIN"] = str(bin_dir / "codex")
            env["BRAIN_MEMORY_TEST_NETWORK_MARKER"] = str(marker)

            setup = self.run_command(
                [
                    str(SETUP),
                    "--vault",
                    str(vault),
                    "--agents",
                    "codex,claude",
                    "--apply",
                    "--skip-mcp",
                    "--target-home",
                    str(home),
                ],
                env=env,
            )
            self.assertEqual(setup.returncode, 0, setup.stdout + setup.stderr)
            self.assertFalse(
                marker.exists(), "local-only setup attempted a network command"
            )

            config = json.loads(
                (home / ".config" / "brain-memory" / "config.json").read_text(
                    encoding="utf-8"
                )
            )
            resolved_vault = vault.resolve()
            self.assertEqual(config["vault_root"], str(resolved_vault))
            self.assertFalse(config["mcp_configured"])

            pointer = (home / ".codex" / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("zapisujesz **bezpośrednio lokalnie**", pointer)
            self.assertIn("slot admission", pointer)

            for hook, hook_input in (
                (
                    home / ".codex" / "hooks" / "brain-memory-codex-session-start.sh",
                    None,
                ),
                (
                    home / ".claude" / "hooks" / "brain-memory-claude-session-start.sh",
                    '{"cwd": "/tmp/project"}\n',
                ),
            ):
                result = self.run_command([str(hook)], env=env, input_text=hook_input)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                context = json.loads(result.stdout)["hookSpecificOutput"][
                    "additionalContext"
                ]
                self.assertIn(str(resolved_vault / "AI"), context)
                self.assertIn("slot admission", context)
            self.assertFalse(marker.exists(), "local hooks attempted a network command")

            self.write_valid_v3_receipt(vault)
            lint = self.run_command(
                [
                    str(DOCTOR),
                    "--target-home",
                    str(home),
                    "--session-quality-only",
                    "--since",
                    "2026-07-26-1200",
                ],
                env=env,
            )
            self.assertEqual(lint.returncode, 0, lint.stdout + lint.stderr)
            self.assertIn("zwalidowano: 1", lint.stdout)
            self.assertFalse(
                marker.exists(), "session-quality-only attempted a network command"
            )

    def test_wrap_up_contract_explicitly_excludes_openclaw_admission(self) -> None:
        for path in (
            REPO_ROOT / "brain-memory" / "SKILL.md",
            REPO_ROOT / "session-wrap-up" / "SKILL.md",
        ):
            self.assertIn(
                DIRECT_RECEIPT_POLICY, path.read_text(encoding="utf-8"), str(path)
            )

        for path in (
            REPO_ROOT
            / "brain-memory"
            / "setup"
            / "templates"
            / "codex-session-start.sh",
            REPO_ROOT
            / "brain-memory"
            / "setup"
            / "templates"
            / "claude-session-start.sh",
        ):
            content = path.read_text(encoding="utf-8")
            self.assertIn("bezpośrednio lokalnie", content, str(path))
            self.assertIn("slot admission", content, str(path))


if __name__ == "__main__":
    unittest.main()
