"""`tools/plumbrule-env` runs one command in the published gate environment."""

from __future__ import annotations

import os
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / "tools" / "plumbrule-env"


def run(*command: str, home: str = "/nonexistent-home") -> subprocess.CompletedProcess:
    environment = {
        "HOME": home,
        "PATH": "/usr/bin:/bin",
        "PYTHONPATH": "/planted/pythonpath",
        "VIRTUAL_ENV": "/planted/venv",
    }
    return subprocess.run(
        [str(WRAPPER), *command],
        capture_output=True,
        text=True,
        env=environment,
        check=False,
    )


class PlumbruleEnvTests(unittest.TestCase):
    def test_a_child_sees_neither_planted_variable(self) -> None:
        result = run("/usr/bin/env")
        names = {line.partition("=")[0] for line in result.stdout.splitlines()}
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertTrue({"PYTHONPATH", "VIRTUAL_ENV"}.isdisjoint(names), names)

    def test_the_two_directories_lead_the_path_in_order(self) -> None:
        result = run("/bin/sh", "-c", 'printf %s "$PATH"', home="/home/fixture")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(
            "/home/fixture/.claude/skills-runtime/bin:/opt/homebrew/bin:/usr/bin:/bin",
            result.stdout,
        )

    def test_the_childs_exit_status_and_arguments_pass_through_unsplit(self) -> None:
        result = run("/bin/sh", "-c", 'printf "%s|" "$@"; exit 7', "x", "a b", "c'd")
        self.assertEqual((7, "a b|c'd|"), (result.returncode, result.stdout))

    def test_no_command_prints_one_usage_line_and_exits_two(self) -> None:
        result = run()
        self.assertEqual((2, ""), (result.returncode, result.stdout))
        self.assertEqual(1, len(result.stderr.splitlines()), result.stderr)
        self.assertIn("usage:", result.stderr)

    def test_git_records_the_wrapper_executable(self) -> None:
        listed = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-s", "--", "tools/plumbrule-env"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
        if listed:
            self.assertEqual("100755", listed[0])
        else:
            # Not yet added: Git will record the mode the file carries on disk.
            self.assertTrue(os.access(WRAPPER, os.X_OK))

    @unittest.skipUnless(shutil.which("shellcheck"), "shellcheck is not installed")
    def test_shellcheck_accepts_the_wrapper(self) -> None:
        result = subprocess.run(
            ["shellcheck", "--severity=error", str(WRAPPER)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, result.returncode, result.stdout)


if __name__ == "__main__":
    unittest.main()
