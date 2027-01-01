"""A writer runs only the targeted checks its own sandbox can execute.

`references/execution-cost-controls.md` → `Writer test scope`, executed by
`tools/writer_checks.py`. The measured case is Asystent's `IMPL-135` writer: its
Codex `workspace-write` sandbox refused a loopback `bind`, and after that refusal
it still ran twenty repetitions of a teardown test and another module whose shared
bootstrap needed the same refused operation.

The sandbox here is a real refusal, not a flag: a `sitecustomize` makes every
Python `socket.bind` raise `EPERM` exactly as Seatbelt does, and starting `ps` fails
with the `PermissionError` Seatbelt raises for it (measured: `[Errno 1] Operation
not permitted: 'ps'`). Every case drives the runner's own command line, the one a
generated brief hands a writer.
"""

from __future__ import annotations

import contextlib
import errno
import hashlib
import io
import json
import os
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import textwrap
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any
from unittest import mock

from tools import writer_checks as subject

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "writer_checks.py"

DENIED_BIND = textwrap.dedent(
    """
    import errno, os, socket

    def bind(self, address):
        raise PermissionError(errno.EPERM, os.strerror(errno.EPERM))

    socket.socket.bind = bind
    """
)

#: A check that counts its own starts, then needs a listening loopback socket.
SERVER_CHECK = textwrap.dedent(
    """
    import socket, sys
    with open(sys.argv[1], "a") as starts:
        starts.write("started\\n")
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    """
)


def _refused_bind(_socket: socket.socket, _address: object) -> None:
    raise PermissionError(errno.EPERM, os.strerror(errno.EPERM))


def _refusing_ps(run: Any) -> Any:
    """`subprocess.run` as the sandbox leaves it: starting `ps` is refused."""

    def refused(argv: list[str], *args: Any, **kwargs: Any) -> Any:
        if argv[:1] == ["ps"]:
            raise PermissionError(errno.EPERM, os.strerror(errno.EPERM), "ps")
        return run(argv, *args, **kwargs)

    return refused


class WriterChecksCase(unittest.TestCase):
    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory(prefix="writer-checks-")
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name).resolve()
        self.ledger = self.scratch / "ledger" / "agent-1.jsonl"
        self.starts = self.scratch / "starts"
        self.check = self.scratch / "server_check.py"
        self.check.write_text(SERVER_CHECK, encoding="utf-8")
        sandbox = self.scratch / "sandbox"
        (sandbox / "bin").mkdir(parents=True)
        (sandbox / "sitecustomize.py").write_text(DENIED_BIND, encoding="utf-8")
        inherited = os.environ.get("PYTHONPATH")
        self.sandboxed = {
            **os.environ,
            "PYTHONPATH": os.pathsep.join(filter(None, [str(sandbox), inherited])),
        }

    def writer(
        self, *arguments: str, sandboxed: bool = True
    ) -> subprocess.CompletedProcess[str]:
        """The runner's own command line, in this process so coverage sees it.

        The checks it starts are real child processes; inside the simulated
        sandbox they inherit the refusing `sitecustomize` and `ps`, and the
        runner's own probe meets the same refusal.
        """
        argv = ["--ledger", str(self.ledger), *arguments]
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.ExitStack() as stack:
            stack.enter_context(
                mock.patch.dict(
                    os.environ,
                    self.sandboxed if sandboxed else dict(os.environ),
                    clear=True,
                )
            )
            if sandboxed:
                stack.enter_context(
                    mock.patch.object(socket.socket, "bind", _refused_bind)
                )
                stack.enter_context(
                    mock.patch.object(
                        subject.subprocess, "run", _refusing_ps(subprocess.run)
                    )
                )
            stack.enter_context(redirect_stdout(stdout))
            stack.enter_context(redirect_stderr(stderr))
            try:
                code = subject.main(argv)
            except SystemExit as exit:
                code = int(exit.code or 0)
        return subprocess.CompletedProcess(
            argv, code, stdout.getvalue(), stderr.getvalue()
        )

    def server_check(
        self, family: str, *flags: str, sandboxed: bool = True
    ) -> subprocess.CompletedProcess[str]:
        return self.writer(
            "run",
            "--family",
            family,
            *flags,
            "--",
            sys.executable,
            str(self.check),
            str(self.starts),
            sandboxed=sandboxed,
        )

    def started(self) -> int:
        return len(self.starts.read_text().splitlines()) if self.starts.exists() else 0

    def pending(self) -> list[dict[str, object]]:
        listed = self.writer("pending")
        self.assertEqual(listed.returncode, 0, listed.stderr)
        if listed.stdout == "none\n":
            return []
        return [json.loads(line) for line in listed.stdout.splitlines()]

    def assert_failed_and_family_open(
        self, failed: subprocess.CompletedProcess[str], family: str
    ) -> None:
        """A check's own failure: its exit, no refusal, and its family still runs."""

        self.assertEqual(failed.returncode, 1, failed.stdout)
        (status,) = [
            line
            for line in failed.stdout.splitlines()
            if line.startswith("writer-check ")
        ]
        self.assertEqual(status[:21], "writer-check failed: ")
        with subject._locked(self.ledger) as descriptor:
            events = [event["event"] for event in subject._events(descriptor)]
        self.assertEqual(events, ["ran"])
        after = self.writer(
            "run", "--family", family, "--", sys.executable, "-c", "print('ran')"
        )
        self.assertEqual(after.returncode, 0, after.stdout)
        self.assertEqual(after.stdout.splitlines()[0], "ran")
        self.assertEqual(self.pending(), [])


class RunnerInterpreterTests(WriterChecksCase):
    def test_a_checks_python3_is_the_runners_interpreter_not_the_login_paths(
        self,
    ) -> None:
        login_bin = self.scratch / "login-bin"
        login_bin.mkdir()
        login_python = login_bin / "python3"
        login_python.write_text("#!/bin/sh\nprintf 'login\\n'\n", encoding="utf-8")
        login_python.chmod(0o755)

        runner_bin = self.scratch / "runner-bin"
        runner_bin.mkdir()
        runner_python = runner_bin / "python3"
        runner_python.symlink_to(sys.executable)
        path = os.pathsep.join(
            filter(None, [str(login_bin), os.environ.get("PATH", "")])
        )

        with (
            mock.patch.dict(os.environ, {"PATH": path}),
            mock.patch.object(subject.sys, "executable", str(runner_python)),
        ):
            result = self.writer(
                "run",
                "--family",
                "interpreter",
                "--",
                "python3",
                "-c",
                "print('runner')",
                sandboxed=False,
            )

        lines = result.stdout.splitlines()
        self.assertEqual(
            (result.returncode, lines[0] if lines else None), (0, "runner")
        )


class KnownRefusalTests(WriterChecksCase):
    def test_a_known_denial_never_starts_the_family_that_needs_it(self) -> None:
        refused = self.server_check(
            "api-server", "--requires", "loopback-listen", "--repeat", "20"
        )
        self.assertEqual(refused.returncode, subject.PENDING_EXIT, refused.stdout)
        self.assertEqual(self.started(), 0)
        inspected = self.writer(
            "run",
            "--family",
            "process-table",
            "--requires",
            "process-inspection",
            "--",
            sys.executable,
            "-c",
            "raise SystemExit(9)",
        )
        self.assertEqual(inspected.returncode, subject.PENDING_EXIT)
        pending = self.pending()
        self.assertEqual(
            [(item["family"], item["repeat"], item["requires"]) for item in pending],
            [
                ("api-server", 20, ["loopback-listen"]),
                ("process-table", 1, ["process-inspection"]),
            ],
        )
        for item in pending:
            self.assertEqual(item["owner"], "final-integration")
            self.assertEqual(
                item["status"], "not run in the writer's sandbox; pending, never a pass"
            )

    def test_the_measurement_not_a_setting_decides_outside_a_sandbox(self) -> None:
        ran = self.server_check(
            "api-server",
            "--requires",
            "loopback-listen",
            "--repeat",
            "3",
            sandboxed=False,
        )
        self.assertEqual(ran.returncode, 0, ran.stdout)
        self.assertEqual(self.started(), 3)
        self.assertEqual(self.pending(), [])


class ProbeTests(WriterChecksCase):
    def test_a_ps_that_only_quotes_the_phrase_is_not_a_denial(self) -> None:
        quoting = subprocess.CompletedProcess(
            ["ps"], 1, "", "ps: see 'Operation not permitted' in the manual\n"
        )
        with mock.patch.object(subject.subprocess, "run", return_value=quoting):
            self.assertEqual(subject._probe_process_inspection()[0], "unknown")
        refused = subprocess.CompletedProcess(
            ["ps"], 1, "", "ps: [Errno 1] Operation not permitted\n"
        )
        with mock.patch.object(subject.subprocess, "run", return_value=refused):
            self.assertEqual(subject._probe_process_inspection()[0], "denied")


