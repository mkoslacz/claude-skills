"""Two whole gate blocks never run at once on one host (`tools/host_gate_lock.py`).

`references/runtime-execution.md` → `## Cross-invocation concurrency` rules it; the
cases below drive the real launch paths that execute it — the published runner,
`round_evidence.py gate-run`, the dispatcher's declared consumer gate, the
protected `gate` measurement and the shell wrapper — with gates that only record
whether another gate was running when they started. Every case points the lock at
its own temporary file, so a real gate elsewhere on this host neither blocks this
module nor is blocked by it.
"""

from __future__ import annotations

import io
import json
import os
import shlex
import signal
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any
from unittest import mock

from tools import host_gate_lock as subject

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "host_gate_lock.py"

#: A gate that records, on start, which other gates were running, holds for a
#: while, and leaves. Overlap is read from its own record, never from a clock. A
#: negative duration holds until the case releases it, so a busy host cannot make
#: it end before the process that must wait for it has reached the lock.
GATE = textwrap.dedent(
    """
    import pathlib, sys, time
    active, name, seconds = pathlib.Path(sys.argv[1]), sys.argv[2], float(sys.argv[3])
    active.mkdir(exist_ok=True)
    others = sorted(path.name for path in active.iterdir())
    (active / name).touch()
    with (active.parent / "gates.log").open("a") as log:
        log.write(f"{name} started beside {others}\\n")
    if seconds < 0:
        deadline = time.monotonic() + 300
        while active.exists() and not (active.parent / "release").exists() and time.monotonic() < deadline:
            time.sleep(0.05)
    else:
        time.sleep(seconds)
    (active / name).unlink(missing_ok=True)
    """
)


class Watched:
    """A child's stdout and stderr, drained as they come, so a case can wait for a line."""

    def __init__(self, process: subprocess.Popen[str]) -> None:
        self.process = process
        self.lines: dict[str, list[str]] = {"stdout": [], "stderr": []}
        self.seen = threading.Condition()
        self.readers = [
            threading.Thread(target=self._drain, args=(name, stream))
            for name, stream in (("stdout", process.stdout), ("stderr", process.stderr))
        ]
        for reader in self.readers:
            reader.start()

    def _drain(self, name: str, stream: Any) -> None:
        for line in stream:
            with self.seen:
                self.lines[name].append(line)
                self.seen.notify_all()

    def await_line(self, needle: str, timeout: float = 180) -> None:
        with self.seen:
            if not self.seen.wait_for(
                lambda: (
                    any(needle in line for line in self.lines["stderr"])
                    or self.process.poll() is not None
                ),
                timeout,
            ):
                raise AssertionError(f"no {needle!r} line within {timeout:g}s")

    def finish(self, timeout: float = 180) -> tuple[int, str, str]:
        returncode = self.process.wait(timeout=timeout)
        for reader in self.readers:
            reader.join(timeout)
        return returncode, "".join(self.lines["stdout"]), "".join(self.lines["stderr"])


class HostGateCase(unittest.TestCase):
    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory(prefix="host-gate-")
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name).resolve()
        self.lock = self.scratch / "host-gate.lock"
        self.gate = self.scratch / "gate.py"
        self.gate.write_text(GATE, encoding="utf-8")
        self.active = self.scratch / "active"
        environment = mock.patch.dict(
            os.environ, {subject.LOCK_ENVIRONMENT: str(self.lock)}
        )
        environment.start()
        self.addCleanup(environment.stop)
        for name in (
            subject.HOLDER_ENVIRONMENT,
            subject.WAIT_ENVIRONMENT,
            subject.CLASS_ENVIRONMENT,
        ):
            os.environ.pop(name, None)
        self.processes: list[subprocess.Popen[str]] = []

    def tearDown(self) -> None:
        for process in self.processes:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=30)
            for stream in (process.stdout, process.stderr):
                if stream is not None:
                    stream.close()

    def gate_argv(self, name: str, seconds: float = 0.0) -> list[str]:
        return [sys.executable, str(self.gate), str(self.active), name, str(seconds)]

    def spawn(self, argv: list[str], **kwargs: Any) -> subprocess.Popen[str]:
        process = subprocess.Popen(
            argv,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            **kwargs,
        )
        self.processes.append(process)
        return process

    def holder(self, seconds: float, name: str = "holder") -> subprocess.Popen[str]:
        """A wrapper holding the lock around a gate that runs for ``seconds``."""
        process = self.spawn(
            [sys.executable, str(TOOL), "run", "--purpose", name, "--"]
            + self.gate_argv(name, seconds)
        )
        deadline = time.monotonic() + 30
        while not (self.active / name).exists():
            if process.poll() is not None:
                self.fail(f"the holder exited early: {process.communicate()}")
            self.assertLess(time.monotonic(), deadline, "the holder never started")
            time.sleep(0.02)
        return process

    def log(self) -> list[str]:
        path = self.scratch / "gates.log"
        return path.read_text().splitlines() if path.exists() else []

    def gate_pids(self, name: str) -> list[int]:
        """This case's own gate processes named ``name``, still running."""
        listed = subprocess.run(
            ["pgrep", "-f", f"{self.gate} {self.active} {name} "],
            capture_output=True,
            text=True,
            check=False,
        )
        return [int(pid) for pid in listed.stdout.split()]

    def fake_checkout(self, name: str, body: str) -> Path:
        """A repository whose whole suite is one module running ``body``."""
        checkout = self.scratch / name
        (checkout / "tests").mkdir(parents=True)
        (checkout / "tests" / "__init__.py").write_text("")
        (checkout / "tests" / "test_block.py").write_text(
            "import subprocess, sys, unittest\n\n"
            "class Block(unittest.TestCase):\n"
            f"    def test_block(self):\n        {body}\n"
        )
        return checkout

    def runner_argv(self, checkout: Path) -> list[str]:
        return [
            sys.executable,
            str(ROOT / "tools" / "concurrent_test_run.py"),
            "--root",
            str(checkout),
            "--jobs",
            "2",
            "--timing-log",
            "",
        ]

    def status(self) -> str:
        return subject.status()

    def main(self, *arguments: str, **environment: str) -> tuple[int, str]:
        """The wrapper's command line in this process; returns its status and stderr."""
        stderr = io.StringIO()
        with (
            mock.patch.dict(os.environ, environment),
            redirect_stderr(stderr),
            redirect_stdout(io.StringIO()),
        ):
            status = subject.main(list(arguments))
        return status, stderr.getvalue()


