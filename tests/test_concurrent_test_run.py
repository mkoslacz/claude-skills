"""What the concurrent gate runner must do to be a safe replacement for `discover`.

The serial command it replaces had one property worth more than its speed: one
process, one dataset, so the published coverage floors could not be reported
from a partial measurement. Running one process per module gives that property
up unless it is rebuilt, so the assertions below are weighted towards the ways a
concurrent run reports a *green* result from an incomplete dataset — a lost
shard, a stale shard standing in for a lost one, a combine that failed — rather
than towards the ways it visibly falls over.

Most subprocesses are faked in-process. The exact-module CLI retains its real
subprocess selection test, while `tools/*` coverage stays on `main()` and the
module-launch seam (`_run_child`), exactly the shape `run_guard_in_process` has
for the guard. `ChildRusageTests` also spawns a real child on purpose:
`_run_child`'s whole reason to exist is what `os.wait4` actually returns for
one, and a fake cannot stand in for the fix being verified.
"""

from __future__ import annotations

import fnmatch
import importlib
import io
import os
import re
import subprocess
import sys
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from tests.gate_scope import E2E_LEVEL, flatten_suite, test_level
from tools import concurrent_test_run as runner


ROOT = Path(__file__).resolve().parents[1]

#: Child return type of `runner._run_child`: (returncode, output, cpu_seconds, timed_out).
ChildResult = tuple[int, str, float, bool]


class FakeSubprocess:
    """Stands in for BOTH `subprocess.run` (erase/combine) and the module-launch
    seam `_run_child` (one call per module), recording calls and writing
    coverage shards.

    A real child writes its shard as a side effect of exiting, so the fake does
    too — the missing-shard check is only meaningful against a fake that can
    both write one and decline to.
    """

    def __init__(
        self,
        *,
        failures: dict[str, int] | None = None,
        silent: set[str] | None = None,
        timeouts: set[str] | None = None,
        combine_returncode: int = 0,
        output: str = "Ran 3 tests in 0.1s\n\nOK\n",
        outputs: dict[str, str] | None = None,
        cpu_seconds: dict[str, float] | None = None,
        layout_responses: dict[tuple[str, str], list[tuple[int, str]]] | None = None,
    ) -> None:
        self.failures = failures or {}
        self.silent = silent or set()
        self.timeouts = timeouts or set()
        self.combine_returncode = combine_returncode
        self.output = output
        self.outputs = outputs or {}
        self.cpu_seconds = cpu_seconds or {}
        self.layout_responses = {
            key: list(responses) for key, responses in (layout_responses or {}).items()
        }
        self.commands: list[list[str]] = []
        self.child_calls: list[list[str]] = []
        self.child_environments: list[dict[str, str]] = []

    def run(
        self,
        command: list[str],
        **kwargs: object,
    ) -> subprocess.CompletedProcess[str]:
        """Stands in for `subprocess.run` — only `erase`/`combine` reach this now."""

        self.commands.append(list(command))
        returncode = self.combine_returncode if "combine" in command else 0
        return subprocess.CompletedProcess(command, returncode, "", "")

    def run_child(
        self,
        command: list[str],
        *,
        cwd: Path,
        env: dict[str, str],
        timeout: float,
    ) -> ChildResult:
        """Stands in for `_run_child` — one call per module launch."""

        self.child_calls.append(list(command))
        self.child_environments.append(dict(env))
        target = command[-1]
        module = (
            ".".join(target.split(".")[:2]) if target.startswith("tests.") else target
        )
        if module in self.timeouts:
            return (-1, "partial output\n", 0.0, True)
        if "COVERAGE_FILE" in env and module not in self.silent:
            Path(env["COVERAGE_FILE"]).write_text("shard", encoding="utf-8")
        layout = env.get("PLUMBRULE_TEST_ARTIFACT_LAYOUT", "legacy")
        responses = self.layout_responses.get((module, layout), [])
        if responses:
            returncode, output = responses.pop(0)
            return returncode, output, self.cpu_seconds.get(module, 0.01), False
        return (
            self.failures.get(module, 0),
            self.outputs.get(module, self.output),
            self.cpu_seconds.get(module, 0.01),
            False,
        )


class ConcurrentRunnerHarness(unittest.TestCase):
    """A temporary repository root plus an in-process drive of `main()`."""

    def make_root(
        self,
        modules: tuple[str, ...] = ("test_a", "test_b"),
        *,
        lane: tuple[str, ...] | None = None,
        known: dict[str, str] | None = None,
    ) -> Path:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        (root / "tests").mkdir()
        for name in modules:
            (root / "tests" / f"{name}.py").write_text("# module\n", encoding="utf-8")
        if lane is not None:
            (root / "tests" / "artifact_layout.py").write_text(
                f"LANE = frozenset({lane!r})\nKNOWN_DIFFERENTIAL = {known or {}}\n",
                encoding="utf-8",
            )
        return root

    def drive(
        self, root: Path, fake: FakeSubprocess, *extra: str, jobs: str | None = "2"
    ) -> tuple[int, str, str]:
        """Run `main()` with subprocesses faked, returning (code, stdout, stderr).

        `jobs=None` leaves `--jobs` off the command line, so the default applies.
        """

        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.dict(
                os.environ, {"COVERAGE_FILE": str(root / ".coverage")}, clear=False
            ),
            mock.patch.object(runner.subprocess, "run", fake.run),
            mock.patch.object(runner, "_run_child", fake.run_child),
            redirect_stdout(out),
            redirect_stderr(err),
        ):
            code = runner.main(
                [
                    "--root",
                    str(root),
                    *(("--jobs", jobs) if jobs is not None else ()),
                    "--timing-log",
                    "",
                    *extra,
                ]
            )
        return code, out.getvalue(), err.getvalue()


