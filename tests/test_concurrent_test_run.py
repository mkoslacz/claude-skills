"""What the concurrent gate runner must do to be a safe replacement for `discover`.

The serial command it replaces had one property worth more than its speed: one
process, one dataset, so the published coverage floors could not be reported
from a partial measurement. Running one process per module gives that property
up unless it is rebuilt, so the assertions below are weighted towards the ways a
concurrent run reports a *green* result from an incomplete dataset — a lost
shard, a stale shard standing in for a lost one, a combine that failed — rather
than towards the ways it visibly falls over.

Every subprocess is faked in-process. A CLI exercised only through a real
subprocess scores as dead code while being fully tested (`CLAUDE.md`), and
`tools/*` carries a coverage floor, so the runner is driven through `main()`
here with `subprocess.run` patched, exactly the shape `run_guard_in_process`
has for the guard.
"""

from __future__ import annotations

import fnmatch
import io
import os
import re
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from tools import concurrent_test_run as runner


ROOT = Path(__file__).resolve().parents[1]


class FakeSubprocess:
    """A `subprocess.run` stand-in that records calls and writes coverage shards.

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
    ) -> None:
        self.failures = failures or {}
        self.silent = silent or set()
        self.timeouts = timeouts or set()
        self.combine_returncode = combine_returncode
        self.output = output
        self.outputs = outputs or {}
        self.commands: list[list[str]] = []

    def __call__(
        self,
        command: list[str],
        **kwargs: object,
    ) -> subprocess.CompletedProcess[str]:
        self.commands.append(list(command))
        if "unittest" not in command:
            returncode = self.combine_returncode if "combine" in command else 0
            return subprocess.CompletedProcess(command, returncode, "", "")
        module = command[-1]
        if module in self.timeouts:
            raise subprocess.TimeoutExpired(command, 1.0, output="partial output\n")
        environment = kwargs.get("env")
        assert isinstance(environment, dict)
        if module not in self.silent:
            Path(environment["COVERAGE_FILE"]).write_text("shard", encoding="utf-8")
        return subprocess.CompletedProcess(
            command,
            self.failures.get(module, 0),
            self.outputs.get(module, self.output),
            "",
        )


class ConcurrentRunnerHarness(unittest.TestCase):
    """A temporary repository root plus an in-process drive of `main()`."""

    def make_root(self, modules: tuple[str, ...] = ("test_a", "test_b")) -> Path:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        (root / "tests").mkdir()
        for name in modules:
            (root / "tests" / f"{name}.py").write_text("# module\n", encoding="utf-8")
        return root

    def drive(
        self, root: Path, fake: FakeSubprocess, *extra: str
    ) -> tuple[int, str, str]:
        """Run `main()` with subprocesses faked, returning (code, stdout, stderr)."""

        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.dict(
                os.environ, {"COVERAGE_FILE": str(root / ".coverage")}, clear=False
            ),
            mock.patch.object(runner.subprocess, "run", fake),
            redirect_stdout(out),
            redirect_stderr(err),
        ):
            code = runner.main(
                ["--root", str(root), "--jobs", "2", "--timing-log", "", *extra]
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
                environment = runner.child_environment(root, "tests.test_a")
                self.assertEqual(
                    environment["COVERAGE_FILE"],
                    str(runner.shard_file(root, "tests.test_a")),
                )
            self.assertIn("PATH", environment)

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


class RunTests(ConcurrentRunnerHarness):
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


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
