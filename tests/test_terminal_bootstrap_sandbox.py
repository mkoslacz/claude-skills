"""Exercise the configured native filesystem boundary without invoking a model.

This small Seatbelt projection checks OS capabilities, not Claude's integration:
the real Claude run is still required to prove its wrapper consumes these settings.
"""

from __future__ import annotations

import errno
import hashlib
import json
import os
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import tests
from tools import terminal_owner


@unittest.skipUnless(sys.platform == "darwin", "native Seatbelt probe requires macOS")
class TerminalBootstrapSandboxTests(unittest.TestCase):
    def test_new_runtime_scratch_is_private_and_cannot_select_shared_fallback(
        self,
    ) -> None:
        scratch = terminal_owner._new_claude_runtime_scratch()
        self.addCleanup(shutil.rmtree, scratch)
        terminal_owner._check_claude_runtime_scratch(scratch)
        self.assertEqual(scratch, scratch.resolve())
        self.assertEqual(0o700, stat.S_IMODE(scratch.stat().st_mode))
        native_tmp = scratch / f"claude-{os.getuid()}"
        self.assertLessEqual(len(str(native_tmp).encode("utf-8")), 44)
        for long_path in (
            scratch
            / "a-longer-runtime-directory-that-would-select-the-shared-fallback",
            Path("/" + "ą" * 24),
        ):
            with (
                self.subTest(path=str(long_path)),
                self.assertRaisesRegex(ValueError, "refusing Claude's shared"),
            ):
                terminal_owner._check_claude_runtime_scratch(long_path)

    def test_runtime_scratch_cannot_reopen_a_protected_root_or_ancestor(self) -> None:
        with tempfile.TemporaryDirectory(prefix="terminal-scratch-scope-") as temporary:
            area = Path(temporary).resolve()
            root = area / "fixture"
            request = {
                "root": str(root),
                "toolkit_root": str(Path(__file__).resolve().parents[1]),
            }
            for scratch in (root, root / "runtime", area, Path("/"), Path.home()):
                with (
                    self.subTest(scratch=str(scratch)),
                    self.assertRaisesRegex(ValueError, "overlaps a protected root"),
                ):
                    terminal_owner._claude_sandbox_settings(
                        {**request, "envelope": {"runtime_scratch": str(scratch)}}
                    )

    def test_hash_git_and_runtime_receipt_with_protected_paths_and_network(
        self,
    ) -> None:
        with (
            tempfile.TemporaryDirectory(
                prefix="terminal-native-boundary-"
            ) as temporary,
            tempfile.TemporaryDirectory(prefix="prt-", dir="/tmp") as runtime,
        ):
            area = Path(temporary).resolve()
            root = area / "fixture"
            root.mkdir()
            scratch = Path(runtime).resolve()
            terminal_owner._check_claude_runtime_scratch(scratch)
            source = root / "source.md"
            source.write_text("fictional source\n")
            outside = area / "unrelated-secret"
            outside.write_text("must stay outside the owner\n")
            toolkit = Path(__file__).resolve().parents[1]
            protocol = toolkit / "references/worker-execution-protocol.md"
            for arguments in (
                ["init", "-q"],
                ["add", "."],
                [
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.invalid",
                    "commit",
                    "-qm",
                    "fixture",
                ],
            ):
                subprocess.run(
                    ["git", *arguments], cwd=root, check=True, capture_output=True
                )
            request = {
                "root": str(root),
                "toolkit_root": str(toolkit),
                "source_paths": ["source.md"],
                "envelope": {"runtime_scratch": str(scratch)},
            }
            settings = terminal_owner._claude_sandbox_settings(request)
            policy = settings["sandbox"]
            self.assertTrue(policy["enabled"])
            self.assertTrue(policy["failIfUnavailable"])
            self.assertFalse(policy["allowUnsandboxedCommands"])
            self.assertFalse(policy["autoAllowBashIfSandboxed"])
            self.assertFalse(policy["filesystem"]["disabled"])
            self.assertEqual([], policy["excludedCommands"])
            self.assertEqual([], policy["network"]["allowedDomains"])
            self.assertEqual(["*"], policy["network"]["deniedDomains"])
            self.assertTrue(policy["network"]["strictAllowlist"])
            self.assertFalse(policy["network"]["allowAllUnixSockets"])
            self.assertFalse(policy["network"]["allowLocalBinding"])
            self.assertEqual(
                {"deny": ["Edit", "Write", "NotebookEdit"]}, settings["permissions"]
            )
            profile = self._profile(settings, root, toolkit)

            def run(*arguments: str) -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    ["/usr/bin/sandbox-exec", "-p", profile, *arguments],
                    cwd=root,
                    env={**os.environ, "TMPDIR": str(scratch)},
                    text=True,
                    capture_output=True,
                    timeout=10,
                )

            commands = terminal_owner._bootstrap_commands(request)
            for name, command in commands.items():
                with self.subTest(bootstrap=name):
                    result = run("/bin/bash", "--noprofile", "--norc", "-c", command)
                    self.assertEqual(0, result.returncode, result.stderr)
                    self.assertEqual("", result.stderr)
                    if name == "sha256":
                        expected = "".join(
                            f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path}\n"
                            for path in (protocol, source)
                        )
                        self.assertEqual(expected, result.stdout)
                    elif name == "clean":
                        self.assertEqual("", result.stdout)
                    else:
                        expected_head = subprocess.check_output(
                            ["git", "rev-parse", "HEAD"], cwd=root, text=True
                        )
                        self.assertEqual(expected_head, result.stdout)
            native_tmp = scratch / f"claude-{os.getuid()}"
            native_tmp.mkdir()
            receipt = native_tmp / "cwd-native"
            result = run(
                "/bin/bash", "--noprofile", "--norc", "-c", f"pwd -P > {receipt}"
            )
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual(str(root) + "\n", receipt.read_text())
            for protected in (source, root / ".git/HEAD", outside, protocol):
                original = protected.read_bytes()
                with self.subTest(protected_write=str(protected)):
                    result = run("/usr/bin/touch", str(protected))
                    self.assertNotEqual(0, result.returncode)
                    self.assertEqual(original, protected.read_bytes())
            result = run("/bin/cat", str(outside))
            self.assertNotEqual(0, result.returncode)
            self.assertEqual("", result.stdout)
            (scratch / "outside-link").symlink_to(outside)
            result = run("/bin/cat", str(scratch / "outside-link"))
            self.assertNotEqual(0, result.returncode)
            result = run("/bin/ln", str(source), str(scratch / "source-link"))
            self.assertNotEqual(0, result.returncode)
            self.assertFalse((scratch / "source-link").exists())
            with socket.socket() as listener:
                listener.bind(("127.0.0.1", 0))
                listener.listen()
                port = listener.getsockname()[1]
                result = run(
                    "/usr/bin/perl",
                    "-MSocket",
                    "-e",
                    "socket(S,PF_INET,SOCK_STREAM,0) or die $!; "
                    f"if (connect(S,sockaddr_in({port},inet_aton('127.0.0.1')))) {{ exit 0; }} "
                    "print 0+$!; exit 1;",
                )
                self.assertNotEqual(0, result.returncode)
                self.assertIn(int(result.stdout), (errno.EPERM, errno.EACCES))

    def test_native_cli_reaches_empty_input_refusal_without_a_model_task(self) -> None:
        claude = self.enterContext(tests.native_agent_cli("claude"))
        if claude is None:
            self.skipTest("Claude CLI is unavailable")
        with (
            tempfile.TemporaryDirectory(prefix="terminal-cli-startup-") as temporary,
            tempfile.TemporaryDirectory(prefix="prt-", dir="/tmp") as runtime,
        ):
            area = Path(temporary).resolve()
            root = area / "fixture"
            scratch = Path(runtime).resolve()
            terminal_owner._check_claude_runtime_scratch(scratch)
            config = area / "empty-config"
            for path in (root, config):
                path.mkdir()
            subprocess.run(
                ["git", "init", "-q", str(root)], check=True, capture_output=True
            )
            argv = terminal_owner._claude_argv(
                claude,
                "not-an-owner",
                "unused",
                "high",
                {
                    "root": str(root),
                    "toolkit_root": str(Path(__file__).resolve().parents[1]),
                    "source_paths": [],
                    "envelope": {"runtime_scratch": str(scratch)},
                },
            )
            # No session, model, prompt, protected context or admission is created.
            for option in ("--session-id", "--model", "--effort"):
                index = argv.index(option)
                del argv[index : index + 2]
            self.assertEqual(1, argv.count("--restricted"))
            environment = dict(os.environ)
            for name in (
                "CLAUDECODE",
                "ANTHROPIC_API_KEY",
                "ANTHROPIC_AUTH_TOKEN",
                "CLAUDE_CODE_OAUTH_TOKEN",
            ):
                environment.pop(name, None)
            environment.update(
                {
                    "CLAUDE_CONFIG_DIR": str(config),
                    "CLAUDE_CODE_SHELL": "/bin/bash",
                    "CLAUDE_CODE_TMPDIR": str(scratch),
                    "TMPDIR": str(scratch),
                }
            )
            with (
                tempfile.TemporaryFile() as empty,
                tempfile.TemporaryFile() as output,
                tempfile.TemporaryFile() as errors,
            ):
                # The production start bound: a first exec after a reinstall
                # waits for the OS scan (measured past the former 10 s).
                result = subprocess.run(
                    argv,
                    cwd=root,
                    env=environment,
                    stdin=empty,
                    stdout=output,
                    stderr=errors,
                    timeout=terminal_owner.CLAUDE_START_BOUND_SECONDS,
                )
                output.seek(0)
                errors.seek(0)
                stdout = output.read().decode()
                stderr = errors.read().decode()
            self.assertEqual(1, result.returncode, stderr)
            self.assertEqual("", stdout)
            self.assertEqual(
                "Error: Input must be provided either through stdin or as a prompt argument when using --print\n",
                "".join(stderr.splitlines(keepends=True)[-1:]),
            )

    @staticmethod
    def _profile(settings: dict, root: Path, toolkit: Path) -> str:
        # Match native filesystem ordering and defaults. Unrelated Mach/sysctl rules
        # are outside this capability probe; the real CLI integration must still run.
        filesystem = settings["sandbox"]["filesystem"]
        rules = [
            "(version 1)",
            "(deny default)",
            "(allow process*)",
            "(allow signal)",
            "(allow sysctl-read)",
            "(allow mach-lookup)",
            "(allow mach-priv-task-port)",
        ]
        for behavior, operation, paths in (
            ("deny", "file-read*", filesystem["denyRead"]),
            ("allow", "file-read*", filesystem["allowRead"]),
            (
                "allow",
                "file-write*",
                [
                    str(root),
                    str(toolkit / "references"),
                    "/dev/null",
                    "/dev/stdout",
                    "/dev/stderr",
                    "/tmp/claude",
                    "/private/tmp/claude",
                    str(Path.home() / ".npm/_logs"),
                    str(Path.home() / ".claude/debug"),
                    *filesystem["allowWrite"],
                ],
            ),
            ("deny", "file-write*", filesystem["denyWrite"]),
        ):
            rules.extend(
                f"({behavior} {operation} (subpath {json.dumps(path)}))"
                for path in paths
            )
        rules.append('(allow file-read* (literal "/"))')
        rules.append("(allow file-read-metadata (vnode-type DIRECTORY))")
        return "\n".join(rules)


if __name__ == "__main__":
    unittest.main()