class DiscoveryTests(unittest.TestCase):
    def test_it_collects_exactly_what_unittest_discover_would(self) -> None:
        """Both directions, over the live tests directory.

        Derived from the loader's own pattern rather than from a list of today's
        modules: every `.py` file in `tests/` is asserted present-or-absent
        according to whether `unittest discover`'s `test*.py` matches it, so a
        helper module that starts being collected, or a test module that stops,
        both redden here.
        """

        collected = set(runner.discover_modules(ROOT))
        on_disk = sorted((ROOT / "tests").glob("*.py"))
        self.assertTrue(on_disk, "no Python file under tests/ — nothing measured")
        for path in on_disk:
            with self.subTest(module=path.name):
                self.assertEqual(
                    f"tests.{path.stem}" in collected,
                    fnmatch.fnmatch(path.name, runner.DISCOVER_PATTERN),
                    path.name,
                )

    def test_the_largest_module_starts_first(self) -> None:
        modules = runner.discover_modules(ROOT)
        sizes = {
            f"tests.{path.stem}": path.stat().st_size
            for path in (ROOT / "tests").glob(runner.DISCOVER_PATTERN)
        }
        self.assertEqual(modules[0], max(sizes, key=lambda name: sizes[name]))

    def test_an_empty_tests_directory_is_an_error_not_a_green_run(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            err = io.StringIO()
            with redirect_stderr(err), redirect_stdout(io.StringIO()):
                code = runner.main(["--root", str(root)])
            self.assertEqual(code, 2)
            self.assertIn("no test module", err.getvalue())


class ChildContractTests(unittest.TestCase):
    def test_each_module_runs_under_branch_coverage(self) -> None:
        command = runner.child_command("tests.test_a", python="/usr/bin/python3")
        self.assertEqual(
            command,
            [
                "/usr/bin/python3",
                "-m",
                "coverage",
                "run",
                "--branch",
                "-m",
                "unittest",
                "tests.test_a",
            ],
        )

    def test_each_module_writes_a_shard_named_after_itself(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop("COVERAGE_FILE", None)
                self.assertEqual(runner.data_file(root), root / ".coverage")
                shard = runner.shard_file(root, "tests.test_a")
            self.assertEqual(shard, root / ".coverage.tests_test_a")
            self.assertNotEqual(shard, runner.shard_file(root, "tests.test_b"))

    def test_coverage_file_selects_where_the_dataset_and_shards_land(self) -> None:
        """CI points `COVERAGE_FILE` at the runner temp; shards must follow it."""

        with TemporaryDirectory() as directory:
            elsewhere = Path(directory) / "ci" / ".coverage"
            elsewhere.parent.mkdir()
            resolved = elsewhere.resolve()
            with mock.patch.dict(
                os.environ, {"COVERAGE_FILE": str(elsewhere)}, clear=False
            ):
                self.assertEqual(runner.data_file(Path("/nowhere")), resolved)
                self.assertEqual(
                    runner.shard_file(Path("/nowhere"), "tests.test_a").parent,
                    resolved.parent,
                )

    def test_the_child_environment_selects_that_shard(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            with mock.patch.dict(
                os.environ, {"COVERAGE_FILE": str(root / ".coverage")}, clear=False
            ):
                with mock.patch.object(
                    runner.tempfile, "gettempdir", return_value=directory
                ):
                    environment = runner.child_environment(root, "tests.test_a")
                self.assertEqual(
                    environment["COVERAGE_FILE"],
                    str(runner.shard_file(root, "tests.test_a")),
                )
            self.assertIn("PATH", environment)

    def test_each_child_gets_a_short_direct_child_tmpdir(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            with mock.patch.object(
                runner.tempfile, "gettempdir", return_value=directory
            ):
                first = runner.child_environment(root, "tests.test_a")
                second = runner.child_environment(root, "tests.test_b")

            first_tmpdir = Path(first["TMPDIR"])
            second_tmpdir = Path(second["TMPDIR"])
            self.assertNotEqual(first_tmpdir, second_tmpdir)
            for child_tmpdir in (first_tmpdir, second_tmpdir):
                with self.subTest(child_tmpdir=child_tmpdir):
                    self.assertTrue(child_tmpdir.is_dir())
                    self.assertEqual(child_tmpdir.parent, Path(directory))
                    self.assertLessEqual(len(str(child_tmpdir)) - len(directory), 12)

    def test_the_whole_tree_run_never_inherits_a_gate_scope_selector(self) -> None:
        """`#IV-06`: an exported `LIFECYCLE_GATE_SCOPE` must not narrow this run.

        Both directions are asserted in the same test: the selector must be
        absent from the child environment (an over-broad "copy `os.environ`
        wholesale" build fails here), and `COVERAGE_FILE` must still be present
        with its own shard path (an over-broad "return an empty environment"
        build fails here instead) — so neither wrong fix can pass silently.
        """

        with TemporaryDirectory() as directory:
            root = Path(directory)
            with mock.patch.dict(
                os.environ,
                {
                    runner.GATE_SCOPE_ENVIRONMENT: "staged-artifact",
                    "COVERAGE_FILE": str(root / ".coverage"),
                },
                clear=False,
            ):
                with mock.patch.object(
                    runner.tempfile, "gettempdir", return_value=directory
                ):
                    environment = runner.child_environment(root, "tests.test_a")
                self.assertNotIn(runner.GATE_SCOPE_ENVIRONMENT, environment)
                self.assertEqual(
                    environment["COVERAGE_FILE"],
                    str(runner.shard_file(root, "tests.test_a")),
                )

    def test_a_module_reports_the_tests_its_child_ran(self) -> None:
        result = runner.ModuleResult(
            module="tests.test_a",
            returncode=0,
            seconds=1.0,
            output="Ran 12 tests in 1.0s\n\nOK\n",
        )
        self.assertEqual(result.tests, 12)
        self.assertTrue(result.ok)

    def test_a_module_that_printed_no_count_contributes_nothing(self) -> None:
        result = runner.ModuleResult("tests.test_a", 1, 1.0, "boom\n")
        self.assertEqual(result.tests, 0)
        self.assertFalse(result.ok)

    def test_jobs_default_to_one_process_per_core(self) -> None:
        self.assertGreaterEqual(runner.default_jobs(), 1)


CPUINFO_TWO_CORES = """processor\t: 0
physical id\t: 0
core id\t\t: 0

processor\t: 1
physical id\t: 0
core id\t\t: 1

processor\t: 2
physical id\t: 0
core id\t\t: 0

processor\t: 3
physical id\t: 0
core id\t\t: 1
"""


class DefaultJobsTests(ConcurrentRunnerHarness):
    """`CR-02`: the default job count is one per physical core, never oversubscribed.

    The host reading is patched at both seams `default_jobs` reads — the logical
    count (`os.cpu_count`) and the physical one (`physical_cores`) — so each
    case names the host it stands for.
    """

    def jobs(self, *, logical: int | None, physical: int | None) -> int:
        with (
            mock.patch.object(runner.os, "cpu_count", return_value=logical),
            mock.patch.object(runner, "physical_cores", return_value=physical),
        ):
            return runner.default_jobs()

    def test_a_hyperthreaded_host_runs_one_job_per_physical_core(self) -> None:
        self.assertEqual(self.jobs(logical=12, physical=6), 6)

    def test_a_host_without_hyperthreading_keeps_every_core(self) -> None:
        self.assertEqual(self.jobs(logical=8, physical=8), 8)

    def test_a_physical_reading_above_the_logical_count_is_clamped_to_it(self) -> None:
        self.assertEqual(self.jobs(logical=4, physical=16), 4)

    def test_an_unreadable_physical_count_falls_back_below_the_logical_count(
        self,
    ) -> None:
        self.assertEqual(self.jobs(logical=12, physical=None), 6)
        self.assertEqual(self.jobs(logical=7, physical=None), 3)

    def test_a_host_that_reports_no_cores_still_gets_one_job(self) -> None:
        self.assertEqual(self.jobs(logical=None, physical=None), 1)
        self.assertEqual(self.jobs(logical=1, physical=None), 1)
        self.assertEqual(self.jobs(logical=None, physical=1), 1)

    def test_macos_reads_the_physical_count_from_sysctl(self) -> None:
        def reply(stdout: str, returncode: int = 0) -> mock.Mock:
            return mock.Mock(
                return_value=subprocess.CompletedProcess([], returncode, stdout, "")
            )

        with mock.patch.object(runner.sys, "platform", "darwin"):
            with mock.patch.object(runner.subprocess, "run", reply("6\n")) as run:
                self.assertEqual(runner.physical_cores(), 6)
            self.assertEqual(run.call_args.args[0], ["sysctl", "-n", "hw.physicalcpu"])
            with mock.patch.object(runner.subprocess, "run", reply("", 1)):
                self.assertIsNone(runner.physical_cores())
            with mock.patch.object(runner.subprocess, "run", reply("many\n")):
                self.assertIsNone(runner.physical_cores())
            with mock.patch.object(
                runner.subprocess, "run", side_effect=FileNotFoundError("sysctl")
            ):
                self.assertIsNone(runner.physical_cores())

    def test_linux_counts_distinct_physical_and_core_id_pairs(self) -> None:
        with mock.patch.object(runner.sys, "platform", "linux"):
            with mock.patch.object(
                runner.Path, "read_text", return_value=CPUINFO_TWO_CORES
            ):
                self.assertEqual(runner.physical_cores(), 2)
            with mock.patch.object(
                runner.Path, "read_text", return_value="processor\t: 0\n\n"
            ):
                self.assertIsNone(runner.physical_cores())
            with mock.patch.object(
                runner.Path, "read_text", side_effect=FileNotFoundError("cpuinfo")
            ):
                self.assertIsNone(runner.physical_cores())

    def test_an_unrecognised_platform_reports_no_physical_count(self) -> None:
        with mock.patch.object(runner.sys, "platform", "win32"):
            self.assertIsNone(runner.physical_cores())

    def test_the_default_reaches_the_pool_and_an_explicit_jobs_still_wins(
        self,
    ) -> None:
        root = self.make_root()
        with (
            mock.patch.object(runner, "default_jobs", return_value=7),
            mock.patch.object(runner, "run_modules", wraps=runner.run_modules) as pool,
        ):
            self.drive(root, FakeSubprocess(), jobs=None)
            self.drive(root, FakeSubprocess(), jobs="3")
        self.assertEqual([call.kwargs["jobs"] for call in pool.call_args_list], [7, 3])

    def test_the_per_module_bound_is_not_raised_to_make_the_default_fit(self) -> None:
        root = self.make_root()
        with (
            mock.patch.object(runner, "default_jobs", return_value=2),
            mock.patch.object(runner, "run_modules", wraps=runner.run_modules) as pool,
        ):
            self.drive(root, FakeSubprocess(), jobs=None)
        self.assertEqual(runner.MODULE_TIMEOUT_SECONDS, 1800.0)
        self.assertEqual(pool.call_args.kwargs["timeout"], 1800.0)


#: Shards split by TestCase from modules that outran the unchanged per-module bound.
SPLIT_SHARDS = (
    "tests.test_terminal_owner_2",
    "tests.test_round_close_2",
    "tests.test_delivery_flow_e2e_2",
    # `docs/audits/pragmatic-review-report-v73.md`: five more shards, and the three
    # modules that now re-export the classes they gave up (each must still collect
    # only its own tests).
    "tests.test_report_content_contract_2",
    "tests.test_report_content_contract_3",
    "tests.test_terminal_owner",
    "tests.test_terminal_owner_3",
    "tests.test_wave_driver",
    "tests.test_wave_driver_2",
    "tests.test_delivery_flow_e2e_3",
    "tests.test_delivery_flow_e2e_4",
    "tests.test_consumer_chain_e2e_2",
    "tests.test_consumer_chain_e2e_3",
    "tests.test_consumer_chain_e2e_4",
    "tests.test_consumer_chain_e2e_5",
    "tests.test_consumer_chain_e2e_7",
    "tests.test_consumer_chain_e2e_8",
    "tests.test_consumer_chain_e2e_9",
    "tests.test_delivery_flow_e2e_6",
    # `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-03`:
    # the five longest end-to-end modules, split by TestCase so no one module sets the
    # run's floor.
    "tests.test_admission_parity_e2e_4_2",
    "tests.test_admission_parity_e2e_5_2",
    "tests.test_admission_parity_e2e_5_3",
    "tests.test_source_reports_admission_e2e_2",
    "tests.test_agy_delivery_e2e_2",
    "tests.test_refusal_route_chain_e2e_2",
)


class SplitShardCollectionTests(unittest.TestCase):
    """`CR-02`: a shard split off a slow module runs only the tests it defines.

    A TestCase imported by name into a shard is collected there as well, so the
    split would run it twice and cost the wall clock it was made to save. Each
    shard must instead reach the retained module's classes through the module.
    """

    def test_each_shard_collects_only_tests_defined_in_itself(self) -> None:
        for name in SPLIT_SHARDS:
            with self.subTest(shard=name):
                collected = flatten_suite(
                    unittest.TestLoader().loadTestsFromModule(
                        importlib.import_module(name)
                    )
                )
                self.assertTrue(collected, f"{name} collects no test at all")
                self.assertEqual(
                    sorted({type(test).__module__ for test in collected}), [name]
                )


class ChildRusageTests(unittest.TestCase):
    """`CR-01`: `_run_child`'s `cpu_seconds` must be the CHILD's own CPU time.

    The one place in this module that spawns a real subprocess on purpose: the
    defect this card fixes is specifically about what a real child's rusage
    reports, so a fake standing in for the child would fake away exactly the
    thing being verified. `test_level(E2E_LEVEL)` names that honestly.
    """

    #: Small enough to keep this test well under a second while still burning
    #: comfortably more CPU than the old bracketing ever reported (~0.003s for
    #: the audit's own 60,000,000-iteration reading) — a two-order-of-magnitude
    #: margin is enough to tell the fix from the defect on any host.
    _BURN_SCRIPT = "import time\nwhile time.process_time() < 0.3: pass"

    @test_level(E2E_LEVEL)
    def test_a_cpu_bound_childs_own_cpu_time_is_reported(self) -> None:
        returncode, output, cpu_seconds, timed_out = runner._run_child(
            [sys.executable, "-c", self._BURN_SCRIPT],
            cwd=ROOT,
            env=dict(os.environ),
            timeout=30.0,
        )
        self.assertEqual(returncode, 0)
        self.assertEqual(output, "")
        self.assertFalse(timed_out)
        # The old orchestrator-side bracket reads ~0.003s regardless of the
        # child's real work (see the negative fixture below); this margin is
        # what separates the fix from the defect it replaces.
        self.assertGreater(cpu_seconds, 0.1)

    @test_level(E2E_LEVEL)
    def test_the_old_orchestrator_side_bracket_is_the_negative_fixture(self) -> None:
        """What `CR-01` measured: `time.process_time()` around the call undercounts.

        `run_module` no longer does this — this test pins the failure mode it
        replaced, so a regression back to bracketing the caller would be
        visible as this assertion's own margin collapsing, not just as the new
        code changing.
        """

        cpu_before = time.process_time()
        subprocess.run(
            [sys.executable, "-c", self._BURN_SCRIPT], check=False, capture_output=True
        )
        cpu_after = time.process_time()
        self.assertLess(cpu_after - cpu_before, 0.1)

    @test_level(E2E_LEVEL)
    def test_a_child_that_overruns_its_bound_is_killed_and_reaped(self) -> None:
        returncode, output, cpu_seconds, timed_out = runner._run_child(
            [sys.executable, "-c", "import time; time.sleep(30)"],
            cwd=ROOT,
            env=dict(os.environ),
            timeout=0.2,
        )
        self.assertTrue(timed_out)
        self.assertEqual(returncode, -1)
        self.assertEqual(output, "")
        # A killed sleeper burns negligible CPU; the field must still be a real
        # (non-negative) reading rather than absent or crashing the caller.
        self.assertGreaterEqual(cpu_seconds, 0.0)

    @test_level(E2E_LEVEL)
    def test_combined_stdout_and_stderr_are_captured_in_order(self) -> None:
        script = (
            "import sys; "
            "sys.stdout.write('out-line\\n'); "
            "sys.stdout.flush(); "
            "sys.stderr.write('err-line\\n')"
        )
        returncode, output, _, timed_out = runner._run_child(
            [sys.executable, "-c", script], cwd=ROOT, env=dict(os.environ), timeout=10.0
        )
        self.assertEqual(returncode, 0)
        self.assertFalse(timed_out)
        self.assertEqual(output, "out-line\nerr-line\n")


class RunTests(ConcurrentRunnerHarness):
    def test_tmpdir_setup_failure_releases_the_inflight_count(self) -> None:
        root = self.make_root()
        with (
            mock.patch.object(runner, "_INFLIGHT_COUNT", 0),
            mock.patch.object(
                runner, "child_environment", side_effect=OSError("TMPDIR unavailable")
            ),
        ):
            with self.assertRaisesRegex(OSError, "TMPDIR unavailable"):
                runner.run_module(root, "tests.test_a", timeout=1.0)
            self.assertEqual(runner._INFLIGHT_COUNT, 0)

    def test_per_module_tmpdirs_are_removed_after_failure_and_timeout(self) -> None:
        root = self.make_root()
        fake = FakeSubprocess(failures={"tests.test_a": 1}, timeouts={"tests.test_b"})
        environments: dict[str, dict[str, str]] = {}
        run_child = fake.run_child

        def record_tmpdir(
            command: list[str], *, cwd: Path, env: dict[str, str], timeout: float
        ) -> ChildResult:
            module = command[-1]
            environments[module] = dict(env)
            (Path(env["TMPDIR"]) / "leak").write_text("left behind", encoding="utf-8")
            return run_child(command, cwd=cwd, env=env, timeout=timeout)

        with (
            mock.patch.object(fake, "run_child", side_effect=record_tmpdir),
            TemporaryDirectory() as directory,
        ):
            temp_root = Path(directory)
            with (
                mock.patch.dict(os.environ, {"TMPDIR": directory}, clear=False),
                mock.patch.object(
                    runner.tempfile, "gettempdir", return_value=directory
                ),
            ):
                code, _, _ = self.drive(root, fake)

            self.assertEqual(code, 1)
            self.assertEqual(set(environments), {"tests.test_a", "tests.test_b"})
            child_tmpdirs = {
                Path(environment["TMPDIR"]) for environment in environments.values()
            }
            self.assertEqual(len(child_tmpdirs), 2)
            for child_tmpdir in child_tmpdirs:
                with self.subTest(child_tmpdir=child_tmpdir):
                    self.assertEqual(child_tmpdir.parent, temp_root)
                    self.assertFalse(child_tmpdir.exists())
            self.assertEqual(list(temp_root.iterdir()), [])

    def test_a_green_run_combines_and_returns_zero(self) -> None:
        root = self.make_root()
        fake = FakeSubprocess()
        code, out, _ = self.drive(root, fake)
        self.assertEqual(code, 0)
        self.assertIn("Ran 6 tests", out)
        subcommands = [command[-1] for command in fake.commands if "-m" in command]
        self.assertIn("erase", subcommands)
        self.assertIn("combine", subcommands)

    def test_a_failing_module_fails_the_run_and_names_it(self) -> None:
        root = self.make_root()
        fake = FakeSubprocess(failures={"tests.test_b": 1})
        code, out, err = self.drive(root, fake)
        self.assertEqual(code, 1)
        self.assertIn("tests.test_b", out)
        self.assertIn("=== tests.test_b ===", err)
        self.assertIn("1 failed", out)

    def test_the_failing_record_block_lists_sorted_records_per_module(self) -> None:
        """`OP-03`: a diffable block, ordered by module then by record, no timing.

        Each fixture module carries its own `FAIL:`/`ERROR:` lines out of order,
        so a plain "keep discovery order" build would fail this alongside a
        plain "keep unittest's own order" build — sorting has to happen on
        both axes for the assertion below to pass.
        """

        root = self.make_root()
        fake = FakeSubprocess(
            failures={"tests.test_a": 1, "tests.test_b": 1},
            outputs={
                "tests.test_a": (
                    "FE\n"
                    "======================================================================\n"
                    "FAIL: test_zeta (tests.test_a.TestA)\n"
                    "----------------------------------------------------------------------\n"
                    "AssertionError\n\n"
                    "======================================================================\n"
                    "ERROR: test_alpha (tests.test_a.TestA)\n"
                    "----------------------------------------------------------------------\n"
                    "ValueError\n\n"
                    "Ran 2 tests in 0.1s\n\nFAILED (failures=1, errors=1)\n"
                ),
                "tests.test_b": (
                    "F\n"
                    "======================================================================\n"
                    "FAIL: test_only (tests.test_b.TestB)\n"
                    "----------------------------------------------------------------------\n"
                    "AssertionError\n\n"
                    "Ran 1 tests in 0.1s\n\nFAILED (failures=1)\n"
                ),
            },
        )
        code, out, _ = self.drive(root, fake)
        self.assertEqual(code, 1)
        self.assertIn(
            "Failing records:\n"
            "tests.test_a:\n"
            "  ERROR: test_alpha (tests.test_a.TestA)\n"
            "  FAIL: test_zeta (tests.test_a.TestA)\n"
            "tests.test_b:\n"
            "  FAIL: test_only (tests.test_b.TestB)",
            out,
        )

    def test_a_green_run_prints_an_empty_failing_record_block_with_a_fixed_header(
        self,
    ) -> None:
        """The header is present even with nothing to diff — never absent."""

        root = self.make_root()
        fake = FakeSubprocess()
        code, out, _ = self.drive(root, fake)
        self.assertEqual(code, 0)
        self.assertTrue(out.rstrip("\n").endswith("\nFailing records:"))

    def test_a_lost_shard_refuses_instead_of_reporting_a_low_floor(self) -> None:
        """The whole reason shards are named: a green child with no data."""

        root = self.make_root()
        fake = FakeSubprocess(silent={"tests.test_b"})
        code, _, err = self.drive(root, fake)
        self.assertEqual(code, 1)
        self.assertIn("no coverage data from tests.test_b", err)
        self.assertNotIn(
            "combine", [command[-1] for command in fake.commands if "-m" in command]
        )

    def test_a_stale_shard_cannot_stand_in_for_a_lost_one(self) -> None:
        root = self.make_root()
        with mock.patch.dict(
            os.environ, {"COVERAGE_FILE": str(root / ".coverage")}, clear=False
        ):
            stale = runner.shard_file(root, "tests.test_b")
        stale.write_text("last week", encoding="utf-8")
        fake = FakeSubprocess(silent={"tests.test_b"})
        code, _, err = self.drive(root, fake)
        self.assertEqual(code, 1)
        self.assertIn("no coverage data from tests.test_b", err)

    def test_a_module_that_overruns_its_bound_is_killed_and_fails(self) -> None:
        root = self.make_root()
        fake = FakeSubprocess(timeouts={"tests.test_a"})
        code, out, err = self.drive(root, fake)
        self.assertEqual(code, 1)
        self.assertIn("TIMEOUT", err)
        self.assertIn("tests.test_a", out)

    def test_a_failed_combine_fails_the_run(self) -> None:
        root = self.make_root()
        fake = FakeSubprocess(combine_returncode=1)
        code, _, err = self.drive(root, fake)
        self.assertEqual(code, 1)
        self.assertIn("coverage combine failed", err)

    def test_jobs_below_one_is_refused(self) -> None:
        root = self.make_root()
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = runner.main(["--root", str(root), "--jobs", "0"])
        self.assertEqual(code, 2)
        self.assertIn("--jobs 0", err.getvalue())

    def test_a_non_positive_timeout_is_refused(self) -> None:
        root = self.make_root()
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = runner.main(["--root", str(root), "--timeout", "0"])
        self.assertEqual(code, 2)
        self.assertIn("--timeout 0", err.getvalue())

    def test_run_module_carries_the_childs_own_cpu_seconds_through(self) -> None:
        """`run_module` must plumb `_run_child`'s reading straight into the field,
        never re-derive it — the whole defect (`CR-01`) was a second, wrong
        measurement layered on top of the child's own."""

        with TemporaryDirectory() as directory:
            root = Path(directory)
            fake = FakeSubprocess(cpu_seconds={"tests.test_a": 12.5})
            with (
                mock.patch.dict(
                    os.environ, {"COVERAGE_FILE": str(root / ".coverage")}, clear=False
                ),
                mock.patch.object(runner, "_run_child", fake.run_child),
            ):
                result = runner.run_module(root, "tests.test_a", timeout=5.0)
        self.assertEqual(result.cpu_seconds, 12.5)


class LayoutDifferentialTests(ConcurrentRunnerHarness):
    REF = "docs/audits/pragmatic-review-report-v158.md#CR-01"
    TEST_ID = "tests.test_a.Sample.test_x"
    FAILURE = (
        "F\nFAIL: test_x (tests.test_a.Sample.test_x) (case=1)\n"
        "Ran 1 test in 0.1s\n\nFAILED (failures=1)\n"
    )
    ERROR = (
        "E\nERROR: test_x (tests.test_a.Sample.test_x)\n"
        "Ran 1 test in 0.1s\n\nFAILED (errors=1)\n"
    )

    def test_a_repeated_difference_fails_with_a_differential_record(self) -> None:
        root = self.make_root(("test_a",), lane=("test_a",))
        fake = FakeSubprocess(
            layout_responses={
                ("tests.test_a", "new"): [
                    (1, self.FAILURE),
                    (1, self.FAILURE),
                ]
            }
        )

        code, out, _ = self.drive(root, fake, "--layout-differential")

        self.assertEqual(code, 1)
        self.assertIn(f"DIFFERENTIAL {self.TEST_ID} legacy=ok new=FAIL", out)
        self.assertIn("LANE modules=1 differential=1 held=0 stale=0 flaky=0", out)
        self.assertEqual(len(fake.child_calls), 4)
        self.assertTrue(
            all(call[1:3] == ["-m", "unittest"] for call in fake.child_calls)
        )
        self.assertEqual(
            [call[-1] for call in fake.child_calls[-2:]],
            [self.TEST_ID, self.TEST_ID],
        )
        # Only the core count is read; no coverage command runs.
        self.assertEqual([c for c in fake.commands if c[0] != "sysctl"], [])
        selected = [
            env
            for env in fake.child_environments
            if "PLUMBRULE_TEST_ARTIFACT_LAYOUT" in env
        ]
        self.assertEqual(len(selected), 2)
        self.assertTrue(
            all(env["PLUMBRULE_TEST_ARTIFACT_LAYOUT"] == "new" for env in selected)
        )
        self.assertTrue(
            all("COVERAGE_FILE" not in env for env in fake.child_environments)
        )

    def test_a_nonrepeating_difference_is_a_flake_and_does_not_fail(self) -> None:
        root = self.make_root(("test_a",), lane=("test_a",))
        fake = FakeSubprocess(
            layout_responses={("tests.test_a", "new"): [(1, self.FAILURE)]}
        )

        code, out, _ = self.drive(root, fake, "--layout-differential")

        self.assertEqual(code, 0)
        self.assertIn(f"FLAKE {self.TEST_ID} legacy=ok new=ok", out)
        self.assertIn("LANE modules=1 differential=0 held=0 stale=0 flaky=1", out)

    def test_a_held_difference_survives_a_changed_failure_shape(self) -> None:
        root = self.make_root(
            ("test_a",), lane=("test_a",), known={self.TEST_ID: self.REF}
        )
        fake = FakeSubprocess(
            layout_responses={
                ("tests.test_a", "new"): [
                    (1, self.FAILURE),
                    (1, self.ERROR),
                ]
            }
        )

        code, out, _ = self.drive(root, fake, "--layout-differential")

        self.assertEqual(code, 0)
        self.assertIn(f"HELD {self.TEST_ID} {self.REF}", out)
        self.assertIn("LANE modules=1 differential=0 held=1 stale=0 flaky=0", out)

    def test_a_held_test_that_no_longer_differs_is_stale_and_fails(self) -> None:
        root = self.make_root(
            ("test_a",), lane=("test_a",), known={self.TEST_ID: self.REF}
        )
        fake = FakeSubprocess()

        code, out, _ = self.drive(root, fake, "--layout-differential")

        self.assertEqual(code, 1)
        self.assertIn(f"STALE {self.TEST_ID} {self.REF}", out)
        self.assertIn("LANE modules=1 differential=0 held=0 stale=1 flaky=0", out)
        self.assertEqual(len(fake.child_calls), 2)

    def test_a_layout_new_import_error_is_one_differential(self) -> None:
        root = self.make_root(("test_a",), lane=("test_a",))
        import_error = (
            "E\nERROR: tests.test_a "
            "(unittest.loader._FailedTest.tests.test_a)\n"
            "Ran 1 test in 0.1s\n\nFAILED (errors=1)\n"
        )
        fake = FakeSubprocess(
            layout_responses={
                ("tests.test_a", "new"): [
                    (1, import_error),
                    (1, import_error),
                ]
            }
        )

        code, out, _ = self.drive(root, fake, "--layout-differential")

        self.assertEqual(code, 1)
        self.assertIn("DIFFERENTIAL tests.test_a legacy=ok new=ERROR", out)
        self.assertEqual(
            [call[-1] for call in fake.child_calls[-2:]],
            ["tests.test_a", "tests.test_a"],
        )

    def test_full_runs_the_new_child_without_changing_legacy_counts_or_shards(
        self,
    ) -> None:
        root = self.make_root(lane=("test_a",))
        fake = FakeSubprocess()

        code, out, _ = self.drive(root, fake)

        self.assertEqual(code, 0)
        self.assertRegex(out, r"Ran 6 tests in .* across 2 modules \(0 failed\)")
        self.assertIn("LANE modules=1 differential=0 held=0 stale=0 flaky=0", out)
        self.assertEqual(
            {path.name for path in root.glob(".coverage.*")},
            {".coverage.tests_test_a", ".coverage.tests_test_b"},
        )
        self.assertEqual(
            [command[-1] for command in fake.commands if "-m" in command],
            ["erase", "combine"],
        )
        selected = [
            env
            for env in fake.child_environments
            if "PLUMBRULE_TEST_ARTIFACT_LAYOUT" in env
        ]
        self.assertEqual(len(selected), 1)
        self.assertNotIn("COVERAGE_FILE", selected[0])

    def test_module_and_wave_runs_start_no_layout_new_child(self) -> None:
        root = self.make_root(lane=("test_a",))
        module_fake = FakeSubprocess()
        module_code, module_out, _ = self.drive(
            root, module_fake, "--module", "tests.test_a"
        )
        self.assertEqual(module_code, 0)
        self.assertNotIn("LANE ", module_out)
        self.assertFalse(
            any(
                "PLUMBRULE_TEST_ARTIFACT_LAYOUT" in env
                for env in module_fake.child_environments
            )
        )

        wave_fake = FakeSubprocess()
        with mock.patch.object(
            runner, "modules_for_depth", return_value=["tests.test_a"]
        ):
            wave_code, wave_out, _ = self.drive(root, wave_fake, "--depth", "wave")
        self.assertEqual(wave_code, 0)
        self.assertNotIn("LANE ", wave_out)
        self.assertFalse(
            any(
                "PLUMBRULE_TEST_ARTIFACT_LAYOUT" in env
                for env in wave_fake.child_environments
            )
        )

    def test_a_root_without_the_seam_reports_an_empty_lane(self) -> None:
        root = self.make_root(("test_a",))
        fake = FakeSubprocess()

        code, out, _ = self.drive(root, fake, "--layout-differential")

        self.assertEqual(code, 0)
        self.assertEqual(out, "LANE modules=0 differential=0 held=0 stale=0 flaky=0\n")
        self.assertEqual(fake.child_calls, [])


class LevelCensusReportingTests(ConcurrentRunnerHarness):
    """`CR-02`'s runner-side half: the per-module level census `report()` prints."""

    def test_scope_census_import_restores_the_callers_path(self) -> None:
        name = "tests.test_census_path_fixture"
        sentinel = runner
        prior = sys.modules.pop(name, None)
        try:
            with (
                mock.patch.object(runner, "_GATE_SCOPE_MODULE_NAME", name),
                mock.patch.dict(os.environ, {"PATH": "ambient-path"}),
            ):

                def import_scope(_name: str) -> object:
                    os.environ["PATH"] = "temporary-git-shim:ambient-path"
                    sys.modules[name] = sentinel
                    return sentinel

                with mock.patch.object(
                    runner.importlib, "import_module", side_effect=import_scope
                ):
                    self.assertIs(sentinel, runner._gate_scope_module())
                self.assertEqual("ambient-path", os.environ["PATH"])
        finally:
            sys.modules.pop(name, None)
            if prior is not None:
                sys.modules[name] = prior

    def test_the_formatted_census_names_every_level_even_at_zero(self) -> None:
        self.assertEqual(
            runner._format_level_census({"unit": 2, "integration": 0, "e2e": 1}),
            "e2e=1 integration=0 unit=2",
        )

    def test_an_unavailable_census_reads_as_unavailable_not_a_crash(self) -> None:
        self.assertEqual(runner._format_level_census(None), "unavailable")

    def test_a_module_that_cannot_be_imported_here_censuses_as_unavailable(
        self,
    ) -> None:
        # The orchestrator process never has the temp fixture modules `drive()`
        # writes on its own `sys.path`, exactly like a module whose collection
        # import fails for real: the census must degrade, never raise.
        self.assertIsNone(runner._module_level_census("tests.definitely_not_a_module"))

    def test_a_real_modules_own_declared_levels_are_censused(self) -> None:
        # `tests.gate_scope` is the shared helper itself and ships no `TestCase`,
        # so its census is every level at zero rather than a crash — this is the
        # one existing, always-importable module this test can read for real
        # without adding a new fixture file (`New files: none`).
        census = runner._module_level_census("tests.gate_scope")
        self.assertEqual(census, {"unit": 0, "integration": 0, "e2e": 0})

    def test_the_reports_per_module_line_carries_a_level_census(self) -> None:
        root = self.make_root()
        fake = FakeSubprocess()
        code, out, _ = self.drive(root, fake)
        self.assertEqual(code, 0)
        # The fixture modules `drive()` writes cannot be imported by the
        # orchestrator (see above), so this pins the degrade path end to end:
        # every per-module line still carries the field, reading `unavailable`.
        self.assertIn("tests.test_a", out)
        self.assertRegex(out, r"tests\.test_a\s+\d+ tests\s+\w+.*levels: unavailable")


class TimingLogTests(ConcurrentRunnerHarness):
    """The persisted per-module record: a duration beside a contention indicator."""

    def test_a_run_writes_one_record_per_module_with_a_contention_indicator(
        self,
    ) -> None:
        root = self.make_root()
        log_path = root / "timings.jsonl"
        fake = FakeSubprocess()
        code, _, _ = self.drive(root, fake, "--timing-log", str(log_path))
        self.assertEqual(code, 0)
        lines = log_path.read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(len(lines), 2)
        for line in lines:
            record = __import__("json").loads(line)
            self.assertIn("seconds", record)
            contention_fields = (
                "load_before",
                "load_after",
                "cpu_seconds",
                "cpu_count",
                "inflight_at_start",
            )
            self.assertTrue(
                any(record.get(field) is not None for field in contention_fields)
            )
        self.assertNotIn(
            "--durations", Path(runner.__file__).read_text(encoding="utf-8")
        )

    def test_a_directory_at_the_log_path_warns_but_does_not_change_exit_status(
        self,
    ) -> None:
        root = self.make_root()
        log_path = root / "timings-dir"
        log_path.mkdir()
        fake = FakeSubprocess()
        code_off, _, _ = self.drive(root, fake)
        fake = FakeSubprocess()
        code_on, _, err = self.drive(root, fake, "--timing-log", str(log_path))
        self.assertEqual(code_on, code_off)
        self.assertIn(str(log_path), err)

    def test_the_runner_never_names_the_flag_durations(self) -> None:
        source = Path(runner.__file__).read_text(encoding="utf-8")
        self.assertNotIn("--durations", source)

    def test_a_second_run_appends_and_keeps_the_first_runs_records(self) -> None:
        root = self.make_root()
        log_path = root / "timings.jsonl"
        self.drive(root, FakeSubprocess(), "--timing-log", str(log_path))
        first_count = len(log_path.read_text(encoding="utf-8").strip().splitlines())
        self.drive(root, FakeSubprocess(), "--timing-log", str(log_path))
        lines = log_path.read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(len(lines), first_count * 2)

    # What IMPL-5 forbade is a code path that reads the log back and decides something
    # from it. The first version of this guard swept for the log's NAME, which cannot tell
    # that apart from a contract test asserting that a document names the log -- and IMPL-6
    # and IMPL-7, whose whole subject is documenting the record's consumers, tripped it while
    # opening nothing. A mention is not a read, so the guard now looks for a read: the log
    # named on a line that also performs one, or on the line immediately above it.
    _READ_CALL = re.compile(
        r"\b(?:open|read_text|read_bytes|readlines|readline|load|loads)\s*\("
    )
    _LOG_NEEDLES = ("gate-timings", "timing_log", "timing-log")

    @classmethod
    def _reads_the_log_back(cls, text: str) -> bool:
        lines = text.splitlines()
        for index, line in enumerate(lines):
            if not any(needle in line for needle in cls._LOG_NEEDLES):
                continue
            window = line + "\n" + (lines[index + 1] if index + 1 < len(lines) else "")
            if cls._READ_CALL.search(window):
                return True
        return False

    def test_nothing_in_the_repository_reads_the_timing_log_back(self) -> None:
        tracked = subprocess.run(
            ["git", "ls-files", "*.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.splitlines()
        offenders = []
        for relative in tracked:
            path = ROOT / relative
            if path == Path(runner.__file__) or path == Path(__file__):
                continue
            if self._reads_the_log_back(
                path.read_text(encoding="utf-8", errors="ignore")
            ):
                offenders.append(relative)
        self.assertEqual(offenders, [])

    def test_the_read_back_guard_still_catches_a_real_reader(self) -> None:
        # The negative control the narrowing owes: naming the log stays legal, opening it
        # does not. Without this pair the guard above could be satisfied by a rule that
        # never fires.
        names_only = (
            'GATE_TIMING_LOG = "$HOME/.local/state/plumbrule/gate-timings.jsonl"\n'
            "self.assertIn(GATE_TIMING_LOG, document)\n"
        )
        self.assertFalse(self._reads_the_log_back(names_only))
        for reader in (
            'records = Path(timing_log).read_text(encoding="utf-8")\n',
            "with open(timing_log) as handle:\n    pass\n",
            'rows = [json.loads(line) for line in\n    open("gate-timings.jsonl")]\n',
        ):
            self.assertTrue(self._reads_the_log_back(reader), reader)


class RunnerSelectionTests(unittest.TestCase):
    def test_main_refuses_a_module_that_was_not_discovered(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            (root / "tests" / "test_a.py").write_text("# test\n", encoding="utf-8")
            err = io.StringIO()
            with (
                mock.patch.object(
                    runner, "modules_for_depth", return_value=["tests.test_a"]
                ),
                mock.patch.object(runner, "run_modules") as run_modules,
                redirect_stderr(err),
                redirect_stdout(io.StringIO()),
            ):
                code = runner.main(
                    ["--root", str(root), "--module", "tests.not_discovered"]
                )
        self.assertEqual(2, code)
        self.assertIn("tests.not_discovered", err.getvalue())
        self.assertIn("not a discovered test module", err.getvalue())
        run_modules.assert_not_called()

    def test_main_runs_only_named_modules_in_a_real_subprocess(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            tests = root / "tests"
            tests.mkdir()
            (tests / "__init__.py").write_text("", encoding="utf-8")
            (tests / "test_selected.py").write_text(
                "import unittest\n"
                "class Selected(unittest.TestCase):\n"
                "    def test_selected(self): self.assertTrue(True)\n",
                encoding="utf-8",
            )
            (tests / "test_unselected.py").write_text(
                "import unittest\n"
                "class Unselected(unittest.TestCase):\n"
                "    def test_unselected(self): self.fail('must not run')\n",
                encoding="utf-8",
            )
            repository_root = Path(__file__).resolve().parents[1]
            environment = dict(os.environ)
            entries = environment.get("PYTHONPATH", "").split(os.pathsep)
            retained = []
            for entry in entries:
                if not entry:
                    continue
                try:
                    same_repository = Path(entry).resolve() == repository_root
                except OSError:
                    same_repository = False
                if not same_repository:
                    retained.append(entry)
            if retained:
                environment["PYTHONPATH"] = os.pathsep.join(retained)
            else:
                environment.pop("PYTHONPATH", None)
            environment["COVERAGE_FILE"] = str(root / ".coverage")
            completed = subprocess.run(
                [
                    sys.executable,
                    str(Path(runner.__file__).resolve()),
                    "--root",
                    str(root),
                    "--module",
                    "tests.test_selected",
                    "--jobs",
                    "1",
                    "--timing-log",
                    "",
                ],
                cwd=root,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertIn("tests.test_selected", completed.stdout)
        self.assertIn("Ran 1 tests", completed.stdout)
        self.assertNotIn("tests.test_unselected", completed.stdout + completed.stderr)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