class DiscoveredRefusalTests(WriterChecksCase):
    def test_a_first_refusal_cuts_the_family_and_nothing_else(self) -> None:
        first = self.server_check("bootstrap", "--repeat", "20")
        self.assertEqual(first.returncode, subject.PENDING_EXIT, first.stdout)
        self.assertEqual(self.started(), 1)
        self.assertEqual(
            first.stdout.splitlines()[-1].split("; ")[1],
            "19 of 20 run(s) not started: "
            + shlex.join([sys.executable, str(self.check), str(self.starts)]),
        )

        again = self.server_check("bootstrap")
        self.assertEqual(again.returncode, subject.PENDING_EXIT)
        self.assertEqual(self.started(), 1)

        independent = self.writer(
            "run",
            "--family",
            "heading-parser",
            "--repeat",
            "2",
            "--",
            sys.executable,
            "-c",
            "print('parsed')",
        )
        self.assertEqual(independent.returncode, 0, independent.stdout)
        self.assertEqual(independent.stdout.count("parsed\n"), 2)

        pending = self.pending()
        self.assertEqual([item["family"] for item in pending], ["bootstrap"])
        self.assertEqual(
            pending[0]["reason"],
            "the environment refused it on run 1: "
            "PermissionError: [Errno 1] Operation not permitted",
        )

    def test_a_failure_the_environment_did_not_cause_stays_a_result(self) -> None:
        for attempt in (1, 2):
            with self.subTest(attempt=attempt):
                failed = self.writer(
                    "run",
                    "--family",
                    "parser",
                    "--",
                    sys.executable,
                    "-c",
                    "raise SystemExit('assertion: 3 != 4')",
                )
                self.assertEqual(failed.returncode, 1)
                self.assertEqual(
                    failed.stdout.splitlines()[-1][:36],
                    "writer-check failed: family parser e",
                )
        self.assertEqual(self.pending(), [])

    def test_a_quoted_refusal_phrase_in_an_assertion_stays_a_result(self) -> None:
        quoted = self.writer(
            "run",
            "--family",
            "permissions",
            "--",
            sys.executable,
            "-c",
            "raise SystemExit(\"expected 'Operation not permitted' but got 'OK'\")",
        )
        self.assertEqual(quoted.returncode, 1, quoted.stdout)
        self.assertEqual(self.pending(), [])

    def test_a_full_signature_an_assertion_quotes_stays_a_failure(self) -> None:
        for number, message in enumerate(
            (
                "expected '[Errno 1] Operation not permitted' but got 'OK'",
                "expected 'PermissionError: [Errno 1] Operation not permitted' "
                "but got 'OK'",
            )
        ):
            with self.subTest(message=message):
                self.ledger = self.scratch / "ledger" / f"quoted-{number}.jsonl"
                quoted = self.writer(
                    "run",
                    "--family",
                    "permission-tests",
                    "--",
                    sys.executable,
                    "-c",
                    f"raise AssertionError({message!r})",
                )
                self.assertEqual(
                    quoted.stdout.splitlines()[:-1][-1], f"AssertionError: {message}"
                )
                self.assert_failed_and_family_open(quoted, "permission-tests")

    def test_a_full_signature_on_a_traceback_source_line_stays_a_failure(
        self,
    ) -> None:
        source = self.scratch / "expects_refusal.py"
        source.write_text(
            'result = "OK"\n'
            'assert result == "PermissionError: [Errno 1] Operation not permitted", '
            '"result differs"\n',
            encoding="utf-8",
        )
        failed = self.writer(
            "run", "--family", "permission-tests", "--", sys.executable, str(source)
        )
        lines = failed.stdout.splitlines()
        self.assertEqual(
            (lines[2], lines[-2]),
            (
                '    assert result == "PermissionError: [Errno 1] Operation not '
                'permitted", "result differs"',
                "AssertionError: result differs",
            ),
        )
        self.assert_failed_and_family_open(failed, "permission-tests")

    @unittest.skipIf(os.geteuid() == 0, "root is never refused signal 0 to pid 1")
    def test_a_real_eperm_the_kernel_returns_still_cuts_the_family(self) -> None:
        # Signal 0 to launchd/init is refused to every unprivileged process:
        # a kernel EPERM, not a simulated one. Under unittest the record ends
        # a traceback block inside the runner's own report, still a record.
        kill = "import os\nos.kill(1, 0)\n"
        under_unittest = textwrap.dedent(
            """
            import os, unittest
            class Signal(unittest.TestCase):
                def test_pid_one(self):
                    os.kill(1, 0)
            unittest.main(argv=["check"])
            """
        )
        for number, program in enumerate((kill, under_unittest)):
            with self.subTest(program=program):
                self.ledger = self.scratch / "ledger" / f"kernel-{number}.jsonl"
                refused = self.writer(
                    "run",
                    "--family",
                    "signals",
                    "--repeat",
                    "3",
                    "--",
                    sys.executable,
                    "-c",
                    program,
                )
                self.assertEqual(refused.returncode, subject.PENDING_EXIT)
                again = self.writer(
                    "run", "--family", "signals", "--", sys.executable, "-c", "1"
                )
                self.assertEqual(again.returncode, subject.PENDING_EXIT)
                other = self.writer(
                    "run", "--family", "parser", "--", sys.executable, "-c", "1"
                )
                self.assertEqual(other.returncode, 0, other.stdout)
                record = "PermissionError: [Errno 1] Operation not permitted"
                first, second = self.pending()
                self.assertEqual(
                    (first["family"], first["repeat"], first["reason"]),
                    ("signals", 3, f"the environment refused it on run 1: {record}"),
                )
                self.assertEqual(
                    (second["family"], second["reason"].partition(": ")[2]),
                    ("signals", record),
                )

    def test_a_check_the_sandbox_refuses_to_start_is_pending(self) -> None:
        started = self.writer(
            "run", "--family", "process-table", "--", "ps", "-p", str(os.getpid())
        )
        self.assertEqual(started.returncode, subject.PENDING_EXIT, started.stdout)
        self.assertEqual(
            [item["reason"] for item in self.pending()],
            [
                "the environment refused it on run 1: "
                "PermissionError: [Errno 1] Operation not permitted: 'ps'"
            ],
        )
        # Only EPERM is a refusal: a check that cannot start for another reason
        # failed, and its family keeps running.
        missing = self.writer(
            "run", "--family", "absent", "--", str(self.scratch / "no-such-check")
        )
        self.assertEqual(missing.returncode, 127, missing.stdout)
        self.assertEqual(len(self.pending()), 1)

    @unittest.skipUnless(shutil.which("node"), "node is not installed here")
    def test_libuv_quotes_fail_and_libuv_refusals_pend(self) -> None:
        # Both quotes print an `Error`-shaped record with a stack; neither error
        # object carries the system error's own `code: 'EPERM'`.
        for number, program in enumerate(
            (
                "require('assert').strictEqual("
                "'OK', 'listen EPERM: operation not permitted 127.0.0.1')",
                "throw new Error('expected EPERM but got OK')",
            )
        ):
            with self.subTest(program=program):
                self.ledger = self.scratch / "ledger" / f"node-quote-{number}.jsonl"
                quoted = self.writer(
                    "run", "--family", "listener", "--", "node", "-e", program
                )
                self.assert_failed_and_family_open(quoted, "listener")
        owned = self.scratch / "owned.txt"
        owned.write_text("", encoding="utf-8")
        # Kernel refusals under libuv's two renderings: chown by a non-owner's
        # target uid, and signal 0 to pid 1.
        for number, (program, record) in enumerate(
            (
                (
                    f"require('fs').chownSync({str(owned)!r}, 0, 0)",
                    f"Error: EPERM: operation not permitted, chown {str(owned)!r}",
                ),
                ("process.kill(1, 0)", "Error: kill EPERM"),
            )
        ):
            with self.subTest(program=program):
                self.ledger = self.scratch / "ledger" / f"node-refusal-{number}.jsonl"
                refused = self.writer(
                    "run", "--family", "ownership", "--", "node", "-e", program
                )
                self.assertEqual(
                    refused.returncode, subject.PENDING_EXIT, refused.stdout
                )
                self.assertEqual(
                    [item["reason"] for item in self.pending()],
                    [f"the environment refused it on run 1: {record}"],
                )

    @unittest.skipUnless(shutil.which("node"), "node is not installed here")
    def test_node_test_tap_output_reads_the_error_object_not_its_quotes(self) -> None:
        # `node --test` writes TAP when piped (Node 22's default): the failing
        # point's own top-level `code` decides, never an `expected:` value.
        owned = self.scratch / "owned.txt"
        owned.write_text("", encoding="utf-8")
        suite = self.scratch / "ownership.test.mjs"
        suite.write_text(
            "import { test } from 'node:test';\n"
            "import assert from 'node:assert';\n"
            "import { chownSync } from 'node:fs';\n"
            "test('quoted', () => assert.deepStrictEqual("
            "{ code: 'OK' }, { code: 'EPERM' }));\n"
            f"test('chown', () => chownSync({str(owned)!r}, 0, 0));\n",
            encoding="utf-8",
        )
        argv = ["node", "--test", "--test-reporter=tap"]
        quoted = self.writer(
            "run",
            "--family",
            "tap",
            "--",
            *argv,
            "--test-name-pattern=quoted",
            str(suite),
        )
        self.assert_failed_and_family_open(quoted, "tap")
        self.ledger = self.scratch / "ledger" / "tap-refusal.jsonl"
        refused = self.writer(
            "run",
            "--family",
            "tap",
            "--",
            *argv,
            "--test-name-pattern=chown",
            str(suite),
        )
        self.assertEqual(refused.returncode, subject.PENDING_EXIT, refused.stdout)
        self.assertEqual(
            [item["reason"] for item in self.pending()],
            [
                'the environment refused it on run 1: error: "EPERM: operation not '
                f'permitted, chown {str(owned)!r}"'
            ],
        )

    @unittest.skipIf(os.geteuid() == 0, "root is never refused signal 0 to pid 1")
    def test_a_refusal_beside_a_test_failure_keeps_the_failure(self) -> None:
        # One unittest run: a kernel refusal in one test, a product regression in
        # the other. The regression is an observed failure; the refusal cannot
        # excuse it, and the family keeps running.
        mixed = self.scratch / "mixed_check.py"
        mixed.write_text(
            "import os, unittest\n"
            "class T(unittest.TestCase):\n"
            "    def test_signal(self):\n"
            "        os.kill(1, 0)\n"
            "    def test_total(self):\n"
            "        self.assertEqual(2, 3)\n"
            "unittest.main()\n",
            encoding="utf-8",
        )
        failed = self.writer(
            "run", "--family", "supervisor", "--", sys.executable, str(mixed)
        )
        self.assertEqual(
            [
                line
                for line in failed.stdout.splitlines()
                if line.startswith(("PermissionError: ", "AssertionError: "))
            ],
            [
                "PermissionError: [Errno 1] Operation not permitted",
                "AssertionError: 2 != 3",
            ],
        )
        self.assert_failed_and_family_open(failed, "supervisor")

    def test_a_group_member_quoting_a_refusal_keeps_the_failure(self) -> None:
        # The second reviewed reproduction one level down: a never-raised member
        # of an exception group quotes a whole refusal traceback. Nothing was
        # refused, so the family keeps running.
        quoted = self.scratch / "group_quote.py"
        quoted.write_text(
            "actual = ('Traceback (most recent call last):\\n'\n"
            "          '  File \"cli.py\", line 12, in stop\\n'\n"
            "          'PermissionError: [Errno 1] Operation not permitted')\n"
            "raise ExceptionGroup('regressions',"
            " [AssertionError('stderr differs; got:\\n' + actual)])\n",
            encoding="utf-8",
        )
        failed = self.writer(
            "run", "--family", "cli", "--", sys.executable, str(quoted)
        )
        self.assert_failed_and_family_open(failed, "cli")

    @unittest.skipIf(os.geteuid() == 0, "root is never refused chown to uid 0")
    @unittest.skipUnless(shutil.which("node"), "node is not installed here")
    def test_node_test_keeps_a_failure_beside_a_refusal_and_reads_derived_points(
        self,
    ) -> None:
        owned = self.scratch / "owned.txt"
        owned.write_text("", encoding="utf-8")
        chown = f"chownSync({str(owned)!r}, 0, 0)"
        mixed = self.scratch / "mixed.test.mjs"
        mixed.write_text(
            "import { test } from 'node:test';\n"
            "import assert from 'node:assert';\n"
            "import { chownSync } from 'node:fs';\n"
            f"test('chown', () => {chown});\n"
            "test('total', () => assert.strictEqual(2, 3));\n",
            encoding="utf-8",
        )
        for number, reporter in enumerate(("spec", "tap")):
            with self.subTest(reporter=reporter):
                self.ledger = self.scratch / "ledger" / f"node-mixed-{number}.jsonl"
                failed = self.writer(
                    "run",
                    "--family",
                    "ownership",
                    "--",
                    "node",
                    "--test",
                    f"--test-reporter={reporter}",
                    str(mixed),
                )
                self.assert_failed_and_family_open(failed, "ownership")
        # TAP prints a suite whose subtest failed and tests its hook cancelled as
        # points of their own; they derive from the refused point and add nothing.
        hooked = self.scratch / "hooked.test.mjs"
        hooked.write_text(
            "import { describe, it, before } from 'node:test';\n"
            "import { chownSync } from 'node:fs';\n"
            f"describe('hooked', () => {{ before(() => {chown});"
            " it('a', () => {}); it('b', () => {}); });\n"
            f"describe('nested', () => {{ it('c', () => {chown}); }});\n",
            encoding="utf-8",
        )
        self.ledger = self.scratch / "ledger" / "node-derived.jsonl"
        refused = self.writer(
            "run",
            "--family",
            "ownership",
            "--",
            "node",
            "--test",
            "--test-reporter=tap",
            str(hooked),
        )
        self.assertEqual(refused.returncode, subject.PENDING_EXIT, refused.stdout)
        self.assertEqual(
            [item["reason"] for item in self.pending()],
            [
                'the environment refused it on run 1: error: "EPERM: operation not '
                f'permitted, chown {str(owned)!r}"'
            ],
        )
        # A refusal at a test file's module scope: the summary's entry for the
        # file cannot be tied to the print above it, so the check fails.
        module = self.scratch / "module.test.cjs"
        module.write_text(
            f"require('node:fs').{chown};\nrequire('node:test')('never', () => {{}});\n",
            encoding="utf-8",
        )
        self.ledger = self.scratch / "ledger" / "node-module.jsonl"
        refused = self.writer(
            "run",
            "--family",
            "ownership",
            "--",
            "node",
            "--test",
            "--test-reporter=spec",
            str(module),
        )
        self.assert_failed_and_family_open(refused, "ownership")

    def test_a_refusal_only_the_writer_can_see_blocks_its_family(self) -> None:
        silent = self.scratch / "bootstrap_check.py"
        silent.write_text(
            "import sys\nopen(sys.argv[1], 'a').write('started\\n')\nraise SystemExit(5)\n"
        )
        command = [sys.executable, str(silent), str(self.starts)]
        first = self.writer(
            "run", "--family", "bootstrap", "--repeat", "20", "--", *command
        )
        self.assertEqual(first.returncode, 5)
        self.assertEqual(self.started(), 1)

        recorded = self.writer(
            "refused",
            "--family",
            "bootstrap",
            "--requires",
            "loopback-listen",
            "--command",
            " ".join(command),
            "--refusal",
            "bootstrap-i0a exited 5: the API server bind was refused",
            "--cause",
            "the sandbox denies loopback listen",
        )
        self.assertEqual(recorded.returncode, 0, recorded.stderr)
        blocked = self.writer(
            "run", "--family", "bootstrap", "--repeat", "20", "--", *command
        )
        self.assertEqual(blocked.returncode, subject.PENDING_EXIT)
        needs = self.server_check("api-server", "--requires", "loopback-listen")
        self.assertEqual(needs.returncode, subject.PENDING_EXIT)
        self.assertEqual(self.started(), 1)
        self.assertEqual(
            [item["family"] for item in self.pending()], ["bootstrap", "api-server"]
        )