class SerializationTests(HostGateCase):
    """Every launch point waits for a holder in another checkout, then runs alone."""

    def test_fifo_survives_cancelled_and_dead_waiters_and_an_independent_light_gate(
        self,
    ) -> None:
        holder = self.holder(-1)

        def enqueue(name: str) -> Watched:
            waiter = Watched(
                self.spawn(
                    [sys.executable, str(TOOL), "run", "--", *self.gate_argv(name)]
                )
            )
            waiter.await_line("waits up to")
            self.assertIsNone(waiter.process.poll())
            return waiter

        interrupted, killed, earlier = (
            enqueue("interrupt"),
            enqueue("kill"),
            enqueue("earlier"),
        )
        interrupted.process.send_signal(signal.SIGINT)
        killed.process.kill()
        self.assertEqual(interrupted.finish()[0], 128 + signal.SIGINT)
        self.assertEqual(killed.finish()[0], -signal.SIGKILL)
        self.assertEqual(
            self.main("run", "--wait-seconds", "0", "--", "true")[0], subject.BUSY_EXIT
        )
        with subject.hold("light", lock_class="light", wait_seconds=0) as light:
            self.assertEqual(light, "held")
            with subject.hold(
                "nested light", lock_class="light", wait_seconds=0
            ) as nested:
                self.assertEqual(nested, "nested")
            with (
                self.assertRaises(subject.HostGateBusy),
                subject.hold("heavy", wait_seconds=0),
            ):
                self.fail("a light token cannot grant a heavy hold")
        earlier.process.send_signal(signal.SIGSTOP)
        os.waitpid(earlier.process.pid, os.WUNTRACED)
        (self.scratch / "release").touch()
        self.assertEqual(holder.wait(timeout=30), 0)
        late = enqueue("late")
        earlier.process.send_signal(signal.SIGCONT)
        self.assertEqual(earlier.finish()[0], 0)
        self.assertEqual(late.finish()[0], 0)
        self.assertEqual(
            self.log(),
            [f"{name} started beside []" for name in ("holder", "earlier", "late")],
        )
        self.assertEqual(list(self.scratch.glob("*.wait-*")), [])

    def test_foreign_queue_lookalikes_are_neither_opened_as_pipes_nor_deleted(
        self,
    ) -> None:
        prefix = f"{self.lock.name}.wait-00000000000000000000-tmp"
        foreign = self.scratch / (prefix + "-not-a-ticket")
        foreign.write_bytes(b"keep")
        pipe = self.scratch / (prefix + "12345678")
        os.mkfifo(pipe)
        link = self.scratch / (prefix + "abcdefgh")
        link.symlink_to(foreign)
        empty = self.scratch / (prefix + "ijklmnop")
        empty.touch()
        process = self.spawn(
            [sys.executable, str(TOOL), "run", "--wait-seconds", "0", "--", "true"]
        )
        self.assertEqual(process.wait(timeout=10), 0)
        self.assertEqual(foreign.read_bytes(), b"keep")
        self.assertTrue(pipe.is_fifo())
        self.assertTrue(link.is_symlink())
        self.assertTrue(empty.is_file())

    def test_command_class_depends_on_the_invoked_program_and_its_options(self) -> None:
        for expected, commands in (
            (
                "heavy",
                [
                    "tools/concurrent_test_run.py",
                    "python3 tools/concurrent_test_run.py",
                    "mypy .",
                    "/bin/python3.13 -m mypy",
                    "python -m pytest -n auto",
                    "pytest -n4",
                    "pytest -qn4",
                    "python3 -m pytest -vvn auto",
                    "node run-full.js --test",
                    "node ./tools/concurrent_test_run.js -- --test",
                    "sh -c 'node -- run-full.js --test'",
                    "pytest --numprocesses=3",
                    "xcodebuild test",
                    "swift test",
                    "/bin/sh quality-gates.sh",
                    "/bin/sh -c 'python3 -m mypy .'",
                    "sh -c 'true && swift test'",
                    "unknown-gate",
                    "",
                ],
            ),
            (
                "light",
                [
                    "node --test tests/",
                    "pytest tests/test_mypy.py",
                    "python3 -m pytest",
                    "python /bin/pytest",
                    "python -m unittest discover",
                    "unittest",
                    "sh -c 'test -f mypy'",
                    "echo xcodebuild",
                    "pytest -- -n4",
                    "pytest -q -- -qn4",
                    "node --test concurrent_test_run.py",
                    "shellcheck x.sh",
                ],
            ),
        ):
            for command in commands:
                for form in (command, shlex.split(command)):
                    with self.subTest(form=form):
                        self.assertEqual(subject.classify_gate_command(form), expected)
        with mock.patch.dict(os.environ, {subject.CLASS_ENVIRONMENT: "heavy"}):
            self.assertEqual(subject.classify_gate_command("node --test"), "heavy")
        self.assertEqual(subject.classify_gate_command("echo 'unclosed"), "heavy")
        with (
            self.assertRaises(subject.HostGateUnavailable),
            subject.hold("unknown", lock_class="other"),
        ):
            self.fail("unknown class accepted")

    def test_interpreter_options_preserve_runner_identity_under_contention(
        self,
    ) -> None:
        from tools import round_evidence

        with (
            subject.hold("unrelated full gate"),
            mock.patch.dict(os.environ, {subject.WAIT_ENVIRONMENT: "0"}),
            redirect_stderr(io.StringIO()),
        ):
            del os.environ[subject.HOLDER_ENVIRONMENT]
            for command in (
                "python3 -B -m unittest",
                "python3 -B -m pytest",
                "python3.14 -IBu -W ignore -X dev -m unittest discover",
                "python3 -u -Xutf8 -Werror -m pytest -q",
                "python3 --check-hash-based-pycs never -Bm unittest",
                "python3 -OO -B /bin/pytest",
                "node --no-warnings --test",
                "node --enable-source-maps --trace-warnings --test tests/",
                "node --max-old-space-size=2048 --no-warnings --test",
                "sh -c 'python3 -Bu -m unittest'",
            ):
                argv = shlex.split(command)
                with self.subTest(command=command):
                    self.assertEqual(subject.classify_gate_command(command), "light")
                    self.assertEqual(subject.classify_gate_command(argv), "light")
                    with round_evidence._host_gate("serial", argv):
                        self.assertIn(subject.HOLDER_ENVIRONMENT + "_LIGHT", os.environ)
            for command in (
                "python -m echo",
                "python -m test",
                "python -m node --test",
                "python -B -m shellcheck",
                "python -I -m pytest -qn4",
                "python -u -m mypy",
                "python -B full.py -m unittest",
                "python -W -m unittest",
                "python -X -m pytest",
                "python -c pass -m unittest",
                "python --unknown -m pytest",
                "node --no-warnings full.js --test",
                "node --no-warnings -- --test",
                "node --require --test",
                "node --eval --test",
                "node --unknown --test",
                "sh -c 'python3 -m echo'",
            ):
                argv = shlex.split(command)
                with self.subTest(command=command):
                    self.assertEqual(subject.classify_gate_command(command), "heavy")
                    self.assertEqual(subject.classify_gate_command(argv), "heavy")
                    with (
                        self.assertRaises(round_evidence.HostGateRefusal) as refusal,
                        round_evidence._host_gate("opaque", argv),
                    ):
                        self.fail(command)
                    self.assertEqual(refusal.exception.label, "HOST_GATE_BUSY")

    def test_node_test_option_order_under_contention(self) -> None:
        for option in (
            "--test-reporter=spec",
            "--test-reporter tap --test-reporter-destination out.tap",
            "--test-reporter-destination=stdout",
            "--test-concurrency=1",
            "--test-concurrency 2",
            "--test-name-pattern 'read (one|two)'",
            "--test-name-pattern='^smoke$'",
            '--test-name-pattern="^smoke$"',
            "--test-global-setup setup.js",
            "--test-skip-pattern flaky",
            "--test-timeout 200",
            "--test-timeout=200",
            "--test-shard=1/2",
            "--test-only --test-force-exit",
            "--experimental-test-coverage --test-coverage-lines=75",
            "--test-isolation=none --no-warnings",
        ):
            for options in (f"{option} --test", f"--test {option}"):
                self.assert_lane(f"node {options} sample.test.js", "light")
        for args in (
            "--test-reporter=spec sample.test.js --test",
            "--test-reporter --test sample.test.js",
            "--test-reporter-destination=--test",
            "--test-name-pattern '--test' sample.test.js",
            "--test-timeout 1 -- --test",
            "--test-only --test-concurrency=1 script.js",
            "--test-unknown --test",
            "--test --eval code",
            "--test --require full.js",
            "--import ./hooks.mjs --test",
        ):
            self.assert_lane(f"node {args}", "heavy")
        for command in (
            "node --test && swift test",
            "node --test $(mypy .)",
            'node --test "$(mypy .)"',
        ):
            self.assertEqual(subject.classify_gate_command(command), "heavy")

    def test_shell_syntax_checks_under_contention(self) -> None:
        for shell in ("sh", "/bin/bash", "dash", "zsh"):
            for args in (
                "-n check.sh",
                "-en check.sh",
                "-n -u -- check.sh",
                "-neu check.sh",
                "-x -ne check.sh",
                "-o noexec check.sh",
                "-nc 'true && swift test'",
            ):
                self.assert_lane(f"{shell} {args}", "light")
            for args in (
                "check.sh -n",
                "-- -n check.sh",
                "-n +n check.sh",
                "-in check.sh",
                "-c 'swift test' -n",
                "-c 'true && swift test'",
                "-c -n check.sh",
                "-unknown check.sh",
            ):
                self.assert_lane(f"{shell} {args}", "heavy")

    def test_python_runner_options_under_contention(self) -> None:
        for command in (
            "python3 -IB -X dev -W ignore -m pytest -q -- -n4",
            "python3 -u -m unittest -v",
            "python3 -B -m pytest -k name",
            "py.test -q --maxfail=1",
            "python3 -Xutf8 -mpytest -q",
        ):
            self.assert_lane(command, "light")
        for command in (
            "python -W ignore -m pytest -qsn 4",
            "python -B -m pytest --numprocesses auto",
            "python -X dev -m py.test -vn=logical",
            "python3 -Impytest -qn4",
            "python3 -B -- runner.py -m pytest",
            "python3 -B -m node --test",
            "python3 -W ignore -m mypy",
            "python3 -B tools/concurrent_test_run.py",
            "sh -c 'python3 tools/concurrent_test_run.py && sh quality.sh'",
        ):
            self.assert_lane(command, "heavy")

    def assert_lane(self, command: str, expected: str) -> None:
        from tools import round_evidence

        with (
            subject.hold("unrelated full gate"),
            mock.patch.dict(os.environ, {subject.WAIT_ENVIRONMENT: "0"}),
            redirect_stderr(io.StringIO()),
        ):
            del os.environ[subject.HOLDER_ENVIRONMENT]
            for form in (command, shlex.split(command)):
                with self.subTest(form=form):
                    self.assertEqual(subject.classify_gate_command(form), expected)
                    if expected == "light":
                        with round_evidence._host_gate("serial", form):
                            self.assertIn(
                                subject.HOLDER_ENVIRONMENT + "_LIGHT", os.environ
                            )
                    else:
                        with (
                            self.assertRaises(
                                round_evidence.HostGateRefusal
                            ) as refusal,
                            round_evidence._host_gate("opaque", form),
                        ):
                            self.fail(command)
                        self.assertEqual(refusal.exception.label, "HOST_GATE_BUSY")

    def assert_waited_then_ran_alone(
        self, process: subprocess.Popen[str], holder: subprocess.Popen[str], name: str
    ) -> tuple[str, str]:
        watched = Watched(process)
        # The holder keeps the lock until this launch point says it is waiting.
        watched.await_line("is held by pid")
        (self.scratch / "release").touch()
        returncode, stdout, stderr = watched.finish()
        self.assertEqual(holder.wait(timeout=60), 0)
        self.assertEqual(returncode, 0, stdout + stderr)
        self.assertEqual(
            self.log(),
            ["holder started beside []", f"{name} started beside []"],
        )
        self.assertEqual(stderr.count("is held by pid"), 1, stderr)
        return stdout, stderr

    def test_the_published_runner_waits_for_a_consumer_gate_in_another_checkout(
        self,
    ) -> None:
        checkout = self.fake_checkout(
            "toolkit-checkout",
            f"subprocess.run({self.gate_argv('runner')!r}, check=True)",
        )
        holder = self.holder(-1)
        runner = self.spawn(
            self.runner_argv(checkout),
            env={**os.environ, "COVERAGE_FILE": str(checkout / ".coverage")},
        )
        self.assert_waited_then_ran_alone(runner, holder, "runner")

    def test_gate_run_waits_before_its_measured_window(self) -> None:
        repository = self.scratch / "consumer"
        repository.mkdir()
        for arguments in (
            ["init", "-q"],
            ["config", "user.email", "gate@example.invalid"],
            ["config", "user.name", "Gate"],
            ["commit", "-q", "--allow-empty", "-m", "a consumer"],
        ):
            subprocess.run(["git", *arguments], cwd=repository, check=True)
        holder = self.holder(-1)
        record = self.spawn(
            [
                sys.executable,
                str(ROOT / "tools" / "round_evidence.py"),
                "gate-run",
                "--root",
                str(repository),
                "--gate",
                "full regression",
                "--log",
                str(self.scratch / "gate-run.log"),
                "--",
                *self.gate_argv("gate-run"),
            ]
        )
        stdout, _ = self.assert_waited_then_ran_alone(record, holder, "gate-run")
        self.assertEqual(json.loads(stdout)["exit"], 0)

    def test_the_declared_consumer_gate_waits_through_the_dispatcher(self) -> None:
        repository = self.scratch / "consumer"
        (repository / "src").mkdir(parents=True)
        (repository / "src" / "app.py").write_text("VALUE = 1\n")
        (repository / ".plumbrule").mkdir()
        (repository / ".plumbrule" / "integration-gate.json").write_text(
            json.dumps(
                {
                    "schema": "plumbrule-integration-gate-v1",
                    "argv": self.gate_argv("declared"),
                    "reason": "the consumer's own suite",
                }
            )
        )
        for arguments in (
            ["init", "-q"],
            ["config", "user.email", "gate@example.invalid"],
            ["config", "user.name", "Gate"],
            ["add", "-A"],
            ["commit", "-q", "-m", "a consumer that declares its gate"],
        ):
            subprocess.run(["git", *arguments], cwd=repository, check=True)
        (repository / "src" / "app.py").write_text("VALUE = 2\n")
        subprocess.run(["git", "add", "src/app.py"], cwd=repository, check=True)
        holder = self.holder(-1)
        dispatched = self.spawn(
            [
                sys.executable,
                str(ROOT / "tools" / "lifecycle_gate_dispatch.py"),
                "--root",
                str(repository),
                "--allow-project-gate",
                "--internal-python-integration",
            ]
        )
        self.assert_waited_then_ran_alone(dispatched, holder, "declared")

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_a_protected_gate_measurement_is_serialized_and_a_reading_is_not(
        self,
    ) -> None:
        from tools.protected_workspace import (
            TOOL_NAME,
            ProtectedWorkspace,
            ProtectedWorkspaceError,
        )

        source = self.scratch / "source"
        source.mkdir()
        (source / "tracked.txt").write_text("committed\n")
        for arguments in (
            ["init", "-q"],
            ["config", "user.email", "gate@example.invalid"],
            ["config", "user.name", "Gate"],
            ["add", "-A"],
            ["commit", "-q", "-m", "a measured source"],
        ):
            subprocess.run(["git", *arguments], cwd=source, check=True)
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=source,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        workspace = ProtectedWorkspace(source, head, self.scratch / "evidence")
        workspace.mark_admitted()

        def request(kind: str) -> dict[str, object]:
            return {
                "action": "run-measurement",
                "kind": kind,
                "command": [sys.executable, "-c", "print('measured')"],
                **workspace.capacity_limits.as_dict(),
                "timeout": 1,
                "max_output_bytes": 1_000_000,
            }

        holder = self.holder(-1)
        waited = io.StringIO()
        with (
            mock.patch.dict(os.environ, {subject.WAIT_ENVIRONMENT: "0"}),
            self.assertRaisesRegex(
                ProtectedWorkspaceError, "the gate measurement did not run"
            ),
            redirect_stderr(waited),
        ):
            workspace.handle(TOOL_NAME, request("gate"))
        self.assertEqual(waited.getvalue().count(f"held by pid {holder.pid} "), 1)

        # A Ctrl-C while the broker waits cancels it, as it does mid-measurement.
        interrupter = threading.Timer(1.0, os.kill, (os.getpid(), signal.SIGINT))
        interrupter.start()
        with self.assertRaises(KeyboardInterrupt), redirect_stderr(io.StringIO()):
            workspace.handle(TOOL_NAME, {**request("gate"), "timeout": 20})
        interrupter.join()
        reading = workspace.handle(TOOL_NAME, {**request("reading"), "timeout": 30})
        self.assertEqual(reading["exit_code"], 0)
        self.assertIsNone(holder.poll(), "the reading waited for the gate holder")
        holder.kill()
        holder.wait(timeout=30)

        # The measured gate itself takes the lock, from a sandbox that may only
        # read the lock file: it nests into the broker's own hold.
        nested = workspace.handle(
            TOOL_NAME,
            {
                **request("gate"),
                "timeout": 60,
                "command": [
                    sys.executable,
                    str(TOOL),
                    "run",
                    "--wait-seconds",
                    "0",
                    "--",
                    sys.executable,
                    "-c",
                    "print('nested gate ran')",
                ],
            },
        )
        result = nested["evidence"]["measurement_result"]
        self.assertEqual(nested["exit_code"], 0, result["stderr"])
        self.assertEqual(result["stdout"], "nested gate ran\n")


