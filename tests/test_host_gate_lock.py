"""Two `heavy` gate blocks never run at once on one host (`tools/host_gate_lock.py`).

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
import shutil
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

from tools import concurrent_test_run as runner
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
        # Every launch here is heavy unless a case names its class: these cases
        # measure serialization, and `PoolTests` measures the classes.
        environment = mock.patch.dict(
            os.environ,
            {
                subject.LOCK_ENVIRONMENT: str(self.lock),
                subject.CLASS_ENVIRONMENT: "heavy",
            },
        )
        environment.start()
        self.addCleanup(environment.stop)
        for name in (
            subject.HOLDER_ENVIRONMENT,
            subject.WAIT_ENVIRONMENT,
            subject.SLOTS_ENVIRONMENT,
        ):
            os.environ.pop(name, None)
        # Backgrounded shell jobs inherit SIGINT=SIG_IGN, which Python preserves
        # across execve; install the default handler so SIGINT cases and spawned
        # children receive SIGINT instead of waiting out the 180s timeout.
        if signal.getsignal(signal.SIGINT) == signal.SIG_IGN:
            signal.signal(signal.SIGINT, signal.default_int_handler)
            self.addCleanup(signal.signal, signal.SIGINT, signal.SIG_IGN)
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
        """``free``, or ``held by`` the first live holder, from the pool's status."""
        used, _, holder = subject.status().partition("; held by ")
        if holder:
            return f"held by {holder}"
        self.assertEqual(used, f"0/{subject.slot_count()} slots used")
        return "free"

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
        with (
            self.assertRaises(subject.HostGateBusy),
            redirect_stderr(io.StringIO()),
            subject.hold("light", lock_class="light", wait_seconds=0),
        ):
            self.fail("a light gate ran beside a heavy holder")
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