#: pytest 9.1.1's default report of a kernel refusal (`os.kill(1, 0)`), verbatim.
PYTEST_REFUSAL = """\
=================================== FAILURES ===================================
_________________________________ test_pid_one _________________________________

    def test_pid_one():
>       os.kill(1, 0)
E       PermissionError: [Errno 1] Operation not permitted

tests/test_pid.py:3: PermissionError
=========================== short test summary info ============================
FAILED tests/test_pid.py::test_pid_one - PermissionError: [Errno 1] Opera...
============================== 1 failed in 0.04s ===============================
"""

#: The same pytest reporting an assertion whose expected text is that record.
PYTEST_QUOTE = """\
=================================== FAILURES ===================================
_____________________________ test_refusal_message _____________________________

    def test_refusal_message():
        got = "OK"
>       assert got == "PermissionError: [Errno 1] Operation not permitted\\nretry"
E       AssertionError: assert 'OK' == 'PermissionEr...mitted\\nretry'
E
E         + OK
E         - PermissionError: [Errno 1] Operation not permitted
E         - retry

tests/test_quote.py:3: AssertionError
"""

#: Node 26 under a Seatbelt `deny network-bind`: an unhandled `'error'` event,
#: whose properties follow the emitter's own frames (verbatim).
NODE_UNHANDLED_LISTEN = """\
node:events:487
      throw er; // Unhandled 'error' event
      ^

Error: listen EPERM: operation not permitted 127.0.0.1
    at Server.setupListenHandle [as _listen2] (node:net:1986:21)
    at listenInCluster (node:net:2065:12)
    at node:net:2274:7
    at process.processTicksAndRejections (node:internal/process/task_queues:90:21)
Emitted 'error' event on Server instance at:
    at emitErrorNT (node:net:2044:8)
    at process.processTicksAndRejections (node:internal/process/task_queues:90:21) {
  code: 'EPERM',
  errno: -1,
  syscall: 'listen',
  address: '127.0.0.1'
}

Node.js v26.0.0
"""

#: A doctest whose expected output is the refusal the product did not raise.
DOCTEST_QUOTE = '''\
def signal_init(pid):
    """
    >>> signal_init(1)
    Traceback (most recent call last):
      ...
    PermissionError: [Errno 1] Operation not permitted
    """
    return "OK"

import doctest, sys
sys.exit(doctest.testmod().failed)
'''

#: A unittest comparing a tool's expected refusal traceback line by line.
NDIFF_QUOTE = """\
import unittest
EXPECTED = (
    "Traceback (most recent call last):\\n"
    '  File "tool.py", line 3, in <module>\\n'
    "PermissionError: [Errno 1] Operation not permitted\\n"
    "tool: refused\\n"
)
class T(unittest.TestCase):
    def test_cli(self):
        self.assertMultiLineEqual(EXPECTED.replace("refused", "ok"), EXPECTED)
unittest.main(argv=["check"])
"""


class RuntimeRecordTests(WriterChecksCase):
    """Each runtime's own error record, through the runner's command line."""

    def printed(self, family: str, text: str) -> subprocess.CompletedProcess[str]:
        """A check whose output is ``text`` and whose exit status is 1."""
        report = self.scratch / f"{family}.txt"
        report.write_text(text, encoding="utf-8")
        program = (
            f"import sys; sys.stdout.write(open({str(report)!r}).read()); sys.exit(1)"
        )
        return self.writer(
            "run", "--family", family, "--", sys.executable, "-c", program
        )

    def assert_pending(
        self, completed: subprocess.CompletedProcess[str], record: str
    ) -> None:
        self.assertEqual(completed.returncode, subject.PENDING_EXIT, completed.stdout)
        (reason,) = [
            line.split("run 1: ", 1)[1]
            for line in completed.stdout.splitlines()
            if line.startswith("writer-check pending for final-integration: ")
        ]
        self.assertEqual(reason[: len(record)], record)

    def test_python_refusals_pend_in_every_shape_they_are_printed(self) -> None:
        eperm = "PermissionError: [Errno 1] Operation not permitted"
        # asyncio re-raises the sandbox's bind refusal with its own words.
        server = (
            "import asyncio\n"
            "asyncio.run(asyncio.start_server(lambda r, w: None, '127.0.0.1', 0))\n"
        )
        # A sub-exception is printed behind the exception group's gutter.
        group = (
            "import asyncio, os\n"
            "async def main():\n"
            "    async with asyncio.TaskGroup() as tasks:\n"
            "        tasks.create_task(asyncio.to_thread(os.kill, 1, 0))\n"
            "asyncio.run(main())\n"
        )
        # CPython 3.13+ prints a multi-line statement, blank line included.
        statement = "import os\nos.kill(\n    1,\n\n    0,\n)\n"
        cases = [
            ("asyncio", server, "PermissionError: [Errno 1] error while attempting "),
            ("group", group, eperm),
            ("statement", statement, eperm),
        ]
        if os.geteuid() == 0:  # pragma: no cover - root is never refused
            cases = cases[:1]
        for number, (family, program, record) in enumerate(cases):
            with self.subTest(family=family):
                self.ledger = self.scratch / "ledger" / f"python-{number}.jsonl"
                self.assert_pending(
                    self.writer(
                        "run", "--family", family, "--", sys.executable, "-c", program
                    ),
                    record,
                )
        self.ledger = self.scratch / "ledger" / "pytest.jsonl"
        self.assert_pending(self.printed("pytest", PYTEST_REFUSAL), eperm)

    def test_a_refusal_quoted_inside_a_failure_report_stays_a_failure(self) -> None:
        for number, (family, program) in enumerate(
            (("doctest", DOCTEST_QUOTE), ("ndiff", NDIFF_QUOTE))
        ):
            with self.subTest(family=family):
                self.ledger = self.scratch / "ledger" / f"quote-{number}.jsonl"
                quoted = self.writer(
                    "run", "--family", family, "--", sys.executable, "-c", program
                )
                self.assert_failed_and_family_open(quoted, family)
        self.ledger = self.scratch / "ledger" / "pytest-quote.jsonl"
        self.assert_failed_and_family_open(
            self.printed("pytest", PYTEST_QUOTE), "pytest"
        )

    @unittest.skipUnless(shutil.which("node"), "node is not installed here")
    def test_node_refusals_pend_when_the_error_object_is_the_runtimes(self) -> None:
        owned = self.scratch / "owned.txt"
        owned.write_text("", encoding="utf-8")
        chown = f"EPERM: operation not permitted, chown {str(owned)!r}"
        # A program's own error carrying a handled refusal as its cause is the
        # program's failure: the refusal does not explain it.
        self.ledger = self.scratch / "ledger" / "node-cause.jsonl"
        wrapped = self.writer(
            "run",
            "--family",
            "cause",
            "--",
            "node",
            "-e",
            f"try {{ require('fs').chownSync({str(owned)!r}, 0, 0) }} catch (err) {{"
            " throw new Error('could not hand over the socket', { cause: err }) }",
        )
        self.assert_failed_and_family_open(wrapped, "cause")
        cases = (
            (
                "callback",
                "require('fs').chown(%r, 0, 0, (err) => { if (err) throw err })",
                f"[Error: {chown}] {{",
            ),
        )
        for number, (family, program, record) in enumerate(cases):
            with self.subTest(family=family):
                self.ledger = self.scratch / "ledger" / f"node-{number}.jsonl"
                self.assert_pending(
                    self.writer(
                        "run",
                        "--family",
                        family,
                        "--",
                        "node",
                        "-e",
                        program % str(owned),
                    ),
                    record,
                )
        self.ledger = self.scratch / "ledger" / "node-listen.jsonl"
        self.assert_pending(
            self.printed("listen", NODE_UNHANDLED_LISTEN),
            "Error: listen EPERM: operation not permitted 127.0.0.1",
        )


