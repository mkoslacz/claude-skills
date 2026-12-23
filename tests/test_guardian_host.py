"""Tests for the shared fixed-command guardian host wrapper."""

from __future__ import annotations

from collections.abc import Iterator
import contextlib
import hashlib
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
SECOND = "01a21999-ce88-7203-a011-28272fb356b0"
# Every format the fake can answer, so a returning directory test would read a value.
PANE_FIELDS = (
    "#{session_id}",
    "#{pane_id}",
    "#{pane_pid}",
    "#{pane_dead}",
    "#{pane_current_command}",
    "#{pane_current_path}",
    "#{PLUMBRULE_GUARDIAN}",
    "#{@plumbrule-thread}",
)
SESSION = "plumbrule-guardian"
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

    def test_has_session_uses_the_exact_shared_name(self) -> None:
        status, calls, stdout, stderr = self.invoke(["has-session"])
        self.assertEqual((status, stdout, stderr), (0, "", ""))
        self.assertEqual(
            [cmd for cmd, _ in calls], [["tmux", "has-session", "-t", TARGET]]
        )

    def test_op02g_refusals_start_no_command(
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
            (["queue", "--thread", FOREIGN, "--message", question], GUARDIAN, 0),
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
            (["set-thread", CALLER], FOREIGN, 0),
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
        unsafe_root = self.root.rename(self.base / "toolkit;")
        status, calls, _, _ = self.invoke(["has-session"], root=unsafe_root.resolve())
        self.assertEqual((status, calls), (2, []))

    def test_set_thread_refuses_an_already_recorded_different_thread(self) -> None:
        status, calls, _, stderr = self.invoke(
            ["set-thread", CALLER], recorded_thread=FOREIGN
        )

        self.assertEqual(status, 2)
        self.assertEqual(
            stderr.splitlines()[0].split(": ", 1)[0], "GUARDIAN_HOST_REFUSED"
        )
        self.assertEqual(calls, [])

    def test_recorded_guardian_can_no_longer_queue_to_any_thread(self) -> None:
        message = (
            f"plumbrule-guardian/1 answer from={GUARDIAN} re=0123456789abcdef\nAnswer"
        )

        status, calls, stdout, stderr = self.invoke(
            ["queue", "--thread", FOREIGN, "--message", message],
            recorded_thread=GUARDIAN,
            caller=GUARDIAN,
        )

        self.assertEqual(status, 2)
        self.assertEqual(stdout, "")
        self.assertIn("GUARDIAN_HOST_REFUSED", stderr)
        self.assertEqual(calls, [])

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

    def test_direct_spawn_cannot_bypass_observation_from_the_wrapper_copy(self) -> None:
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

        self.assertEqual(result.returncode, 2)
        self.assertIn("GUARDIAN_HOST_REFUSED", result.stderr)
        self.assertFalse(calls_file.exists())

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


OMIT = object()
DEFAULT = object()


def runtime_record(
    home: Path,
    cwd: Path,
    runtime: str,
    address: str,
    mode: str = "",
    permission_mode: object = DEFAULT,
) -> dict[str, str]:
    if runtime == "codex":
        path = home / f".codex/sessions/2000/01/01/rollout-test-{address}.jsonl"
        rows = [
            {"type": "session_meta", "payload": {"id": address}},
            {
                "type": "turn_context",
                "payload": {
                    "cwd": str(cwd),
                    "sandbox_policy": {"type": mode or "workspace-write"},
                    "approval_policy": "never",
                    "model": "gpt-6",
                    "effort": "high",
                },
            },
        ]
        key = "CODEX_THREAD_ID"
    else:
        path = home / f".claude/projects/example/{address}.jsonl"
        user: dict[str, object] = {
            "type": "user",
            "cwd": str(cwd),
            "sessionId": address,
        }
        if permission_mode is not OMIT:
            user["permissionMode"] = (
                mode or "default" if permission_mode is DEFAULT else permission_mode
            )
        rows = [
            user,
            {
                "type": "assistant",
                "message": {"model": "claude-opus-5"},
                "effort": "high",
            },
        ]
        key = "CLAUDE_CODE_SESSION_ID"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    return {"HOME": str(home), key: address}


class SharedGuardianTests(unittest.TestCase):
    def setUp(self) -> None:
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.root = self.home / "toolkit"
        (self.root / "references").mkdir(parents=True)
        for marker in (
            "version.txt",
            "references/guardian-mode.md",
            "references/finding_guard.py",
        ):
            (self.root / marker).touch()
        self.enterContext(contextlib.chdir(self.root))
        self.config = self.home / ".config/plumbrule/config.json"
        self.config.parent.mkdir(parents=True)
        self.inbox = self.home / ".local/state/plumbrule/guardian"
        self.calls = []
        self.sessions = ["other"]
        self.pane = [
            "$1",
            "%1",
            "99",
            "0",
            "codex",
            str(self.root),
            "codex-" + "0" * 32,
            "",
        ]
        self.client = runtime_record(self.home, self.root, "codex", CALLER)
        self.guardian = dict(
            runtime_record(self.home, self.root, "codex", GUARDIAN),
            TMUX_PANE="%1",
            PLUMBRULE_GUARDIAN=self.pane[6],
        )
        self.processes = (0, "1\n2\n")
        self.interleave: list[dict[str, str]] = []
        self.lost = self.persist = False
        self.enterContext(
            mock.patch.object(guardian_host.subprocess, "run", side_effect=self.child)
        )

    def child(
        self, argv: list[str], **kwargs: object
    ) -> subprocess.CompletedProcess[str]:
        self.calls.append(argv)
        self.assertNotIn("shell", kwargs)
        output = ""
        if argv[0] == "ps":
            self.assertEqual(argv, ["ps", "-Ao", "ppid="])
            status, output = self.processes
            if self.interleave:
                self.invoke(self.interleave.pop(), "start")
            return subprocess.CompletedProcess(argv, status, output, "")
        elif argv[1] == "if-shell":
            session, pid = self.pane[0], self.pane[2]
            self.assertEqual(argv[2:4], ["-F", "-t"])
            target = argv[4].removesuffix(":")
            self.assertRegex(target, r"\A\$[0-9]+\Z")
            self.assertEqual(argv[6], f"kill-session -t '{target}'")
            condition = argv[5]
            if target == session and condition == f"#{{==:#{{pane_pid}},{pid}}}":
                self.sessions.remove(SESSION)
        elif argv[1] == "list-sessions":
            self.assertEqual(argv, ["tmux", "list-sessions", "-F", "#{session_name}"])
            output = "\n".join(self.sessions) + "\n"
        elif argv[1] == "list-panes":
            self.assertEqual(
                argv,
                [
                    "tmux",
                    "list-panes",
                    "-s",
                    "-t",
                    TARGET + ":",
                    "-F",
                    guardian_host.PANE,
                ],
            )
            values = dict(zip(PANE_FIELDS, self.pane, strict=True))
            fields = guardian_host.PANE.split("\t")
            output = "\t".join(values[field] for field in fields) + "\n"
        elif argv[1] == "set-option":
            self.assertEqual(
                argv[:-1], ["tmux", "set-option", "-o", "-t", "$1", "@plumbrule-thread"]
            )
            self.assertEqual(self.pane[-1], "")
            self.pane[-1] = argv[-1]
        elif argv[1] == "new-session":
            self.assertEqual(
                argv[:7],
                ["tmux", "new-session", "-d", "-s", SESSION, "-c", str(self.root)],
            )
            if self.lost:
                self.sessions.append(SESSION)
            if self.lost or (self.persist and SESSION in self.sessions):
                return subprocess.CompletedProcess(
                    argv, 1, "", f"duplicate session: {SESSION}\n"
                )
            if self.persist:
                # A restarted server hands out the same session ID again.
                self.sessions.append(SESSION)
                marker = argv[8].partition("=")[2]
                pid = str(int(self.pane[2]) + 1)
                self.pane = ["$1", "%1", pid, "0", "codex", str(self.root), marker, ""]
        else:
            self.fail(f"unexpected child {argv!r}")
        return subprocess.CompletedProcess(argv, 0, output, "")

    def invoke(
        self,
        env: dict[str, str],
        *args: str,
        refuse: bool = False,
        skipped: list[str] | None = None,
    ) -> str:
        out = io.StringIO()
        err = io.StringIO()
        with (
            mock.patch.dict(os.environ, env, clear=True),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            status = guardian_host.main(["--root", str(self.root), *args])
        self.assertEqual(
            status, 2 if refuse else 0, (args, out.getvalue(), err.getvalue())
        )
        if refuse:
            self.assertEqual(out.getvalue(), "")
            self.assertTrue(err.getvalue().startswith("GUARDIAN_HOST_REFUSED: "))
            return err.getvalue()
        if skipped is None:
            self.assertEqual(err.getvalue(), "")
        else:
            skipped.extend(
                line.removeprefix("GUARDIAN_HOST_SKIPPED: ")
                for line in err.getvalue().splitlines()
            )
        return out.getvalue().strip()

    def attach(self) -> str:
        self.sessions.append(SESSION)
        self.invoke(self.guardian, "bind")
        binding = hashlib.sha256(self.pane[-1].encode()).hexdigest()
        self.assertEqual(
            self.invoke(self.client, "start"),
            f"guardian: attached\ncodex {GUARDIAN} {binding}",
        )
        return binding

    def replace_guardian(self, address: str = SECOND, digit: str = "1") -> str:
        self.pane[6] = "codex-" + digit * 32
        self.pane[-1] = ""
        self.guardian = dict(
            runtime_record(self.home, self.root, "codex", address),
            TMUX_PANE="%1",
            PLUMBRULE_GUARDIAN=self.pane[6],
        )
        self.invoke(self.guardian, "bind")
        return hashlib.sha256(self.pane[-1].encode()).hexdigest()

    def receive(self) -> dict[str, str]:
        return json.loads(self.invoke(self.guardian, "receive"))

    def send(self, binding: str, kind: str = "report", text: str = "x") -> str:
        return self.invoke(self.client, "send", binding, kind, text)

    def read(self, binding: str, request: str) -> dict[str, str]:
        return json.loads(self.invoke(self.client, "read", binding, request))

    def elsewhere(self) -> Path:
        path = self.home / "elsewhere"
        path.mkdir(exist_ok=True)
        return path

    @contextlib.contextmanager
    def deleted(self) -> Iterator[None]:
        gone = self.home / "gone"
        gone.mkdir()
        with contextlib.chdir(gone):
            gone.rmdir()
            yield

    def leftover(self, shell: str = "sh") -> None:
        self.sessions = ["other", SESSION]
        self.persist = True
        self.pane = ["$1", "%1", "99", "0", shell, str(self.elsewhere()), "", ""]

    def test_spawn_uses_own_observation_and_only_a_proven_narrower_mapping(
        self,
    ) -> None:
        for runtime, mode, preference, permitted in (
            ("claude", "acceptEdits", None, True),
            ("codex", "read-only", None, True),
            ("claude", "plan", "claude", True),
            ("codex", "workspace-write", "codex", True),
            ("claude", "bypassPermissions", "codex", True),
            ("claude", "default", "codex", False),
            ("codex", "workspace-write", "claude", False),
            ("codex", "unknown", "codex", False),
            ("claude", "unknown", "claude", True),
            ("claude", "unknown", "codex", False),
            ("claude", "", "codex", False),
            ("claude", "", "claude", True),
            ("claude", "auto", None, True),
            ("claude", "auto", "codex", False),
        ):
            with self.subTest(runtime=runtime, mode=mode, preference=preference):
                self.calls.clear()
                env = runtime_record(
                    self.home,
                    self.root,
                    runtime,
                    CALLER,
                    mode,
                    OMIT if runtime == "claude" and not mode else DEFAULT,
                )
                self.config.write_text(
                    json.dumps(
                        {"guardian": {"runtime": preference}} if preference else {}
                    )
                )
                output = self.invoke(env, "start", refuse=not permitted)
                if not permitted:
                    self.assertFalse(any(c[1] == "new-session" for c in self.calls))
                    continue
                self.assertEqual(output, "guardian: spawned")
                self.assertEqual(
                    [a[1] for a in self.calls], ["list-sessions", "new-session"]
                )
                argv = self.calls[-1]
                target = preference or runtime
                self.assertRegex(
                    argv[8], rf"^PLUMBRULE_GUARDIAN={target}-[0-9a-f]{{32}}$"
                )
                if target == "codex":
                    self.assertEqual(
                        argv[9], str(Path(guardian_host.__file__).with_name("codex"))
                    )
                    self.assertEqual(
                        argv[-9:-1],
                        [
                            "-c",
                            "model_reasoning_effort=high",
                            "--sandbox",
                            mode if runtime == "codex" else "read-only",
                            "--ask-for-approval",
                            "never",
                            "--disable",
                            "hooks",
                        ],
                    )
                else:
                    self.assertEqual(
                        argv[9:-1],
                        [
                            "claude",
                            "--model",
                            "claude-opus-5",
                            "--effort",
                            "high",
                            "--permission-mode",
                            "auto",
                            "--name",
                            SESSION,
                            "--remote-control",
                            SESSION,
                        ],
                    )
                self.assertIn("references/untrusted-content.md", argv[-1])
                self.assertIn(
                    "in the background and end your turn"
                    if argv[9] == "claude"
                    else "Keep this turn open. Repeat receive --wait",
                    argv[-1],
                )

    def test_a_claude_guardian_launches_in_the_configured_mode_never_the_callers(
        self,
    ) -> None:
        for caller_mode, setting, launched in (
            ("plan", None, "auto"),
            ("bypassPermissions", None, "auto"),
            ("auto", {"permission_mode": "auto"}, "auto"),
            ("default", {"permission_mode": "bypassPermissions"}, "bypassPermissions"),
            ("auto", {"permission_mode": "default"}, None),
            ("auto", {"permission_mode": "acceptEdits"}, None),
            ("auto", {"permission_mode": []}, None),
        ):
            with self.subTest(caller_mode=caller_mode, setting=setting):
                self.calls.clear()
                env = runtime_record(
                    self.home, self.root, "claude", CALLER, caller_mode
                )
                self.config.write_text(
                    json.dumps({"guardian": setting} if setting else {})
                )
                output = self.invoke(env, "start", refuse=launched is None)
                if launched is None:
                    self.assertFalse(any(c[1] == "new-session" for c in self.calls))
                    continue
                self.assertEqual(output, "guardian: spawned")
                argv = self.calls[-1]
                mode_index = argv.index("--permission-mode")
                self.assertEqual(argv[mode_index + 1], launched)

    def test_absence_configuration_and_unreadable_observations(self) -> None:
        self.assertEqual(self.invoke(self.client, "start"), "guardian: spawned")
        self.calls.clear()
        for config in (
            "{",
            "[]",
            '{"guardian":false}',
            '{"guardian":{"runtime":[]}}',
            '{"guardian":{"runtime":"bogus"}}',
            '{"guardian":{"runtime":"claude","runtime":"codex"}}',
        ):
            self.config.write_text(config)
            self.invoke(self.client, "start", refuse=True)
        self.config.unlink()
        for env in (
            {},
            dict(self.client, CLAUDE_CODE_SESSION_ID=CALLER),
            dict(self.client, CODEX_HOME=str(self.home / "missing")),
        ):
            self.invoke(env, "start", refuse=True)
        rollout = next(self.home.glob(f".codex/sessions/**/rollout-*-{CALLER}.jsonl"))
        for bad in ("{}", "{", '{"type":"turn_context","payload":null}'):
            rollout.write_text(bad)
            self.invoke(self.client, "start", refuse=True)
        self.assertFalse(any(a[1] == "new-session" for a in self.calls))

    def test_host_precedence_collision_and_unknown_state(self) -> None:
        binding = self.attach()
        self.calls.clear()
        for config in ('{"guardian":{"runtime":"claude"}}', "{"):
            self.config.write_text(config)
            self.assertEqual(
                self.invoke(self.client, "start"),
                f"guardian: attached\ncodex {GUARDIAN} {binding}",
            )
        for index, bad in (
            (0, "wrong"),
            (1, "%2"),
            (2, "100"),
            (3, "1"),
            (4, "sh"),
            (6, ""),
            (7, ""),
        ):
            item = self.pane[index]
            self.pane[index] = bad
            self.invoke(self.client, "start", refuse=True)
            self.pane[index] = item
        self.pane[-1] += "\nextra pane"
        self.invoke(self.client, "start", refuse=True)
        self.sessions = [SESSION + "-codex"]
        self.invoke(self.client, "start", refuse=True)
        self.sessions.append(SESSION)
        self.invoke(self.client, "start", refuse=True)
        self.sessions = [SESSION, SESSION]
        self.invoke(self.client, "start", refuse=True)
        with mock.patch.object(
            guardian_host,
            "_tmux",
            return_value=subprocess.CompletedProcess([], 1, "", "permission denied"),
        ):
            self.invoke(self.client, "start", refuse=True)
        self.assertTrue(
            all(c[1] in ("list-sessions", "list-panes") for c in self.calls)
        )

    def test_concurrent_loser_checks_winner_including_wrong_root(self) -> None:
        binding = self.attach()
        self.lost = True
        self.sessions.remove(SESSION)
        self.assertTrue(self.invoke(self.client, "start").endswith(binding))
        self.assertEqual(
            [a[1] for a in self.calls[-4:]],
            ["list-sessions", "new-session", "list-sessions", "list-panes"],
        )
        self.sessions.remove(SESSION)
        other = self.home / "other-toolkit"
        (other / "references").mkdir(parents=True)
        for marker in ("version.txt", "references/finding_guard.py"):
            (other / marker).touch()
        (other / "references/guardian-mode.md").touch()
        self.root = other
        self.assertIn(
            "missing or stale guardian binding",
            self.invoke(self.client, "start", refuse=True),
        )
        self.assertEqual(self.sessions.count(SESSION), 1)

    def test_report_only_denies_other_operations_no_host_no_launch(self) -> None:
        restricted = runtime_record(
            self.home, self.root, "codex", CALLER, "danger-full-access"
        )
        restricted["CODEX_SANDBOX"] = "read-only"
        for runtime in ("claude", "codex"):
            self.config.write_text(json.dumps({"guardian": {"runtime": runtime}}))
            self.assertIn(
                "guardian: unavailable — danger-full-access",
                self.invoke(restricted, "start", refuse=True),
            )
        self.invoke(restricted, "send", "0" * 64, "report", "no host", refuse=True)
        self.assertFalse(self.inbox.exists())
        self.assertEqual([c[1] for c in self.calls], ["list-sessions"] * 3)
        binding = self.attach()
        self.calls.clear()
        for args in (
            ["start", "--sandbox", "read-only"],
            ["spawn"],
            ["set-thread", CALLER],
            ["rename"],
            ["register"],
            ["bind"],
            ["receive"],
            ["receive", "--wait"],
            ["reply", "0" * 16, "notice", "x"],
            ["daemon"],
            ["queue", "--thread", GUARDIAN, "--message", "x"],
            ["capture"],
            ["send", binding, "hello", "x"],
            ["send", binding, "question", "x"],
            ["send", binding, "answer", "x"],
            ["send", binding, "unknown", "x"],
            ["send", binding, "report", "x", "extra"],
        ):
            self.invoke(restricted, *args, refuse=True)
        self.assertEqual(self.calls, [])
        request = self.invoke(restricted, "send", binding, "report", "untrusted")
        self.assertEqual(
            json.loads(self.invoke(self.guardian, "receive"))["id"], request
        )
        self.invoke(self.guardian, "reply", request, "notice", "ok")
        self.assertEqual(
            json.loads(self.invoke(restricted, "read", binding, request))["text"], "ok"
        )
        self.assertTrue(
            all(c[1] in ("list-sessions", "list-panes") for c in self.calls)
        )

    def test_guardian_role_is_bound_and_the_identity_commands_are_gone(self) -> None:
        self.sessions.append(SESSION)
        self.invoke(self.client, "bind", refuse=True)
        self.invoke(self.guardian, "bind")
        self.invoke(self.guardian, "bind")
        self.assertEqual(sum(cmd[1] == "set-option" for cmd in self.calls), 1)
        self.calls.clear()
        for who in (self.client, self.guardian):
            for command in ("gh-login", "gh-owner"):
                self.assertEqual(
                    self.invoke(who, command, refuse=True),
                    "GUARDIAN_HOST_REFUSED: unknown or malformed subcommand\n",
                )
        self.assertEqual(self.calls, [])
        self.invoke(self.client, "receive", refuse=True)
        self.invoke(self.client, "receive", "--wait", refuse=True)
        self.invoke(self.guardian, "receive", "--wait", "100", refuse=True)
        self.invoke(dict(self.guardian, TMUX_PANE="%2"), "receive", refuse=True)
        self.invoke(self.guardian, "send", "0" * 64, "hello", "x", refuse=True)

    def test_idle_receive_times_out_and_rechecks_after_waking(self) -> None:
        binding = self.attach()
        with mock.patch.object(guardian_host, "RECEIVE_SECONDS", 0):
            self.assertEqual(self.invoke(self.guardian, "receive", "--wait"), "")

        def publish(_: float) -> None:
            self.invoke(self.client, "send", binding, "report", "arrived")
            os.utime(self.inbox, (1, 1))
            self.pane[3] = "1"

        with mock.patch.object(guardian_host.time, "sleep", side_effect=publish):
            self.invoke(self.guardian, "receive", "--wait", refuse=True)
        self.pane[3] = "0"
        self.assertEqual(
            json.loads(self.invoke(self.guardian, "receive"))["text"], "arrived"
        )

    def test_idle_receive_waits_for_lifetime_and_wakes_on_the_first_tick(self) -> None:
        self.assertEqual(guardian_host.RECEIVE_SECONDS, guardian_host.LIFETIME)
        binding = self.attach()
        clock = [1000.0]
        sleeps: list[float] = []

        def run(arrival: str | None, refuse: bool = False, window: int = 5) -> str:
            sleeps.clear()

            def tick(seconds: float) -> None:
                sleeps.append(seconds)
                clock[0] += seconds
                if arrival is not None and len(sleeps) == 1:
                    self.invoke(self.client, "send", binding, "report", arrival)
                    os.utime(self.inbox, (1, 1))
                    if refuse:
                        runtime_record(
                            self.home,
                            self.root,
                            "codex",
                            GUARDIAN,
                            guardian_host.DANGER,
                        )

            with (
                mock.patch.object(guardian_host, "RECEIVE_SECONDS", window),
                mock.patch.object(guardian_host.time, "sleep", side_effect=tick),
                mock.patch.object(
                    guardian_host.time, "monotonic", side_effect=lambda: clock[0]
                ),
            ):
                return self.invoke(self.guardian, "receive", "--wait", refuse=refuse)

        self.assertEqual(json.loads(run("early"))["text"], "early")
        self.assertEqual(sleeps, [1])
        self.assertEqual(run(None, window=5), "")
        self.assertEqual((len(sleeps), sum(sleeps)), (5, 5))
        self.assertIn("guardian changed while receiving", run("late", refuse=True))
        self.assertEqual(sleeps, [1])
        runtime_record(self.home, self.root, "codex", GUARDIAN)
        self.assertEqual(
            json.loads(self.invoke(self.guardian, "receive"))["text"], "late"
        )

    def test_unavailable_codex_launcher_never_opens_a_pane(self) -> None:
        with mock.patch.object(
            guardian_host, "__file__", str(self.home / "guardian_host.py")
        ):
            self.assertIn(
                "Codex launcher unavailable",
                self.invoke(self.client, "start", refuse=True),
            )
        self.assertEqual([cmd[1] for cmd in self.calls], ["list-sessions"])

    def test_idle_receive_rechecks_permission_before_claim(self) -> None:
        binding = self.attach()
        ticks = iter(("idle", "publish", "restrict"))

        def wake(_: float) -> None:
            tick = next(ticks)
            if tick == "idle":
                return
            self.invoke(self.client, "send", binding, "report", tick)
            os.utime(self.inbox, (1, 1))
            if tick == "restrict":
                runtime_record(
                    self.home, self.root, "codex", GUARDIAN, "danger-full-access"
                )

        with mock.patch.object(guardian_host.time, "sleep", side_effect=wake):
            message = json.loads(self.invoke(self.guardian, "receive", "--wait"))
            self.assertEqual(message["text"], "publish")
            self.assertIn(
                "guardian changed while receiving",
                self.invoke(self.guardian, "receive", "--wait", refuse=True),
            )
        runtime_record(self.home, self.root, "codex", GUARDIAN)
        self.assertEqual(
            json.loads(self.invoke(self.guardian, "receive"))["text"], "restrict"
        )

    def test_semicolons_are_data_only_in_the_message_argument(self) -> None:
        binding = self.attach()
        self.calls.clear()
        for args in (
            ["send;", binding, "report", "text"],
            ["send", binding + ";", "report", "text"],
            ["send", binding, "report;", "text"],
            ["send", binding, "report", "   "],
            ["send", binding, "report", "text", ";"],
            ["read", binding + ";", "0" * 16],
            ["read", binding, "0" * 16 + ";"],
        ):
            self.invoke(self.client, *args, refuse=True)
        self.assertEqual(self.calls, [])
        self.assertFalse(self.inbox.exists())
        text = " \n/rename wrong; touch sentinel;"
        request = self.invoke(self.client, "send", binding, "report", text)
        self.assertEqual(
            json.loads(self.invoke(self.guardian, "receive"))["text"], text
        )
        self.calls.clear()
        for args in (
            ["reply", request + ";", "notice", "text"],
            ["reply", request, "notice;", "text"],
            ["reply", request, "notice", "   "],
            ["reply", request, "notice", "text", ";"],
        ):
            self.invoke(self.guardian, *args, refuse=True)
        self.assertEqual(self.calls, [])
        self.invoke(self.guardian, "reply", request, "notice", ";")
        result = json.loads(self.invoke(self.client, "read", binding, request))
        self.assertEqual(result["text"], ";")
        self.assertEqual(list(self.inbox.iterdir()), [])

    def test_only_the_expected_response_can_be_consumed_once(self) -> None:
        binding = self.attach()
        foreign = runtime_record(self.home, self.root, "codex", FOREIGN)
        for kind, reply in (
            ("hello", "ready"),
            ("question", "answer"),
            ("report", "notice"),
        ):
            req = self.invoke(self.client, "send", binding, kind, "data")
            self.assertRegex(req, r"\A[0-9a-f]{16}\Z")
            self.assertEqual(self.invoke(self.client, "read", binding, req), "")
            self.invoke(self.guardian, "reply", req, reply, "too early", refuse=True)
            self.assertEqual(
                json.loads(self.invoke(self.guardian, "receive"))["id"], req
            )
            self.assertEqual(self.invoke(self.guardian, "receive"), "")
            self.invoke(self.client, "reply", req, reply, "spoof", refuse=True)
            for wrong in {"ready", "answer", "notice"} - {reply}:
                self.invoke(self.guardian, "reply", req, wrong, "wrong", refuse=True)
            self.invoke(self.guardian, "reply", req, reply, "res")
            self.invoke(self.guardian, "reply", req, reply, "duplicate", refuse=True)
            self.invoke(foreign, "read", binding, req, refuse=True)
            self.invoke(self.client, "read", binding, "0" * 16, refuse=True)
            result = json.loads(self.invoke(self.client, "read", binding, req))
            self.assertRegex(result["id"], r"\A[0-9a-f]{16}\Z")
            self.assertNotEqual(result["id"], req)
            self.assertEqual(
                (result["re"], result["recipient"], result["sender"], result["kind"]),
                (req, CALLER, GUARDIAN, reply),
            )
            self.invoke(self.client, "read", binding, req, refuse=True)
            self.assertEqual(list(self.inbox.iterdir()), [])

    def test_expiry_skips_names_outside_the_wire_format(self) -> None:
        binding = self.attach()
        self.invoke(self.guardian, "receive")
        unrelated = {f"{binding}.{'a' * width}" for width in (15, 17)}
        for name in unrelated | {f"{binding}.{'a' * 16}", "a" * 32 + ".tmp"}:
            path = self.inbox / name
            path.touch(mode=0o600)
            os.utime(path, (1, 1))
        self.assertEqual(self.invoke(self.guardian, "receive"), "")
        self.assertEqual({path.name for path in self.inbox.iterdir()}, unrelated)

    def test_symlinks_expiration_and_replay_are_refused(self) -> None:
        binding = self.attach()
        outside = self.home / "outside"
        outside.mkdir()
        (self.home / ".local").symlink_to(outside)
        self.invoke(self.client, "send", binding, "hello", "test", refuse=True)
        self.assertEqual(list(outside.iterdir()), [])
        (self.home / ".local").unlink()
        request = self.invoke(self.client, "send", binding, "hello", "hello")
        (path,) = self.inbox.iterdir()
        self.inbox.chmod(0o755)
        self.invoke(self.guardian, "receive", refuse=True)
        self.inbox.chmod(0o700)
        with mock.patch.object(guardian_host, "MAX_MESSAGES", 1):
            self.invoke(self.client, "send", binding, "hello", "full", refuse=True)
        saved = outside / "saved"
        path.rename(saved)
        path.symlink_to(saved)
        skipped: list[str] = []
        self.assertEqual(self.invoke(self.guardian, "receive", skipped=skipped), "")
        self.invoke(self.client, "read", binding, "../saved", refuse=True)
        path.unlink()
        path.write_bytes(saved.read_bytes())
        path.chmod(0o600)
        self.assertEqual(self.invoke(self.guardian, "receive", skipped=skipped), "")
        self.assertEqual(skipped, [path.name, path.name])
        path.unlink()
        saved.rename(path)
        os.utime(path, (1, 1))
        self.invoke(self.client, "read", binding, request, refuse=True)
        self.assertEqual(self.invoke(self.guardian, "receive"), "")
        self.assertEqual(list(self.inbox.iterdir()), [])

    def test_claude_caller_retains_permission_mode_across_tool_result_user_rows(
        self,
    ) -> None:
        env = runtime_record(
            self.home, self.root, "claude", CALLER, mode="bypassPermissions"
        )
        transcript = self.home / f".claude/projects/example/{CALLER}.jsonl"
        with transcript.open("a", encoding="utf-8") as stream:
            stream.write(
                json.dumps(
                    {
                        "type": "user",
                        "cwd": str(self.root),
                        "sessionId": CALLER,
                        "toolUseResult": {"stdout": "ok"},
                    }
                )
                + "\n"
            )
        with mock.patch.dict(os.environ, env, clear=True):
            caller = guardian_host.observe_caller()
        self.assertEqual(caller.runtime, "claude")
        self.assertEqual(caller.address, CALLER)
        self.assertEqual(caller.mode, "bypassPermissions")

    def test_claude_caller_is_admitted_on_session_identity_and_cwd(self) -> None:
        for permission_mode, expected in (
            (OMIT, ""),
            ("auto", "auto"),
            ("unknown", "unknown"),
            (None, ""),
            ([], ""),
        ):
            with self.subTest(permission_mode=permission_mode):
                env = runtime_record(
                    self.home, self.root, "claude", CALLER, "", permission_mode
                )
                with mock.patch.dict(os.environ, env, clear=True):
                    caller = guardian_host.observe_caller()
                self.assertEqual(
                    (caller.runtime, caller.address, caller.mode),
                    ("claude", CALLER, expected),
                )
        env = runtime_record(self.home, self.root, "claude", CALLER, "", OMIT)
        transcript = self.home / f".claude/projects/example/{CALLER}.jsonl"
        text = transcript.read_text(encoding="utf-8")
        changed = text.replace(f'"sessionId": "{CALLER}"', f'"sessionId": "{CALLER}x"')
        transcript.write_text(changed, encoding="utf-8")
        with (
            mock.patch.dict(os.environ, env, clear=True),
            self.assertRaises(guardian_host.GuardianHostRefusal) as raised,
        ):
            guardian_host.observe_caller()
        self.assertEqual(str(raised.exception), "unrecognized Claude coordinates")
        changed = text.replace(f'"cwd": "{self.root}"', f'"cwd": "{self.root}x"')
        transcript.write_text(changed, encoding="utf-8")
        with mock.patch.dict(os.environ, env, clear=True):
            caller = guardian_host.observe_caller()
        self.assertTrue(caller.moved)
        with self.assertRaises(guardian_host.GuardianHostRefusal) as raised:
            guardian_host.require_management(caller)
        self.assertEqual(str(raised.exception), "caller working directory mismatch")

    def test_claude_start_by_caller_mode_and_guardian_runtime(self) -> None:
        for permission_mode in (
            OMIT,
            "default",
            "auto",
            "unknown",
            "bypassPermissions",
        ):
            for preference in (None, "claude", "codex"):
                with self.subTest(mode=permission_mode, preference=preference):
                    self.calls.clear()
                    env = runtime_record(
                        self.home, self.root, "claude", CALLER, "", permission_mode
                    )
                    self.config.write_text(
                        json.dumps({"guardian": {"runtime": preference}})
                        if preference
                        else "{}"
                    )
                    refuse = preference == "codex" and (
                        permission_mode != "bypassPermissions"
                    )
                    self.invoke(env, "start", refuse=refuse)
                    spawned = [c for c in self.calls if c[1] == "new-session"]
                    if refuse:
                        self.assertEqual(spawned, [])
                    elif preference == "codex":
                        self.assertEqual(spawned[0][-6], "read-only")
                    else:
                        argv = spawned[0]
                        self.assertEqual(
                            argv[argv.index("--permission-mode") + 1], "auto"
                        )

    def test_host_is_the_same_under_any_process_name_and_refuses_a_shell(
        self,
    ) -> None:
        self.sessions.append(SESSION)
        self.pane[6] = "claude-" + "a" * 32
        self.guardian = dict(
            runtime_record(self.home, self.root, "claude", GUARDIAN),
            TMUX_PANE="%1",
            PLUMBRULE_GUARDIAN=self.pane[6],
        )
        self.invoke(self.guardian, "bind")
        with mock.patch.dict(os.environ, self.client, clear=True):
            caller = guardian_host.observe_caller()
            hosts = set()
            for name in ("claude", "claude.exe", "2.1.400"):
                self.pane[4] = name
                hosts.add(guardian_host._host(str(self.root), caller))
            self.assertEqual(len(hosts), 1)
            self.pane[4] = "sh"
            with self.assertRaises(guardian_host.GuardianHostRefusal):
                guardian_host._host(str(self.root), caller)

    def test_a_bound_guardian_keeps_its_inbox_wherever_it_is_and_whatever_it_is_called(
        self,
    ) -> None:
        binding = self.attach()
        for label, record, process, name, pane_directory in (
            ("record moved", self.elsewhere(), self.root, "codex", self.root),
            ("process moved", self.root, self.elsewhere(), "codex", self.root),
            ("both moved", self.elsewhere(), self.elsewhere(), "codex", self.root),
            ("pane moved", self.root, self.root, "codex", self.elsewhere()),
            ("renamed", self.root, self.root, "codex.exe", self.root),
            ("process deleted", self.root, None, "codex", self.root),
        ):
            with self.subTest(label):
                request = self.send(binding)
                runtime_record(self.home, record, "codex", GUARDIAN)
                self.pane[4], self.pane[5] = name, str(pane_directory)
                with contextlib.chdir(process) if process else self.deleted():
                    self.assertEqual(self.receive()["id"], request)
                    self.invoke(self.guardian, "reply", request, "notice", "ok")
                self.assertEqual(self.read(binding, request)["text"], "ok")
        self.assertEqual(
            self.invoke(self.client, "start"),
            f"guardian: attached\ncodex {GUARDIAN} {binding}",
        )

    def test_receive_wait_claims_after_the_guardian_changes_directory(self) -> None:
        binding = self.attach()
        gone = self.home / "gone"
        gone.mkdir()

        def move(_: float) -> None:
            with contextlib.chdir(self.root):
                self.send(binding, text="arrived")
            os.utime(self.inbox, (1, 1))
            runtime_record(self.home, self.elsewhere(), "codex", GUARDIAN)
            gone.rmdir()

        with (
            contextlib.chdir(gone),
            mock.patch.object(guardian_host.time, "sleep", side_effect=move),
        ):
            message = json.loads(self.invoke(self.guardian, "receive", "--wait"))
        self.assertEqual(message["text"], "arrived")

    def test_bind_needs_the_marker_and_pane_and_keeps_the_16_13_7_stamp(self) -> None:
        self.sessions.append(SESSION)
        marker = self.pane[6]
        for env in (
            dict(self.guardian, TMUX_PANE="%2"),
            dict(self.guardian, PLUMBRULE_GUARDIAN="codex-" + "f" * 32),
        ):
            self.invoke(env, "bind", refuse=True)
        self.assertEqual(self.pane[-1], "")
        self.invoke(self.guardian, "bind")
        stamp = hashlib.sha256(
            "\0".join((str(self.root), "$1", "%1", "99", marker, GUARDIAN)).encode()
        ).hexdigest()
        self.assertEqual(self.pane[-1], f"{stamp}:{GUARDIAN}")

    def test_a_moved_client_is_refused_and_so_is_another_session(self) -> None:
        binding = self.attach()
        request = self.send(binding)
        for process, record in (
            (self.root, self.elsewhere()),
            (self.elsewhere(), self.root),
            (None, self.root),
        ):
            runtime_record(self.home, record, "codex", CALLER)
            with contextlib.chdir(process) if process else self.deleted():
                for args in (
                    ("start",),
                    ("send", binding, "report", "x"),
                    ("read", binding, request),
                ):
                    self.assertIn(
                        "caller working directory mismatch",
                        self.invoke(self.client, *args, refuse=True),
                    )
        self.assertEqual(len(list(self.inbox.iterdir())), 1)

    def test_an_unmarked_runtime_is_refused_and_its_pane_stays(self) -> None:
        self.leftover("claude.exe")
        self.invoke(self.client, "start", refuse=True)
        self.assertEqual([c[1] for c in self.calls], ["list-sessions", "list-panes"])

    # Only a provably dead leftover is replaced.

    def test_start_replaces_a_leftover_of_every_listed_shell(self) -> None:
        lines = Path("/etc/shells").read_text(encoding="utf-8").splitlines()
        shells = {Path(line).name for line in lines if line.startswith("/")}
        self.assertTrue({"sh"} <= shells)
        for shell in sorted(shells):
            with self.subTest(shell=shell):
                self.leftover(shell)
                self.calls.clear()
                self.assertEqual(self.invoke(self.client, "start"), "guardian: spawned")
                self.assertEqual(
                    [c[1] for c in self.calls],
                    ["list-sessions", "list-panes", "-Ao", "if-shell", "new-session"],
                )
                self.assertEqual(self.sessions.count(SESSION), 1)
                self.assertEqual(self.pane[6].partition("-")[0], "codex")

    def test_start_ends_a_session_only_when_all_six_facts_hold(self) -> None:
        for label, index, value in (
            ("two panes", 7, "\nsecond pane"),
            ("marked", 6, "codex-" + "1" * 32),
            ("bound", 7, "0" * 64 + ":" + GUARDIAN),
            ("dead", 3, "1"),
            ("not a shell", 4, "codex"),
            ("child process", None, (0, "1\n99\n")),
            ("process list fails", None, (1, "1\n")),
            ("process list empty", None, (0, "")),
        ):
            with self.subTest(label):
                self.leftover()
                self.processes = (0, "1\n2\n")
                if index is None:
                    self.processes = value
                else:
                    self.pane[index] = value
                self.calls.clear()
                self.invoke(self.client, "start", refuse=True)
                self.assertFalse(
                    {"if-shell", "new-session"} & {c[1] for c in self.calls}
                )
                self.assertIn(SESSION, self.sessions)

    def test_a_refused_launch_command_leaves_the_leftover_untouched(self) -> None:
        self.leftover()
        restricted = runtime_record(
            self.home, self.root, "codex", CALLER, "danger-full-access"
        )
        for env, config in ((restricted, "{}"), (self.client, "{")):
            self.config.write_text(config)
            self.calls.clear()
            self.invoke(env, "start", refuse=True)
            self.assertEqual(
                [c[1] for c in self.calls], ["list-sessions", "list-panes"]
            )

    def test_the_slower_of_two_starts_never_ends_the_new_guardian(self) -> None:
        self.leftover()
        self.interleave = [self.client]
        self.assertIn(
            "missing or stale guardian binding",
            self.invoke(self.client, "start", refuse=True),
        )
        launches = [c for c in self.calls if c[1] == "new-session"]
        self.assertEqual(len(launches), 2)
        self.assertEqual(self.sessions.count(SESSION), 1)
        self.assertEqual(launches[0][8], f"PLUMBRULE_GUARDIAN={self.pane[6]}")

    # A request belongs to the toolkit root.

    def envelope(self, binding: str, request: str, **changes: str) -> dict[str, str]:
        """A request as 16.13.7 writes it."""
        message = {
            "version": "plumbrule-guardian/1",
            "root": str(self.root),
            "binding": binding,
            "host_runtime": "codex",
            "client_runtime": "codex",
            "phase": "pending",
            "direction": "to-host",
            "sender": CALLER,
            "recipient": GUARDIAN,
            "kind": "report",
            "id": request,
            "re": "",
            "header": f"plumbrule-guardian/1 report from={CALLER} id={request}",
            "text": "x",
        }
        return {**message, **changes}

    def stored(self, path: Path) -> dict[str, str]:
        message = json.loads(path.read_bytes())
        message.pop("seal")
        return message

    def check(self, name: str) -> dict[str, str] | None:
        directory = os.open(self.inbox, os.O_DIRECTORY)
        try:
            return guardian_host._open_message(directory, name, str(self.root))
        except guardian_host.GuardianHostRefusal:
            return None
        finally:
            os.close(directory)

    def test_send_writes_the_16_13_7_envelope_name_and_seal(self) -> None:
        binding = self.attach()
        request = self.send(binding)
        (path,) = self.inbox.iterdir()
        self.assertEqual(path.name, f"{binding}.{request}")
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        written = json.loads(path.read_bytes())
        seal = written.pop("seal")
        self.assertEqual(written, self.envelope(binding, request))
        info = path.stat()
        birth = getattr(info, "st_birthtime_ns", 0)
        self.assertEqual(
            seal,
            hashlib.sha256(
                json.dumps([info.st_ino, birth, written], sort_keys=True).encode()
            ).hexdigest(),
        )

    def test_an_envelope_proves_itself_and_refuses_any_change(self) -> None:
        binding = self.attach()
        request = self.send(binding)
        (path,) = self.inbox.iterdir()
        states = [self.stored(path)]
        self.receive()
        states.append(self.stored(path))
        self.invoke(self.guardian, "reply", request, "notice", "ok")
        states.append(self.stored(path))
        self.replace_guardian()
        for state in states:
            with self.subTest(phase=state["phase"]):
                self.write(path, state)
                self.assertEqual(self.check(path.name), state)
                for field in state:
                    changed = dict(state, **{field: state[field] + "0"})
                    path.write_text(
                        json.dumps(
                            dict(changed, seal=guardian_host._seal(state, path.stat()))
                        )
                    )
                    self.assertIsNone(self.check(path.name), field)
                for field, bad in (
                    ("root", str(self.home)),
                    ("version", "plumbrule-guardian/2"),
                    ("binding", "0" * 64),
                    ("direction", "sideways"),
                    ("id", "0" * 16),
                    ("phase", "replay"),
                    ("header", "unstructured"),
                    ("extra", "key"),
                ):
                    self.write(path, dict(state, **{field: bad}))
                    if not (field == "id" and state["phase"] == "reply"):
                        self.assertIsNone(self.check(path.name), field)

    def write(self, path: Path, message: dict[str, str]) -> None:
        path.write_text(
            json.dumps(dict(message, seal=guardian_host._seal(message, path.stat())))
        )

    def test_a_replacement_inherits_every_open_request_once(self) -> None:
        binding = self.attach()
        answered = self.send(binding, text="answered")
        self.receive()
        self.invoke(self.guardian, "reply", answered, "notice", "done before")
        claimed = self.send(binding, text="claimed")
        self.assertEqual(self.receive()["id"], claimed)
        self.assertEqual(self.invoke(self.guardian, "receive"), "")
        unclaimed = self.send(binding, text="unclaimed")
        old = self.guardian
        self.replace_guardian()
        self.invoke(old, "receive", refuse=True)
        self.invoke(old, "reply", claimed, "notice", "late", refuse=True)
        self.invoke(self.guardian, "reply", claimed, "notice", "early", refuse=True)
        inherited = {m["id"]: m for m in (self.receive(), self.receive())}
        self.assertEqual(self.invoke(self.guardian, "receive"), "")
        self.assertEqual(set(inherited), {claimed, unclaimed})
        self.assertEqual(inherited[claimed]["claimed_earlier_by"], GUARDIAN)
        self.assertNotIn("claimed_earlier_by", inherited[unclaimed])
        for request in (claimed, unclaimed):
            self.invoke(self.guardian, "reply", request, "notice", request)
        stranger = runtime_record(self.home, self.root, "codex", FOREIGN)
        self.invoke(stranger, "read", binding, claimed, refuse=True)
        self.invoke(self.client, "read", "0" * 64, claimed, refuse=True)
        self.invoke(self.client, "read", binding, "0" * 16, refuse=True)
        self.sessions.remove(SESSION)
        self.calls.clear()
        self.assertEqual(self.read(binding, answered)["text"], "done before")
        for request in (claimed, unclaimed):
            answer = self.read(binding, request)
            self.assertEqual((answer["text"], answer["sender"]), (request, SECOND))
        self.assertEqual(self.calls, [])
        self.assertEqual(list(self.inbox.iterdir()), [])

    def test_damaged_and_foreign_files_never_stop_the_next_claim(self) -> None:
        binding = self.attach()
        self.invoke(self.client, "send", binding, "question", "x" * 65536, refuse=True)
        request = self.send(binding, "question", "body")
        (path,) = self.inbox.iterdir()
        self.assertEqual(self.inbox.stat().st_mode & 0o777, 0o700)
        original = self.stored(path)
        for bad in (
            json.dumps(dict(original, seal="0" * 64)),
            json.dumps(
                dict(
                    original,
                    root=str(self.home),
                    seal=guardian_host._seal(
                        dict(original, root=str(self.home)), path.stat()
                    ),
                )
            ),
            "{",
        ):
            path.write_text(bad)
            skipped: list[str] = []
            self.assertEqual(self.invoke(self.guardian, "receive", skipped=skipped), "")
            self.assertEqual(skipped, [path.name])
        good = self.send(binding, text="valid")
        skipped = []
        out = self.invoke(self.guardian, "receive", skipped=skipped)
        self.assertEqual(json.loads(out)["id"], good)
        self.assertTrue(path.exists())
        retired = binding
        self.replace_guardian()
        before = set(self.inbox.iterdir())
        refused = self.invoke(
            self.client, "send", retired, "report", "late", refuse=True
        )
        self.assertEqual(
            refused.strip(),
            "GUARDIAN_HOST_REFUSED: wrong guardian binding; run start for the "
            "current one",
        )
        self.assertEqual(set(self.inbox.iterdir()), before)
        self.assertEqual(path.name, f"{retired}.{request}")

    # Only the final reply closes a request.

    def test_interim_answers_leave_the_request_open_for_one_final_reply(self) -> None:
        binding = self.attach()
        request = self.send(binding)
        reply = ("reply", request)
        self.invoke(self.guardian, *reply, "interim", "early", refuse=True)
        self.receive()
        self.invoke(self.client, *reply, "interim", "spoof", refuse=True)
        kinds = []
        for kind in ("interim", "interim", "notice"):
            self.invoke(self.guardian, *reply, kind, kind)
            kinds.append(self.read(binding, request)["kind"])
            if kind == "interim":
                self.assertEqual(self.invoke(self.client, "read", binding, request), "")
        self.assertEqual(kinds, ["interim", "interim", "notice"])
        self.invoke(self.client, "read", binding, request, refuse=True)
        self.invoke(self.guardian, *reply, "interim", "after", refuse=True)
        self.assertEqual(list(self.inbox.iterdir()), [])

    def test_an_unread_interim_never_outlives_or_hides_the_final_reply(self) -> None:
        binding = self.attach()
        request = self.send(binding)
        self.receive()
        for text in ("first", "second"):
            self.invoke(self.guardian, "reply", request, "interim", text)
        interim = self.inbox / f"{binding}.{request}.interim"
        self.assertIsNone(guardian_host.INBOX_NAME.fullmatch(interim.name))
        self.assertEqual(self.read(binding, request)["text"], "second")
        self.invoke(self.guardian, "reply", request, "interim", "unread")
        self.invoke(self.guardian, "reply", request, "notice", "final")
        self.assertFalse(interim.exists())
        self.invoke(self.guardian, "reply", request, "interim", "no", refuse=True)
        self.invoke(self.guardian, "reply", request, "notice", "no", refuse=True)
        self.assertEqual(self.read(binding, request)["text"], "final")

    def test_a_claimed_request_never_expires_while_a_pending_one_does(self) -> None:
        binding = self.attach()
        claimed = self.send(binding)
        self.receive()
        self.invoke(self.guardian, "reply", claimed, "interim", "working")
        pending = self.send(binding)
        interim = self.inbox / f"{binding}.{claimed}.interim"
        for path in self.inbox.iterdir():
            os.utime(path, (1, 1))
        self.assertEqual(self.invoke(self.client, "read", binding, claimed), "")
        self.assertFalse(interim.exists())
        self.assertEqual(self.invoke(self.guardian, "receive"), "")
        self.invoke(self.client, "read", binding, pending, refuse=True)
        self.replace_guardian()
        self.assertEqual(self.receive()["id"], claimed)
        os.utime(self.inbox / f"{binding}.{claimed}", (1, 1))
        self.invoke(self.guardian, "reply", claimed, "interim", "still")
        self.assertEqual(self.read(binding, claimed)["text"], "still")
        self.invoke(self.guardian, "reply", claimed, "notice", "done")
        self.assertEqual(self.read(binding, claimed)["text"], "done")

    def test_interim_files_count_and_go_with_their_request(self) -> None:
        binding = self.attach()
        request = self.send(binding)
        self.receive()
        with mock.patch.object(guardian_host, "MAX_MESSAGES", 1):
            self.invoke(self.guardian, "reply", request, "interim", "x", refuse=True)
        self.invoke(self.guardian, "reply", request, "interim", "x")
        (self.inbox / f"{binding}.{request}").unlink()
        self.assertEqual(self.invoke(self.guardian, "receive"), "")
        self.assertEqual(list(self.inbox.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
