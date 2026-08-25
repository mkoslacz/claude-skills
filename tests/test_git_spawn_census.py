"""Contract for `tools/git_spawn_census.py`, the re-emitted git-process reading.

The finding this reader replaces failed in one specific way: its recipe returned
`0` for a run it never watched, and `0` against an emission of `2,950` is the
reading a perfect fix would produce. So the assertions that matter most here are
the ones proving a non-measurement raises instead of counting: a displaced
counter, an unloadable module, a module collecting no tests, a failing run, and a
measured window in which nothing spawned at all.

Every census in this module measures a *fixture* module written into a temporary
directory, never `tests.test_context_packet` — the real reading takes ~25 s and
belongs to whoever runs the observable, not to every suite run. The one assertion
that ties this contract to the real subject is
`test_the_default_module_is_the_one_the_observable_names`, which reads the
constant rather than paying for the run.
"""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import git_spawn_census as CENSUS  # noqa: E402

#: A fixture test that spawns exactly this many git processes per test method.
GIT_SPAWNS_PER_TEST = 2

SPAWNING_MODULE = """
import subprocess
import unittest


class SpawningTests(unittest.TestCase):
    def test_spawns_git_twice(self) -> None:
        for _ in range(2):
            subprocess.run(
                ["git", "--version"], capture_output=True, check=False
            )
"""

QUIET_MODULE = """
import unittest


class QuietTests(unittest.TestCase):
    def test_spawns_nothing(self) -> None:
        self.assertTrue(True)
"""

EMPTY_MODULE = """
'''A module with no test case at all.'''
"""

FAILING_MODULE = """
import subprocess
import unittest


class FailingTests(unittest.TestCase):
    def test_fails_after_spawning(self) -> None:
        subprocess.run(["git", "--version"], capture_output=True, check=False)
        self.fail("deliberate")
"""


class FixtureModuleMixin(unittest.TestCase):
    """Write throwaway importable modules and remove every trace of them."""

    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        sys.path.insert(0, str(self.root))
        self._planted: list[str] = []
        self.addCleanup(self._unplant)
        self.addCleanup(self.directory.cleanup)

    def _unplant(self) -> None:
        for name in self._planted:
            sys.modules.pop(name, None)
        while str(self.root) in sys.path:
            sys.path.remove(str(self.root))

    def plant(self, source: str, stem: str) -> str:
        """Write `source` as an importable module and return its dotted name."""

        name = f"censusfixture_{stem}_{os.getpid()}"
        (self.root / f"{name}.py").write_text(source, encoding="utf-8")
        self._planted.append(name)
        return name


class InvokedExecutableTests(unittest.TestCase):
    """Every shape a `Popen` construction can name its program in."""

    def test_a_list_argv_is_read_from_its_first_element(self) -> None:
        self.assertTrue(CENSUS.is_git_invocation(["git", "status"]))
        self.assertFalse(CENSUS.is_git_invocation(["node", "--version"]))

    def test_a_tuple_argv_is_read_the_same_way(self) -> None:
        self.assertTrue(CENSUS.is_git_invocation(("git", "rev-parse", "HEAD")))

    def test_an_absolute_path_is_matched_on_its_basename(self) -> None:
        self.assertTrue(CENSUS.is_git_invocation(["/usr/bin/git", "log"]))
        self.assertFalse(CENSUS.is_git_invocation(["/usr/bin/gitk"]))

    def test_a_path_object_argv_element_resolves(self) -> None:
        self.assertTrue(CENSUS.is_git_invocation([Path("/usr/bin/git")]))

    def test_a_bare_path_object_argv_resolves(self) -> None:
        self.assertTrue(CENSUS.is_git_invocation(Path("/usr/bin/git")))

    def test_a_shell_string_is_read_from_its_first_token(self) -> None:
        self.assertTrue(CENSUS.is_git_invocation("git status --porcelain"))
        self.assertFalse(CENSUS.is_git_invocation("npm run test"))

    def test_a_bytes_argv_element_decodes(self) -> None:
        self.assertTrue(CENSUS.is_git_invocation([b"git", b"status"]))

    def test_a_bytes_shell_string_decodes(self) -> None:
        self.assertTrue(CENSUS.is_git_invocation(b"git status"))

    def test_the_executable_keyword_overrides_argv_zero(self) -> None:
        """`Popen(args, executable=…)` runs `executable`, whatever `args[0]` says."""

        self.assertTrue(CENSUS.is_git_invocation(["not-git"], "/usr/bin/git"))
        self.assertFalse(CENSUS.is_git_invocation(["git"], "/usr/bin/node"))

    def test_an_unreadable_argv_names_no_executable(self) -> None:
        self.assertIsNone(CENSUS.invoked_executable([]))
        self.assertIsNone(CENSUS.invoked_executable(""))
        self.assertIsNone(CENSUS.invoked_executable(42))
        self.assertIsNone(CENSUS.invoked_executable([None]))
        # Only a shell string is tokenised, so only it can fail to tokenise.
        self.assertIsNone(CENSUS.invoked_executable("'unbalanced"))
        self.assertEqual(CENSUS.invoked_executable(["'unbalanced"]), "'unbalanced")