class RecordStructureTests(unittest.TestCase):
    """Each structural condition of a refusal record, on both of its sides."""

    TRACEBACK = (
        "Traceback (most recent call last):\n"
        '  File "check.py", line 2, in <module>\n'
        "    os.kill(1, 0)\n"
    )
    EPERM = "PermissionError: [Errno 1] Operation not permitted"
    LISTEN = "Error: listen EPERM: operation not permitted 127.0.0.1"
    CORE = "    at Server.setupListenHandle [as _listen2] (node:net:1986:21)\n"
    OWN = "    at Context.<anonymous> (/srv/node-app/test/listen.test.js:4:9)\n"
    CHOWN = "EPERM: operation not permitted, chown 'owned.txt'"
    TAP = (
        "not ok 1 - listens\n  ---\n  error: 'listen EPERM: operation not"
        " permitted 127.0.0.1'\n  code: 'EPERM'\n  ...\n"
    )

    @staticmethod
    def uncaught(body: str) -> str:
        """Node's own uncaught print: excerpt, caret, the error, the trailer."""
        return (
            "node:events:487\n      throw er;\n      ^\n\n"
            + body
            + "\nNode.js v26.0.0\n"
        )

    @staticmethod
    def failing_test(body: str) -> str:
        """An entry of `node --test`'s failing-tests summary."""
        return "✖ failing tests:\n\ntest at t.js:3:1\n✖ listens (3.1ms)\n" + body

    def python_cases(self) -> tuple[tuple[str, str, str | None], ...]:
        eperm, traceback = self.EPERM, self.TRACEBACK
        return (
            ("a traceback's record", traceback + eperm + "\n", eperm),
            (
                "an ANSI-coloured record",
                traceback
                + f"\x1b[1;35mPermissionError\x1b[0m: \x1b[35m{eperm[17:]}\x1b[0m\n",
                eperm,
            ),
            (
                "asyncio's words before the kernel's",
                traceback + "PermissionError: [Errno 1] error while attempting to bind"
                " on address ('127.0.0.1', 0): [errno 1] operation not permitted\n",
                "PermissionError: [Errno 1] error while attempting to bind on address"
                " ('127.0.0.1', 0): [errno 1] operation not permitted",
            ),
            (
                "another errno, the same words",
                traceback + "PermissionError: [Errno 13] Operation not permitted\n",
                None,
            ),
            (
                "a test's own EPERM words",
                traceback + "PermissionError: [Errno 1] denied by policy\n",
                None,
            ),
            (
                "the record's own type",
                traceback + "AssertionError: " + eperm[17:],
                None,
            ),
            (
                "a later record, not the one ending the frames",
                traceback + "AssertionError: differs\n" + eperm + "\n",
                None,
            ),
            ("a record without its header", eperm + "\n", None),
            (
                "a header off column 0",
                "".join(f"    {line}\n" for line in (traceback + eperm).splitlines()),
                None,
            ),
            (
                "a header off column 0 above a record on it",
                "    Traceback (most recent call last):\n"
                '      File "t.py", line 1\n' + eperm + "\n",
                None,
            ),
            (
                "a record inside the frames",
                traceback + "    " + eperm + "\nRuntimeError: later\n",
                None,
            ),
            (
                "an exception group's gutter",
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: unhandled errors (1 sub-exception)\n"
                "  +-+---------------- 1 ----------------\n"
                "    | Traceback (most recent call last):\n"
                '    |   File "t.py", line 3, in main\n'
                f"    | {eperm}\n"
                "    +------------------------------------\n",
                eperm,
            ),
            (
                "a gutter after the exception group closed",
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: x (1 sub-exception)\n"
                "  +------------------------------------\n"
                + traceback
                + f"    | {eperm}\nRuntimeError: later\n",
                None,
            ),
            (
                "pytest's exception line",
                f"E       {eperm}\n\nt.py:2: PermissionError\n",
                eperm,
            ),
            (
                "pytest's message lines",
                f"E       AssertionError: differs\nE\nE           {eperm}\nE         - ok\n",
                None,
            ),
            (
                "pytest quoting the record on its exception line",
                f"E       AssertionError: expected '{eperm}' but got 'OK'\n",
                None,
            ),
            (
                "a handled, printed refusal before another failure",
                traceback + eperm + "\n" + traceback + "AssertionError: 2 != 3\n",
                None,
            ),
            (
                # The d6425093 review: printed with `traceback.print_exc()`, then
                # `sys.exit` with the program's own failure.
                "a printed refusal the program's own failure message follows",
                traceback + eperm + "\nactual product regression: wrong output\n",
                None,
            ),
            (
                "a printed refusal chain the program's own output follows",
                traceback
                + eperm
                + "\n\nThe above exception was the direct cause of the following"
                " exception:\n\n"
                + traceback
                + eperm
                + "\nexit status 1: wrong output\n",
                None,
            ),
            (
                "a refusal the output ends with, as a process that died of it",
                "starting\n" + traceback + eperm + "\n\n",
                eperm,
            ),
            (
                "a refusal inside unittest's ERROR block, its summary after it",
                "E\n"
                + "=" * 70
                + "\nERROR: test_kill (T.test_kill)\n"
                + "-" * 70
                + "\n"
                + traceback
                + eperm
                + "\n\n"
                + "-" * 70
                + "\nRan 1 test in 0.001s\n\nFAILED (errors=1)\n",
                eperm,
            ),
            (
                "a refusal inside unittest's ERROR block, the test's docstring first",
                "E\n"
                + "=" * 70
                + "\nERROR: test_kill (T.test_kill)\nKills the served child.\n"
                + "-" * 70
                + "\n"
                + traceback
                + eperm
                + "\n\n"
                + "-" * 70
                + "\nRan 1 test in 0.001s\n\nFAILED (errors=1)\n",
                eperm,
            ),
            (
                "a printed ERROR line and rule no unittest block opened",
                "ERROR: could not serve\n"
                + "-" * 70
                + "\n"
                + traceback
                + eperm
                + "\nwrong output\n",
                None,
            ),
            (
                "a block of rules whose header is not unittest's ERROR or FAIL",
                "=" * 70
                + "\nNOTE: serving\n"
                + "-" * 70
                + "\n"
                + traceback
                + eperm
                + "\nwrong output\n",
                None,
            ),
            (
                "a unittest block whose rule is past a docstring line",
                "=" * 70
                + "\nERROR: test_kill (T.test_kill)\nfirst\nsecond\n"
                + "-" * 70
                + "\n"
                + traceback
                + eperm
                + "\nwrong output\n",
                None,
            ),
            (
                "a refusal printed after unittest's summary rule",
                ".\n"
                + "-" * 70
                + "\nRan 1 test in 0.001s\n\nOK\n"
                + traceback
                + eperm
                + "\nwrong output\n",
                None,
            ),
            (
                "a refusal inside a pytest section, its summary after it",
                "=" * 20
                + " FAILURES "
                + "=" * 20
                + "\n"
                + "_" * 20
                + " test_kill "
                + "_" * 20
                + "\n"
                + traceback
                + eperm
                + "\n"
                + "=" * 20
                + " short test summary info "
                + "=" * 20
                + "\nFAILED t.py::test_kill - PermissionError: [Errno 1] Op...\n",
                eperm,
            ),
            (
                "a pytest-shaped title no FAILURES banner opened",
                "_" * 20
                + " test_kill "
                + "_" * 20
                + "\n"
                + traceback
                + eperm
                + "\nwrong output\n",
                None,
            ),
            (
                "a refusal inside a pytest section whose title fills the line",
                "=" * 20
                + " ERRORS "
                + "=" * 20
                + "\n"
                + "_ ERROR at setup of test_a_very_long_name_that_fills_the_line[p] _"
                + "\n"
                + traceback
                + eperm
                + "\n"
                + "=" * 20
                + " 1 error in 0.02s "
                + "=" * 20
                + "\n",
                eperm,
            ),
            (
                "a refusal in a pytest section after another's captured output",
                "=" * 20
                + " FAILURES "
                + "=" * 20
                + "\n"
                + "_" * 20
                + " test_a "
                + "_" * 20
                + "\n    assert served\n"
                + "-" * 20
                + " Captured stdout call "
                + "-" * 20
                + "\nserving\n"
                + "_" * 20
                + " test_kill "
                + "_" * 20
                + "\n"
                + traceback
                + eperm
                + "\n"
                + "=" * 20
                + " short test summary info "
                + "=" * 20
                + "\nFAILED t.py::test_kill - PermissionError: [Errno 1] Op...\n",
                eperm,
            ),
            (
                "a pytest-shaped title printed after pytest's report ended",
                "=" * 20
                + " FAILURES "
                + "=" * 20
                + "\n"
                + "_" * 20
                + " test_a "
                + "_" * 20
                + "\n    assert served\n"
                + "=" * 20
                + " 1 failed in 0.02s "
                + "=" * 20
                + "\n"
                + "_" * 20
                + " teardown "
                + "_" * 20
                + "\n"
                + traceback
                + eperm
                + "\nwrong output\n",
                None,
            ),
            (
                "a refusal logged after a pytest section's own separator",
                "=" * 20
                + " FAILURES "
                + "=" * 20
                + "\n"
                + "_" * 20
                + " test_kill "
                + "_" * 20
                + "\n    assert served\n"
                + "-" * 20
                + " Captured stderr call "
                + "-" * 20
                + "\n"
                + traceback
                + eperm
                + "\nwrong output\n",
                None,
            ),
            (
                "a refusal chain the output ends with, its first link reported",
                traceback + "PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted\n\nDuring handling of the above exception,"
                " another exception occurred:\n\n" + traceback + eperm + "\n",
                "PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted",
            ),
            (
                "a group of a never-raised refused member, output after it",
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: made (1 sub-exception)\n"
                "  +-+---------------- 1 ----------------\n"
                f"    | {eperm}\n"
                "    +------------------------------------\n"
                "wrong output\n",
                None,
            ),
            (
                "a refusal CPython ignored, the output ending with it",
                "wrong output\nException ignored in atexit callback: <function f>\n"
                + traceback
                + eperm
                + "\n",
                None,
            ),
            (
                "a refusal a thread died of, its chain and the output ending with it",
                "wrong output\nException in thread Thread-1 (serve):\n"
                + traceback
                + "PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted\n\nDuring handling of the above exception,"
                " another exception occurred:\n\n" + traceback + eperm + "\n",
                None,
            ),
            (
                "a group CPython ignored, the output ending with it",
                "Exception ignored in: <function f>\n"
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: made (1 sub-exception)\n"
                "  +-+---------------- 1 ----------------\n"
                f"    | {eperm}\n"
                "    +------------------------------------\n",
                None,
            ),
            (
                "a refusal the process died of after one CPython ignored",
                "Exception ignored in: <function f>\n"
                + traceback
                + eperm
                + "\n"
                + traceback
                + "PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted\n",
                "PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted",
            ),
            (
                "a refusal a finalizer raised at exit, after the exit message",
                "actual product regression: wrong output\nTraceback (most recent call"
                ' last):\n  File "/usr/lib/python3.14/weakref.py", line 666, in'
                " _exitfunc\n    f()\n" + eperm + "\n",
                None,
            ),
            (
                "a refusal whose first frame is weakref's, no exit finalizer",
                'Traceback (most recent call last):\n  File "/usr/lib/python3.14/weakref.py",'
                " line 590, in __call__\n    return info.func()\n" + eperm + "\n",
                eperm,
            ),
            (
                "a refusal asyncio's handler logged for a task never retrieved",
                "actual product regression: wrong output\nTask exception was never"
                " retrieved\nfuture: <Task finished name='Task-2' coro=<kill() done>"
                " exception=PermissionError(1, 'Operation not permitted')>\n"
                + traceback
                + eperm
                + "\n",
                None,
            ),
            (
                "a refusal asyncio's handler logged in a callback",
                "Exception in callback serve()\nhandle: <Handle serve()>\n"
                + traceback
                + eperm
                + "\n",
                None,
            ),
            (
                "the main thread's refused group straight after a thread's group",
                "Exception in thread worker:\n"
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: made (1 sub-exception)\n"
                "  +-+---------------- 1 ----------------\n"
                f"    | {eperm}\n"
                "    +------------------------------------\n"
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: made (1 sub-exception)\n"
                "  +-+---------------- 1 ----------------\n"
                "    | PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted\n"
                "    +------------------------------------\n",
                "PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted",
            ),
            (
                # Its note cannot be told from output printed past a handled
                # refusal, so a refusal carrying one conservatively fails.
                "a refusal carrying an exception note",
                traceback + eperm + "\nwhile signalling the supervisor (pid 1)\n",
                None,
            ),
            (
                "a refusal logged in pytest's captured log beside its own group",
                f"E       {eperm}\n\nt.py:2: PermissionError\n"
                + "-" * 20
                + " Captured log call "
                + "-" * 20
                + "\nERROR    root:t.py:13 refused\n"
                + traceback
                + eperm
                + "\n"
                + "=" * 20
                + " 1 failed in 0.02s "
                + "=" * 20
                + "\n",
                eperm,
            ),
            (
                "a whole refusal traceback an assertion's message quotes",
                traceback
                + "AssertionError: expected output:\n"
                + traceback
                + eperm
                + "\nbut got OK\n",
                None,
            ),
            (
                "every record a refusal, the first one reported",
                traceback + "PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted\n" + traceback + eperm + "\n",
                "PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted",
            ),
            (
                "a refusal before a header that ends without its record",
                traceback + eperm + "\n" + traceback,
                None,
            ),
            (
                "unittest's progress mark before its refused test",
                "E\n"
                + "=" * 70
                + "\nERROR: test_pid_one (T.test_pid_one)\n"
                + traceback
                + eperm
                + "\n",
                eperm,
            ),
            (
                "pytest's refused group beside a failing one",
                f"E       {eperm}\n\nt.py:2: PermissionError\n"
                "____ test_total ____\n\nE       assert 2 == 3\n",
                None,
            ),
            (
                "pytest's progress rows before its refused group",
                "E" + " " * 72 + "[100%]\n\nE [1/1]\n\nE" + " " * 60 + "530.1us\n\n"
                "    def signalled():\n>       os.kill(1, 0)\n"
                f"E       {eperm}\n\nt.py:4: PermissionError\n",
                eperm,
            ),
            (
                "two refused pytest groups, the first one reported",
                "E       PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted\n\nt.py:2: PermissionError\n"
                f"____ test_kill ____\n\nE       {eperm}\n",
                "PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted",
            ),
            (
                "a group member never raised, quoting a refusal traceback",
                "  + Exception Group Traceback (most recent call last):\n"
                '  |   File "t.py", line 11, in <module>\n'
                "  | ExceptionGroup: cli stop regressions (1 sub-exception)\n"
                "  +-+---------------- 1 ----------------\n"
                "    | AssertionError: stderr differs; got:\n"
                "    | Traceback (most recent call last):\n"
                '    |   File "/srv/app/cli.py", line 12, in stop\n'
                f"    | {eperm}\n"
                "    +------------------------------------\n",
                None,
            ),
            (
                "a group member never raised beside a refused one",
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: batch failed (2 sub-exceptions)\n"
                "  +-+---------------- 1 ----------------\n"
                "    | Traceback (most recent call last):\n"
                '    |   File "t.py", line 5, in <module>\n'
                f"    | {eperm}\n"
                "    +---------------- 2 ----------------\n"
                "    | AssertionError: invoice total is 6, expected 5\n"
                "    +------------------------------------\n",
                None,
            ),
            (
                "never-raised refused members, the first one reported",
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: made (2 sub-exceptions)\n"
                "  +-+---------------- 1 ----------------\n"
                "    | PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted\n"
                "    +---------------- 2 ----------------\n"
                f"    | {eperm}\n"
                "    +------------------------------------\n",
                "PermissionError: [Errno 1] error while attempting to bind:"
                " operation not permitted",
            ),
            (
                "a never-raised member whose message ends like a group's record",
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: checks (1 sub-exception)\n"
                "  +-+---------------- 1 ----------------\n"
                "    | AssertionError: 3 of 5 checks failed (2 sub-exceptions)\n"
                "    +------------------------------------\n"
                + traceback
                + eperm
                + "\n",
                None,
            ),
            (
                "a never-raised member quoting a nested member's opener",
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: checks (1 sub-exception)\n"
                "  +-+---------------- 1 ----------------\n"
                "    | AssertionError: report differs; got:\n"
                "    | +-+---------------- 1 ----------------\n"
                "    | Traceback (most recent call last):\n"
                '    |   File "cli.py", line 3, in stop\n'
                f"    | {eperm}\n"
                "    +------------------------------------\n",
                None,
            ),
            (
                # ProcessPoolExecutor: the member's cause is the worker's traceback.
                "a member whose chain starts at a cause printed without a traceback",
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: pool (1 sub-exception)\n"
                "  +-+---------------- 1 ----------------\n"
                "    | concurrent.futures.process._RemoteTraceback: \n"
                '    | """\n'
                "    | Traceback (most recent call last):\n"
                '    |   File "worker.py", line 3, in run\n'
                f"    | {eperm}\n"
                '    | """\n'
                "    | \n"
                "    | The above exception was the direct cause of the following"
                " exception:\n"
                "    | \n"
                "    | Traceback (most recent call last):\n"
                '    |   File "main.py", line 9, in main\n'
                f"    | {eperm}\n"
                "    +------------------------------------\n",
                eperm,
            ),
            (
                "a never-raised member whose chain ends in a product failure",
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: batch (2 sub-exceptions)\n"
                "  +-+---------------- 1 ----------------\n"
                "    | Traceback (most recent call last):\n"
                '    |   File "t.py", line 5, in <module>\n'
                f"    | {eperm}\n"
                "    +---------------- 2 ----------------\n"
                "    | ValueError: amount must be positive: -3\n"
                "    | \n"
                "    | The above exception was the direct cause of the following"
                " exception:\n"
                "    | \n"
                "    | AssertionError: invoice 7 rejected\n"
                "    +------------------------------------\n",
                None,
            ),
            (
                "a never-raised nested group with a note, of refused members",
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: probes (1 sub-exception)\n"
                "  +-+---------------- 1 ----------------\n"
                "    | ExceptionGroup: shard a (1 sub-exception)\n"
                "    | shard a probe\n"
                "    +-+---------------- 1 ----------------\n"
                "      | Traceback (most recent call last):\n"
                '      |   File "t.py", line 4, in <module>\n'
                f"      | {eperm}\n"
                "      +------------------------------------\n",
                eperm,
            ),
            (
                # CPython prints 15 members; the rest could be anything.
                "a group whose members CPython left unprinted",
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: many (16 sub-exceptions)\n"
                "  +-+---------------- 1 ----------------\n"
                "    | Traceback (most recent call last):\n"
                '    |   File "t.py", line 4, in <module>\n'
                f"    | {eperm}\n"
                "    +---------------- ... ----------------\n"
                "    | and 1 more exception\n"
                "    +------------------------------------\n",
                None,
            ),
            (
                "nested groups of refused members, raised or not",
                "  + Exception Group Traceback (most recent call last):\n"
                "  | ExceptionGroup: outer (2 sub-exceptions)\n"
                "  +-+---------------- 1 ----------------\n"
                "    | ExceptionGroup: never raised (1 sub-exception)\n"
                "    +-+---------------- 1 ----------------\n"
                "      | Traceback (most recent call last):\n"
                '      |   File "t.py", line 4, in <module>\n'
                f"      | {eperm}\n"
                "      +------------------------------------\n"
                "    +---------------- 2 ----------------\n"
                "    | Exception Group Traceback (most recent call last):\n"
                '    |   File "t.py", line 7, in <module>\n'
                "    | ExceptionGroup: raised (1 sub-exception)\n"
                "    +-+---------------- 1 ----------------\n"
                "      | Traceback (most recent call last):\n"
                '      |   File "t.py", line 4, in <module>\n'
                f"      | {eperm}\n"
                "      +------------------------------------\n",
                eperm,
            ),
        )

    def node_cases(self) -> tuple[tuple[str, str, str | None], ...]:
        listen, core, own, chown = self.LISTEN, self.CORE, self.OWN, self.CHOWN
        uncaught, failing = self.uncaught, self.failing_test
        return (
            ("Node's uncaught libuv error", uncaught(listen + "\n" + core), listen),
            (
                "the kernel's kill",
                uncaught(
                    "Error: kill EPERM\n"
                    "    at process.kill (node:internal/process/per_thread:227:13)\n"
                ),
                "Error: kill EPERM",
            ),
            (
                "a spawn refused for its file",
                uncaught(
                    "Error: spawn /bin/ps EPERM\n"
                    "    at ChildProcess._handle.onexit (node:internal/child_process:285:19)\n"
                ),
                "Error: spawn /bin/ps EPERM",
            ),
            (
                "an emitter's properties after its note",
                uncaught(
                    "Error: connect EPERM 10.0.0.1:80\n"
                    + core
                    + "Emitted 'error' event on Socket instance at:\n"
                    "    at emitErrorNT (node:net:2044:8) {\n  code: 'EPERM',\n"
                    "  syscall: 'connect'\n}"
                ),
                "Error: connect EPERM 10.0.0.1:80",
            ),
            (
                "the trailer off column 0",
                uncaught(listen + "\n" + core).replace("\nNode", "\n    Node"),
                None,
            ),
            (
                "the error before its caret",
                listen + "\n" + core + "\nNode.js v26.0.0\n",
                None,
            ),
            (
                "a libuv message from a test's frame",
                uncaught(listen + "\n" + own),
                None,
            ),
            (
                "a message that only starts like libuv's",
                uncaught("Error: listen EPERM because of policy\n" + core),
                None,
            ),
            (
                "a test's own object coded EPERM",
                uncaught(
                    "Error: could not serve\n" + own.rstrip() + " {\n  code: 'EPERM'\n}"
                ),
                None,
            ),
            (
                "a core error whose message is not libuv's",
                uncaught(
                    "Error: Command failed: EPERM x\n"
                    "    at genericNodeError (node:internal/errors:998:15)\n"
                ),
                None,
            ),
            (
                "a code nested below the object's own properties",
                uncaught(
                    "Error: could not serve\n" + core.rstrip() + " {\n  details: {\n"
                    "    code: 'EPERM'\n  }\n}"
                ),
                None,
            ),
            (
                "a code quoted in a multi-line message",
                uncaught(
                    "Error: rendered wrongly\n  code: 'EPERM',\n"
                    + core.rstrip()
                    + " {\n  code: 'ERR_RENDER'\n}"
                ),
                None,
            ),
            (
                "a stackless libuv error",
                uncaught(f"[Error: {chown}] {{\n  errno: -1,\n  code: 'EPERM',\n}}"),
                f"[Error: {chown}] {{",
            ),
            (
                "a stackless error whose own code is another",
                uncaught(f"[Error: {chown}] {{\n  code: 'ERR_MOCKED'\n}}"),
                None,
            ),
            (
                # A program's own error is its failure, whatever cause it carries.
                "a program's own error carrying a libuv cause",
                uncaught(
                    "Error: could not hand over\n" + own.rstrip() + " {\n"
                    f"  [cause]: Error: {chown}\n"
                    "      at Object.chownSync (node:fs:2132:11) {\n"
                    "    code: 'EPERM'\n  }\n}"
                ),
                None,
            ),
            (
                # A cause is never read: whoever raised the wrapper, its own
                # failure is what the output records.
                "the runtime's own error carrying a libuv cause",
                uncaught(
                    "Error: could not hand over\n" + core.rstrip() + " {\n"
                    f"  [cause]: Error: {chown}\n"
                    "      at Object.chownSync (node:fs:2132:11) {\n"
                    "    code: 'EPERM'\n  }\n}"
                ),
                None,
            ),
            (
                "a libuv error in another property",
                uncaught(
                    "Error: could not serve\n" + own.rstrip() + " {\n  errors: [\n"
                    f"    [Error: {chown}] {{\n      code: 'EPERM'\n    }}\n  ]\n}}"
                ),
                None,
            ),
            ("Node's error printed by another runner", listen + "\n" + core, None),
            (
                "node --test's failing test",
                failing("  " + listen + "\n  " + core),
                listen,
            ),
            (
                "a failing test's error off its place",
                failing("      " + listen + "\n      " + core),
                None,
            ),
            (
                "an assertion before a quoted error",
                failing(
                    "  AssertionError [ERR_ASSERTION]: differs\n  "
                    + core
                    + "  "
                    + listen
                    + "\n  "
                    + core
                ),
                None,
            ),
            (
                "a failing test relayed without its summary entry",
                "✖ listens (3.1ms)\n  " + listen + "\n  " + core,
                None,
            ),
            (
                "another failing test beside a refused one",
                failing("  " + listen + "\n  " + core)
                + "\ntest at t.js:9:1\n✖ totals (0.4ms)\n"
                "  AssertionError [ERR_ASSERTION]: 2 !== 3\n  " + own,
                None,
            ),
            (
                "a failing test whose error is off its place beside a refused one",
                failing("  " + listen + "\n  " + core)
                + "\ntest at t.js:9:1\n✖ totals (0.4ms)\n      "
                + listen
                + "\n",
                None,
            ),
            (
                "a test its refused hook cancelled, printed without a duration",
                "✖ failing tests:\n\ntest at t.js:3:9\n✖ a\n"
                "  'test did not finish before its parent and was cancelled'\n\n"
                "test at t.js:3:1\n✖ suite (1.6ms)\n  " + listen + "\n  " + core,
                listen,
            ),
            (
                "Node's uncaught assertion beside a Python refusal",
                uncaught("AssertionError [ERR_ASSERTION]: 2 !== 3\n" + own)
                + self.TRACEBACK
                + self.EPERM
                + "\n",
                None,
            ),
            (
                # Only the print that ends the output is the process's own death.
                "an uncaught refusal print another print follows",
                uncaught("Error: kill EPERM\n" + core) + uncaught(listen + "\n" + core),
                listen,
            ),
            (
                "an uncaught refusal print product output follows",
                uncaught(listen + "\n" + core)
                + "actual product regression: wrong output\n",
                None,
            ),
            (
                "a pytest refusal before an uncaught one, the first one reported",
                f"E       {self.EPERM}\n\nt.py:2: PermissionError\n"
                + uncaught(listen + "\n" + core),
                self.EPERM,
            ),
            (
                "two refused failing tests, the first one reported",
                failing("  Error: kill EPERM\n  " + core)
                + "\ntest at t.js:9:1\n✖ listens (0.4ms)\n  "
                + listen
                + "\n  "
                + core,
                "Error: kill EPERM",
            ),
            (
                # Node 26 spec: a test file whose module scope was refused. Nothing
                # ties the print to the file's own process, so its entry fails.
                "a test file's entry right after a refused print",
                uncaught(listen + "\n" + core)
                + "✖ server.test.js (160.9ms)\n\n✖ failing tests:\n\n"
                "test at server.test.js:1:1\n✖ server.test.js (160.9ms)\n"
                "  'test failed'\n",
                None,
            ),
            (
                "a test file's entry no refused print of its own precedes",
                failing("  " + listen + "\n  " + core)
                + "\ntest at other.test.js:1:1\n✖ other.test.js (99.1ms)\n"
                "  'test failed'\n",
                None,
            ),
            (
                "a failing entry with a directive after its duration",
                failing("  " + listen + "\n  " + core)
                + "\ntest at t.js:5:1\n✖ known bug (0.1ms) # EXPECTED FAILURE\n"
                "  'test was expected to fail but passed'\n",
                None,
            ),
            (
                "a todo entry beside a refused one",
                failing("  " + listen + "\n  " + core)
                + "\ntest at t.js:5:1\n⚠ later (0.2ms) # TODO\n"
                "  AssertionError [ERR_ASSERTION]: 1 !== 2\n",
                listen,
            ),
            (
                "an entry whose title runs onto a second line",
                failing("  " + listen + "\n  " + core)
                + "\ntest at t.js:6:1\n✖ parses line one\nline two (1.2ms)\n"
                "  AssertionError [ERR_ASSERTION]: 2 !== 3\n",
                None,
            ),
            (
                "a todo entry with a reason, Node 26 and Node 22",
                failing("  " + listen + "\n  " + core)
                + "\ntest at t.js:5:1\n⚠ later (0.2ms) # needs root\n"
                "  AssertionError [ERR_ASSERTION]: 1 !== 2\n"
                "\ntest at t.js:6:1\n✖ sooner (0.2ms) # needs root\n"
                "  AssertionError [ERR_ASSERTION]: 1 !== 2\n",
                listen,
            ),
            (
                "a failing entry whose title holds a directive's words",
                failing("  " + listen + "\n  " + core)
                + "\ntest at t.js:5:1\n✖ keeps a trailing # TODO comment (1.3ms)\n"
                "  AssertionError [ERR_ASSERTION]: 2 !== 3\n",
                None,
            ),
            (
                "an entry whose title runs onto an indented line",
                failing("  " + listen + "\n  " + core)
                + "\ntest at t.js:5:1\n✖ renders the block\n  indented (1.4ms)\n"
                "  AssertionError [ERR_ASSERTION]: 2 !== 3\n",
                None,
            ),
            (
                "an entry whose title starts on its next line",
                failing("  " + listen + "\n  " + core)
                + "\ntest at t.js:5:1\n✖ \n  GIVEN an unpaid invoice\n (1.2ms)\n"
                "  AssertionError [ERR_ASSERTION]: 2 !== 3\n",
                None,
            ),
            (
                "an entry whose title holds a blank line",
                failing("  " + listen + "\n  " + core)
                + "\ntest at t.js:5:1\n✖ renders a paragraph break\n\n"
                "between two blocks (1.385218ms)\n"
                "  AssertionError [ERR_ASSERTION]: 2 !== 3\n",
                None,
            ),
            (
                "a failing entry whose title holds a duration and a reason",
                failing("  " + listen + "\n  " + core) + "\ntest at t.js:5:1\n"
                "✖ debounces keystrokes (300ms) # regression 4121 (1.253793ms)\n"
                "  AssertionError [ERR_ASSERTION]: 2 !== 3\n",
                None,
            ),
            (
                "a failing entry whose title holds Node's own duration form",
                failing("  " + listen + "\n  " + core)
                + "\ntest at t.js:7:1\n✖ retries after (1.5ms) # backoff (2.345ms)\n"
                "  AssertionError [ERR_ASSERTION]: 2 !== 3\n",
                None,
            ),
            (
                "a refused entry whose title holds a duration and a reason",
                "✖ failing tests:\n\ntest at t.js:5:1\n"
                "✖ debounces keystrokes (300ms) # regression 4121 (1.253793ms)\n"
                "  " + listen + "\n  " + core,
                listen,
            ),
            (
                # Node 22: an unawaited subtest, cancelled after it started.
                "a test cancelled after it started, beside a refused one",
                failing("  " + listen + "\n  " + core)
                + "\ntest at t.js:9:3\n✖ adds (0.647603ms)\n"
                "  'test did not finish before its parent and was cancelled'\n",
                None,
            ),
            (
                "a test cancelled before it started, its title ending like a duration",
                "✖ failing tests:\n\ntest at t.js:12:3\n✖ answers within (200ms)\n"
                "  'test did not finish before its parent and was cancelled'\n\n"
                "test at t.js:3:1\n✖ suite (1.6ms)\n  " + listen + "\n  " + core,
                listen,
            ),
            (
                "an entry at a location with a space",
                failing("  " + listen + "\n  " + core)
                + "\ntest at unit tests/b.test.js:3:1\n✖ totals (2.9ms)\n"
                "  AssertionError [ERR_ASSERTION]: 2 !== 3\n",
                None,
            ),
        )

    def tap_cases(self) -> tuple[tuple[str, str, str | None], ...]:
        tap = self.TAP
        refusal = "error: 'listen EPERM: operation not permitted 127.0.0.1'"
        return (
            ("a TAP point's own code", tap, refusal),
            ("a TAP point without its diagnostics", tap.replace("  ---\n", ""), None),
            (
                "a TAP code nested in a value",
                tap.replace("  code: 'EPERM'", "  expected:\n    code: 'EPERM'"),
                None,
            ),
            (
                "a TAP point whose stack starts in Node's core",
                tap.replace(
                    "  ...\n",
                    "  stack: |-\n    process.kill (node:internal/process/per_thread:1)\n"
                    "  ...\n",
                ),
                refusal,
            ),
            (
                "a TAP point whose stack starts in the test",
                tap.replace(
                    "  ...\n",
                    "  stack: |-\n    Object.<anonymous> (/srv/app/test/mocked.test.js:7:5)\n"
                    "    Object.apply (node:internal/test_runner/mock/mock:756:20)\n"
                    "  ...\n",
                ),
                None,
            ),
            (
                "a stackless TAP point holding a plain object",
                "not ok 1 - chown\n  ---\n  error: \"{ code: 'EPERM', syscall: 'chown' }\"\n"
                "  code: 'EPERM'\n  ...\n",
                None,
            ),
            (
                "a TAP point quoted inside another's diagnostics",
                "not ok 1 - renders\n  ---\n  error: 'differs'\n  code: 'ERR_ASSERTION'\n"
                "  expected: |-\n    " + tap.replace("\n", "\n    ") + "\n  ...\n",
                None,
            ),
            ("a passing TAP point", tap.replace("not ok", "ok"), None),
            (
                "a SKIP TAP point",
                tap.replace("listens", "listens # SKIP needs root"),
                None,
            ),
            (
                "a todo TAP point",
                tap.replace("listens", "listens # todo needs root"),
                None,
            ),
            (
                "a failing TAP point beside a refused one",
                tap + "not ok 2 - totals\n  ---\n  error: 'differs'\n"
                "  code: 'ERR_ASSERTION'\n  ...\n",
                None,
            ),
            (
                "a TAP point without diagnostics beside a refused one",
                tap + "not ok 2 - totals\n",
                None,
            ),
            (
                "a todo point failing beside a refused one",
                tap + "not ok 2 - totals # TODO\n  ---\n  error: 'differs'\n  ...\n",
                refusal,
            ),
            (
                "a suite whose refused subtest failed it",
                "".join(f"    {line}\n" for line in tap.splitlines())
                + "not ok 1 - suite\n  ---\n  failureType: 'subtestsFailed'\n"
                "  error: '1 subtest failed'\n  code: 'ERR_TEST_FAILURE'\n  ...\n",
                refusal,
            ),
            (
                "tests their suite's refused hook cancelled before they started",
                "    not ok 1 - a\n      ---\n      duration_ms: 0\n"
                "      failureType: 'cancelledByParent'\n"
                "      error: 'test did not finish before its parent and was"
                " cancelled'\n      code: 'ERR_TEST_FAILURE'\n      ...\n"
                + tap.replace("  code:", "  failureType: 'hookFailed'\n  code:"),
                refusal,
            ),
            (
                # Node 22: a test whose own promise never settled, beside a refusal.
                "a test cancelled after it started",
                tap + "not ok 2 - product emits done\n  ---\n  duration_ms: 4.340436\n"
                "  failureType: 'cancelledByParent'\n  error: 'Promise resolution is"
                " still pending but the event loop has already resolved'\n"
                "  code: 'ERR_TEST_FAILURE'\n  ...\n",
                None,
            ),
            (
                "a derived failure type nested in a value",
                tap + "not ok 2 - totals\n  ---\n  error: 'differs'\n"
                "  expected:\n    failureType: 'subtestsFailed'\n  ...\n",
                None,
            ),
            (
                "an error key without a value beside a refused point",
                tap + "not ok 2 - totals\n  ---\n  error:\n  code: 'ERR_TEST_FAILURE'\n"
                "  ...\n",
                None,
            ),
            (
                "two refused points, the first one reported",
                tap
                + "not ok 2 - chowns\n  ---\n  error: 'EPERM: operation not permitted,"
                " chown ''owned.txt'''\n  code: 'EPERM'\n  ...\n",
                refusal,
            ),
        )

    def test_a_closing_report_is_the_death_only_of_a_process_that_exited_1(
        self,
    ) -> None:
        traceback = 'Traceback (most recent call last):\n  File "t.py", line 1\n'
        eperm = "PermissionError: [Errno 1] Operation not permitted"
        closing = traceback + eperm + "\n"
        framed = (
            "=" * 20
            + " FAILURES "
            + "=" * 20
            + "\n"
            + "_" * 20
            + " test_kill "
            + "_" * 20
            + "\n"
            + closing
            + "=" * 20
            + " 1 failed in 0.02s "
            + "=" * 20
            + "\n"
        )
        for returncode, output, record in (
            (1, closing, eperm),
            (-9, closing, None),
            (2, closing, None),
            (75, closing, None),
            (2, framed, eperm),
            (-15, framed, eperm),
        ):
            with self.subTest(returncode=returncode, framed=output == framed):
                self.assertEqual(
                    subject.environment_refusal(output, returncode), record
                )

    def test_every_condition_decides_on_its_own(self) -> None:
        for name, output, record in (
            *self.python_cases(),
            *self.node_cases(),
            *self.tap_cases(),
        ):
            with self.subTest(name=name):
                self.assertEqual(subject.environment_refusal(output), record)