class BoundAndReleaseTests(HostGateCase):
    """A bounded wait refuses by name; no ending of a holder leaves the lock held."""

    def test_a_busy_host_refuses_after_the_bound_and_no_gate_starts(self) -> None:
        holder = self.holder(-1)
        status, stderr = self.main(
            "run", "--wait-seconds", "0.3", "--", *self.gate_argv("refused")
        )
        self.assertEqual(status, subject.BUSY_EXIT)
        self.assertEqual(stderr.splitlines()[-1][:16], "HOST_GATE_BUSY: ")
        self.assertEqual(stderr.count(f"pid {holder.pid} "), 2, stderr)
        self.assertEqual(stderr.splitlines()[-1][-11:], "did not run")

        checkout = self.fake_checkout(
            "refused-checkout",
            f"subprocess.run({self.gate_argv('never')!r}, check=True)",
        )
        runner = self.spawn(
            self.runner_argv(checkout),
            env={
                **os.environ,
                subject.WAIT_ENVIRONMENT: "0.3",
                "COVERAGE_FILE": str(checkout / ".coverage"),
            },
        )
        runner.communicate(timeout=60)
        self.assertEqual(runner.returncode, subject.BUSY_EXIT)
        self.assertEqual(list(checkout.glob(".coverage*")), [])

        repository = self.scratch / "busy-consumer"
        repository.mkdir()
        for arguments in (
            ["init", "-q"],
            ["config", "user.email", "gate@example.invalid"],
            ["config", "user.name", "Gate"],
            ["commit", "-q", "--allow-empty", "-m", "a consumer"],
        ):
            subprocess.run(["git", *arguments], cwd=repository, check=True)
        recorded = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools" / "round_evidence.py"),
                "gate-run",
                "--root",
                str(repository),
                "--gate",
                "full regression",
                "--log",
                str(self.scratch / "busy-gate-run.log"),
                "--",
                *self.gate_argv("gate-run-refused"),
            ],
            capture_output=True,
            text=True,
            env={**os.environ, subject.WAIT_ENVIRONMENT: "0.3"},
            check=False,
        )
        self.assertEqual(recorded.returncode, subject.BUSY_EXIT, recorded.stderr)
        self.assertEqual(recorded.stdout, "")
        self.assertEqual(recorded.stderr.splitlines()[-1][:16], "HOST_GATE_BUSY: ")
        self.assertFalse((self.scratch / "busy-gate-run.log").exists())
        self.assertEqual(self.log(), ["holder started beside []"])

    def test_normal_failing_killed_and_terminated_holders_all_release(self) -> None:
        for status in (0, 3):
            with self.subTest(exit=status):
                returned, _ = self.main(
                    "run", "--", sys.executable, "-c", f"raise SystemExit({status})"
                )
                self.assertEqual(returned, status)
                self.assertEqual(self.status(), "free")

        with self.subTest(ending="an exception inside the hold"):
            with (
                self.assertRaisesRegex(RuntimeError, "gate crashed"),
                subject.hold("crashing block"),
            ):
                raise RuntimeError("gate crashed")
            self.assertEqual(self.status(), "free")

        with self.subTest(ending="SIGKILL of the holder"):
            holder = self.holder(60, "killed")
            self.assertEqual(
                self.status().split(" since ")[0], f"held by pid {holder.pid}"
            )
            holder.kill()
            holder.wait(timeout=30)
            self.assertEqual(self.status(), "free")
            self.assertEqual(
                self.main("run", "--wait-seconds", "5", "--", "true")[0], 0
            )
            # The limit this lock names: SIGKILL cannot reach the gate the
            # holder started, so that gate outlives the hold. It is this case's own.
            orphans = self.gate_pids("killed")
            self.assertEqual(len(orphans), 1)
            for pid in orphans:
                os.kill(pid, signal.SIGKILL)

        with self.subTest(ending="SIGTERM reaches the gate before the lock is freed"):
            holder = self.holder(60, "terminated")
            holder.send_signal(signal.SIGTERM)
            self.assertEqual(holder.wait(timeout=30), 128 + signal.SIGTERM)
            self.assertEqual(self.gate_pids("terminated"), [])
            self.assertEqual(self.status(), "free")

    def test_a_stop_reaches_the_gate_and_the_lock_goes_with_it(self) -> None:
        wrapper = self.spawn(
            [sys.executable, str(TOOL), "run", "--"] + self.gate_argv("stopped", 60)
        )
        deadline = time.monotonic() + 30
        while not (self.active / "stopped").exists():
            self.assertLess(time.monotonic(), deadline, "the gate never started")
            time.sleep(0.02)
        wrapper.send_signal(signal.SIGTERM)
        self.assertEqual(wrapper.wait(timeout=60), 128 + signal.SIGTERM)
        self.assertEqual(self.gate_pids("stopped"), [])
        self.assertEqual(self.status(), "free")

    def stopped_holder(self, gate: str) -> tuple[int, str, float]:
        """A holder with a 1 s grace, sent SIGTERM once its ``gate`` has started.

        Returns the holder's status, what it printed, and how long the stop took.
        """
        started = self.scratch / "gate-started"
        holder = self.spawn(
            [
                sys.executable,
                "-c",
                "import sys; sys.path.insert(0, sys.argv[1]); "
                "from tools import host_gate_lock as lock; "
                "lock.STOP_GRACE_SECONDS = 1.0; "
                "status = lock.call('stopped holder', "
                "lambda: lock.spawn([sys.executable, '-c', sys.argv[2]])); "
                "print('holder went on after the stop', status)",
                str(ROOT),
                gate,
            ]
        )
        deadline = time.monotonic() + 30
        while not started.exists():
            self.assertLess(time.monotonic(), deadline, "the gate never started")
            time.sleep(0.02)
        began = time.monotonic()
        holder.send_signal(signal.SIGTERM)
        stdout, _ = holder.communicate(timeout=60)
        return holder.returncode, stdout, time.monotonic() - began

    def test_a_gate_that_ignores_its_stop_is_killed_within_the_grace(self) -> None:
        pid_file = self.scratch / "deaf-pid"
        status, stdout, took = self.stopped_holder(
            "import os, pathlib, signal, time; "
            "signal.signal(signal.SIGTERM, signal.SIG_IGN); "
            f"pathlib.Path({str(pid_file)!r}).write_text(str(os.getpid())); "
            f"pathlib.Path({str(self.scratch / 'gate-started')!r}).touch(); "
            "time.sleep(60)"
        )
        self.assertEqual((status, stdout), (128 + signal.SIGTERM, ""))
        self.assertLess(took, 20)
        with self.assertRaises(ProcessLookupError):
            os.kill(int(pid_file.read_text()), 0)
        self.assertEqual(self.status(), "free")

    def test_a_stopped_holder_never_goes_on_even_when_its_gate_exits_zero(
        self,
    ) -> None:
        status, stdout, _ = self.stopped_holder(
            "import pathlib, signal, sys, time; "
            "signal.signal(signal.SIGTERM, lambda *_: sys.exit(0)); "
            f"pathlib.Path({str(self.scratch / 'gate-started')!r}).touch(); "
            "time.sleep(60)"
        )
        self.assertEqual((status, stdout), (128 + signal.SIGTERM, ""))

    def test_the_gate_stays_in_its_holders_process_group(self) -> None:
        wrapper = self.spawn(
            [sys.executable, str(TOOL), "run", "--"]
            + [
                sys.executable,
                "-c",
                "import os; print(os.getpgrp(), os.getpgid(os.getppid()))",
            ]
        )
        stdout, _ = wrapper.communicate(timeout=60)
        self.assertEqual(wrapper.returncode, 0)
        gate_group, holder_group = stdout.split()
        self.assertEqual(gate_group, holder_group)

    def test_a_holder_started_under_nohup_keeps_ignoring_a_hangup(self) -> None:
        wrapper = self.spawn(
            [sys.executable, str(TOOL), "run", "--"] + self.gate_argv("nohup", 1.5),
            preexec_fn=lambda: signal.signal(signal.SIGHUP, signal.SIG_IGN),
        )
        deadline = time.monotonic() + 30
        while not (self.active / "nohup").exists():
            self.assertLess(time.monotonic(), deadline, "the gate never started")
            time.sleep(0.02)
        wrapper.send_signal(signal.SIGHUP)
        self.assertEqual(wrapper.wait(timeout=60), 0)
        self.assertEqual(self.log(), ["nohup started beside []"])

    def test_a_stopped_runner_ends_its_modules_and_starts_no_more(self) -> None:
        checkout = self.fake_checkout(
            "stopped-checkout",
            f"subprocess.run({self.gate_argv('first', 4)!r}, check=True)",
        )
        (checkout / "tests" / "test_queued.py").write_text(
            "import pathlib, unittest\n\nclass Queued(unittest.TestCase):\n"
            "    def test_queued(self):\n"
            f"        pathlib.Path({str(self.scratch / 'queued-ran')!r}).touch()\n"
        )
        runner = self.spawn(
            [*self.runner_argv(checkout)[:-4], "--jobs", "1", "--timing-log", ""],
            env={**os.environ, "COVERAGE_FILE": str(checkout / ".coverage")},
        )
        deadline = time.monotonic() + 60
        while not (self.active / "first").exists():
            self.assertLess(time.monotonic(), deadline, "the first module never ran")
            time.sleep(0.05)
        runner.send_signal(signal.SIGTERM)
        # A process the module itself started keeps the runner, and so the lock,
        # until it ends: the lock is never released beside a gate still running.
        _, stderr = runner.communicate(timeout=120)
        self.assertEqual(runner.returncode, 128 + signal.SIGTERM, stderr)
        self.assertEqual(self.gate_pids("first"), [])
        self.assertFalse((self.scratch / "queued-ran").exists())
        self.assertEqual(self.status(), "free")

    def test_a_nested_runner_ends_its_modules_when_its_holder_is_stopped(
        self,
    ) -> None:
        module_pid = self.scratch / "module-pid"
        checkout = self.fake_checkout(
            "nested-stop",
            "import os, pathlib, time; "
            f"pathlib.Path({str(module_pid)!r}).write_text(str(os.getpid())); "
            "time.sleep(60)",
        )
        wrapper = self.spawn(
            [sys.executable, str(TOOL), "run", "--", *self.runner_argv(checkout)],
            env={**os.environ, "COVERAGE_FILE": str(checkout / ".coverage")},
        )
        deadline = time.monotonic() + 60
        while not module_pid.exists():
            self.assertLess(time.monotonic(), deadline, "the module never started")
            time.sleep(0.05)
        wrapper.send_signal(signal.SIGTERM)
        self.assertEqual(wrapper.wait(timeout=60), 128 + signal.SIGTERM)
        with self.assertRaises(ProcessLookupError):
            os.kill(int(module_pid.read_text()), 0)
        self.assertEqual(self.status(), "free")

    def test_an_interrupted_waiter_leaves_the_holder_holding(self) -> None:
        holder = self.holder(-1)
        waiter = Watched(self.spawn([sys.executable, str(TOOL), "run", "--", "true"]))
        waiter.await_line("waits up to")
        waiter.process.send_signal(signal.SIGINT)
        returncode, _, stderr = waiter.finish()
        self.assertEqual(returncode, 128 + signal.SIGINT, stderr)
        self.assertEqual(stderr.splitlines()[-1][:22], "HOST_GATE_INTERRUPTED:")
        self.assertEqual(self.status().split(" since ")[0], f"held by pid {holder.pid}")