class GitSpawnCounterTests(unittest.TestCase):
    """The seam itself: what it sees, and that it puts the constructor back."""

    def test_it_counts_git_and_non_git_spawns_separately(self) -> None:
        with CENSUS.GitSpawnCounter() as counter:
            subprocess.run(["git", "--version"], capture_output=True, check=False)
            subprocess.run(
                [sys.executable, "-c", "pass"], capture_output=True, check=False
            )
        self.assertEqual(counter.git, 1)
        self.assertEqual(counter.total, 2)

    def test_it_sees_a_direct_popen_construction(self) -> None:
        """`subprocess.run` is not the only call path, so the seam is the constructor."""

        with CENSUS.GitSpawnCounter() as counter:
            process = subprocess.Popen(
                ["git", "--version"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            process.wait()
        self.assertEqual(counter.git, 1)

    def test_it_reads_executable_when_it_is_passed_positionally(self) -> None:
        """`Popen(args, bufsize, executable)` names the program in its third slot.

        Reading only the keyword would undercount every such call silently, which
        is the class of miss this whole module exists to refuse.
        """

        git = shutil.which("git")
        self.assertIsNotNone(git, "this host has no git to spawn")
        with CENSUS.GitSpawnCounter() as counter:
            process = subprocess.Popen(
                ["not-git", "--version"],
                -1,
                git,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            process.wait()
        self.assertEqual(counter.git, 1)

    def test_it_restores_the_constructor_even_when_the_body_raises(self) -> None:
        original = subprocess.Popen.__init__
        with self.assertRaises(ValueError):  # noqa: SIM117
            with CENSUS.GitSpawnCounter():
                self.assertIsNot(subprocess.Popen.__init__, original)
                raise ValueError("boom")
        self.assertIs(subprocess.Popen.__init__, original)

    def test_reset_clears_both_tallies(self) -> None:
        counter = CENSUS.GitSpawnCounter()
        counter.git = 7
        counter.total = 9
        counter.reset()
        self.assertEqual((counter.git, counter.total), (0, 0))


class CanaryTests(unittest.TestCase):
    """The self-proof that separates a real zero from a counter nobody invoked."""

    def test_a_live_counter_passes_its_own_canary(self) -> None:
        with CENSUS.GitSpawnCounter() as counter:
            CENSUS.prove_the_counter_is_live(counter)
            self.assertGreaterEqual(counter.git, 1)

    def test_a_counter_that_observes_nothing_raises_rather_than_counting(self) -> None:
        """This is the recorded recipe's failure, reproduced against the guard."""

        counter = CENSUS.GitSpawnCounter()
        with self.assertRaises(CENSUS.CensusError) as caught:
            CENSUS.prove_the_counter_is_live(counter)
        self.assertIn("canary", str(caught.exception))
        self.assertIn("an uncounted run is an error, not a zero", str(caught.exception))

    def test_a_canary_that_cannot_be_spawned_raises(self) -> None:
        counter = CENSUS.GitSpawnCounter()
        with (
            patch.object(
                CENSUS.subprocess, "run", side_effect=OSError("no such binary")
            ),
            self.assertRaises(CENSUS.CensusError) as caught,
        ):
            CENSUS.prove_the_counter_is_live(counter)
        self.assertIn("could not be spawned", str(caught.exception))


class RunCensusTests(FixtureModuleMixin):
    """The measurement, and every way it refuses to produce a number."""

    def test_it_counts_the_git_processes_a_module_spawns(self) -> None:
        name = self.plant(SPAWNING_MODULE, "spawning")
        result = CENSUS.run_census([name])
        self.assertEqual(result.git_processes, GIT_SPAWNS_PER_TEST)
        self.assertEqual(result.tests_run, 1)
        self.assertEqual(result.modules, (name,))
        self.assertGreaterEqual(result.subprocess_spawns, result.git_processes)

    def test_the_canary_is_excluded_from_the_reported_count(self) -> None:
        """The proof spawn is the census's own, not the module's."""

        name = self.plant(SPAWNING_MODULE, "excluded")
        self.assertEqual(CENSUS.run_census([name]).git_processes, GIT_SPAWNS_PER_TEST)

    def test_no_module_is_refused(self) -> None:
        with self.assertRaises(CENSUS.CensusError) as caught:
            CENSUS.run_census([])
        self.assertIn("no module", str(caught.exception))

    def test_an_unloadable_module_raises_rather_than_reporting_zero(self) -> None:
        with self.assertRaises(CENSUS.CensusError) as caught:
            CENSUS.run_census(["censusfixture_absent_module"])
        message = str(caught.exception)
        self.assertIn("could not load", message)
        self.assertIn("no count to report", message)

    def test_a_module_collecting_no_tests_raises_rather_than_reporting_zero(
        self,
    ) -> None:
        name = self.plant(EMPTY_MODULE, "empty")
        with self.assertRaises(CENSUS.CensusError) as caught:
            CENSUS.run_census([name])
        self.assertIn("collected no tests", str(caught.exception))

    def test_a_failing_run_raises_rather_than_reporting_its_partial_count(self) -> None:
        name = self.plant(FAILING_MODULE, "failing")
        with self.assertRaises(CENSUS.CensusError) as caught:
            CENSUS.run_census([name])
        self.assertIn("did not pass", str(caught.exception))

    def test_a_window_in_which_nothing_spawned_raises_rather_than_reporting_zero(
        self,
    ) -> None:
        """A live canary is not enough; the measured window must be live too."""

        name = self.plant(QUIET_MODULE, "quiet")
        with self.assertRaises(CENSUS.CensusError) as caught:
            CENSUS.run_census([name])
        message = str(caught.exception)
        self.assertIn("no spawn of any program", message)
        self.assertIn("neither is a measurement of a process count", message)

    def test_it_restores_the_constructor_after_a_refusal(self) -> None:
        original = subprocess.Popen.__init__
        name = self.plant(QUIET_MODULE, "restore")
        with self.assertRaises(CENSUS.CensusError):
            CENSUS.run_census([name])
        self.assertIs(subprocess.Popen.__init__, original)

    def test_the_measured_run_writes_to_the_caller_s_stream(self) -> None:
        name = self.plant(SPAWNING_MODULE, "streamed")
        stream = io.StringIO()
        CENSUS.run_census([name], stream)
        self.assertIn("Ran 1 test", stream.getvalue())


class ReportTests(unittest.TestCase):
    """Both numbers, in the emission's units, with the verdict spelled out."""

    def result(self, git_processes: int) -> CENSUS.CensusResult:
        return CENSUS.CensusResult(
            modules=("tests.test_context_packet",),
            git_processes=git_processes,
            tests_run=38,
            subprocess_spawns=git_processes + 1,
        )

    def test_the_test_count_is_reported_beside_the_process_count(self) -> None:
        """A process count alone cannot separate fewer spawns from fewer tests."""

        rendered = CENSUS.format_report(self.result(672), 1000)
        self.assertIn("git processes: 672", rendered)
        self.assertIn("tests run: 38", rendered)

    def test_a_count_within_the_target_reads_met(self) -> None:
        self.assertIn("— met", CENSUS.format_report(self.result(672), 1000))

    def test_a_count_over_the_target_reads_not_met(self) -> None:
        self.assertIn("— NOT met", CENSUS.format_report(self.result(2950), 1000))

    def test_the_json_shape_carries_both_numbers(self) -> None:
        payload = self.result(672).as_dict()
        self.assertEqual(payload["git_processes"], 672)
        self.assertEqual(payload["tests_run"], 38)
        self.assertEqual(payload["modules"], ["tests.test_context_packet"])


class CommandLineTests(FixtureModuleMixin):
    """The shipped entry point, driven in-process so its returns are covered.

    A CLI exercised only through a real subprocess scores as dead code while being
    fully tested, which is the recorded reason `tools/*` breached its floor once
    already. `test_the_real_entry_point_runs` keeps the subprocess half.
    """

    def main(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = CENSUS.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_a_measured_run_within_target_exits_zero_and_prints_both_numbers(
        self,
    ) -> None:
        name = self.plant(SPAWNING_MODULE, "cli_ok")
        code, out, _ = self.main("--module", name, "--quiet")
        self.assertEqual(code, CENSUS.EXIT_MEASURED)
        self.assertIn(f"git processes: {GIT_SPAWNS_PER_TEST}", out)
        self.assertIn("tests run: 1", out)

    def test_a_measured_run_over_target_exits_one(self) -> None:
        """Over target is a distinct code from unmeasured, so neither hides the other."""

        name = self.plant(SPAWNING_MODULE, "cli_over")
        code, out, _ = self.main("--module", name, "--max-processes", "1", "--quiet")
        self.assertEqual(code, CENSUS.EXIT_OVER_TARGET)
        self.assertIn("NOT met", out)

    def test_an_unmeasured_run_exits_two_and_prints_nothing_to_stdout(self) -> None:
        code, out, err = self.main("--module", "censusfixture_absent_module", "--quiet")
        self.assertEqual(code, CENSUS.EXIT_NOT_MEASURED)
        self.assertEqual(out, "")
        self.assertIn("ERROR:", err)

    def test_json_mode_reports_a_measured_run(self) -> None:
        name = self.plant(SPAWNING_MODULE, "cli_json")
        code, out, _ = self.main("--module", name, "--quiet", "--json")
        payload = json.loads(out)
        self.assertEqual(code, CENSUS.EXIT_MEASURED)
        self.assertTrue(payload["measured"])
        self.assertTrue(payload["within_target"])
        self.assertEqual(payload["git_processes"], GIT_SPAWNS_PER_TEST)
        self.assertEqual(payload["tests_run"], 1)

    def test_json_mode_reports_an_unmeasured_run_as_measured_false(self) -> None:
        """A machine reader must never see a zero count for a run that measured nothing."""

        code, out, _ = self.main(
            "--module", "censusfixture_absent_module", "--quiet", "--json"
        )
        payload = json.loads(out)
        self.assertEqual(code, CENSUS.EXIT_NOT_MEASURED)
        self.assertFalse(payload["measured"])
        self.assertNotIn("git_processes", payload)
        self.assertIn("could not load", payload["error"])

    def test_without_quiet_the_measured_run_goes_to_stderr(self) -> None:
        name = self.plant(SPAWNING_MODULE, "cli_loud")
        code, out, err = self.main("--module", name)
        self.assertEqual(code, CENSUS.EXIT_MEASURED)
        self.assertIn("Ran 1 test", err)
        self.assertNotIn("Ran 1 test", out)

    def test_argv_defaults_to_sys_argv(self) -> None:
        name = self.plant(SPAWNING_MODULE, "cli_argv")
        argv = ["git_spawn_census.py", "--module", name, "--quiet"]
        out = io.StringIO()
        with patch.object(sys, "argv", argv), redirect_stdout(out):
            code = CENSUS.main()
        self.assertEqual(code, CENSUS.EXIT_MEASURED)
        self.assertIn("tests run: 1", out.getvalue())

    def test_the_real_entry_point_runs(self) -> None:
        """The subprocess half: the shipped script, as an operator invokes it."""

        name = self.plant(SPAWNING_MODULE, "cli_subprocess")
        environment = dict(os.environ)
        environment["PYTHONPATH"] = os.pathsep.join(
            (str(self.root), environment.get("PYTHONPATH", ""))
        ).rstrip(os.pathsep)
        completed = subprocess.run(
            [
                sys.executable,
                str(CENSUS.REPOSITORY_ROOT / "tools" / "git_spawn_census.py"),
                "--module",
                name,
                "--quiet",
                "--json",
            ],
            capture_output=True,
            text=True,
            env=environment,
            cwd=CENSUS.REPOSITORY_ROOT,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["git_processes"], GIT_SPAWNS_PER_TEST)
        self.assertEqual(payload["tests_run"], 1)


class ObservableSubjectTests(unittest.TestCase):
    """The reading stays pinned to the module and target the finding named."""

    def test_the_default_module_is_the_one_the_observable_names(self) -> None:
        self.assertEqual(CENSUS.DEFAULT_MODULES, ("tests.test_context_packet",))

    def test_the_default_target_is_the_one_recorded_with_the_finding(self) -> None:
        self.assertEqual(CENSUS.DEFAULT_MAX_PROCESSES, 1000)

    def test_the_named_module_exists_in_this_repository(self) -> None:
        for dotted in CENSUS.DEFAULT_MODULES:
            path = CENSUS.REPOSITORY_ROOT / (dotted.replace(".", os.sep) + ".py")
            self.assertTrue(path.is_file(), f"{dotted} is not in this repository")


if __name__ == "__main__":
    unittest.main()