class CommandLineTests(WriterChecksCase):
    def test_the_command_line_a_brief_hands_out_refuses_in_a_real_process(
        self,
    ) -> None:
        completed = subprocess.run(
            [sys.executable, str(TOOL), "--ledger", str(self.ledger), "run"]
            + ["--family", "api-server", "--requires", "loopback-listen", "--"]
            + [sys.executable, str(self.check), str(self.starts)],
            capture_output=True,
            text=True,
            env=self.sandboxed,
            timeout=120,
            check=False,
        )
        self.assertEqual(completed.returncode, subject.PENDING_EXIT, completed.stderr)
        self.assertEqual(self.started(), 0)
        self.assertEqual([item["family"] for item in self.pending()], ["api-server"])

    def test_the_reviewed_quoted_refusal_fails_in_a_real_process(self) -> None:
        # The reviewed reproduction's argv: it exited 75 and cut its family.
        runner = [sys.executable, str(TOOL), "--ledger", str(self.ledger), "run"]
        family = ["--family", "permission-tests", "--", sys.executable, "-c"]
        exits, outputs = [], []
        for program in (
            "raise AssertionError(\"expected '[Errno 1] Operation not permitted' "
            "but got 'OK'\")",
            "print('CHECK DID RUN')",
        ):
            completed = subprocess.run(
                [*runner, *family, program],
                capture_output=True,
                text=True,
                timeout=120,
                check=False,
            )
            exits.append(completed.returncode)
            outputs.append(completed.stdout.splitlines()[0])
        self.assertEqual(exits, [1, 0])
        self.assertEqual(outputs[1], "CHECK DID RUN")
        self.assertEqual(self.pending(), [])

    @unittest.skipIf(os.geteuid() == 0, "root is never refused signal 0 to pid 1")
    def test_the_reviewed_residual_failures_fail_in_a_real_process(self) -> None:
        # The 8d48353a review's two programs, verbatim: each exited 75 and cut
        # its family, so the next check of that family never ran.
        handled = (
            "import os,traceback\ntry:\n os.kill(1,0)\nexcept PermissionError:\n"
            ' traceback.print_exc()\nraise AssertionError("actual product'
            ' regression: 2 != 3")'
        )
        quoted = (
            "raise AssertionError('expected output:\\nTraceback (most recent call"
            ' last):\\n  File "queried_tool.py", line 9, in <module>\\n    os.kill(1,'
            " 0)\\nPermissionError: [Errno 1] Operation not permitted\\nbut got OK')"
        )
        for number, program in enumerate((handled, quoted)):
            with self.subTest(number=number):
                self.ledger = self.scratch / "ledger" / f"residual-{number}.jsonl"
                runner = [sys.executable, str(TOOL), "--ledger", str(self.ledger)]
                family = ["run", "--family", "product-tests", "--", sys.executable]
                exits, statuses = [], []
                for check in (program, "print('CHECK DID RUN')"):
                    completed = subprocess.run(
                        [*runner, *family, "-c", check],
                        capture_output=True,
                        text=True,
                        timeout=120,
                        check=False,
                    )
                    exits.append(completed.returncode)
                    statuses += [
                        line[:47]
                        for line in completed.stdout.splitlines()
                        if line.startswith("writer-check ")
                    ]
                self.assertEqual(exits, [1, 0])
                self.assertEqual(
                    statuses,
                    [
                        "writer-check failed: family product-tests exite",
                        "writer-check ran: family product-tests, 1 of 1 ",
                    ],
                )
                with subject._locked(self.ledger) as descriptor:
                    events = [event["event"] for event in subject._events(descriptor)]
                self.assertEqual(events, ["ran", "ran"])

    @unittest.skipIf(os.geteuid() == 0, "root is never refused signal 0 to pid 1")
    @unittest.skipUnless(shutil.which("node"), "node is not installed here")
    def test_the_remaining_reviewed_failures_fail_in_a_real_process(self) -> None:
        # The d6425093 review's two programs, verbatim: a refusal the program
        # handled and printed before it failed for its own reason. Each exited
        # 75 and cut its family.
        programs = (
            [
                sys.executable,
                "-c",
                'import os,sys,traceback\ntry:\n os.kill(1,0)\nexcept PermissionError:\n traceback.print_exc()\nsys.exit("actual product regression: wrong output")',
            ],
            [
                "node",
                "-e",
                "let handled; try { process.kill(1,0) } catch(e) { handled=e }\nconst produced=1; if (produced!==2) throw new Error('actual product regression: produced 1 instead of 2', {cause:handled})",
            ],
            # A refusal CPython ignored at exit, and one a thread died of, each
            # ending the output of a process that failed for its own reason.
            [
                sys.executable,
                "-c",
                'import atexit,os,sys\natexit.register(lambda: os.kill(1,0))\nsys.exit("actual product regression: wrong output")',
            ],
            [
                sys.executable,
                "-c",
                'import os,sys,threading\nprint("wrong output", flush=True)\nt=threading.Thread(target=lambda: os.kill(1,0))\nt.start(); t.join()\nsys.exit(1)',
            ],
            # A refusal a finalizer raised at exit, and one asyncio's handler
            # logged for a task never retrieved, after the program's own failure.
            [
                sys.executable,
                "-c",
                'import os,sys,weakref\nclass R: pass\nr=R()\nweakref.finalize(r, os.kill, 1, 0)\nsys.exit("actual product regression: wrong output")',
            ],
            [
                sys.executable,
                "-c",
                'import asyncio,os,sys\nkept=[]\nasync def kill(): os.kill(1,0)\nasync def main():\n kept.append(asyncio.ensure_future(kill())); await asyncio.sleep(0.05)\nasyncio.run(main())\nsys.exit("actual product regression: wrong output")',
            ],
            # A refusal handled and printed by a process a signal then killed:
            # its exit is not that of a process that died of the refusal.
            [
                sys.executable,
                "-c",
                "import os,signal,traceback\ntry:\n os.kill(1,0)\nexcept PermissionError:\n traceback.print_exc()\nos.kill(os.getpid(), signal.SIGKILL)",
            ],
        )
        for number, argv in enumerate(programs):
            # The writer returns the check's own status: SIGKILL's -9 as 247.
            failed = 247 if "SIGKILL" in argv[-1] else 1
            with self.subTest(number=number):
                self.ledger = self.scratch / "ledger" / f"remaining-{number}.jsonl"
                runner = [sys.executable, str(TOOL), "--ledger", str(self.ledger)]
                family = ["run", "--family", "product-tests", "--"]
                exits, statuses = [], []
                for check in (argv, [sys.executable, "-c", "print('CHECK DID RUN')"]):
                    completed = subprocess.run(
                        [*runner, *family, *check],
                        capture_output=True,
                        text=True,
                        timeout=120,
                        check=False,
                    )
                    exits.append(completed.returncode)
                    statuses += [
                        line[:47]
                        for line in completed.stdout.splitlines()
                        if line.startswith("writer-check ")
                    ]
                self.assertEqual(exits, [failed, 0])
                self.assertEqual(
                    statuses,
                    [
                        "writer-check failed: family product-tests exite",
                        "writer-check ran: family product-tests, 1 of 1 ",
                    ],
                )


