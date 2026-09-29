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
import io
import json
import os
import shlex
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
        paths = {
            subject.ledger_path(brief, "Agent 2")
            for brief in (first, relaunch, other_guide)
        }
        self.assertEqual(len(paths), 3)
        self.assertEqual(
            subject.ledger_path(first, "Agent 2"),
            subject.ledger_path(first, "Agent 2"),
        )
        self.assertEqual(
            {path.parent for path in paths}, {Path("/tmp/plumbrule-writer-checks")}
        )


if __name__ == "__main__":  # pragma: no cover - direct invocation
    unittest.main()
