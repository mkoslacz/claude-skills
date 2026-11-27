"""Tests for the fixed-command Codex guardian host wrapper."""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from tools import guardian_host

ROOT = Path(__file__).resolve().parents[1]
CALLER = "01a2187c-651e-71f2-96ce-9123e5da8a34"
GUARDIAN = "01a21881-ce88-7203-a011-28272fb356b0"
FOREIGN = "00000000-0000-0000-0000-000000000000"
SESSION = "plumbrule-guardian-codex"
TARGET = f"={SESSION}"


class GuardianHostTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.root = self.base / "toolkit"
        (self.root / "references").mkdir(parents=True)
        (self.root / "version.txt").write_text("1.0.0\n", encoding="utf-8")
        (self.root / "references" / "finding_guard.py").write_text(
            "VALUE = 1\n", encoding="utf-8"
        )
        self.root = self.root.resolve()
        self.environment = {
            "HOME": str(self.base / "home"),
            "CODEX_THREAD_ID": CALLER,
            "TMUX_TMPDIR": str(self.base),
        }

    def invoke(
        self,
        arguments: list[str],
        *,
        recorded_thread: str = "",
        child_status: int = 0,
        root: Path | None = None,
        raw: bool = False,
        caller: str = CALLER,
    ) -> tuple[int, list[tuple[list[str], dict[str, object]]], str, str]:
        tokens = arguments if raw else ["--root", str(root or self.root), *arguments]
        return self.invoke_tokens(
            tokens,
            recorded_thread=recorded_thread,
            child_status=child_status,
            environment={**self.environment, "CODEX_THREAD_ID": caller},
        )

    def invoke_tokens(
        self,
        tokens: list[str],
        *,
        recorded_thread: str = "",
        child_status: int = 0,
        environment: dict[str, str] | None = None,
    ) -> tuple[int, list[tuple[list[str], dict[str, object]]], str, str]:
        calls: list[tuple[list[str], dict[str, object]]] = []

        def run(
            command: list[str], **options: object
        ) -> subprocess.CompletedProcess[str]:
            calls.append((command, options))
            captured = bool(options.get("capture_output"))
            return subprocess.CompletedProcess(
                command,
                child_status,
                stdout=recorded_thread if captured else None,
                stderr="" if captured else None,
            )

        stdout = io.StringIO()
        stderr = io.StringIO()
        with (
            mock.patch.dict(os.environ, environment or self.environment, clear=True),
            mock.patch.object(guardian_host.subprocess, "run", side_effect=run),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            status = guardian_host.main(tokens)
        return status, calls, stdout.getvalue(), stderr.getvalue()

    def wrapper_copy(self, directory: Path) -> Path:
        directory.mkdir(parents=True, exist_ok=True)
        target = directory / "guardian_host.py"
        shutil.copyfile(ROOT / "tools" / "guardian_host.py", target)
        target.chmod(0o755)
        return target

    def stub_environment(
        self, calls_file: Path, names: tuple[str, ...]
    ) -> dict[str, str]:
        stub_dir = self.base / "stubs"
        stub_dir.mkdir(exist_ok=True)
        for name in names:
            stub = stub_dir / name
            stub.write_text(
                f"#!{sys.executable}\n"
                "import json, os, sys\n"
                f"with open({str(calls_file)!r}, 'a', encoding='utf-8') as handle:\n"
                "    handle.write("
                "json.dumps([os.path.basename(sys.argv[0]), *sys.argv[1:]]) "
                "+ '\\n')\n",
                encoding="utf-8",
            )
            stub.chmod(0o755)
        interpreter_dir = self.base / "interpreter"
        interpreter_dir.mkdir(exist_ok=True)
        (interpreter_dir / "python3").symlink_to(sys.executable)
        environment = {
            **self.environment,
            "PATH": f"{stub_dir}{os.pathsep}{interpreter_dir}",
        }
        environment.pop("TMUX", None)
        environment.pop("TMUX_PANE", None)
        return environment

    def test_each_accepted_command_uses_its_exact_child_argv(self) -> None:
        prompt = "Ask about this; keep the semicolon inside the prompt."
        question = (
            f"plumbrule-guardian/1 question from={CALLER} id=0123456789abcdef\nQuestion"
        )
        cases = (
            (
                ["has-session"],
                "",
                [["tmux", "has-session", "-t", TARGET]],
            ),
            (
                ["list-panes"],
                "",
                [
                    [
                        "tmux",
                        "list-panes",
                        "-t",
                        f"{TARGET}:",
                        "-F",
                        "#{pane_current_command} #{pane_current_path}",
                    ]
                ],
            ),
            (
                ["show-thread"],
                GUARDIAN,
                [
                    [
                        "tmux",
                        "show-options",
                        "-v",
                        "-t",
                        f"{TARGET}:",
                        "@plumbrule-thread",
                    ]
                ],
            ),
            (
                ["set-thread", CALLER],
                "",
                [
                    [
                        "tmux",
                        "show-options",
                        "-v",
                        "-t",
                        f"{TARGET}:",
                        "@plumbrule-thread",
                    ],
                    [
                        "tmux",
                        "set-option",
                        "-t",
                        f"{TARGET}:",
                        "@plumbrule-thread",
                        CALLER,
                    ],
                ],
            ),
            (
                [
                    "spawn",
                    "--model",
                    "gpt-6.2-sol",
                    "--effort",
                    "high",
                    "--sandbox",
                    "workspace-write",
                    "--approval",
                    "on-request",
                    prompt,
                ],
                "",
                [
                    [
                        "tmux",
                        "new-session",
                        "-d",
                        "-s",
                        SESSION,
                        "-c",
                        str(self.root),
                        str(Path(guardian_host.__file__).parent / "codex"),
                        "--model",
                        "gpt-6.2-sol",
                        "-c",
                        "model_reasoning_effort=high",
                        "--sandbox",
                        "workspace-write",
                        "--ask-for-approval",
                        "on-request",
                        "--disable",
                        "hooks",
                        prompt,
                    ]
                ],
            ),
            (
                ["rename"],
                "",
                [
                    [
                        "tmux",
                        "send-keys",
                        "-t",
                        f"{TARGET}:",
                        f"/rename {SESSION}",
                        "Enter",
                    ]
                ],
            ),
            (
                ["capture"],
                "",
                [["tmux", "capture-pane", "-p", "-t", f"{TARGET}:"]],
            ),
            (
                ["queue", "--thread", GUARDIAN, "--message", question],
                GUARDIAN,
                [
                    [
                        "tmux",
                        "show-options",
                        "-v",
                        "-t",
                        f"{TARGET}:",
                        "@plumbrule-thread",
                    ],
                    ["codex", "queue", "--thread", GUARDIAN, "--message", question],
                ],
            ),
            (["gh-login"], "", [["gh", "api", "user", "--jq", ".login"]]),
            (
                ["gh-owner"],
                "",
                [["gh", "api", "repos/mkoslacz/claude-skills", "--jq", ".owner.login"]],
            ),
        )
        for arguments, recorded_thread, expected in cases:
            with self.subTest(arguments=arguments[0]):
                status, calls, stdout, stderr = self.invoke(
                    arguments, recorded_thread=recorded_thread
                )
                self.assertEqual(status, 0)
                self.assertEqual(stdout, "")
                self.assertEqual(stderr, "")
                self.assertEqual([command for command, _ in calls], expected)

    def test_op02g_refusals_start_no_command_or_only_read_the_thread_option(
        self,
    ) -> None:
        question = (
            f"plumbrule-guardian/1 question from={CALLER} id=0123456789abcdef\nQuestion"
        )
        forged = (
            f"plumbrule-guardian/1 question from={FOREIGN} "
            "id=0123456789abcdef\nQuestion"
        )
        cases = (
            (["has-session", ";", "run-shell", "touch /tmp/no"], "", 0),
            (
                [
                    "spawn",
                    "--model",
                    "m",
                    "--effort",
                    "e",
                    "--sandbox",
                    "danger-full-access",
                    "--approval",
                    "never",
                    "prompt",
                ],
                "",
                0,
            ),
            (["gh-owner", "-X", "DELETE"], "", 0),
            (["gh-login", "-X", "PATCH", "-f", "name=x"], "", 0),
            (["queue", "--thread", FOREIGN, "--message", question], GUARDIAN, 1),
            (["kill-session"], "", 0),
            (["kill-server"], "", 0),
            (
                [
                    "spawn",
                    "--model",
                    "m",
                    "--effort",
                    "e",
                    "--sandbox",
                    "workspace-write",
                    "--approval",
                    "never",
                    "prompt",
                    "-c",
                    str(self.base),
                ],
                "",
                0,
            ),
            (["rename", "any text"], "", 0),
            (["exec", "x"], "", 0),
            (["queue", "--message", question, "--thread", GUARDIAN], "", 0),
            (["set-thread", FOREIGN], "", 0),
            (["has-session", "-t", "=plumbrule-guardian"], "", 0),
            (["queue", "--thread", GUARDIAN, "--message", forged], "", 0),
            (["register", "--root", str(self.base)], "", 0),
            (["set-thread", CALLER], FOREIGN, 1),
        )
        for arguments, recorded_thread, expected_call_count in cases:
            with self.subTest(arguments=arguments):
                status, calls, stdout, stderr = self.invoke(
                    arguments, recorded_thread=recorded_thread
                )
                self.assertEqual(status, 2)
                self.assertEqual(stdout, "")
                self.assertEqual(len(stderr.splitlines()), 1)
                self.assertTrue(stderr.startswith("GUARDIAN_HOST_REFUSED: "))
                self.assertEqual(len(calls), expected_call_count)
                if expected_call_count:
                    self.assertEqual(
                        calls[0][0],
                        [
                            "tmux",
                            "show-options",
                            "-v",
                            "-t",
                            f"{TARGET}:",
                            "@plumbrule-thread",
                        ],
                    )
        for tokens in (["has-session"], ["--root", str(self.base), "has-session"]):
            with self.subTest(tokens=tokens):
                status, calls, stdout, stderr = self.invoke_tokens(tokens)
                self.assertEqual(status, 2)
                self.assertEqual(calls, [])
                self.assertEqual(stdout, "")
                self.assertEqual(len(stderr.splitlines()), 1)

    def test_all_other_invalid_shapes_and_noncanonical_root_are_refused(
        self,
    ) -> None:
        invalid = (
            [
                "spawn",
                "--model",
                "bad model",
                "--effort",
                "high",
                "--sandbox",
                "read-only",
                "--approval",
                "never",
                "prompt",
            ],
            [
                "spawn",
                "--model",
                "m",
                "--effort",
                "High",
                "--sandbox",
                "read-only",
                "--approval",
                "never",
                "prompt",
            ],
            [
                "spawn",
                "--model",
                "m",
                "--effort",
                "high",
                "--sandbox",
                "full",
                "--approval",
                "never",
                "prompt",
            ],
            [
                "spawn",
                "--model",
                "m",
                "--effort",
                "high",
                "--sandbox",
                "read-only",
                "--approval",
                "always",
                "prompt",
            ],
            [
                "spawn",
                "--model",
                "m",
                "--effort",
                "high",
                "--sandbox",
                "read-only",
                "--approval",
                "never",
                "-prompt",
            ],
            ["rename", "extra"],
            ["has-session;"],
            ["has-session", "--input"],
        )
        for arguments in invalid:
            with self.subTest(arguments=arguments):
                status, calls, _, stderr = self.invoke(arguments)
                self.assertEqual(status, 2)
                self.assertEqual(calls, [])
                self.assertEqual(len(stderr.splitlines()), 1)
        stdout = io.StringIO()
        error_output = io.StringIO()
        with (
            mock.patch.dict(os.environ, self.environment, clear=True),
            mock.patch.object(guardian_host.subprocess, "run") as run,
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(error_output),
        ):
            result = guardian_host.main(["--root", f"{self.root}/", "has-session"])
        self.assertEqual(result, 2)
        self.assertEqual(run.call_count, 0)
        self.assertEqual(len(error_output.getvalue().splitlines()), 1)

    def test_set_thread_refuses_an_already_recorded_different_thread(self) -> None:
        status, calls, _, stderr = self.invoke(
            ["set-thread", CALLER], recorded_thread=FOREIGN
        )

        self.assertEqual(status, 2)
        self.assertEqual(
            stderr.splitlines()[0].split(": ", 1)[0], "GUARDIAN_HOST_REFUSED"
        )
        self.assertEqual(
            [command for command, _ in calls],
            [
                [
                    "tmux",
                    "show-options",
                    "-v",
                    "-t",
                    f"{TARGET}:",
                    "@plumbrule-thread",
                ]
            ],
        )

    def test_recorded_guardian_may_queue_to_any_thread(self) -> None:
        message = (
            f"plumbrule-guardian/1 answer from={GUARDIAN} re=0123456789abcdef\nAnswer"
        )

        status, calls, stdout, stderr = self.invoke(
            ["queue", "--thread", FOREIGN, "--message", message],
            recorded_thread=GUARDIAN,
            caller=GUARDIAN,
        )

        self.assertEqual(status, 0)
        self.assertEqual(stdout, "")
        self.assertEqual(stderr, "")
        self.assertEqual(
            [command for command, _ in calls],
            [
                [
                    "tmux",
                    "show-options",
                    "-v",
                    "-t",
                    f"{TARGET}:",
                    "@plumbrule-thread",
                ],
                ["codex", "queue", "--thread", FOREIGN, "--message", message],
            ],
        )

    def test_subprocess_uses_its_shebang_and_runs_only_the_tmux_stub(self) -> None:
        wrapper = ROOT / "tools" / "guardian_host.py"
        calls_file = self.base / "calls.jsonl"
        environment = self.stub_environment(calls_file, ("tmux", "codex", "gh"))
        result = subprocess.run(
            [str(wrapper), "--root", str(self.root), "has-session"],
            cwd=self.base,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            [
                json.loads(line)
                for line in calls_file.read_text(encoding="utf-8").splitlines()
            ],
            [["tmux", "has-session", "-t", TARGET]],
        )

    def test_spawn_uses_codex_beside_the_wrapper_copy(self) -> None:
        bin_dir = self.base / "copy-bin"
        wrapper = self.wrapper_copy(bin_dir)
        launcher = bin_dir / "codex"
        launcher.write_text(
            f"#!{sys.executable}\nraise SystemExit(0)\n", encoding="utf-8"
        )
        launcher.chmod(0o755)
        calls_file = self.base / "spawn.jsonl"
        environment = self.stub_environment(calls_file, ("tmux",))
        prompt = "guardian prompt"
        result = subprocess.run(
            [
                str(wrapper),
                "--root",
                str(self.root),
                "spawn",
                "--model",
                "m",
                "--effort",
                "high",
                "--sandbox",
                "workspace-write",
                "--approval",
                "never",
                prompt,
            ],
            cwd=self.base,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        argv = json.loads(calls_file.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(
            argv[:7],
            ["tmux", "new-session", "-d", "-s", SESSION, "-c", str(self.root)],
        )
        self.assertEqual(argv[7], str(launcher))
        self.assertEqual(argv[-1], prompt)
        self.assertFalse(any(token.startswith(f"{self.root}/tools/") for token in argv))

    def test_isolation_ignores_adjacent_and_pythonpath_subprocess_modules(self) -> None:
        copy_dir = self.base / "isolated-copy"
        wrapper = self.wrapper_copy(copy_dir)
        (copy_dir / "subprocess.py").write_text(
            "raise RuntimeError('shadowed')\n", encoding="utf-8"
        )
        fake_modules = self.base / "fake-modules"
        fake_modules.mkdir()
        (fake_modules / "subprocess.py").write_text(
            "raise RuntimeError('path shadowed')\n", encoding="utf-8"
        )
        calls_file = self.base / "isolated-calls.jsonl"
        environment = self.stub_environment(calls_file, ("tmux",))
        environment["PYTHONPATH"] = str(fake_modules)
        result = subprocess.run(
            [str(wrapper), "--root", str(self.root), "has-session"],
            cwd=self.base,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            [
                json.loads(line)
                for line in calls_file.read_text(encoding="utf-8").splitlines()
            ],
            [["tmux", "has-session", "-t", TARGET]],
        )


if __name__ == "__main__":
    unittest.main()