class LedgerSafetyTests(WriterChecksCase):
    def test_a_ledger_it_cannot_own_refuses_before_any_check(self) -> None:
        target = self.scratch / "elsewhere"
        target.mkdir()
        self.ledger.parent.symlink_to(target, target_is_directory=True)
        refused = self.server_check("api-server")
        self.assertEqual(refused.returncode, 2)
        self.assertEqual(refused.stderr[:15], "WRITER_CHECKS: ")
        self.assertEqual(self.started(), 0)

    def test_every_prepared_run_gets_its_own_ledger(self) -> None:
        first = Path("/records/run-1/briefs/agent2-workstream-B.brief.txt")
        relaunch = Path("/records/run-2/briefs/agent2-workstream-B.brief.txt")
        other_guide = Path("/records/other/briefs/agent2-workstream-B.brief.txt")
        with mock.patch.dict(os.environ, {"TMPDIR": str(self.scratch)}, clear=True):
            paths = {
                subject.ledger_path(brief, "Agent 2")
                for brief in (first, relaunch, other_guide)
            }
            self.assertEqual(
                subject.ledger_path(first, "Agent 2"),
                subject.ledger_path(first, "Agent 2"),
            )
        self.assertEqual(len(paths), 3)
        self.assertEqual(
            {path.parent for path in paths}, {Path("/tmp/plumbrule-writer-checks")}
        )

    def test_absolute_override_moves_the_ledger(self) -> None:
        brief = self.scratch / "writer.brief.txt"
        destination = self.scratch / "writer-ledgers"
        with mock.patch.dict(os.environ, {}, clear=True):
            default = subject.ledger_path(brief, "Agent 2")
        with mock.patch.dict(
            os.environ, {"PLUMBRULE_WRITER_CHECKS_DIR": str(destination)}
        ):
            self.assertEqual(
                subject.ledger_path(brief, "Agent 2"), destination / default.name
            )

    def test_existing_ledgers_take_precedence_including_native_admission(self) -> None:
        legacy = self.scratch / "legacy"
        legacy.mkdir()
        destination = self.scratch / "writer-ledgers"
        for suffix in (".jsonl", ".start-native.jsonl"):
            with (
                self.subTest(suffix=suffix),
                mock.patch.object(subject, "LEDGER_ROOT", legacy),
            ):
                brief = self.scratch / f"writer{suffix}.brief.txt"
                with mock.patch.dict(os.environ, {}, clear=True):
                    existing = subject.ledger_path(brief, "Agent 2").with_suffix(suffix)
                with mock.patch.dict(
                    os.environ, {"PLUMBRULE_WRITER_CHECKS_DIR": str(destination)}
                ):
                    self.assertEqual(
                        subject.ledger_path(brief, "Agent 2").with_suffix(suffix),
                        destination / existing.name,
                    )
                    existing.write_text('{"legacy": true}\n', encoding="utf-8")
                    selected = subject.ledger_path(brief, "Agent 2").with_suffix(suffix)
                    self.assertEqual(selected, existing)
                    self.assertEqual(
                        selected.read_text(encoding="utf-8"), '{"legacy": true}\n'
                    )

    def test_relative_override_names_the_environment_variable(self) -> None:
        with (
            mock.patch.dict(os.environ, {"PLUMBRULE_WRITER_CHECKS_DIR": "relative"}),
            self.assertRaisesRegex(ValueError, "PLUMBRULE_WRITER_CHECKS_DIR"),
        ):
            subject.ledger_path(self.scratch / "writer.brief.txt", "Agent 2")