class NestingTests(HostGateCase):
    """A gate started by the holder passes through; nothing else is trusted to."""

    def test_a_runner_started_under_a_holder_passes_through(self) -> None:
        checkout = self.fake_checkout("checkout", "pass")
        completed = subprocess.run(
            [sys.executable, str(TOOL), "run", "--wait-seconds", "60", "--"]
            + self.runner_argv(checkout),
            capture_output=True,
            text=True,
            env={
                **os.environ,
                subject.WAIT_ENVIRONMENT: "0",
                "COVERAGE_FILE": str(checkout / ".coverage"),
            },
            timeout=120,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertEqual(completed.stderr.count("is held by"), 0, completed.stderr)

    def test_a_stale_or_foreign_token_never_passes_through(self) -> None:
        holder = self.holder(-1)
        foreign = {subject.HOLDER_ENVIRONMENT: "not-the-holders-token"}
        status, stderr = self.main(
            "run", "--wait-seconds", "0.3", "--", "true", **foreign
        )
        self.assertEqual(status, subject.BUSY_EXIT, stderr)
        holder.kill()
        holder.wait(timeout=30)
        self.assertEqual(
            self.main("run", "--wait-seconds", "0", "--", "true", **foreign)[0], 0
        )

    def test_nesting_follows_the_holders_lock_even_when_home_moves(self) -> None:
        with subject.hold("outer block") as outer:
            self.assertEqual(outer, "held")
            self.assertEqual(os.environ[subject.LOCK_ENVIRONMENT], str(self.lock))
            nested = subprocess.run(
                [sys.executable, str(TOOL), "run", "--wait-seconds", "0", "--", "true"],
                env={**os.environ, "HOME": str(self.scratch / "elsewhere")},
                check=False,
            )
            self.assertEqual(nested.returncode, 0)
            with subject.hold("inner block") as inner:
                self.assertEqual(inner, "nested")
        self.assertEqual(self.status(), "free")
        self.assertNotIn(subject.HOLDER_ENVIRONMENT, os.environ)


class ScopeTests(HostGateCase):
    """What takes the lock, and what a test run outside any real gate uses."""

    def test_a_long_holder_purpose_still_lets_its_own_gate_through(self) -> None:
        with subject.hold("x" * 20_000) as outer:
            self.assertEqual(outer, "held")
            nested = subprocess.run(
                [sys.executable, str(TOOL), "run", "--wait-seconds", "0", "--", "true"],
                check=False,
            )
            self.assertEqual(nested.returncode, 0)

    def test_a_shallow_runner_depth_runs_beside_a_full_gate(self) -> None:
        from tools import concurrent_test_run as runner

        checkout = self.fake_checkout("shallow", "pass")
        holder = self.holder(-1)
        with (
            mock.patch.object(
                runner, "modules_for_depth", return_value=["tests.test_block"]
            ),
            mock.patch.dict(
                os.environ,
                {
                    subject.WAIT_ENVIRONMENT: "0",
                    "COVERAGE_FILE": str(checkout / ".coverage"),
                },
            ),
            redirect_stdout(io.StringIO()),
            redirect_stderr(io.StringIO()),
            mock.patch.object(runner, "run_coverage", return_value=0),
        ):
            shallow = runner.main(
                ["--root", str(checkout), "--depth", "fast", "--timing-log", ""]
            )
            full = runner.main(
                ["--root", str(checkout), "--depth", "full", "--timing-log", ""]
            )
        self.assertEqual((shallow, full), (0, subject.BUSY_EXIT))
        self.assertIsNone(holder.poll())

    def test_a_test_run_outside_a_real_gate_never_uses_the_host_lock(self) -> None:
        probe = (
            "import os, tests; "
            "print(os.environ.get('PLUMBRULE_HOST_GATE_LOCK', 'unset'))"
        )
        environment = {
            name: value
            for name, value in os.environ.items()
            if name not in (subject.LOCK_ENVIRONMENT, subject.HOLDER_ENVIRONMENT)
        }
        alone = subprocess.run(
            [sys.executable, "-c", probe],
            capture_output=True,
            text=True,
            cwd=ROOT,
            env=environment,
            check=True,
        ).stdout.strip()
        self.assertEqual(
            (Path(alone).name, Path(alone).parent.name[:26]),
            ("host-gate.lock", "plumbrule-suite-gate-lock-"),
        )
        with subject.hold("a live holder"):
            under_a_holder = subprocess.run(
                [sys.executable, "-c", probe],
                capture_output=True,
                text=True,
                cwd=ROOT,
                check=True,
            ).stdout.strip()
        self.assertEqual(under_a_holder, str(self.lock))
        stale = subprocess.run(
            [
                sys.executable,
                "-c",
                probe
                + "; print(os.environ.get('"
                + subject.HOLDER_ENVIRONMENT
                + "', 'dropped'))",
            ],
            capture_output=True,
            text=True,
            cwd=ROOT,
            env={
                **environment,
                subject.HOLDER_ENVIRONMENT: "a-token-no-live-holder-issued",
                subject.LOCK_ENVIRONMENT: str(self.lock),
            },
            check=True,
        ).stdout.split()
        self.assertEqual(
            (Path(stale[0]).parent.name[:26], stale[1]),
            ("plumbrule-suite-gate-lock-", "dropped"),
        )


class DispatcherStopTests(HostGateCase):
    def test_a_stopped_python_block_names_the_signal(self) -> None:
        from tools import lifecycle_gate_dispatch as dispatch

        stopped_block = (
            dispatch.GateCommand(
                (
                    sys.executable,
                    "-c",
                    "import os, signal; os.kill(os.getpid(), signal.SIGTERM)",
                ),
                "toolkit",
            ),
        )
        stderr = io.StringIO()
        with (
            mock.patch.object(dispatch, "_PYTHON_BLOCK", stopped_block),
            redirect_stderr(stderr),
        ):
            status = dispatch._internal_python(dispatch.ROOT)
        self.assertEqual(status, 128 + signal.SIGTERM)
        expected = f"was terminated by signal {int(signal.SIGTERM)}"
        self.assertEqual(stderr.getvalue().splitlines()[-1][-len(expected) :], expected)


class ConfigurationTests(HostGateCase):
    def test_an_unusable_lock_or_bound_refuses_without_running_the_gate(self) -> None:
        marker = self.scratch / "ran"
        blocked = self.scratch / "not-a-directory"
        blocked.write_text("")
        for environment, expected in (
            ({subject.LOCK_ENVIRONMENT: str(blocked / "lock")}, "cannot open"),
            ({subject.WAIT_ENVIRONMENT: "forever"}, "finite, non-negative"),
        ):
            with self.subTest(environment=environment):
                status, stderr = self.main(
                    "run",
                    "--",
                    sys.executable,
                    "-c",
                    f"open({str(marker)!r}, 'w')",
                    **environment,
                )
                self.assertEqual(status, subject.UNAVAILABLE_EXIT)
                self.assertEqual(stderr[:23], "HOST_GATE_UNAVAILABLE: ")
                self.assertEqual(stderr.count(expected), 1, stderr)
                self.assertFalse(marker.exists())
        elsewhere = self.scratch / "elsewhere"
        elsewhere.mkdir()
        (self.scratch / "linked").symlink_to(elsewhere, target_is_directory=True)
        status, stderr = self.main(
            "run",
            "--",
            "true",
            **{subject.LOCK_ENVIRONMENT: str(self.scratch / "linked" / "lock")},
        )
        self.assertEqual(status, subject.UNAVAILABLE_EXIT)
        self.assertEqual(stderr.count("is not this user's own directory"), 1, stderr)
        status, stderr = self.main("run", "--", str(self.scratch / "no-such-gate"))
        self.assertEqual(status, subject.UNAVAILABLE_EXIT)
        self.assertEqual(stderr.count("did not start"), 1, stderr)
        refused_status = self.main(
            "status", **{subject.LOCK_ENVIRONMENT: str(blocked / "lock")}
        )
        self.assertEqual(refused_status[0], subject.UNAVAILABLE_EXIT)
        self.assertEqual(self.main("status"), (0, ""))
        with self.assertRaises(SystemExit):
            self.main("run")


if __name__ == "__main__":  # pragma: no cover - direct invocation
    unittest.main()
