"""Tests for trusted-root registration and the installed Codex guardian copy."""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import tomllib
import unittest
from unittest import mock

import tests
from tests.test_guardian_host import CALLER, GUARDIAN, runtime_record
from tools import guardian_register

ROOT = Path(__file__).resolve().parents[1]
COPY_NAMES = (
    "guardian_host.py",
    "codex",
    "__init__.py",
    "launch_preconditions.py",
)


class GuardianRegisterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.home = self.base / "home"
        self.home.mkdir()
        self.claude_dir = self.base / "claude"
        self.claude_dir.mkdir()
        self.codex_home = self.base / "codex"
        self.codex_home.mkdir()
        self.data_home = self.base / "data"
        self.data_home.mkdir()
        self.claude_file = self.claude_dir / ".claude.json"
        self.claude_file.write_text('{"projects": {}}\n', encoding="utf-8")
        self.claude_file.chmod(0o640)
        self.codex_file = self.codex_home / "config.toml"
        self.codex_file.write_text("# codex config\n", encoding="utf-8")
        self.root = self.make_toolkit("toolkit")

    def make_toolkit(self, name: str) -> Path:
        root = self.base / name
        (root / "references").mkdir(parents=True)
        (root / "tools").mkdir()
        (root / "version.txt").write_text("1.0.0\n", encoding="utf-8")
        (root / "references" / "finding_guard.py").write_text(
            "VALUE = 1\n", encoding="utf-8"
        )
        for path in COPY_NAMES:
            source = ROOT / "tools" / path
            target = root / "tools" / path
            shutil.copyfile(source, target)
            target.chmod(source.stat().st_mode & 0o777)
        return root.resolve()

    def environment(self) -> dict[str, str]:
        return {
            "HOME": str(self.home),
            "CLAUDE_CONFIG_DIR": str(self.claude_dir),
            "CODEX_HOME": str(self.codex_home),
            "XDG_DATA_HOME": str(self.data_home),
        }

    def invoke(
        self, root: Path, extra_env: dict[str, str] | None = None
    ) -> tuple[int, str, str]:
        environment = self.environment()
        environment.update(extra_env or {})
        stdout = io.StringIO()
        stderr = io.StringIO()
        with (
            mock.patch.dict(os.environ, environment, clear=True),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            status = guardian_register.main(["--root", str(root)])
        return status, stdout.getvalue(), stderr.getvalue()

    def copy_paths(self) -> list[Path]:
        base = self.data_home / "plumbrule"
        return [
            base / "bin" / "guardian_host.py",
            base / "bin" / "codex",
            base / "tools" / "__init__.py",
            base / "tools" / "launch_preconditions.py",
        ]

    def rule_paths(self) -> list[Path]:
        return sorted((self.codex_home / "rules").glob("plumbrule-guardian-*.rules"))

    @staticmethod
    def read_rule_pattern(path: Path) -> list[str]:
        line = path.read_text(encoding="utf-8").splitlines()[1]
        encoded = line.partition("pattern=[")[2].partition("], decision=")[0]
        return json.loads(f"[{encoded}]")

    def test_two_toolkit_roots_get_two_trust_entries_and_rules(self) -> None:
        second = self.make_toolkit("second-toolkit")

        first_status, first_out, first_err = self.invoke(self.root)
        second_status, second_out, second_err = self.invoke(second)

        self.assertEqual((first_status, second_status), (0, 0))
        self.assertEqual(first_err, "")
        self.assertEqual(second_err, "")
        claude = json.loads(self.claude_file.read_text(encoding="utf-8"))
        codex = tomllib.loads(self.codex_file.read_text(encoding="utf-8"))
        self.assertEqual(
            {
                path: value["hasTrustDialogAccepted"]
                for path, value in claude["projects"].items()
            },
            {str(self.root): True, str(second): True},
        )
        self.assertEqual(
            {path: value["trust_level"] for path, value in codex["projects"].items()},
            {str(self.root): "trusted", str(second): "trusted"},
        )
        rules = self.rule_paths()
        self.assertEqual(len(rules), 2)
        patterns = [self.read_rule_pattern(path) for path in rules]
        self.assertEqual(
            {tuple(pattern) for pattern in patterns},
            {
                (
                    str(self.data_home / "plumbrule" / "bin" / "guardian_host.py"),
                    "--root",
                    str(self.root),
                ),
                (
                    str(self.data_home / "plumbrule" / "bin" / "guardian_host.py"),
                    "--root",
                    str(second),
                ),
            },
        )
        self.assertEqual(first_out.count("codex rules "), 1)
        self.assertEqual(second_out.count("codex rules "), 1)

    def test_repeat_is_byte_and_mtime_identical_without_backup(self) -> None:
        status, _, _ = self.invoke(self.root)
        self.assertEqual(status, 0)
        paths = [
            self.claude_file,
            self.codex_file,
            *self.copy_paths(),
            *self.rule_paths(),
        ]
        before = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in paths}
        backups = (
            sorted(self.claude_dir.glob("*.plumbrule-backup-*")),
            sorted(self.codex_home.glob("*.plumbrule-backup-*")),
        )

        status, output, error = self.invoke(self.root)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertIn(f"claude trust {self.root}: unchanged", output)
        self.assertIn(f"codex trust {self.root}: unchanged", output)
        self.assertIn("codex wrapper", output)
        self.assertEqual(
            {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in paths},
            before,
        )
        self.assertEqual(
            (
                sorted(self.claude_dir.glob("*.plumbrule-backup-*")),
                sorted(self.codex_home.glob("*.plumbrule-backup-*")),
            ),
            backups,
        )

    def test_relative_missing_and_file_roots_leave_configuration_unchanged(
        self,
    ) -> None:
        old_claude = self.claude_file.read_bytes()
        old_codex = self.codex_file.read_bytes()
        regular_file = self.base / "regular-file"
        regular_file.write_text("file\n", encoding="utf-8")
        for root in (Path("relative-root"), self.base / "missing", regular_file):
            with self.subTest(root=root):
                stdout = io.StringIO()
                stderr = io.StringIO()
                with (
                    mock.patch.dict(os.environ, self.environment(), clear=True),
                    contextlib.redirect_stdout(stdout),
                    contextlib.redirect_stderr(stderr),
                ):
                    status = guardian_register.main(["--root", str(root)])
                self.assertEqual(status, 2)
                self.assertEqual(stdout.getvalue(), "")
                self.assertEqual(len(stderr.getvalue().splitlines()), 1)
                self.assertIn(str(root), stderr.getvalue())
                self.assertEqual(self.claude_file.read_bytes(), old_claude)
                self.assertEqual(self.codex_file.read_bytes(), old_codex)

    def test_symlink_root_registers_and_prints_its_canonical_path(self) -> None:
        alias = self.base / "toolkit-alias"
        alias.symlink_to(self.root, target_is_directory=True)

        status, output, error = self.invoke(alias)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertTrue(all(str(self.root) in line for line in output.splitlines()))
        self.assertEqual(
            set(json.loads(self.claude_file.read_text(encoding="utf-8"))["projects"]),
            {str(self.root)},
        )

    def test_new_claude_entry_uses_the_eight_field_default(self) -> None:
        self.claude_file.write_text('{"projects": {}}\n', encoding="utf-8")

        status, output, error = self.invoke(self.root)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertEqual(output.splitlines()[0], f"claude trust {self.root}: written")
        entry = json.loads(self.claude_file.read_text(encoding="utf-8"))["projects"][
            str(self.root)
        ]
        self.assertEqual(
            entry,
            {
                "allowedTools": [],
                "mcpContextUris": [],
                "mcpServers": {},
                "enabledMcpjsonServers": [],
                "disabledMcpjsonServers": [],
                "hasTrustDialogAccepted": True,
                "hasClaudeMdExternalIncludesApproved": False,
                "hasClaudeMdExternalIncludesWarningShown": False,
            },
        )

    def test_false_claude_trust_changes_only_the_trust_key(self) -> None:
        old_document = {
            "projects": {
                str(self.root): {
                    "hasTrustDialogAccepted": False,
                    "keep": {"value": 7},
                }
            },
            "other": ["unchanged"],
        }
        self.claude_file.write_text(json.dumps(old_document), encoding="utf-8")

        status, output, error = self.invoke(self.root)

        new_document = json.loads(self.claude_file.read_text(encoding="utf-8"))
        old_document["projects"][str(self.root)].pop("hasTrustDialogAccepted")
        new_without_key = json.loads(json.dumps(new_document))
        new_without_key["projects"][str(self.root)].pop("hasTrustDialogAccepted")
        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertEqual(output.splitlines()[0], f"claude trust {self.root}: written")
        self.assertEqual(old_document, new_without_key)

    def test_held_claude_lock_times_out_without_removing_lock_or_writing(self) -> None:
        lock = Path(f"{self.claude_file}.lock")
        lock.mkdir()
        original = self.claude_file.read_bytes()

        with mock.patch.object(guardian_register, "LOCK_WAIT_SECONDS", 0.01):
            status, output, error = self.invoke(self.root)

        self.assertEqual(status, 1)
        self.assertEqual(error, "")
        self.assertIn(
            f"claude trust {self.root}: refused — timed out waiting for {lock}",
            output,
        )
        self.assertTrue(lock.is_dir())
        self.assertEqual(self.claude_file.read_bytes(), original)

    def test_created_claude_lock_is_removed_after_registration(self) -> None:
        status, _, error = self.invoke(self.root)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertFalse(Path(f"{self.claude_file}.lock").exists())

    def test_malformed_claude_json_is_refused_without_a_file_write(self) -> None:
        self.claude_file.write_text("{broken\n", encoding="utf-8")
        original = self.claude_file.read_bytes()

        status, output, error = self.invoke(self.root)

        self.assertEqual(status, 1)
        self.assertEqual(error, "")
        self.assertTrue(output.startswith(f"claude trust {self.root}: refused"))
        self.assertEqual(self.claude_file.read_bytes(), original)
        self.assertEqual(list(self.claude_dir.glob("*.plumbrule-backup-*")), [])

    def test_claude_backup_preserves_old_bytes_and_mode_and_new_mode_is_0600(
        self,
    ) -> None:
        old_bytes = self.claude_file.read_bytes()
        self.claude_file.chmod(0o644)

        status, _, error = self.invoke(self.root)

        backups = list(self.claude_dir.glob(".claude.json.plumbrule-backup-*"))
        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), old_bytes)
        self.assertEqual(stat.S_IMODE(backups[0].stat().st_mode), 0o644)
        self.assertEqual(stat.S_IMODE(self.claude_file.stat().st_mode), 0o600)

    def test_existing_codex_table_gets_one_line_and_preserves_other_bytes(self) -> None:
        old = (
            f'# retained\n[projects."{self.root}"] # header comment\n'
            "# comment retained\nother = 1\n"
        )
        self.codex_file.write_text(old, encoding="utf-8")

        status, output, error = self.invoke(self.root)

        expected = old.replace(
            f'[projects."{self.root}"] # header comment\n',
            f'[projects."{self.root}"] # header comment\ntrust_level = "trusted"\n',
            1,
        )
        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertEqual(output.splitlines()[1], f"codex trust {self.root}: written")
        self.assertEqual(self.codex_file.read_text(encoding="utf-8"), expected)
        self.assertEqual(
            tomllib.loads(expected)["projects"][str(self.root)]["trust_level"],
            "trusted",
        )

    def test_absent_codex_table_is_appended_without_changing_existing_bytes(
        self,
    ) -> None:
        old = "# no trailing newline"
        self.codex_file.write_text(old, encoding="utf-8")

        status, _, error = self.invoke(self.root)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertEqual(
            self.codex_file.read_text(encoding="utf-8"),
            f'{old}\n[projects."{self.root}"]\ntrust_level = "trusted"\n',
        )

    def test_empty_projects_table_is_preserved_when_root_table_is_appended(
        self,
    ) -> None:
        old = "[projects]\n"
        self.codex_file.write_text(old, encoding="utf-8")

        status, _, error = self.invoke(self.root)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertEqual(
            self.codex_file.read_text(encoding="utf-8"),
            f'{old}[projects."{self.root}"]\ntrust_level = "trusted"\n',
        )

    def test_toml_readback_mismatch_is_refused_without_a_write(self) -> None:
        original = self.codex_file.read_bytes()
        parser = guardian_register._parse_toml

        def mismatching_parser(text: str) -> dict[str, object]:
            result = parser(text)
            if 'trust_level = "trusted"' in text:
                result["unexpected"] = True
            return result

        with mock.patch.object(
            guardian_register, "_parse_toml", side_effect=mismatching_parser
        ):
            status, output, error = self.invoke(self.root)

        self.assertEqual(status, 1)
        self.assertEqual(error, "")
        self.assertIn("TOML document changed outside the trust key", output)
        self.assertEqual(self.codex_file.read_bytes(), original)
        self.assertEqual(list(self.codex_home.glob("*.plumbrule-backup-*")), [])

    def assert_claude_only(self) -> None:
        wrapper, *codex_files = self.copy_paths()
        self.assertEqual(
            wrapper.read_bytes(), (self.root / "tools/guardian_host.py").read_bytes()
        )
        self.assertEqual(stat.S_IMODE(wrapper.stat().st_mode), 0o555)
        self.assertFalse(any(path.exists() for path in codex_files))
        self.assertEqual(self.rule_paths(), [])

    def test_no_trust_installs_nothing(self) -> None:
        for environment in ({"SKIP_CODEX": "1", "SKIP_CLAUDE": "1"}, {}):
            if not environment:
                self.claude_file.unlink()
                self.codex_file.unlink()
            self.assertEqual(self.invoke(self.root, environment)[0], 0)
            self.assertFalse(any(path.exists() for path in self.copy_paths()))
            self.assertEqual(self.rule_paths(), [])

    def test_absent_codex_configuration_or_home_is_skipped(self) -> None:
        self.codex_file.unlink()

        status, output, error = self.invoke(self.root)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertIn(
            f"codex trust {self.root}: skipped — configuration file is absent", output
        )
        self.assertEqual(self.rule_paths(), [])
        self.assert_claude_only()

        missing_home = self.base / "missing-codex-home"
        status, output, error = self.invoke(
            self.root, {"CODEX_HOME": str(missing_home)}
        )
        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertIn("codex trust", output)
        self.assertFalse(missing_home.exists())
        self.assert_claude_only()

    def test_explicit_untrusted_value_is_never_overwritten(self) -> None:
        original = f'[projects."{self.root}"]\ntrust_level = "untrusted"\n'
        self.codex_file.write_text(original, encoding="utf-8")

        status, output, error = self.invoke(self.root)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertEqual(
            output.splitlines()[1],
            f'codex trust {self.root}: skipped — trust_level is "untrusted"; '
            "an explicit value is never overwritten",
        )
        self.assertEqual(self.codex_file.read_text(encoding="utf-8"), original)
        self.assertEqual(self.rule_paths(), [])
        self.assert_claude_only()

    def test_missing_tomllib_refuses_codex_registration_by_name(self) -> None:
        original = self.codex_file.read_bytes()

        with mock.patch.object(guardian_register, "tomllib", None):
            status, output, error = self.invoke(self.root)

        self.assertEqual(status, 1)
        self.assertEqual(error, "")
        self.assertIn("tomllib is unavailable", output)
        self.assertEqual(self.codex_file.read_bytes(), original)
        self.assertEqual(self.rule_paths(), [])
        self.assert_claude_only()

    def test_consumer_root_gets_no_wrapper_or_rule(self) -> None:
        consumer = (self.base / "consumer").resolve()
        (consumer / "references").mkdir(parents=True)
        (consumer / "version.txt").write_text("0.1\n", encoding="utf-8")
        (consumer / "references" / "finding_guard.py").write_text(
            "\n", encoding="utf-8"
        )

        status, output, error = self.invoke(consumer)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertIn(f"codex wrapper {consumer}: skipped — not a toolkit root", output)
        self.assertEqual(self.rule_paths(), [])
        self.assertFalse((self.data_home / "plumbrule" / "bin").exists())

    def test_xdg_data_home_inside_root_refuses_without_copy_or_rule(self) -> None:
        status, output, error = self.invoke(
            self.root, {"XDG_DATA_HOME": str(self.root / "data")}
        )

        self.assertEqual(status, 1)
        self.assertEqual(error, "")
        self.assertIn("codex wrapper", output)
        self.assertIn("refused — copy destination is inside the toolkit root", output)
        self.assertEqual(self.rule_paths(), [])
        self.assertFalse((self.root / "data").exists())

    def test_copy_is_read_only_and_equal_to_all_sources_and_rule_is_narrow(
        self,
    ) -> None:
        status, output, error = self.invoke(self.root)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        copies = self.copy_paths()
        sources = [
            self.root / "tools" / "guardian_host.py",
            self.root / "tools" / "codex",
            self.root / "tools" / "__init__.py",
            self.root / "tools" / "launch_preconditions.py",
        ]
        for source, target in zip(sources, copies, strict=True):
            self.assertTrue(target.is_file())
            self.assertFalse(target.is_symlink())
            self.assertEqual(target.read_bytes(), source.read_bytes())
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o555)
        self.assertEqual(len(self.rule_paths()), 1)
        pattern = self.read_rule_pattern(self.rule_paths()[0])
        self.assertEqual(
            pattern,
            [str(copies[0]), "--root", str(self.root)],
        )
        self.assertFalse(any(token.startswith(f"{self.root}/") for token in pattern))
        self.assertEqual(
            output.splitlines()[2],
            f"codex wrapper {self.root}: written: {self.data_home}/plumbrule/bin",
        )

    def test_stale_copy_is_replaced_and_repeat_preserves_every_mtime(self) -> None:
        status, _, _ = self.invoke(self.root)
        self.assertEqual(status, 0)
        copies = self.copy_paths()
        wrapper = copies[0]
        wrapper.chmod(0o755)
        wrapper.write_bytes(wrapper.read_bytes() + b"# stale\n")
        copies[1].chmod(0o755)
        copies[1].write_bytes(b"truncated\n")
        copies[2].unlink()

        status, output, error = self.invoke(self.root)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertIn("codex wrapper", output)
        for source, target in zip(
            [self.root / "tools" / name for name in COPY_NAMES], copies, strict=True
        ):
            self.assertEqual(target.read_bytes(), source.read_bytes())
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o555)
        before = [path.stat().st_mtime_ns for path in copies + self.rule_paths()]
        status, repeat_output, error = self.invoke(self.root)
        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertIn("codex wrapper", repeat_output)
        self.assertEqual(
            [path.stat().st_mtime_ns for path in copies + self.rule_paths()], before
        )

    def test_symlink_copy_is_replaced_without_touching_its_target(self) -> None:
        status, _, _ = self.invoke(self.root)
        self.assertEqual(status, 0)
        wrapper = self.copy_paths()[0]
        target = self.base / "symlink-target.py"
        target.write_bytes(b"outside\n")
        wrapper.unlink()
        wrapper.symlink_to(target)

        status, _, error = self.invoke(self.root)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertFalse(wrapper.is_symlink())
        self.assertEqual(
            wrapper.read_bytes(),
            (self.root / "tools" / "guardian_host.py").read_bytes(),
        )
        self.assertEqual(target.read_bytes(), b"outside\n")

    def test_default_and_toolchain_rules_are_untouched(self) -> None:
        rules_dir = self.codex_home / "rules"
        rules_dir.mkdir()
        default = rules_dir / "default.rules"
        toolchain = rules_dir / "plumbrule-toolchain.rules"
        default.write_bytes(b"default bytes\n")
        toolchain.write_bytes(b"toolchain bytes\n")

        status, _, error = self.invoke(self.root)

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertEqual(default.read_bytes(), b"default bytes\n")
        self.assertEqual(toolchain.read_bytes(), b"toolchain bytes\n")

    def test_no_runtime_processes_are_started(self) -> None:
        calls = self.base / "calls.jsonl"
        stub_dir = self.base / "stubs"
        stub_dir.mkdir()
        for name in ("claude", "codex", "tmux", "gh"):
            stub = stub_dir / name
            stub.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, sys\n"
                f"with open({str(calls)!r}, 'a', encoding='utf-8') as h:\n"
                "    h.write("
                "json.dumps([os.path.basename(sys.argv[0]), *sys.argv[1:]]) "
                "+ '\\n')\n",
                encoding="utf-8",
            )
            stub.chmod(0o755)

        path = f"{stub_dir}{os.pathsep}{Path(sys.executable).parent}"
        status, _, error = self.invoke(self.root, {"PATH": path})

        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        self.assertFalse(calls.exists())

    def test_script_subprocess_registers_with_repository_removed_from_pythonpath(
        self,
    ) -> None:
        environment = self.environment()
        inherited_pythonpath = os.environ.get("PYTHONPATH", "")
        environment["PYTHONPATH"] = os.pathsep.join(
            entry
            for entry in inherited_pythonpath.split(os.pathsep)
            if entry and Path(entry).resolve() != ROOT
        )
        python = shutil.which("python3") or sys.executable
        result = subprocess.run(
            [
                python,
                str(ROOT / "tools" / "guardian_register.py"),
                "--root",
                str(self.root),
            ],
            cwd=self.base,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertIn(f"claude trust {self.root}: written", result.stdout)
        self.assertIn(f"codex trust {self.root}: written", result.stdout)

    def test_installed_launcher_runs_the_stub_from_its_own_tree(self) -> None:
        status, _, error = self.invoke(self.root)
        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        stub_dir = self.base / "stub-bin"
        stub_dir.mkdir()
        calls = self.base / "codex-calls.jsonl"
        binary = stub_dir / "codex"
        binary.write_text(
            "#!/usr/bin/env python3\n"
            "import json, sys\n"
            f"open({str(calls)!r}, 'a', encoding='utf-8').write("
            "json.dumps(sys.argv[1:]) + '\\n')\n",
            encoding="utf-8",
        )
        binary.chmod(0o755)
        launcher = self.copy_paths()[1]
        python_dir = self.base / "launcher-interpreter"
        python_dir.mkdir()
        (python_dir / "python3").symlink_to(sys.executable)
        environment = {
            "HOME": str(self.home),
            "CODEX_HOME": str(self.codex_home),
            "PATH": f"{stub_dir}{os.pathsep}{python_dir}",
            "PLUMBRULE_CODEX_BINARY": str(binary),
        }
        result = subprocess.run(
            [str(launcher), "--version"],
            cwd=self.base,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            calls.read_text(encoding="utf-8").splitlines(), ['["--version"]']
        )

    def test_execpolicy_allows_only_the_installed_wrapper_prefix(self) -> None:
        codex = self.enterContext(tests.native_agent_cli("codex"))
        if codex is None:
            self.skipTest("codex is not available for execpolicy check")
        status, _, error = self.invoke(self.root)
        self.assertEqual(status, 0)
        self.assertEqual(error, "")
        rule = self.rule_paths()[0]
        wrapper = self.copy_paths()[0]
        environment = {"CODEX_HOME": str(self.codex_home), "HOME": str(self.home)}
        cases = (
            ([str(wrapper), "--root", str(self.root), "has-session"], "allow"),
            (
                [
                    str(self.root / "tools" / "guardian_host.py"),
                    "--root",
                    str(self.root),
                    "has-session",
                ],
                "no-match",
            ),
            ([str(wrapper), "has-session"], "no-match"),
            (["tmux", "has-session", "-t", "=plumbrule-guardian"], "no-match"),
            (["codex", "queue", "--thread", "id", "--message", "m"], "no-match"),
            (["gh", "api", "user", "--jq", ".login"], "no-match"),
        )
        for command, expected in cases:
            with self.subTest(command=command):
                result = subprocess.run(
                    [
                        codex,
                        "execpolicy",
                        "check",
                        "--rules",
                        str(rule),
                        "--",
                        *command,
                    ],
                    env=environment,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                payload = json.loads(result.stdout)
                self.assertIn("matchedRules", payload)
                if expected == "allow":
                    self.assertTrue(payload["matchedRules"])
                else:
                    self.assertEqual(payload["matchedRules"], [])

    def test_codex_report_only_cannot_register_even_directly(self) -> None:
        env = runtime_record(
            self.home, Path.cwd(), "codex", CALLER, "danger-full-access"
        )
        env["CODEX_HOME"] = str(self.home / ".codex")
        original = self.claude_file.read_bytes()
        status, _, error = self.invoke(self.root, env)
        self.assertEqual(status, 2)
        self.assertIn("danger-full-access", error)
        self.assertEqual(self.claude_file.read_bytes(), original)
        self.assertFalse(self.copy_paths()[0].exists())
        self.assertEqual(self.rule_paths(), [])

    def test_a_moved_codex_record_cannot_register(self) -> None:
        env = runtime_record(self.home, self.base, "codex", CALLER)
        env["CODEX_HOME"] = str(self.home / ".codex")
        original = self.claude_file.read_bytes()
        status, _, error = self.invoke(self.root, env)
        self.assertEqual(
            (status, error),
            (2, "guardian_register: caller working directory mismatch\n"),
        )
        self.assertEqual(self.claude_file.read_bytes(), original)
        self.assertEqual(self.rule_paths(), [])

    def test_installed_bridge_all_pairs_and_report_only(self) -> None:
        stubs = self.base / "stubs"
        stubs.mkdir()
        (stubs / "python3").symlink_to(sys.executable)
        (self.root / "references/guardian-mode.md").write_text("standing brief")
        config = self.home / ".config/plumbrule/config.json"
        config.parent.mkdir(parents=True)
        for command in ("claude", "codex", "tmux", "gh"):
            stub = stubs / command
            stub.write_text(
                f"#!{sys.executable}\n"
                + r"""
import json, os, sys
from pathlib import Path
home = Path.home()
command = Path(sys.argv[0]).name
with (home/"calls").open("a") as out:
    print(json.dumps([command,*sys.argv[1:]]),file=out)
if command in ("claude","codex"):
    assert sys.argv[1]=="--model"
    sys.exit(0)
assert command=="tmux"
state = home/"session"
args = sys.argv[1:]
if args[0]=="list-sessions":
    print("plumbrule-guardian" if state.exists() else "other")
elif args[0]=="new-session":
    assert args[:5]==["new-session","-d","-s","plumbrule-guardian","-c"]
    assert args[6]=="-e"
    runtime = Path(args[8]).name
    with state.open("x") as f:
        json.dump(["$1","%1","37","0",runtime,args[7].split("=")[1],""],f)
    os.execvp(args[8],args[8:])
elif args[0]=="list-panes":
    assert args[1:5]==["-s","-t","=plumbrule-guardian:","-F"]
    assert "#{PLUMBRULE_GUARDIAN}" in args[5] and "#{@plumbrule-thread}" in args[5]
    print("\t".join(json.loads(state.read_text())))
elif args[0]=="set-option":
    assert args[1:5]==["-o","-t","$1","@plumbrule-thread"]
    pane = json.loads(state.read_text())
    assert not pane[-1]
    pane[-1]=args[-1]
    state.write_text(json.dumps(pane))
else:
    raise AssertionError(args)
"""
            )
            stub.chmod(0o755)
        wrapper = self.copy_paths()[0]
        inbox = self.home / ".local/state/plumbrule/guardian"
        state = self.home / "session"
        log = self.home / "calls"
        env = {"PATH": str(stubs), "PLUMBRULE_CODEX_BINARY": str(stubs / "codex")}

        def call(who: dict[str, str], *args: str, refuse: bool = False) -> str:
            result = subprocess.run(
                [str(wrapper), "--root", str(self.root), *args],
                cwd=self.root,
                env={**env, **who},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                result.returncode,
                2 if refuse else 0,
                (args, result.stdout, result.stderr),
            )
            if refuse:
                marker, separator, reason = result.stderr.partition(": ")
                self.assertEqual((marker, separator), ("GUARDIAN_HOST_REFUSED", ": "))
                self.assertTrue(reason.strip())
                self.assertEqual(result.stdout, "")
            return result.stdout.strip()

        for runtime, other in (("claude", "codex"), ("codex", "claude")):
            config.write_text(json.dumps({"guardian": {"runtime": runtime}}))
            install = (
                {"SKIP_CODEX": "1"} if runtime == "claude" else {"SKIP_CLAUDE": "1"}
            )
            self.assertEqual(self.invoke(self.root, install)[0], 0)
            if runtime == "claude":
                self.assert_claude_only()
            launcher = runtime_record(self.home, self.root, runtime, CALLER)
            self.assertEqual(call(launcher, "start"), "guardian: spawned")
            marker = json.loads(state.read_text())[5]
            host = dict(
                runtime_record(self.home, self.root, runtime, GUARDIAN),
                TMUX_PANE="%1",
                PLUMBRULE_GUARDIAN=marker,
            )
            call(host, "bind")
            config.write_text(json.dumps({"guardian": {"runtime": other}}))
            for client_runtime, mode in (
                (runtime, ""),
                (other, ""),
                ("codex", "danger-full-access"),
            ):
                with self.subTest(host=runtime, client=client_runtime, mode=mode):
                    client = runtime_record(
                        self.home, self.root, client_runtime, CALLER, mode
                    )
                    output = call(client, "start")
                    self.assertTrue(
                        output.startswith(f"guardian: attached\n{runtime} {GUARDIAN} ")
                    )
                    binding = output.split()[-1]
                    for kind, reply in (
                        ("hello", "ready"),
                        ("question", "answer"),
                        ("report", "notice"),
                    ):
                        body = (
                            "console.log(1);"
                            if kind == "report"
                            else "data\n/rename wrong; touch sentinel"
                        )
                        response = "received;" if kind == "report" else "response"
                        if mode and kind != "report":
                            call(client, "send", binding, kind, body, refuse=True)
                            continue
                        if kind == "hello" and client_runtime == runtime:
                            with subprocess.Popen(
                                [
                                    str(wrapper),
                                    "--root",
                                    str(self.root),
                                    "receive",
                                    "--wait",
                                ],
                                cwd=self.root,
                                env={**env, **host},
                                stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE,
                                text=True,
                            ) as receiver:
                                try:
                                    deadline = time.monotonic() + 5
                                    while (
                                        not inbox.exists()
                                        and time.monotonic() < deadline
                                    ):
                                        time.sleep(0.01)
                                    self.assertTrue(inbox.is_dir())
                                    self.assertIsNone(receiver.poll())
                                    request = call(client, "send", binding, kind, body)
                                    output, error = receiver.communicate(timeout=10)
                                    self.assertEqual(receiver.returncode, 0, error)
                                    delivered = json.loads(output)
                                finally:
                                    if receiver.poll() is None:
                                        receiver.kill()
                        else:
                            request = call(client, "send", binding, kind, body)
                            delivered = json.loads(call(host, "receive"))
                        self.assertEqual(
                            (delivered["id"], delivered["sender"], delivered["text"]),
                            (request, CALLER, body),
                        )
                        self.assertEqual(
                            delivered["header"],
                            f"plumbrule-guardian/1 {kind} from={CALLER} id={request}",
                        )
                        call(host, "reply", request, reply, response)
                        result = json.loads(call(client, "read", binding, request))
                        self.assertEqual(
                            result["header"],
                            f"plumbrule-guardian/1 {reply} from={GUARDIAN} re={request}",
                        )
                        self.assertEqual(result["text"], response)
                        self.assertEqual(list(inbox.iterdir()), [])
                    self.assertFalse((self.root / "sentinel").exists())
            calls = [json.loads(line) for line in log.read_text().splitlines()]
            self.assertEqual([a[0] for a in calls if a[0] != "tmux"], [runtime])
            self.assertEqual(sum(a[1] == "new-session" for a in calls), 1)
            self.assertEqual(sum(a[1] == "set-option" for a in calls), 1)
            inbox.rmdir()
            state.unlink()
            log.unlink()


if __name__ == "__main__":
    unittest.main()