class CorpusLedgerTests(WriterChecksCase):
    def test_run_records_the_commit_it_measured(self) -> None:
        result = self.writer(
            "run", "--family", "commit-record", "--", sys.executable, "-c", "pass"
        )
        self.assertEqual(result.returncode, 0, result.stdout)
        with subject._locked(self.ledger) as descriptor:
            (row,) = subject._events(descriptor)
        self.assertEqual(row["commit"], subject._head_commit())

    def test_corpus_normalisation_accepts_only_the_complete_command(self) -> None:
        expected = ["python3", "-m", "unittest", "tests.test_lightweight_contract"]
        admitted = (
            ["timeout", "1800", *expected],
            ["env", "TMPDIR=/x", *expected],
            ["TMPDIR=/x", *expected],
        )
        for command in admitted:
            with self.subTest(command=command):
                self.assertTrue(subject.normalise_corpus_command(command, expected))
        refused = (
            ["LIFECYCLE_GATE_SCOPE=staged", *expected],
            ["python3", "-m", "unittest", "-k", "x", expected[-1]],
            ["python3", "-m", "unittest", "tests.test_writer_checks"],
            ["timeout", "1800"],
        )
        for command in refused:
            with self.subTest(command=command):
                self.assertFalse(subject.normalise_corpus_command(command, expected))

    def test_corpus_record_uses_ledger_command_directory_and_commit(self) -> None:
        brief = self.scratch / "executor-brief.md"
        brief.write_text(
            "## Test scope\n```json\n"
            + json.dumps({"checks_ledger": str(self.ledger)})
            + "\n```\n",
            encoding="utf-8",
        )
        expected = ["python3", "-m", "unittest", "tests.test_lightweight_contract"]
        row = {
            "event": "ran",
            "command": ["timeout", "1800", *expected],
            "cwd": str(ROOT),
            "commit": subject._head_commit(),
            "exit": 0,
        }
        self.ledger.parent.mkdir(parents=True, exist_ok=True)
        self.ledger.write_text(json.dumps(row) + "\n", encoding="utf-8")
        self.assertTrue(
            subject.corpus_check_record(brief, ROOT, row["commit"], expected)
        )

        for field, value in (
            ("command", ["python3", "-m", "unittest", "-k", "x", expected[-1]]),
            ("command", ["python3", "-m", "unittest", "tests.test_writer_checks"]),
            ("cwd", str(self.scratch)),
            ("cwd", ""),
            ("commit", "0" * 40),
            ("exit", 1),
        ):
            with self.subTest(field=field, value=value):
                invalid = {**row, field: value}
                self.ledger.write_text(json.dumps(invalid) + "\n", encoding="utf-8")
                self.assertFalse(
                    subject.corpus_check_record(brief, ROOT, row["commit"], expected)
                )

    def test_an_untrusted_ledger_path_is_not_admitted(self) -> None:
        target = self.scratch / "ledger-target"
        target.mkdir()
        (target / "records.jsonl").write_text("{}\n", encoding="utf-8")
        parent = self.scratch / "ledger-link"
        parent.symlink_to(target, target_is_directory=True)
        brief = self.scratch / "unsafe-brief.md"
        brief.write_text(
            "## Test scope\n```json\n"
            + json.dumps({"checks_ledger": str(parent / "records.jsonl")})
            + "\n```\n",
            encoding="utf-8",
        )
        self.assertFalse(
            subject.corpus_check_record(
                brief,
                ROOT,
                subject._head_commit(),
                ["python3", "-m", "unittest", "tests.test_lightweight_contract"],
            )
        )

    def test_writer_check_uses_ignored_worktree_scratch_as_tmpdir(self) -> None:
        from tools import evidence_retention

        repo = self.scratch / "repo"
        repo.mkdir()
        for cmd in (
            ["git", "init", "-q"],
            ["git", "config", "user.email", "test@example.com"],
            ["git", "config", "user.name", "Test"],
        ):
            subprocess.run(cmd, cwd=repo, check=True)
        (repo / "README.md").write_text("hi\n", encoding="utf-8")
        subprocess.run(["git", "add", "README.md"], cwd=repo, check=True)
        subprocess.run(["git", "commit", "-qm", "init"], cwd=repo, check=True)

        wt = self.scratch / "wt"
        subprocess.run(
            ["git", "worktree", "add", "-q", "--detach", str(wt), "HEAD"],
            cwd=repo,
            check=True,
        )
        scratch = evidence_retention.provision_writer_scratch(wt)
        self.assertTrue(scratch.is_dir())
        self.assertTrue(scratch.resolve().is_relative_to(wt.resolve()))

        out = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools/writer_checks.py"),
                "--ledger",
                str(self.ledger),
                "run",
                "--family",
                "scratch",
                "--",
                sys.executable,
                "-c",
                "import tempfile; print(tempfile.gettempdir())",
            ],
            cwd=wt,
            capture_output=True,
            text=True,
            env={**os.environ, "TMPDIR": str(wt)},
            check=True,
        )
        observed = Path(out.stdout.splitlines()[0]).resolve()
        self.assertEqual(observed, scratch.resolve())
        ignored = subprocess.run(
            ["git", "-C", str(wt), "check-ignore", "-q", str(observed)],
            check=False,
        )
        self.assertEqual(ignored.returncode, 0)
        status = subprocess.run(
            ["git", "-C", str(wt), "status", "--porcelain"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(status.stdout, "")


class ExternalWriterTmpdirTests(WriterChecksCase):
    def _repository(self, name: str, *, ignore_scratch: bool = True) -> Path:
        repo = self.scratch / name
        repo.mkdir()
        for command in (
            ["git", "init", "-q"],
            ["git", "config", "user.email", "test@example.com"],
            ["git", "config", "user.name", "Test"],
        ):
            subprocess.run(command, cwd=repo, check=True)
        (repo / "README.md").write_text("hi\n", encoding="utf-8")
        if ignore_scratch:
            (repo / ".gitignore").write_text(
                ".plumbrule/tmp.noindex/\n", encoding="utf-8"
            )
        subprocess.run(["git", "add", "."], cwd=repo, check=True)
        subprocess.run(["git", "commit", "-qm", "init"], cwd=repo, check=True)
        return repo

    def _check_tmpdir(
        self,
        repo: Path,
        temp_root: Path,
        *,
        inherit_tmpdir: bool,
        unwritable: bool = False,
    ) -> str:
        observed = self.scratch / f"{repo.name}-tmpdir"
        environment = dict(os.environ)
        environment.pop("TMPDIR", None)
        if inherit_tmpdir:
            environment["TMPDIR"] = str(temp_root)
        previous = Path.cwd()
        try:
            os.chdir(repo)
            with contextlib.ExitStack() as stack:
                stack.enter_context(
                    mock.patch.dict(os.environ, environment, clear=True)
                )
                stack.enter_context(
                    mock.patch.object(
                        subject.tempfile, "gettempdir", return_value=str(temp_root)
                    )
                )
                stack.enter_context(redirect_stdout(io.StringIO()))
                if unwritable:
                    stack.enter_context(
                        mock.patch.object(
                            subject.tempfile,
                            "NamedTemporaryFile",
                            side_effect=PermissionError("read-only temp directory"),
                        )
                    )
                self.assertEqual(
                    subject.run_check(
                        self.ledger,
                        family=repo.name,
                        command=[
                            sys.executable,
                            "-c",
                            "import os,sys; open(sys.argv[1], 'w').write(os.environ.get('TMPDIR', 'unset'))",
                            str(observed),
                        ],
                    ),
                    0,
                )
        finally:
            os.chdir(previous)
        return observed.read_text(encoding="utf-8")

    def test_prefers_a_writable_temp_directory_outside_the_repository(self) -> None:
        repo = self._repository("external")
        temp_root = self.scratch / "external-temp"
        temp_root.mkdir()
        self.assertEqual(
            self._check_tmpdir(repo, temp_root, inherit_tmpdir=True),
            str(
                temp_root
                / "plumbrule-writer"
                / hashlib.sha256(str(repo).encode()).hexdigest()[:16]
            ),
        )

    def test_an_unwritable_external_temp_root_falls_back_to_writer_scratch(
        self,
    ) -> None:
        repo = self._repository("unusable")
        temp_root = self.scratch / "unwritable-temp"
        temp_root.mkdir()
        self.assertEqual(
            self._check_tmpdir(repo, temp_root, inherit_tmpdir=True, unwritable=True),
            str(repo / subject.WRITER_SCRATCH_REL),
        )

    def test_a_temp_root_inside_the_repository_falls_back_to_writer_scratch(
        self,
    ) -> None:
        repo = self._repository("internal")
        temp_root = repo / "tmp"
        temp_root.mkdir()
        self.assertEqual(
            self._check_tmpdir(repo, temp_root, inherit_tmpdir=True),
            str(repo / subject.WRITER_SCRATCH_REL),
        )

    def test_no_external_temp_and_unignored_scratch_leave_tmpdir_unset(self) -> None:
        repo = self._repository("unignored", ignore_scratch=False)
        temp_root = self.scratch / "not-a-directory"
        temp_root.write_text("file\n", encoding="utf-8")
        self.assertEqual(
            self._check_tmpdir(repo, temp_root, inherit_tmpdir=False),
            "unset",
        )


class PerWorktreeWriterTmpdirTests(WriterChecksCase):
    def test_distinct_toplevels_get_distinct_temp_directories(self) -> None:
        first = self.scratch / "repo-a"
        second = self.scratch / "repo-b"
        first.mkdir()
        second.mkdir()
        self.assertNotEqual(
            subject._external_writer_tmpdir(first),
            subject._external_writer_tmpdir(second),
        )

    def test_one_toplevel_gets_the_same_temp_directory_each_time(self) -> None:
        toplevel = self.scratch / "repo"
        toplevel.mkdir()
        self.assertEqual(
            subject._external_writer_tmpdir(toplevel),
            subject._external_writer_tmpdir(toplevel),
        )

    def test_temp_directory_name_uses_the_first_16_sha256_digits(self) -> None:
        toplevel = self.scratch / "repo"
        toplevel.mkdir()
        tmpdir = subject._external_writer_tmpdir(toplevel)
        self.assertIsNotNone(tmpdir)
        assert tmpdir is not None
        self.assertEqual(
            (tmpdir.name, tmpdir.parent.name),
            (
                hashlib.sha256(str(toplevel).encode()).hexdigest()[:16],
                "plumbrule-writer",
            ),
        )


if __name__ == "__main__":  # pragma: no cover - direct invocation
    unittest.main()