class PoolTests(HostGateCase):
    """Classes take weighted slots of one pool, in arrival order."""

    def setUp(self) -> None:
        super().setUp()
        os.environ.pop(subject.CLASS_ENVIRONMENT)

    def pool(self, slots: int | str) -> None:
        os.environ[subject.SLOTS_ENVIRONMENT] = str(slots)

    def run_argv(self, lock_class: str, name: str, seconds: float) -> list[str]:
        return [
            sys.executable,
            str(TOOL),
            "run",
            "--lock-class",
            lock_class,
            "--",
            *self.gate_argv(name, seconds),
        ]

    def started(self, name: str, process: subprocess.Popen[str]) -> None:
        deadline = time.monotonic() + 30
        while not (self.active / name).exists():
            if process.poll() is not None:
                self.fail(f"{name} exited early: {process.communicate()}")
            self.assertLess(time.monotonic(), deadline, f"{name} never started")
            time.sleep(0.02)

    def test_the_classifier_reads_a_closed_token_list(self) -> None:
        for expected, commands in (
            (
                "heavy",
                [
                    "python3 tools/concurrent_test_run.py --depth full",
                    "/x/tools/concurrent_test_run.py",
                    "pytest -n auto",
                    "python3 -m pytest -q -n logical",
                    "py.test -n 8",
                    "sh -c 'python3 -m pytest -n auto'",
                    "sh -c 'python3 tools/concurrent_test_run.py && ruff check .'",
                    "bash -lc 'cd app; (python3 /x/tools/concurrent_test_run.py)>log'",
                    "env CI=1 sh -c 'sh -c \"pytest -n auto\"'",
                    "bash -e -o pipefail -c 'x=$(pytest -n auto) # all'",
                ],
            ),
            (
                "medium",
                [
                    "pytest -n 2",
                    "python -m pytest -n 7",
                    "swift test",
                    "/usr/bin/cargo test --all",
                    "go test ./...",
                    "xcodebuild -scheme App test",
                    "mypy .",
                ],
            ),
            (
                "light",
                [
                    "python3 tools/concurrent_test_runner.py",
                    "pytest -n 1",
                    "-n auto pytest",
                    "pytest -nauto",
                    "pytest -n=8",
                    "pytest --numprocesses 8",
                    "swift build",
                    "make test",
                    "python3 -m mypy",
                    "node --test",
                    "python3 -m unittest tests.test_x",
                    "sh quality-gates.sh",
                    "sh -c 'ruff check . && node --test'",
                    "rg 'pytest -n auto' docs",
                    "sh -c 'rg \"pytest -n auto\" docs'",
                    "python3 -c 'print(1) # pytest -n auto'",
                    "'/x/go test/check' test",
                    'sh -c "it\'s pytest -n auto"',
                    "",
                ],
            ),
        ):
            for command in commands:
                with self.subTest(command=command):
                    argv = shlex.split(command)
                    self.assertEqual(subject.classify_gate_command(argv), expected)
        self.assertEqual(
            subject.classify_gate_command(["swift", "test"], "light"), "light"
        )
        for value, expected in (("medium", "medium"), ("auto", "heavy")):
            with mock.patch.dict(os.environ, {subject.CLASS_ENVIRONMENT: value}):
                self.assertEqual(
                    subject.classify_gate_command(["mypy", "."], "heavy"), "heavy"
                )
                self.assertEqual(
                    subject.classify_gate_command(["pytest", "-n", "8"]), expected
                )
        with (
            self.assertRaises(subject.HostGateUnavailable),
            subject.hold("unknown", lock_class="other"),
        ):
            self.fail("unknown class accepted")

    def test_a_whole_gate_nobody_recognises_takes_medium_never_light(self) -> None:
        for command, explicit, expected in (
            ("./check.sh", None, "medium"),
            ("make test", None, "medium"),
            ("pytest", None, "medium"),
            ("sh -c 'pytest -n auto'", None, "heavy"),
            ("sh -c 'python3 tools/concurrent_test_run.py'", None, "heavy"),
            ("python3 tools/concurrent_test_run.py", "light", "light"),
            ("./check.sh", "heavy", "heavy"),
        ):
            with self.subTest(command=command, explicit=explicit):
                self.assertEqual(
                    subject.whole_gate_class(shlex.split(command), explicit), expected
                )
        with mock.patch.dict(os.environ, {subject.CLASS_ENVIRONMENT: "light"}):
            self.assertEqual(subject.whole_gate_class(["./check.sh"]), "light")

    def test_gate_run_without_a_class_shares_the_pool_unless_it_starts_the_runner(
        self,
    ) -> None:
        self.pool(4)
        repository = self.scratch / "sharing-consumer"
        repository.mkdir()
        for arguments in (
            ["init", "-q"],
            ["config", "user.email", "gate@example.invalid"],
            ["config", "user.name", "Gate"],
            ["commit", "-q", "--allow-empty", "-m", "a consumer"],
        ):
            subprocess.run(["git", *arguments], cwd=repository, check=True)
        medium = self.spawn(self.run_argv("medium", "medium", -1))
        self.started("medium", medium)
        for number, (options, shell, expected) in enumerate(
            (
                ([], "true", 0),
                ([], "true tools/concurrent_test_run.py", subject.BUSY_EXIT),
            )
        ):
            with self.subTest(options=options, shell=shell):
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
                        str(self.scratch / f"sharing-{number}.log"),
                        *options,
                        "--",
                        "sh",
                        "-c",
                        shell,
                    ],
                    capture_output=True,
                    text=True,
                    env={**os.environ, subject.WAIT_ENVIRONMENT: "0.3"},
                    check=False,
                )
                self.assertEqual(recorded.returncode, expected, recorded.stderr)
        (self.scratch / "release").touch()
        self.assertEqual(medium.wait(timeout=30), 0)

    def test_the_pool_size_follows_the_cores_and_a_clamped_override(self) -> None:
        for cores, expected in ((18, 6), (4, 2), (None, 2), (30, 6), (9, 3)):
            with (
                self.subTest(cores=cores),
                mock.patch.object(subject.os, "cpu_count", return_value=cores),
            ):
                self.assertEqual(subject.slot_count(), expected)
        with mock.patch.object(subject.os, "cpu_count", return_value=18):
            for value, expected in (("1", 1), ("3", 3), ("0", 1), ("9", 8), ("x", 6)):
                with self.subTest(override=value):
                    self.pool(value)
                    self.assertEqual(subject.slot_count(), expected)
        self.pool(3)
        self.assertEqual(
            [path.name for path in subject.slot_paths()],
            [f"host-gate.slot-{index}.lock" for index in range(3)],
        )
        self.assertEqual(subject.status(), "0/3 slots used")

    def test_medium_and_light_share_the_pool_and_a_queued_heavy_is_never_overtaken(
        self,
    ) -> None:
        self.pool(4)
        medium = self.spawn(self.run_argv("medium", "medium", -1))
        self.started("medium", medium)
        light = self.spawn(self.run_argv("light", "light", -1))
        self.started("light", light)
        self.assertEqual(subject.status().split(";")[0], "3/4 slots used")
        heavy = Watched(self.spawn(self.run_argv("heavy", "heavy", 0)))
        heavy.await_line("waits up to")
        # One slot is free, but the light gate arrived after the waiting heavy one.
        later = Watched(self.spawn(self.run_argv("light", "later", 0)))
        later.await_line("waits up to")
        (self.scratch / "release").touch()
        for process in (heavy, later):
            self.assertEqual(process.finish()[0], 0)
        self.assertEqual((medium.wait(timeout=30), light.wait(timeout=30)), (0, 0))
        self.assertEqual(
            self.log(),
            [
                "medium started beside []",
                "light started beside ['medium']",
                "heavy started beside []",
                "later started beside []",
            ],
        )
        self.assertEqual(self.status(), "free")

    def test_a_killed_holder_frees_its_slots_for_the_next_waiter(self) -> None:
        self.pool(2)
        holder = self.spawn(self.run_argv("medium", "killed", 60))
        self.started("killed", holder)
        waiter = Watched(self.spawn(self.run_argv("light", "next", 0)))
        waiter.await_line("waits up to")
        holder.kill()
        holder.wait(timeout=30)
        self.assertEqual(waiter.finish()[0], 0)
        # SIGKILL cannot reach the gate the holder started; it is this case's own.
        self.assertEqual(
            self.log(), ["killed started beside []", "next started beside ['killed']"]
        )
        for pid in self.gate_pids("killed"):
            os.kill(pid, signal.SIGKILL)

    def test_a_medium_gate_on_two_slots_is_exclusive(self) -> None:
        self.pool(2)
        with subject.hold("medium", lock_class="medium", wait_seconds=0):
            self.assertEqual(subject.status().split(";")[0], "2/2 slots used")
            del os.environ[subject.HOLDER_ENVIRONMENT]
            for lock_class in subject.LOCK_CLASSES:
                with (
                    self.subTest(lock_class=lock_class),
                    self.assertRaises(subject.HostGateBusy),
                    redirect_stderr(io.StringIO()),
                    subject.hold("second", lock_class=lock_class, wait_seconds=0),
                ):
                    self.fail(f"a {lock_class} gate ran beside a two-slot medium")
        self.pool(1)
        with subject.hold("light", lock_class="light", wait_seconds=0):
            del os.environ[subject.HOLDER_ENVIRONMENT]
            with (
                self.assertRaises(subject.HostGateBusy),
                redirect_stderr(io.StringIO()),
                subject.hold("light", lock_class="light", wait_seconds=0),
            ):
                self.fail("one slot admitted two light gates")

    def test_a_gate_under_a_holder_never_waits_for_its_ancestor(self) -> None:
        self.pool(3)
        for outer in subject.LOCK_CLASSES:
            for inner in subject.LOCK_CLASSES:
                with (
                    self.subTest(outer=outer, inner=inner),
                    subject.hold("outer", lock_class=outer, wait_seconds=0),
                    subject.hold("inner", lock_class=inner, wait_seconds=0) as held,
                ):
                    covered = subject._CLASS_WEIGHTS.get(outer, 3)
                    self.assertEqual(
                        held,
                        "nested"
                        if covered >= subject._CLASS_WEIGHTS.get(inner, 3)
                        else "held",
                    )
                    used = subject.status().split(";")[0]
                    self.assertEqual(
                        used,
                        f"{max(covered, subject._CLASS_WEIGHTS.get(inner, 3))}/3 slots used",
                    )
        # A light wrapper whose child is the full runner, with a foreign heavy
        # gate queued between them: the child takes the missing slots.
        with subject.hold("light wrapper", lock_class="light", wait_seconds=0):
            token = os.environ.pop(subject.HOLDER_ENVIRONMENT)
            foreign = Watched(self.spawn(self.run_argv("heavy", "foreign", 0)))
            foreign.await_line("waits up to")
            os.environ[subject.HOLDER_ENVIRONMENT] = token
            checkout = self.fake_checkout("child", "pass")
            child = subprocess.run(
                [sys.executable, str(TOOL), "run", "--wait-seconds", "5", "--"]
                + self.runner_argv(checkout),
                env={**os.environ, "COVERAGE_FILE": str(checkout / ".coverage")},
                capture_output=True,
                text=True,
                timeout=120,
                check=False,
            )
            self.assertEqual(child.returncode, 0, child.stderr)
        self.assertEqual(foreign.finish()[0], 0)
        self.assertEqual(self.log(), ["foreign started beside []"])

    def test_an_extension_whose_slots_are_busy_is_refused_at_once(self) -> None:
        # Two light wrappers each starting a heavy child crossed until the bound:
        # each child now refuses at once, naming the class its wrapper needs.
        self.pool(3)
        other = self.spawn(self.run_argv("light", "other", -1))
        self.started("other", other)
        with subject.hold("light wrapper", lock_class="light", wait_seconds=0):
            child = self.run_argv("heavy", "child", 0)
            child[3:3] = ["--wait-seconds", "60"]
            started = time.monotonic()
            refused = subprocess.run(child, capture_output=True, text=True, timeout=60)
            self.assertEqual(refused.returncode, subject.BUSY_EXIT, refused.stderr)
            self.assertLess(time.monotonic() - started, 20)
            self.assertIn("--lock-class heavy", refused.stderr)
            self.assertNotIn("waits up to", refused.stderr)
            # Control: once the other gate leaves, the same child extends at once.
            (self.scratch / "release").touch()
            self.assertEqual(other.wait(timeout=30), 0)
            ran = subprocess.run(child, capture_output=True, text=True, timeout=60)
            self.assertEqual(ran.returncode, 0, ran.stderr)
        self.assertEqual(
            self.log(), ["other started beside []", "child started beside []"]
        )


