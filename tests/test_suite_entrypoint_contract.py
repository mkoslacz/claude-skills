"""What importing the `tests` package is allowed to do to the ambient environment.

The package init prepends one directory to `PATH` so every `git` argv0 in this suite
reaches the developer binary instead of Apple's `xcselect` shim.  That is a speed change
on a shared resource, so the invariants worth guarding are the ones that would make it
harmful rather than merely ineffective: that the directory shadows nothing but `git`,
that a host without a developer toolchain still starts the suite, and that
`references/finding_guard.py`'s absolute Git pin is untouched by any of it.
"""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

import tests
from references import finding_guard, scratch_workspace


ROOT = Path(__file__).resolve().parents[1]


def developer_git_or_none() -> str | None:
    """Resolve the host's developer Git through the module that owns the technique.

    Imported by name rather than through `tests.resolve_developer_git` on purpose: that
    wrapper answers `None` for every failure, so a renamed or deleted helper would look
    exactly like a host without Xcode and silently turn these assertions into skips.
    """

    try:
        return scratch_workspace._child_git_executable()
    except scratch_workspace.ScratchWorkspaceSafetyError:
        return None


class SuiteGitResolutionTests(unittest.TestCase):
    """The prepend that makes every `git` spawn in this suite reach a real binary."""

    def test_git_resolves_to_the_developer_binary_inside_a_test_run(self) -> None:
        """`shutil.which("git")` is the developer Git, never the xcrun shim."""

        developer_git = developer_git_or_none()
        if developer_git is None:
            self.skipTest("host has no resolvable developer Git")
        resolved = shutil.which("git")
        self.assertIsNotNone(resolved)
        assert resolved is not None
        self.assertNotEqual(os.path.realpath(resolved), "/usr/bin/git")
        self.assertEqual(
            os.path.realpath(resolved), os.path.realpath(developer_git), resolved
        )

    def test_the_prepended_directory_shadows_git_and_nothing_else(self) -> None:
        """One entry, `git`, and it is a link — the operator's `python3` survives."""

        if tests.GIT_SHIM_DIRECTORY is None:
            self.skipTest("no shim directory was installed on this host")
        directory = tests.GIT_SHIM_DIRECTORY
        self.assertEqual(sorted(os.listdir(directory)), ["git"], directory)
        self.assertTrue(os.path.islink(os.path.join(directory, "git")))
        self.assertEqual(os.environ["PATH"].split(os.pathsep)[0], directory)
        interpreter = shutil.which("python3")
        self.assertIsNotNone(interpreter)
        assert interpreter is not None
        self.assertNotEqual(os.path.dirname(interpreter), directory)
        developer_git = developer_git_or_none()
        if developer_git is not None:
            developer_bin = os.path.dirname(developer_git)
            self.assertNotIn(developer_bin, os.environ["PATH"].split(os.pathsep))
            self.assertNotEqual(
                os.path.dirname(os.path.realpath(interpreter)), developer_bin
            )

    def test_a_child_process_inherits_the_same_resolution(self) -> None:
        """A subprocess `python3 -m unittest tests.…` gets the prepend, not a rebuild."""

        if tests.GIT_SHIM_DIRECTORY is None:
            self.skipTest("no shim directory was installed on this host")
        completed = subprocess.run(
            [
                sys.executable,
                "-c",
                "import os, shutil, tests;"
                " print(tests.GIT_SHIM_DIRECTORY);"
                " print(os.path.realpath(shutil.which('git')))",
            ],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        child_directory, child_git = completed.stdout.split()
        self.assertEqual(child_directory, tests.GIT_SHIM_DIRECTORY)
        self.assertNotEqual(child_git, "/usr/bin/git")

    def test_the_install_only_ever_adds_an_entry_and_never_drops_one(self) -> None:
        """Nothing that resolved before the prepend stops resolving after it.

        This is what keeps `tests/test_foreign_repo_gate.py`'s
        `shutil.which("git") is None` guards from turning into silent skips — and a
        skip is not a failure, so the invariant needs an assertion of its own rather
        than a module that quietly stops running.
        """

        self.assertIsNotNone(shutil.which("git"))
        ambient = os.pathsep.join(("/usr/local/bin", "/usr/bin", "/bin"))
        with (
            mock.patch.dict(os.environ, {"PATH": ambient}, clear=False),
            mock.patch.object(sys, "platform", "darwin"),
            mock.patch.object(
                tests, "resolve_developer_git", return_value=shutil.which("git")
            ),
        ):
            installed = tests.install_developer_git_on_path()
            self.assertIsNotNone(installed)
            assert installed is not None
            self.addCleanup(shutil.rmtree, installed, True)
            entries = os.environ["PATH"].split(os.pathsep)
        self.assertEqual(entries[0], installed)
        self.assertEqual(entries[1:], ambient.split(os.pathsep))


class SuiteGitFailSoftTests(unittest.TestCase):
    """Every way the resolution can fail leaves the ambient `git` in place."""

    def setUp(self) -> None:
        self.ambient = os.pathsep.join(("/usr/local/bin", "/usr/bin", "/bin"))

    def assert_untouched(self, installed: str | None) -> None:
        self.assertIsNone(installed)
        self.assertEqual(os.environ["PATH"], self.ambient)

    def test_a_host_without_a_developer_git_keeps_the_ambient_path(self) -> None:
        """The documented fail-soft case: no toolchain, no change, suite still starts."""

        with (
            mock.patch.dict(os.environ, {"PATH": self.ambient}, clear=False),
            mock.patch.object(tests, "resolve_developer_git", return_value=None),
        ):
            self.assert_untouched(tests.install_developer_git_on_path())

    def test_a_resolver_that_raises_keeps_the_ambient_path(self) -> None:
        """`resolve_developer_git` swallows the safety error rather than propagating it."""

        error = scratch_workspace.ScratchWorkspaceSafetyError("no toolchain")
        with mock.patch.object(
            scratch_workspace, "_child_git_executable", side_effect=error
        ):
            self.assertIsNone(tests.resolve_developer_git())

    def test_an_unwritable_temporary_directory_keeps_the_ambient_path(self) -> None:
        """A sandboxed child cannot create the directory; that is not a start failure."""

        with (
            mock.patch.dict(os.environ, {"PATH": self.ambient}, clear=False),
            mock.patch.object(
                tests, "resolve_developer_git", return_value="/somewhere/git"
            ),
            mock.patch.object(
                tempfile, "mkdtemp", side_effect=OSError("read-only file system")
            ),
        ):
            self.assert_untouched(tests.install_developer_git_on_path())

    def test_a_failed_symlink_removes_the_directory_it_created(self) -> None:
        """A half-built shim is never left on `PATH` or on disk."""

        created: list[str] = []
        real_mkdtemp = tempfile.mkdtemp

        def recording_mkdtemp(*args: object, **kwargs: object) -> str:
            directory = real_mkdtemp(*args, **kwargs)  # type: ignore[arg-type]
            created.append(directory)
            return directory

        with (
            mock.patch.dict(os.environ, {"PATH": self.ambient}, clear=False),
            mock.patch.object(
                tests, "resolve_developer_git", return_value="/somewhere/git"
            ),
            mock.patch.object(tempfile, "mkdtemp", side_effect=recording_mkdtemp),
            mock.patch.object(os, "symlink", side_effect=OSError("denied")),
        ):
            self.assert_untouched(tests.install_developer_git_on_path())
        self.assertEqual(len(created), 1)
        self.assertFalse(os.path.exists(created[0]), created[0])

    def test_a_non_darwin_host_never_resolves_or_prepends(self) -> None:
        """Off Darwin there is no xcrun shim to bypass, so nothing is even attempted."""

        with (
            mock.patch.dict(os.environ, {"PATH": self.ambient}, clear=False),
            mock.patch.object(sys, "platform", "linux"),
            mock.patch.object(tests, "resolve_developer_git") as resolve,
        ):
            self.assert_untouched(tests.install_developer_git_on_path())
        resolve.assert_not_called()


class InheritedShimTests(unittest.TestCase):
    """Recognising a parent's directory instead of building a second one."""

    def setUp(self) -> None:
        self.directory = tempfile.mkdtemp(prefix=tests.GIT_SHIM_PREFIX)
        self.addCleanup(shutil.rmtree, self.directory, True)
        self.ambient = os.pathsep.join((self.directory, "/usr/bin", "/bin"))

    def link_to(self, target: str) -> None:
        os.symlink(target, os.path.join(self.directory, "git"))

    def test_a_live_inherited_shim_is_reused_without_resolving_again(self) -> None:
        """The whole point of the marker: a child pays neither the import nor the spawn."""

        self.link_to("/bin/sh")
        with (
            mock.patch.dict(os.environ, {"PATH": self.ambient}, clear=False),
            mock.patch.object(sys, "platform", "darwin"),
            mock.patch.object(tests, "resolve_developer_git") as resolve,
        ):
            self.assertEqual(tests.install_developer_git_on_path(), self.directory)
            self.assertEqual(os.environ["PATH"], self.ambient)
        resolve.assert_not_called()

    def test_a_shim_whose_link_is_gone_is_not_reused(self) -> None:
        """A directory a dead parent left behind resolves nothing and is rebuilt."""

        with mock.patch.dict(os.environ, {"PATH": self.ambient}, clear=False):
            self.assertIsNone(tests.inherited_git_shim())

    def test_a_dangling_link_is_not_reused(self) -> None:
        """The link must reach something executable, not merely exist."""

        self.link_to(os.path.join(self.directory, "absent-git"))
        with mock.patch.dict(os.environ, {"PATH": self.ambient}, clear=False):
            self.assertIsNone(tests.inherited_git_shim())

    def test_only_the_leading_path_entry_counts(self) -> None:
        """A shim that something else has already shadowed is not the resolution."""

        self.link_to("/bin/sh")
        shadowed = os.pathsep.join(("/usr/bin", self.directory))
        with mock.patch.dict(os.environ, {"PATH": shadowed}, clear=False):
            self.assertIsNone(tests.inherited_git_shim())

    def test_a_foreign_leading_entry_is_never_claimed(self) -> None:
        """Only a directory this module named is ever treated as its own."""

        with mock.patch.dict(os.environ, {"PATH": "/usr/bin"}, clear=False):
            self.assertIsNone(tests.inherited_git_shim())
        with mock.patch.dict(os.environ, {"PATH": ""}, clear=False):
            self.assertIsNone(tests.inherited_git_shim())


class SuiteAgentCLIGuardTests(unittest.TestCase):
    """No test process starts the host's `claude`/`codex` or reads its model catalogue.

    `docs/audits/pragmatic-review-report-v137.md#CR-01`: a stub-toolkit `close-round
    --final` slept out the host cache's launch margin and then ran `claude -p`.
    """

    def host_cli(self, directory: str) -> str:
        """A stand-in for a host install, declared to the guard as one."""

        path = os.path.join(directory, "claude")
        Path(path).write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        os.chmod(path, 0o755)
        real = os.path.realpath(path)
        for patcher in (
            mock.patch.dict(tests.HOST_AGENT_CLIS, {"claude": (path,)}),
            mock.patch.object(tests, "_HOST_AGENT_CLI_REALPATHS", frozenset({real})),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)
        return path

    def test_a_child_resolves_both_names_to_refusals_and_keeps_the_suite_config(
        self,
    ) -> None:
        """A tool started as a subprocess reaches the stand-ins, not the host."""

        directory = tests.AGENT_CLI_DIRECTORY
        self.assertIsNotNone(directory, "the agent CLI stand-ins were not installed")
        child = (
            "import os, shutil, subprocess\n"
            "print(os.environ['CLAUDE_CONFIG_DIR'])\n"
            "for name in ('claude', 'codex'):\n"
            "    print(os.path.dirname(shutil.which(name)))\n"
            "    done = subprocess.run([name, '-p', 'Reply with OK.'],"
            " capture_output=True, text=True)\n"
            "    print(done.returncode, done.stderr.strip())\n"
        )
        completed = subprocess.run(
            [sys.executable, "-I", "-c", child], capture_output=True, text=True
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(
            completed.stdout.splitlines(),
            [
                os.path.join(str(directory), "claude-config"),
                str(directory),
                f"1 {tests.AGENT_CLI_REFUSAL}: claude -p Reply with OK.",
                str(directory),
                f"1 {tests.AGENT_CLI_REFUSAL}: codex -p Reply with OK.",
            ],
        )
        self.assertEqual(os.listdir(os.path.join(str(directory), "claude-config")), [])

    def test_this_process_refuses_a_host_cli_by_every_spelling(self) -> None:
        """By path, by name, as `executable`, and through a shell — never swallowed."""

        self.assertFalse(issubclass(tests.RealAgentCLIRefused, Exception))
        with tempfile.TemporaryDirectory() as directory:
            host = self.host_cli(directory)
            spellings = (
                ([host, "-p", "x"], {}),
                (["claude", "-p", "x"], {"env": {"PATH": directory}}),
                (["anything"], {"executable": host}),
                (f"{host} -p x", {"shell": True}),
            )
            for argv, options in spellings:
                with (
                    self.subTest(argv=argv, options=options),
                    self.assertRaises(tests.RealAgentCLIRefused),
                ):
                    subprocess.run(argv, check=False, **options)
            with self.assertRaises(tests.RealAgentCLIRefused):
                subprocess.run(["anything"], -1, host)
            fixture = os.path.join(directory, "fixture")
            os.mkdir(fixture)
            stub = os.path.join(fixture, "claude")
            Path(stub).write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            os.chmod(stub, 0o755)
            # Negative control: a test's own `claude` stub is not the host's.
            self.assertEqual(subprocess.run([stub]).returncode, 0)

    def test_a_declared_native_probe_admits_the_host_cli_only_inside_its_block(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            host = self.host_cli(directory)
            with tests.native_agent_cli("claude") as admitted:
                self.assertEqual(admitted, host)
                self.assertEqual(subprocess.run([host]).returncode, 0)
            with self.assertRaises(tests.RealAgentCLIRefused):
                subprocess.run([host])

    def test_a_model_refresh_reads_no_host_catalogue_and_never_waits_for_it(
        self,
    ) -> None:
        """The measured path: a host cache inside its launch margin is not seen."""

        from tests.claude_model_fixture import write_cache
        from tools import claude_models

        with tempfile.TemporaryDirectory() as home:
            # Stale in 60 s: inside the 600 s margin `refresh()` used to sleep out.
            write_cache(
                Path(home) / ".claude/cache/model-catalog/host.json",
                now=time.time() * 1000 - 3_540_000,
            )
            real_sleep = time.sleep

            def no_expiry_wait(seconds: float) -> None:
                # `subprocess` polls with sub-second sleeps; only the expiry wait is long.
                if seconds >= 1:
                    raise AssertionError(f"slept {seconds}")
                real_sleep(seconds)

            with (
                mock.patch.dict(os.environ, {"HOME": home}),
                mock.patch.object(claude_models.time, "sleep", no_expiry_wait),
            ):
                with self.assertRaisesRegex(
                    claude_models.ModelRefusal, "^CLAUDE_MODEL_EVIDENCE_REQUIRED: "
                ):
                    claude_models.capture()
                with self.assertRaises(claude_models.ModelRefusal) as refused:
                    claude_models.refresh(timeout=10)
        self.assertRegex(
            str(refused.exception),
            rf"^CLAUDE_MODEL_REFRESH_FAILED: claude exited 1: "
            rf"{tests.AGENT_CLI_REFUSAL}: claude -p --model \S+ --max-turns 1 Reply with OK\.$",
        )


class ProtectedRoleGitPinTests(unittest.TestCase):
    """The one Git resolution `PATH` must never reach."""

    def test_the_role_d2_pin_stays_absolute_and_path_independent(self) -> None:
        """`_ROLE_D2_TRUSTED_GIT_EXECUTABLE` is a path, not a name PATH can redirect."""

        pin = finding_guard._ROLE_D2_TRUSTED_GIT_EXECUTABLE
        self.assertEqual(pin, Path("/usr/bin/git"))
        self.assertTrue(pin.is_absolute())
        with mock.patch.dict(
            os.environ, {"PATH": str(tests.GIT_SHIM_DIRECTORY or "/usr/bin")}
        ):
            trusted = finding_guard._role_d2_trusted_git_executable()
        if trusted is not None:
            self.assertEqual(trusted, "/usr/bin/git")


if __name__ == "__main__":
    unittest.main()