class ModulePoolTests(HostGateCase):
    """The module pool takes its own slots, whoever starts it: six slots, eighteen cores."""

    def setUp(self) -> None:
        super().setUp()
        os.environ[subject.SLOTS_ENVIRONMENT] = "6"
        cores = mock.patch.object(runner, "default_jobs", return_value=18)
        cores.start()
        self.addCleanup(cores.stop)

    def modules(self, count: int) -> tuple[Path, list[str]]:
        """A checkout of ``count`` modules, each logging the gates it runs beside."""
        checkout = Path(tempfile.mkdtemp(dir=self.scratch))
        (checkout / "tests").mkdir()
        (checkout / "tests" / "__init__.py").touch()
        names = [f"m{number}" for number in range(count)]
        for name in names:
            (checkout / "tests" / f"test_{name}.py").write_text(
                "import subprocess, unittest\n\n"
                "class Block(unittest.TestCase):\n"
                "    def test_block(self):\n"
                f"        subprocess.run({self.gate_argv(name)!r}, check=True)\n"
            )
        return checkout, [f"tests.test_{name}" for name in names]

    def run_pool(self, count: int, jobs: int | None = None) -> tuple[list[str], str]:
        """The modules one pool ran, and what it said on stderr."""
        checkout, modules = self.modules(count)
        stderr = io.StringIO()
        with (
            mock.patch.dict(
                os.environ,
                {
                    subject.WAIT_ENVIRONMENT: "0.3",
                    "COVERAGE_FILE": str(checkout / ".coverage"),
                },
            ),
            redirect_stderr(stderr),
        ):
            results = runner.run_modules(checkout, modules, jobs=jobs, timeout=60)
        self.assertEqual([True] * count, [result.ok for result in results])
        self.assertEqual(modules, [result.module for result in results])
        return [result.module for result in results], stderr.getvalue()

    def test_the_share_follows_what_runs_at_once(self) -> None:
        for jobs, children, expected in (
            (None, 138, (18, "heavy")),
            (None, 18, (18, "heavy")),
            (None, 9, (6, "medium")),
            (None, 4, (6, "medium")),
            (None, 3, (6, None)),
            (1, 197, (1, None)),
            (6, 197, (6, "medium")),
            (7, 197, (7, "heavy")),
            (18, 5, (18, "medium")),
        ):
            with self.subTest(jobs=jobs, children=children):
                self.assertEqual(expected, runner.pool_share(jobs, children))

    def test_a_wide_pool_waits_for_a_whole_gate_and_a_short_one_does_not(self) -> None:
        holder = self.holder(-1)
        for count in (4, 18):
            with self.subTest(count=count), self.assertRaises(subject.HostGateBusy):
                self.run_pool(count)
        self.assertEqual(self.log(), ["holder started beside []"])
        self.run_pool(2)
        self.assertEqual(len(self.log()), 3)
        self.assertIsNone(holder.poll())

    def test_a_small_set_shares_the_host_and_a_filling_one_does_not(self) -> None:
        with subject.hold("medium", lock_class="medium", wait_seconds=0):
            token = os.environ.pop(subject.HOLDER_ENVIRONMENT)
            self.run_pool(5)
            with self.assertRaises(subject.HostGateBusy):
                self.run_pool(18)
            os.environ[subject.HOLDER_ENVIRONMENT] = token

    def test_under_a_smaller_holder_the_same_modules_run_fewer_at_a_time(self) -> None:
        # Another gate has the other slots: asking for more would be refused.
        with subject.hold("another", lock_class="medium", wait_seconds=0):
            another = os.environ.pop(subject.HOLDER_ENVIRONMENT)
            for lock_class, jobs in (("light", 3), ("medium", 6)):
                with (
                    self.subTest(holder=lock_class),
                    subject.hold("holder", lock_class=lock_class, wait_seconds=0),
                ):
                    self.assertEqual(jobs, runner.pool_share(None, 20)[0])
                    ran, stderr = self.run_pool(20)
                    self.assertEqual((20, ""), (len(ran), stderr))
            os.environ[subject.HOLDER_ENVIRONMENT] = another

    def test_a_sandbox_without_the_lock_files_runs_the_check_and_says_so(self) -> None:
        closed = self.scratch / "closed"
        closed.mkdir()
        closed.chmod(0o500)
        self.addCleanup(closed.chmod, 0o700)
        os.environ[subject.LOCK_ENVIRONMENT] = str(closed / "host-gate.lock")
        ran, stderr = self.run_pool(4)
        self.assertEqual(4, len(ran))
        self.assertEqual("HOST_GATE_UNHELD: ", stderr[:18])
        # A whole gate is never run unheld.
        checkout, _ = self.modules(1)
        whole = subprocess.run(
            self.runner_argv(checkout), capture_output=True, text=True, check=False
        )
        self.assertEqual(subject.UNAVAILABLE_EXIT, whole.returncode, whole.stderr)

    def test_the_runner_reports_a_busy_host_as_not_run(self) -> None:
        self.holder(-1)
        checkout, modules = self.modules(4)
        argv = [part for name in modules for part in ("--module", name)]
        busy = subprocess.run(
            [*self.runner_argv(checkout), "--jobs", "18", *argv],
            env={**os.environ, subject.WAIT_ENVIRONMENT: "0.3"},
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(subject.BUSY_EXIT, busy.returncode, busy.stderr)
        self.assertEqual("HOST_GATE_BUSY: ", busy.stderr.splitlines()[-1][:16])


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

    def test_sigint_waiter_case_passes_when_started_with_sigint_ignored(self) -> None:
        script = (
            "import signal, subprocess, sys; "
            "signal.signal(signal.SIGINT, signal.SIG_IGN); "
            "raise SystemExit(subprocess.run(sys.argv[1:]).returncode)"
        )
        completed = subprocess.run(
            [
                sys.executable,
                "-c",
                script,
                sys.executable,
                "-m",
                "unittest",
                f"{type(self).__module__}.{type(self).__qualname__}."
                "test_an_interrupted_waiter_leaves_the_holder_holding",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(
            completed.returncode,
            0,
            f"stdout:\n{completed.stdout}\nstderr:\n{completed.stderr}",
        )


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

    def test_a_short_shallow_run_goes_beside_a_full_gate(self) -> None:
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

    def test_only_a_holder_of_every_slot_shares_its_lock_with_the_suite(self) -> None:
        """Under a smaller hold a test's own whole gate would be refused as busy."""
        os.environ[subject.SLOTS_ENVIRONMENT] = "6"
        for lock_class, shared in (("medium", False), ("heavy", True)):
            with (
                self.subTest(holder=lock_class),
                subject.hold("h", lock_class=lock_class),
            ):
                used = subprocess.run(
                    [
                        sys.executable,
                        "-c",
                        "import os, tests; "
                        f"print(os.environ[{subject.LOCK_ENVIRONMENT!r}])",
                    ],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout.strip()
                self.assertEqual(shared, used == str(self.lock), used)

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


#: A gate that records its own pid, then starts a child that starts a grandchild.
#: Each of the three records its pid and sleeps; ``deaf`` makes all ignore SIGTERM.
#: ``orphan``: the grandchild takes a process group of its own and the child ends.
FAMILY = textwrap.dedent(
    """
    import os, pathlib, signal, subprocess, sys, time
    where, depth, deaf = pathlib.Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    if deaf == "deaf":
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
    leaves = deaf == "orphan" and depth == 1
    if depth:
        argv = [sys.executable, __file__, str(where), str(depth - 1), deaf]
        subprocess.Popen(argv, process_group=0 if leaves else None)
    (where / f"pid-{depth}").write_text(str(os.getpid()))
    time.sleep(0 if leaves else 60)
    """
)


class LimitTests(HostGateCase):
    """A declared limit ends the gate and everything it started, and says so."""

    def setUp(self) -> None:
        super().setUp()
        self.family = self.scratch / "family.py"
        self.family.write_text(FAMILY, encoding="utf-8")

    def family_argv(self, name: str, deaf: str = "") -> list[str]:
        where = self.scratch / name
        where.mkdir()
        return [sys.executable, str(self.family), str(where), "2", deaf]

    def assert_gone(self, pid: int) -> None:
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            time.sleep(0.02)
        os.kill(pid, signal.SIGKILL)
        self.fail(f"process {pid} outlived the gate")

    def pids(self, name: str) -> list[int]:
        """The three recorded pids, waited for: the gate, child and grandchild."""
        paths = [self.scratch / name / f"pid-{depth}" for depth in range(3)]
        deadline = time.monotonic() + 30
        while not all(path.exists() and path.read_text() for path in paths):
            self.assertLess(time.monotonic(), deadline, "the family never started")
            time.sleep(0.02)
        return [int(path.read_text()) for path in paths]

    def test_a_limit_has_its_own_outcome_and_an_exit_in_time_keeps_its_status(
        self,
    ) -> None:
        with self.assertRaises(subject.HostGateLimit):
            subject.spawn(["sleep", "30"], limit=1)
        self.assertEqual(subject.spawn(["sh", "-c", "exit 3"], limit=30), 3)

        class Late(subprocess.Popen):
            """Exits, then reports the timeout: the same moment as the limit."""

            def wait(self, timeout: float | None = None) -> int:
                if timeout is None:
                    return super().wait()
                super().wait()
                raise subprocess.TimeoutExpired(self.args, timeout)

        with mock.patch.object(subject.subprocess, "Popen", Late):
            self.assertEqual(subject.spawn(["sh", "-c", "exit 3"], limit=30), 3)

    def test_at_the_limit_nothing_the_gate_started_lives_and_the_slots_are_free(
        self,
    ) -> None:
        for name, deaf in (("polite", ""), ("deaf", "deaf"), ("orphan", "orphan")):
            with self.subTest(name):
                argv = self.family_argv(name, deaf)
                with (
                    mock.patch.object(subject, "STOP_GRACE_SECONDS", 0.5),
                    self.assertRaises(subject.HostGateLimit),
                    subject.hold("limited"),
                ):
                    subject.spawn(argv, limit=1.5)
                for pid in self.pids(name):
                    self.assert_gone(pid)
                self.assertEqual(self.status(), "free")

    def test_a_declared_light_pool_runs_on_its_share_and_ends_whole_at_its_limit(
        self,
    ) -> None:
        os.environ.pop(subject.CLASS_ENVIRONMENT)
        os.environ[subject.SLOTS_ENVIRONMENT] = "6"
        seen = self.scratch / "seen"
        seen.mkdir()
        checkout = self.fake_checkout(
            "pooled",
            "import os, pathlib, time\n"
            f"        pathlib.Path({str(seen)!r}, str(os.getpid())).touch()\n"
            "        time.sleep(60)",
        )
        block = checkout / "tests" / "test_block.py"
        script = str(ROOT / "tools" / "concurrent_test_run.py")
        argv = [sys.executable, script, "--root", str(checkout)]
        argv += ["--timing-log", str(self.scratch / "timings")]
        for number in range(24):
            shutil.copy(block, block.with_name(f"test_block_{number}.py"))
            argv += ["--module", f"tests.test_block_{number}"]
        (checkout / ".plumbrule").mkdir()
        (checkout / ".plumbrule" / "integration-gate.json").write_text(
            json.dumps(
                {
                    "schema": "plumbrule-integration-gate-v1",
                    "argv": argv,
                    "reason": "a pool",
                    "lock_class": "light",
                    "limit_seconds": 6,
                }
            )
        )
        for arguments in (
            ["init", "-q"],
            ["add", "-A"],
            ["-c", "user.name=g", "-c", "user.email=g@e", "commit", "-qm", "base"],
        ):
            subprocess.run(["git", *arguments], cwd=checkout, check=True)
        script = str(ROOT / "tools" / "round_evidence.py")
        log = str(self.scratch / "pooled.log")
        ended = subprocess.run(
            [sys.executable, script, "gate-run", "--root", str(checkout)]
            + ["--gate", "full regression", "--log", log, "--", *argv],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ended.returncode, subject.LIMIT_EXIT, ended.stderr)
        pids = [int(path.name) for path in seen.iterdir()]
        share = max(1, runner.default_jobs() // 6)
        self.assertEqual(len(pids), share)  # one slot of six, never the whole host
        for pid in pids:
            self.assert_gone(pid)
        self.assertEqual(self.status(), "free")

    def test_a_gate_that_ends_in_time_is_not_touched_nor_is_a_child_it_left(
        self,
    ) -> None:
        left = self.scratch / "left"
        status = subject.spawn(
            [
                "sh",
                "-c",
                f"sleep 30 >/dev/null 2>&1 & echo $! > {shlex.quote(str(left))}",
            ],
            limit=30,
        )
        pid = int(left.read_text())
        self.addCleanup(os.kill, pid, signal.SIGKILL)
        self.assertEqual(status, 0)
        time.sleep(0.5)  # a signalled child takes a moment to go
        os.kill(pid, 0)  # raises if the child it left was ended

    def test_waiting_for_a_slot_does_not_use_up_the_limit(self) -> None:
        holder = self.holder(1.5)
        with subject.hold("queued"):
            self.assertEqual(subject.spawn(["sleep", "0.2"], limit=1), 0)
        self.assertEqual(holder.wait(timeout=30), 0)

    def test_a_nested_gate_is_ended_and_the_outer_holder_keeps_its_slots(
        self,
    ) -> None:
        with subject.hold("outer"):
            with self.assertRaises(subject.HostGateLimit), subject.hold("inner") as how:
                self.assertEqual(how, "nested")
                subject.spawn(["sleep", "30"], limit=0.5)
            self.assertEqual(
                subject.status().partition(" ")[0],
                f"{subject.slot_count()}/{subject.slot_count()}",
            )

    def limited_holder(self, gate: list[str]) -> subprocess.Popen[str]:
        """A holder running ``gate`` under a limit it never reaches."""
        return self.spawn(
            [
                sys.executable,
                "-c",
                "import json, sys; sys.path.insert(0, sys.argv[1]); "
                "from tools import host_gate_lock as lock; "
                "lock.STOP_GRACE_SECONDS = 1.5; "
                "sys.exit(lock.call('limited holder', "
                "lambda: lock.spawn(json.loads(sys.argv[2]), limit=120)))",
                str(ROOT),
                json.dumps(gate),
            ],
            process_group=0,  # never an orphaned group, which ignores a stop
        )

    def test_a_stop_of_the_holder_ends_the_limited_gate_and_its_family(
        self,
    ) -> None:
        for name, signum, deaf in (
            ("interrupted", signal.SIGINT, ""),
            ("terminated", signal.SIGTERM, "deaf"),
        ):
            with self.subTest(name):
                holder = self.limited_holder(self.family_argv(name, deaf))
                pids = self.pids(name)
                self.assertNotEqual(os.getpgid(pids[0]), os.getpgid(holder.pid))
                holder.send_signal(signum)
                holder.communicate(timeout=60)
                self.assertNotEqual(holder.returncode, 0)
                for pid in pids:
                    self.assert_gone(pid)
                self.assertEqual(self.status(), "free")

    def test_a_stop_and_a_continue_of_the_holder_reach_the_limited_gate(
        self,
    ) -> None:
        beats = self.scratch / "beats"
        holder = self.limited_holder(
            [
                sys.executable,
                "-c",
                "import pathlib, sys, time\n"
                "while True:\n"
                "    with open(sys.argv[1], 'a') as out:\n"
                "        out.write('.')\n"
                "    time.sleep(0.02)\n",
                str(beats),
            ]
        )

        def beating(seconds: float = 0.3) -> bool:
            before = beats.stat().st_size
            time.sleep(seconds)
            return beats.stat().st_size > before

        def within(expected: bool) -> None:
            deadline = time.monotonic() + 20
            while beating() is not expected:
                self.assertLess(
                    time.monotonic(), deadline, f"beating is {not expected}"
                )

        deadline = time.monotonic() + 30
        while not beats.exists():
            self.assertLess(time.monotonic(), deadline, "the gate never started")
            time.sleep(0.02)
        holder.send_signal(signal.SIGTSTP)
        _, state = os.waitpid(holder.pid, os.WUNTRACED)
        self.assertTrue(os.WIFSTOPPED(state))
        within(False)
        holder.send_signal(signal.SIGCONT)
        within(True)
        holder.send_signal(signal.SIGTERM)
        self.assertEqual(holder.wait(timeout=60), 128 + signal.SIGTERM)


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
