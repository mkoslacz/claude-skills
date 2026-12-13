from __future__ import annotations

import hashlib
import json
import os
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests import test_wave_driver as wave_driver_tests
from tests.test_wave_driver import (
    GUIDE_PATH,
    drive,
    git,
    launcher_receipt,
    launch_entries,
    stage_task,
)
from tools import wave_driver as subject


class WaveDriverRouteTests(unittest.TestCase):
    def test_verified_native_binding_only_blocks_the_unfinished_card(self) -> None:
        from tests.test_codex_native_flow import NativeFlowTests

        fixture = self.fixture(NativeFlowTests)
        fixture.setup_guide(["standard", "standard"], grouped=True)
        launch = fixture.prepare()
        call = fixture.calls[0]
        child = fixture.fake_spawn(
            call,
            final_message="IMPL-2: OK\ncat: f1.py: EPERM\nTerminal state: blocked",
        )
        fixture.bind(call, child)
        failed, denied = subject._worker_failures([("one", launch)], fixture.root)
        self.assertEqual(["IMPL-1"], failed)
        self.assertEqual({"IMPL-1": {"operation": "cat", "path": "f1.py"}}, denied)
        run = Path(launch["run_dir"])
        original = json.loads(Path(launch["launch_input"]).read_text())
        subject._write_close_round_record(
            run,
            1,
            {
                "command": "close-round",
                "status": "blocked",
                "guide": original["guide"],
                "wave": 1,
                "run_id": run.name,
                "base": original["base"],
                "worker_environment_refusals": denied,
            },
            (),
        )
        (run / subject.CLOSE_ROUND_DIRNAME).mkdir()
        args = subject._worker_redispatch_arguments(run, original, recovery=True)
        command = [
            "prepare",
            original["guide"],
            "1",
            original["base"],
            "--root",
            str(fixture.root),
            "--records-root",
            str(run.parent),
            *args,
        ]
        self.assertEqual(2, drive(*command)[0])
        code, out, err = drive(*command, "--cards", "IMPL-1")
        self.assertEqual(0, code, err)
        continued = json.loads(Path(out.strip()).read_text())
        self.assertEqual(["IMPL-1"], continued["agents"][0]["cards"])
        child.unlink()
        with self.assertRaisesRegex(ValueError, "CODEX_NATIVE_EVIDENCE"):
            subject._extract_native_return_text(Path(call["record"]))

    def test_worker_read_denials_require_a_read_diagnostic_and_a_path(self) -> None:
        for diagnostic in (
            "PermissionError: [Errno 1] Operation not permitted: 'src'",
            "ls: src: Operation not permitted",
            "cat: src/a.py: EPERM",
            "open 'src/a.py': Operation not permitted",
            "open('src/a.py', 'r'): EPERM",
            "open('src/a.py', O_RDONLY): Operation not permitted",
            'os.open("src/a.py", os.O_RDONLY): EPERM',
            "os.listdir('src'): EPERM",
            "ls: cannot open directory 'src': Operation not permitted",
            "Error: EPERM: operation not permitted, scandir 'src'",
            "EPERM: operation not permitted, open 'src/a.py'",
        ):
            with self.subTest(diagnostic=diagnostic):
                self.assertTrue(subject.classify_worker_sandbox_eperm(diagnostic))
                self.assertFalse(
                    subject.classify_worker_sandbox_eperm(f"quoted: {diagnostic}")
                )
        for message in (
            "ls: src: OK",
            "open 'src/a.py': OK",
            "PermissionError: [Errno 13] Permission denied: 'src'",
            "AssertionError: expected 1",
            "SyntaxError: invalid syntax",
            "FAILED tests/test_example.py",
            "write: src/a.py: EPERM",
            "open('src/a.py', 'w')\nPermissionError: [Errno 1] Operation not permitted: 'src/a.py'",
            "os.truncate('src/a.py', 0)\nPermissionError: [Errno 1] Operation not permitted: 'src/a.py'",
            "    os.truncate('src/a.py', 0)\n    ^^^^^^^^^^^^^^^^^^^^^^^^^^\nPermissionError: [Errno 1] Operation not permitted: 'src/a.py'",
            "open('src/a.py', 'r+'): EPERM",
            "open('src/a.py', O_WRONLY): Operation not permitted",
            "Path('src/a.py').unlink()\nPermissionError: [Errno 1] Operation not permitted: 'src/a.py'",
            "mkdir: src: Operation not permitted",
            "EPERM: operation not permitted, unlink 'src'",
            "Example: ls: src: EPERM",
            "Example:\n    ls: src: EPERM",
            "Example:\n\n    cat: src/a.py: EPERM",
            "Example:\n```\nls: src: EPERM\n```",
            "`ls: src: EPERM`",
            "open: EPERM",
        ):
            with self.subTest(message=message):
                self.assertFalse(subject.classify_worker_sandbox_eperm(message))

    def test_worker_denial_is_local_to_the_failed_read(self) -> None:
        for operation, line in (
            ("cat", "cat: src/a.py: EPERM"),
            ("open", "open('src/a.py', 'rb'): EPERM"),
        ):
            diagnostic = f"Updated write() tests\n{line}\nUnrelated write() note"
            self.assertTrue(subject.classify_worker_sandbox_eperm(diagnostic))
            self.assertEqual(subject._read_denial(diagnostic), (operation, "src/a.py"))

    def test_worker_traceback_respects_the_failed_operation(self) -> None:
        error = "PermissionError: [Errno 1] Operation not permitted: 'src/a.py'"
        header = 'Traceback (most recent call last):\n  File "worker.py", line 7\n'
        for operation in (
            "path.open(mode='w')",
            "with Path('src/a.py').open('wb') as out:",
            "path.open('ab')",
            "path.open('xt')",
            "path.open('rb+')",
            "path.open(mode = 'r+b')",
            "open('src/a.py', mode='a+')",
            "self.fp = open(Path('src/a.py'), 'wb')",
            "os.open('src/a.py', os.O_CLOEXEC | os.O_RDWR)",
        ):
            with self.subTest(operation=operation):
                self.assertFalse(
                    subject.classify_worker_sandbox_eperm(f"{operation}\n{error}")
                )
                trace = (
                    f"{header}    {operation}\n    ^^^^^\n"
                    '  File "pathlib.py", line 88\n    return io.open(self, mode)\n'
                )
                self.assertFalse(subject.classify_worker_sandbox_eperm(trace + error))
                self.assertTrue(
                    subject.classify_worker_sandbox_eperm(trace + header + error)
                )
        for context in (
            "path.open(mode='rb')",
            "with path.open('r') as src:",
            "Updated write() tests",
            "Note: path.open('w') succeeded",
            "path.write_text('done')\n\n",
        ):
            with self.subTest(context=context):
                self.assertTrue(
                    subject.classify_worker_sandbox_eperm(f"{context}\n{error}")
                )

    def test_only_read_flags_and_unquoted_diagnostics_select_recovery(self) -> None:
        for flags in (
            "O_CLOEXEC | O_RDONLY",
            "os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK",
        ):
            diagnostic = f"os.open('src/a.py', {flags}): Operation not permitted"
            self.assertEqual(subject._read_denial(diagnostic), ("open", "src/a.py"))
        for flags in (
            "O_WRONLY",
            "os.O_RDWR",
            "O_CREAT",
            "O_TRUNC",
            "O_APPEND",
            "UNKNOWN",
        ):
            self.assertIsNone(
                subject._read_denial(f"open('src/a.py', O_RDONLY | {flags}): EPERM")
            )
        for example in (
            "Example:\n    ls: src: EPERM\n\n    cat: src/b.py: EPERM",
            "Sample:\nls: src: EPERM\ncat: src/b.py: EPERM",
            "Quoted:\n    Traceback (most recent call last):\n"
            "    PermissionError: [Errno 1] Operation not permitted: 'src'",
        ):
            with self.subTest(example=example):
                self.assertIsNone(subject._read_denial(example))
                self.assertEqual(
                    subject._read_denial(example + "\n\ncat: src/a.py: EPERM"),
                    ("cat", "src/a.py"),
                )

    def test_open_diagnostics_and_tracebacks_share_access_rules(self) -> None:
        path = "src/a, b.py"
        error = f"PermissionError: [Errno 1] Operation not permitted: {path!r}"
        for read, operations in (
            (
                True,
                (
                    "open(PATH)",
                    "open(PATH, opener=None)",
                    "open(file=PATH, encoding='utf-8', newline='', errors='replace')",
                    "open(PATH, 'r', -1, 'utf-8')",
                    "io.open(mode='rt', file=PATH, buffering=1)",
                    "builtins.open(PATH, mode='rb')",
                    "Path(PATH).open(encoding='utf-8')",
                    "Path.open(Path(PATH), 'br')",
                    "pathlib.Path(PATH).read_text(encoding='utf-8')",
                    "Path(PATH).read_bytes()",
                    "os.open(PATH, 0)",
                    "os.open(PATH, flags=os.O_RDONLY)",
                    "os.open(path=PATH, flags=0 | os.O_CLOEXEC, mode=0o600)",
                    "os.open(PATH, (os.O_RDONLY | os.O_NOFOLLOW) | 0, 0o644)",
                    f"os.open(PATH, {os.O_CLOEXEC})",
                    "os.open(PATH, os.O_DIRECTORY)",
                ),
            ),
            (
                False,
                (
                    "open(PATH, mode='w', encoding='utf-8')",
                    "open(PATH, mode='r+')",
                    "open(PATH, mode=0)",
                    "open(PATH, mode=opaque)",
                    "open(PATH, opener=custom_open)",
                    "io.open(PATH, 'rb', -1, None, None, None, True, callback)",
                    "open(PATH, **options)",
                    "open(PATH, 'r', mode='w')",
                    "io.open(PATH, os.O_RDONLY)",
                    "Path(PATH).open(mode='x')",
                    "Path(PATH).open(0)",
                    "os.open(PATH, 'r')",
                    "os.open(PATH)",
                    "os.open(PATH, 1)",
                    "os.open(PATH, flags=2)",
                    "os.open(PATH, flags=0 | os.O_APPEND)",
                    "os.open(PATH, flags=os.O_RDONLY | os.O_TRUNC)",
                    "os.open(PATH, os.O_CREAT | 0, 0o600)",
                    "os.open(PATH, os.O_CLOEXEC | 1)",
                    f"os.open(PATH, {os.O_CLOEXEC | os.O_RDWR})",
                    f"os.open(PATH, {os.O_CREAT | os.O_RDONLY})",
                    "os.open(PATH, flags)",
                    "os.open(PATH, flags=os.O_RDONLY | unknown())",
                    "os.open(PATH, other.O_RDONLY)",
                    "os.open(PATH, os.O_RDONLY & os.O_CLOEXEC)",
                ),
            ),
        ):
            for template in operations:
                operation = template.replace("PATH", repr(path))
                with self.subTest(operation=operation):
                    direct = f"{operation}: EPERM"
                    denied = subject._read_denial(direct)
                    self.assertEqual(
                        denied[1] if denied else None, path if read else None
                    )
                    self.assertFalse(
                        subject.classify_worker_sandbox_eperm(f"quoted: {direct}")
                    )
                    self.assertFalse(
                        subject.classify_worker_sandbox_eperm(f"{operation}: OK")
                    )
                    self.assertEqual(
                        subject.classify_worker_sandbox_eperm(f"{operation}\n{error}"),
                        read,
                    )

    def test_direct_open_and_directory_paths(self) -> None:
        for name in ("listdir", "scandir"):
            for argument in ("src", "'src'", "path='src'"):
                self.assertEqual(
                    subject._read_denial(f"os.{name}({argument}): EPERM"),
                    (name, "src"),
                )
            self.assertIsNone(subject._read_denial(f"os.{name}(path=lookup()): EPERM"))
            self.assertIsNone(
                subject._read_denial(f"os.{name}('src', path='other'): EPERM")
            )
        for path in ("src/a.py", "./src/a.py", "/root/src/a.py"):
            self.assertEqual(
                subject._read_denial(f"open({path}, O_RDONLY): EPERM"), ("open", path)
            )
            self.assertIsNone(subject._read_denial(f"open({path}, O_WRONLY): EPERM"))

    def test_traceback_locations_and_chained_receivers(self) -> None:
        header = 'Traceback (most recent call last):\n  File "job.py", line 7\n'
        error = "PermissionError: [Errno 1] Operation not permitted: 'src/a.py'"
        library = '  File "pathlib.py", line 88\n    return io.open(self, mode)\n'
        for read, operations in (
            (
                True,
                (
                    "data = open('src/a.py').read().replace('a', 'b')",
                    "return files[0].read_text().strip().replace('a', 'b')",
                    "files[0].open('rb').read()",
                    "factories[0]().open('rb').read()",
                    "paths['src'].open(mode='r')",
                    "os.listdir('src/a.py')",
                    "open('src/a.py', 'rb').read().replace(b'w', b'x')",
                    "os.open('src/a.py', os.O_RDONLY | os.O_CLOEXEC)",
                    "with open('src/a.py', encoding='utf-8') as src:",
                ),
            ),
            (
                False,
                (
                    "files[0].open('wb')",
                    "paths['dst'].open(mode='r+b')",
                    "self.files[0].write_text('done')",
                    "files[0].write_bytes(data)",
                    "files[0].replace('other')",
                    "with files[i].open('a') as out:",
                    "return get_file().open('x')",
                    "self.files[i] = io.open('src/a.py', 'w+')",
                    "os.open('src/a.py', flags=os.O_CREAT | os.O_RDONLY)",
                ),
            ),
        ):
            for operation in operations:
                for marker in ("", "    ~~~~~~~~~~^^^^^^^\n"):
                    trace = f"{header}    {operation}\n{marker}"
                    with self.subTest(operation=operation, marker=marker):
                        for frames in ("", library, library + marker):
                            self.assertEqual(
                                subject.classify_worker_sandbox_eperm(
                                    trace + frames + error
                                ),
                                read,
                            )
                        self.assertTrue(
                            subject.classify_worker_sandbox_eperm(
                                trace + header + error
                            )
                        )

    def test_multiline_mode_stays_bound_to_the_frame_across_markers(self) -> None:
        for mode, read in (("wb", False), ("r+", False), ("rb", True)):
            trace = (
                'Traceback (most recent call last):\n  File "job.py", line 1, in run\n'
                "    files[0].open(\n    ~~~~~~~~~~~~~^\n"
                f'        "{mode}",\n        ^^^^^\n    )\n    ^\n'
                '  File "pathlib.py", line 88\n    return io.open(self, mode)\n'
                "PermissionError: [Errno 1] Operation not permitted: 'src/a.py'"
            )
            with self.subTest(mode=mode):
                self.assertEqual(subject.classify_worker_sandbox_eperm(trace), read)

    def test_marker_identifies_the_failing_call_among_other_operations(self) -> None:
        source = "    destination.write_text(files[0].read_text())"
        marker = " " * source.index("files") + "~~~~~~~~^^^^^^^^^^^^"
        error = "PermissionError: [Errno 1] Operation not permitted: 'src/a.py'"
        self.assertEqual(
            subject._read_denial(f"{source}\n{marker}\n{error}"), ("read", "src/a.py")
        )
        self.assertIsNone(
            subject._read_denial(f"{source}\n    ^{('^' * (len(source) - 5))}\n{error}")
        )

    def test_location_lines_do_not_open_or_close_example_fences(self) -> None:
        trace = (
            'Traceback (most recent call last):\n  File "worker.py", line 7\n'
            "    os.listdir('src')\n    ~~~~~~~~~~^^^^^^^\n"
            "PermissionError: [Errno 1] Operation not permitted: 'src'"
        )
        self.assertEqual(subject._read_denial(trace), ("read", "src"))
        for example in (
            f"~~~python\n{trace}\n~~~",
            f"```text\n{trace}\n```",
            f"~~~~\n~~~\n{trace}\n~~~~",
            f"Sample output:\n{trace}",
            "Quoted:\n    " + trace.replace("\n", "\n    "),
            "> " + trace.replace("\n", "\n> "),
        ):
            with self.subTest(example=example):
                self.assertIsNone(subject._read_denial(example))
                self.assertEqual(
                    subject._read_denial(example + "\n\ncat: src/a.py: EPERM"),
                    ("cat", "src/a.py"),
                )

    def test_explicit_filesystem_actions_do_not_inherit_the_bare_error_default(
        self,
    ) -> None:
        error = "PermissionError: [Errno 1] Operation not permitted: 'src'"
        for action in (
            "os.link('src', 'dest')",
            "os.symlink('src', 'dest')",
            "os.chown('src', 0, 0)",
            "os.utime('src', None)",
            "os.makedirs('src')",
            "Path('src').hardlink_to('dest')",
            "path.symlink_to('dest')",
            "os.setxattr('src', key, value)",
        ):
            with self.subTest(action=action):
                self.assertIsNone(subject._read_denial(f"{action}\n{error}"))
        for action in (
            "os.listdir('src')",
            "os.scandir('src')",
            "os.open('src', os.O_RDONLY)",
        ):
            with self.subTest(action=action):
                self.assertEqual(
                    subject._read_denial(f"{action}\n{error}"), ("read", "src")
                )
        self.assertIsNone(subject._read_denial(error + " -> 'dest'"))
        for action in (
            "os.open('a', os.O_RDONLY)",
            "io.open('a', 'rb')",
            "builtins.open('a')",
        ):
            with self.subTest(action=action):
                denial = (
                    f"{action}\nPermissionError: [Errno 1] Operation not permitted: 'a'"
                )
                self.assertEqual(subject._read_denial(denial), ("read", "a"))

    def fixture(
        self, fixture_type=wave_driver_tests.StubToolkitFixture, method="runTest"
    ):
        value = fixture_type(method)
        value.setUp()
        self.addCleanup(value.doCleanups)
        self.addCleanup(value.tearDown)
        return value

    def test_final_commit_route_handles_empty_staged_and_skipped_indexes(self) -> None:
        fixture = self.fixture()
        # prepare leaves the ledger reservation staged; an empty index starts clean.
        git(fixture.root, "reset", "--quiet", "--", "execution.md")
        self.assertEqual("", git(fixture.root, "diff", "--cached", "--name-only"))
        skipped_steps = tuple(
            f"{name}=fixture omission"
            for name in subject.CLOSE_STEPS
            if name != "commit"
        )

        empty = subject.close(
            root=fixture.root,
            records_root=fixture.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(final=True, skip_declarations=skipped_steps),
            toolkit=fixture.toolkit,
        )
        commit = next(row for row in empty["steps"] if row["step"] == "commit")
        self.assertEqual(
            ("ok", "done: nothing is staged, the commit is already in the tree"),
            (commit["status"], commit["detail"]),
        )

        (fixture.root / "src" / "a.py").write_text("staged\n", encoding="utf-8")
        git(fixture.root, "add", "--", "src/a.py")
        staged = subject.close(
            root=fixture.root,
            records_root=fixture.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(final=True, skip_declarations=skipped_steps),
            toolkit=fixture.toolkit,
        )
        commit = next(row for row in staged["steps"] if row["step"] == "commit")
        self.assertEqual("failed", commit["status"])
        self.assertIn("src/a.py", commit["detail"])

        skipped = subject.close(
            root=fixture.root,
            records_root=fixture.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(
                final=True,
                skip_declarations=(*skipped_steps, "commit=legacy"),
            ),
            toolkit=fixture.toolkit,
        )
        commit = next(row for row in skipped["steps"] if row["step"] == "commit")
        self.assertEqual(
            ("skipped", "legacy"), (commit["status"], commit["skip_reason"])
        )

    def test_close_round_writes_one_argv_record_for_each_run(self) -> None:
        fixture = self.fixture(wave_driver_tests.CloseRoundAutomaticSkipTests)
        common = ("retain=fixture has no Workflow",)

        def run(invocation: tuple[str, ...], skips: tuple[str, ...]) -> dict:
            return subject.close_round(
                root=fixture.root,
                records_root=fixture.records_root,
                run_id="run-1",
                wave=1,
                inputs=subject.CloseInputs(
                    skip_declarations=(*common, *skips),
                ),
                workflow_dir=None,
                invocation=invocation,
                toolkit=fixture.toolkit,
            )

        first_argv = (
            "python3",
            "tools/wave_driver.py",
            "close-round",
            "1",
            "run-1",
            "--skip",
            common[0],
        )
        second_argv = (*first_argv, "--skip", "readings=record this invocation")
        first = run(first_argv, ())
        first_record = fixture.records_root / "run-1" / "close-round-1-run-1.json"
        first_bytes = first_record.read_bytes()
        second = run(second_argv, ("readings=record this invocation",))
        second_record = fixture.records_root / "run-1" / "close-round-1-run-2.json"

        self.assertEqual(("ok", "ok"), (first["status"], second["status"]))
        self.assertEqual(first_bytes, first_record.read_bytes())
        self.assertEqual(
            first_argv, tuple(json.loads(first_record.read_text())["argv"])
        )
        self.assertEqual(
            second_argv, tuple(json.loads(second_record.read_text())["argv"])
        )
        self.assertEqual(1, json.loads(first_record.read_text())["run"])
        self.assertEqual(2, json.loads(second_record.read_text())["run"])

    def test_context_fixture_absence_auto_skips_and_explicit_conflict_refuses(
        self,
    ) -> None:
        fixture = self.fixture(wave_driver_tests.CloseRoundAutomaticSkipTests)
        self.assertFalse((fixture.root / subject.CONTEXT_BUDGET_FIXTURE).exists())
        result = subject.close_round(
            root=fixture.root,
            records_root=fixture.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(
                final=True,
                has_context_budget=False,
                skip_declarations=("retain=fixture has no Workflow",),
            ),
            workflow_dir=None,
            toolkit=fixture.toolkit,
        )
        inner = fixture.inner_close(result)
        context = next(row for row in inner["steps"] if row["step"] == "context")
        self.assertEqual(
            ("skipped", "the target declares no context budget"),
            (context["status"], context["skip_reason"]),
        )
        conflict = subject.close_round(
            root=fixture.root,
            records_root=fixture.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(
                final=True,
                has_context_budget=False,
                no_context_budget=True,
                skip_declarations=(
                    "retain=fixture has no Workflow",
                    "context=operator chose this reason",
                ),
            ),
            workflow_dir=None,
            toolkit=fixture.toolkit,
        )
        self.assertEqual("failed", conflict["status"])
        close = next(row for row in conflict["steps"] if row["step"] == "close")
        self.assertIn(
            "--no-context-budget conflicts with --skip context", close["detail"]
        )
        explicit_skip = subject.close_round(
            root=fixture.root,
            records_root=fixture.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(
                final=True,
                has_context_budget=False,
                skip_declarations=(
                    "retain=fixture has no Workflow",
                    "context=operator recorded this omission",
                ),
            ),
            workflow_dir=None,
            toolkit=fixture.toolkit,
        )
        inner = fixture.inner_close(explicit_skip)
        context = next(row for row in inner["steps"] if row["step"] == "context")
        self.assertEqual("operator recorded this omission", context["skip_reason"])

    def test_reading_grammar_accepts_all_three_leads_inside_reading_blocks(
        self,
    ) -> None:
        guide = "\n\n".join(
            (
                "### IMPL-1: old form\n\n#### Reading at guide time\n\n"
                "`docs/a.md#IV-01` — From the toolkit repository root: `echo old`",
                "### IMPL-2: bare form\n\n#### Reading at guide time\n\n"
                "Read how: `echo bare`; proxy: x\nRead how: `echo bare`; proxy: x",
                "### IMPL-3: SPA form\n\n#### Reading at guide time\n\n"
                "- **Read how (verbatim):** the operator opens the page",
                # asystent-2's committed I0a and I0b-1 guides: no colon after the lead.
                "### IMPL-4: asystent form\n\n#### Reading at guide time\n\n"
                "`docs/a.md#OP-02` — From the checkout root run `echo run`; "
                "control: `echo control` → `x`",
                "### IMPL-5: no command\n\n#### Reading at guide time\n\n"
                "`docs/a.md#OP-07` — From the checkout root runs nothing here",
            )
        )
        self.assertEqual(
            [
                ("IMPL-1", "echo old"),
                ("IMPL-2", "echo bare"),
                ("IMPL-3", "manual — the operator opens the page"),
                ("IMPL-4", "echo run"),
            ],
            subject.guide_readings(guide),
        )

    def test_gate_artifacts_are_archived_without_changing_their_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = {
                ".log": b"first log",
                ".record.json": b"first record",
                ".log.environment.json": b"first environment",
            }
            for suffix, value in first.items():
                (root / f"target-gate{suffix}").write_bytes(value)
            subject._archive_gate_artifacts(root, "target-gate")
            self.assertEqual(
                first,
                {
                    path.name.removeprefix("target-gate.run-1"): path.read_bytes()
                    for path in root.glob("target-gate.run-1.*")
                },
            )
            (root / "target-gate.log").write_bytes(b"second log")
            subject._archive_gate_artifacts(root, "target-gate")
            self.assertEqual(
                b"first log", (root / "target-gate.run-1.log").read_bytes()
            )
            self.assertEqual(
                b"second log", (root / "target-gate.run-2.log").read_bytes()
            )

    def test_close_round_record_writer_counts_runs_and_preserves_argv(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = {"command": "close-round", "steps": [{"step": "close"}]}
            first = subject._write_close_round_record(
                root, 2, result, ("close", "first")
            )
            first_bytes = first.read_bytes()
            second = subject._write_close_round_record(
                root, 2, result, ("close", "second")
            )
            self.assertEqual("close-round-2-run-1.json", first.name)
            self.assertEqual("close-round-2-run-2.json", second.name)
            self.assertEqual(first_bytes, first.read_bytes())
            self.assertEqual(1, json.loads(first.read_text())["run"])
            self.assertEqual(
                ["close", "second"], json.loads(second.read_text())["argv"]
            )
            self.assertEqual(second, sorted(root.glob("close-round-2-run-*.json"))[-1])

    def test_launcher_resume_and_following_integrator_from_second_workflow_are_retained(
        self,
    ) -> None:
        fixture = self.fixture(
            wave_driver_tests.NativeRecordRetentionTests,
            "test_a_launcher_resume_reads_both_workflow_dirs_and_keeps_its_starting_record",
        )
        call = fixture.delegated_run_without_fix("re-measured\nREMEASUREMENT=PASS\n")
        subject.retain_workflow_records(fixture.run_dir, fixture.workflow)
        launcher_prompt = call["workflow_stages"][0]["prompt"]
        integrator_prompt = next(
            stage["prompt"]
            for stage in call["workflow_stages"]
            if stage["role"] == "integrator"
        )
        resumed = fixture.directory / "workflow-launcher-and-integrator-resume"
        resumed.mkdir()
        fixture.transcript(
            "launcher-resume",
            launcher_prompt,
            workflow_dir=resumed,
            wrapper_result="wrapper already started or complete",
            launcher_return=launcher_receipt(["delivered.txt"]),
        )
        integrator_source, integrator_bytes, _ = fixture.transcript(
            "integrator-resume",
            stage_task(integrator_prompt, "launcher returned"),
            workflow_dir=resumed,
        )
        (resumed / "journal.jsonl").write_text(
            fixture.result_event("launcher-resume")
            + "\n"
            + fixture.result_event("integrator-resume")
            + "\n",
            encoding="utf-8",
        )
        record = Path(call["record"])
        current = record.with_name(f"{record.stem}.integrator.jsonl")
        first_bytes = current.read_bytes()
        result = subject.retain_workflow_records(
            fixture.run_dir, [fixture.workflow, resumed]
        )
        # The resumed launcher's integrator is the current record; the first run's
        # integrator moves to its history name, and nothing is refused.
        self.assertEqual(integrator_bytes, current.read_bytes())
        self.assertNotEqual(integrator_source, current)
        self.assertEqual(
            first_bytes,
            record.with_name(f"{record.stem}.integrator.attempt-1.jsonl").read_bytes(),
        )
        owners = {row["owner"] for row in result["retained"]}
        self.assertIn("Agent 1/integrator attempt 1", owners)
        self.assertIn("Agent 1/launcher attempt 2", owners)

    def test_a_launcher_resume_read_from_its_own_workflow_directory_keeps_its_integrator(
        self,
    ) -> None:
        fixture = self.fixture(
            wave_driver_tests.NativeRecordRetentionTests,
            "test_retain_records_a_fix_stage_a_passing_integrator_never_started",
        )
        call = fixture.delegated_run_without_fix("re-measured\nREMEASUREMENT=PASS\n")
        subject.retain_workflow_records(fixture.run_dir, fixture.workflow)
        resumed = fixture.directory / "workflow-launcher-resume"
        resumed.mkdir()
        events = []
        for index, stage in enumerate(call["workflow_stages"], start=1):
            if stage["role"] not in {"launcher", "integrator"}:
                continue
            identity = f"resume-{index}"
            task = (
                stage["prompt"]
                if stage["role"] == "launcher"
                else stage_task(stage["prompt"], "launcher returned\n\nblank line")
            )
            path, _raw, _meta = fixture.transcript(identity, task, workflow_dir=resumed)
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            rows[1]["message"]["content"][0]["text"] = "resumed: launcher-resume"
            path.write_text("".join(json.dumps(row) + "\n" for row in rows))
            events.append(fixture.result_event(identity))
        fixture.transcript(
            "writer-2", fixture.calls[1]["arguments"]["prompt"], workflow_dir=resumed
        )
        events.append(fixture.result_event("writer-2"))
        (resumed / "journal.jsonl").write_text(
            "\n".join(events) + "\n", encoding="utf-8"
        )

        result = subject.retain_workflow_records(fixture.run_dir, resumed)
        self.assertEqual(
            [
                "Agent 1/integrator",
                "Agent 1/integrator attempt 1",
                "Agent 1/launcher",
                "Agent 1/launcher attempt 2",
                "Agent 2/writer",
            ],
            sorted(row["owner"] for row in result["retained"]),
        )

    def launch_verify(self, fixture, out: Path, *extra: str, effort: str = "high"):
        return drive(
            "launch-verify",
            "--root",
            str(fixture.root),
            "--toolkit",
            str(fixture.toolkit),
            "--guide",
            GUIDE_PATH,
            "--report",
            fixture.REPORT,
            "--head",
            fixture.head,
            "--wave",
            "2",
            "--collection",
            str(fixture.earlier),
            "--required-readings",
            str(fixture.readings),
            "--model",
            "fable",
            "--effort",
            effort,
            "--run-nonce",
            "route-test",
            "--out",
            str(out),
            "--claude-catalogue",
            str(fixture.claude_catalogue),
            *extra,
        )

    def test_launch_verify_derives_attempted_cards_base_and_target(self) -> None:
        fixture = self.fixture(
            wave_driver_tests.LaunchVerifyTests,
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call",
        )
        fixture.write_report_cards(("IMPL-2",))
        report_path = fixture.root / fixture.REPORT
        report_table = report_path.read_text(encoding="utf-8").split(
            "## Card results", 1
        )[1]
        verification = "docs/impl-guides/previous-verification.md"
        report_path.write_text(
            f"# report\n\n## Summary\n\n- **Source guide:** `{GUIDE_PATH}`\n"
            f"- **Previous verification-chain head:** `{verification}`\n\n"
            f"## Card results{report_table}",
            encoding="utf-8",
        )
        verification_path = fixture.root / verification
        verification_path.write_text("# Previous verification\n", encoding="utf-8")
        git(fixture.root, "add", "--", fixture.REPORT)
        git(fixture.root, "add", "--", verification)
        git(fixture.root, "commit", "--quiet", "--message", "repair subset report")
        fixture.head = git(fixture.root, "rev-parse", "HEAD")
        fixture.readings.write_text(
            json.dumps(
                [{"card": f"{GUIDE_PATH}#IMPL-2", "command": "echo 2", "result": "2"}]
            ),
            encoding="utf-8",
        )
        out = fixture.directory / "route-defaults"
        code, stdout, stderr = self.launch_verify(fixture, out)
        self.assertEqual(0, code, (stdout, stderr))
        collect = next(
            call["argv"]
            for call in fixture.calls()
            if call["tool"] == "round_evidence.py" and call["argv"][:1] == ["collect"]
        )
        self.assertEqual("IMPL-2", collect[collect.index("--cards") + 1])
        self.assertEqual(verification, collect[collect.index("--verification") + 1])
        capture = next(
            call["argv"]
            for call in fixture.calls()
            if call["tool"] == "round_evidence.py" and call["argv"][:1] == ["capture"]
        )
        self.assertEqual(fixture.head, capture[capture.index("--expected-base") + 1])
        target = subject.default_verify_target(fixture.root, out)
        self.assertFalse(target.resolve().is_relative_to(fixture.root.resolve()))
        self.assertEqual(out.resolve(), target.resolve().parent)
        self.assertEqual(fixture.head, git(target, "rev-parse", "HEAD"))
        with self.assertRaisesRegex(subject.WaveDriverError, "--target is at"):
            subject._ensure_verify_target(fixture.root, target, fixture.base)

    def test_launch_verify_checks_the_judgment_floor_before_creating_step_artifacts(
        self,
    ) -> None:
        fixture = self.fixture(
            wave_driver_tests.LaunchVerifyTests,
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call",
        )
        high_out = fixture.directory / "route-floor-high"
        high_code, high_stdout, high_stderr = self.launch_verify(
            fixture, high_out, effort="high"
        )
        high_result = json.loads(high_stdout)
        self.assertTrue(high_result["steps"], high_stderr)
        self.assertNotEqual("preflight", high_result.get("failed_step"), high_stderr)

        out = fixture.directory / "route-floor-max"
        code, stdout, stderr = self.launch_verify(fixture, out, effort="max")
        result = json.loads(stdout)
        self.assertEqual(1, code, stderr)
        self.assertEqual([], result["steps"])
        self.assertEqual("preflight", result["failed_step"])
        self.assertIn("claude-fable-5-2/high", result["refusal"])
        self.assertFalse(out.exists())

    def test_between_collection_commit_uses_integration_only_collect_route(
        self,
    ) -> None:
        fixture = self.fixture(
            wave_driver_tests.LaunchVerifyTests,
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call",
        )
        first_head = fixture.head
        inter_wave = fixture.root / "docs/impl-guides" / "commit-index-note.md"
        inter_wave.write_text("index commit\n", encoding="utf-8")
        git(fixture.root, "add", "--", str(inter_wave.relative_to(fixture.root)))
        git(
            fixture.root,
            "commit",
            "--quiet",
            "--message",
            "commit-index between collections",
        )
        intervening_head = git(fixture.root, "rev-parse", "HEAD")
        writer = fixture.root / "src" / "writer-route.py"
        writer.write_text("writer\n", encoding="utf-8")
        git(fixture.root, "add", "--", "src/writer-route.py")
        git(fixture.root, "commit", "--quiet", "--message", "next writer")
        writer_head = git(fixture.root, "rev-parse", "HEAD")
        first = fixture.directory / "collection-first.json"
        second = fixture.directory / "collection-second.json"
        first.write_text(
            json.dumps(
                {
                    "writers": [
                        {"owner": "integration-first", "final_head": first_head}
                    ],
                    "receipts": [
                        {
                            "owner": "integration-first",
                            "expected_base": fixture.base,
                            "final_head": first_head,
                        }
                    ],
                    "terminal_records": [
                        {
                            "owner": "integration-first",
                            "expected_base": fixture.base,
                            "final_head": first_head,
                        }
                    ],
                    "manifest": {
                        "workers": [
                            {"owner": "integration-first", "role": "integration"}
                        ]
                    },
                }
            ),
            encoding="utf-8",
        )
        second.write_text(
            json.dumps(
                {
                    "writers": [{"owner": "writer-next", "final_head": writer_head}],
                    "receipts": [
                        {
                            "owner": "writer-next",
                            "expected_base": intervening_head,
                            "final_head": writer_head,
                        }
                    ],
                    "terminal_records": [
                        {
                            "owner": "writer-next",
                            "expected_base": intervening_head,
                            "final_head": writer_head,
                        }
                    ],
                    "manifest": {
                        "workers": [{"owner": "writer-next", "role": "writer"}]
                    },
                }
            ),
            encoding="utf-8",
        )
        collected = subject._collect_between_collections(
            root=fixture.root,
            collections=(first, second),
            guide=GUIDE_PATH,
            wave=2,
            admitted_head=writer_head,
            output=fixture.directory / "between-collections",
            toolkit=subject.TOOLKIT_ROOT,
        )
        self.assertEqual(3, len(collected))
        middle = json.loads(collected[1].read_text(encoding="utf-8"))
        self.assertEqual("integration", middle["manifest"]["workers"][0]["role"])
        self.assertEqual(intervening_head, middle["receipts"][0]["final_head"])

    def test_launch_verify_fills_a_leading_product_gap_before_preflight(self) -> None:
        fixture = self.fixture(
            wave_driver_tests.LaunchVerifyTests,
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call",
        )
        product = fixture.root / "src" / "a.py"
        product.write_text("attempt-base product change\n", encoding="utf-8")
        git(fixture.root, "add", "--", "src/a.py")
        git(
            fixture.root,
            "commit",
            "--quiet",
            "--message",
            "product before first collection",
        )
        first_base = git(fixture.root, "rev-parse", "HEAD")
        report = fixture.root / fixture.REPORT
        report.write_text(
            "# report\n\n"
            f"**Source:** `{GUIDE_PATH}`, `none`\n\n"
            "## Card results\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{GUIDE_PATH}#IMPL-1` | blocked | no writer receipt |\n",
            encoding="utf-8",
        )
        git(fixture.root, "add", "--", fixture.REPORT)
        git(fixture.root, "commit", "--quiet", "--message", "receiptless report")
        fixture.head = git(fixture.root, "rev-parse", "HEAD")
        from tools import report_preflight

        attempt_base = report_preflight.attempt_base_commit(
            report.read_text(encoding="utf-8"), fixture.root
        )
        owner = "orchestrator:prior-integration"
        fixture.earlier.write_text(
            json.dumps(
                {
                    "writers": [{"owner": owner, "final_head": first_base}],
                    "receipts": [
                        {
                            "owner": owner,
                            "expected_base": first_base,
                            "final_head": first_base,
                            "actual_changed_paths": [],
                            "cards": [],
                        }
                    ],
                    "terminal_records": [
                        {
                            "owner": owner,
                            "expected_base": first_base,
                            "final_head": first_base,
                        }
                    ],
                    "manifest": {"workers": [{"owner": owner, "role": "integration"}]},
                }
            ),
            encoding="utf-8",
        )

        code, result, stderr = fixture.launch_verify(integration_base=first_base)

        self.assertEqual((0, "ok"), (code, result["status"]), (result, stderr))
        before = next(
            row for row in result["steps"] if row["step"] == "before-verifier"
        )
        self.assertEqual(0, before["exit"])
        gap_path = (
            fixture.out / "integration-collections" / "collection-leading-gap.json"
        )
        self.assertTrue(gap_path.is_file())
        gap = json.loads(gap_path.read_text(encoding="utf-8"))
        capture = json.loads(
            (gap_path.parent / "capture-leading-gap.json").read_text(encoding="utf-8")
        )
        self.assertEqual(
            "orchestrator:launch-verify-leading-gap", gap["writers"][0]["owner"]
        )
        self.assertEqual(first_base, gap["writers"][0]["final_head"])
        self.assertEqual(attempt_base, capture["expected_base"])
        self.assertEqual(attempt_base, gap["receipts"][0]["expected_base"])

    def test_leading_gap_skips_equal_base_and_lifecycle_only_changes(self) -> None:
        fixture = self.fixture(wave_driver_tests.GitFixture)

        def collection(base: str, name: str) -> Path:
            path = fixture.directory / f"{name}.json"
            path.write_text(
                json.dumps({"terminal_records": [{"expected_base": base}]}),
                encoding="utf-8",
            )
            return path

        same = collection(fixture.base, "same-base")
        equal_output = fixture.directory / "equal-base-output"
        equal = subject._collect_between_collections(
            root=fixture.root,
            collections=(same,),
            guide=GUIDE_PATH,
            wave=1,
            admitted_head=fixture.base,
            output=equal_output,
            toolkit=subject.TOOLKIT_ROOT,
            attempt_base=fixture.base,
        )
        self.assertEqual([same], equal)
        self.assertFalse((equal_output / "collection-leading-gap.json").exists())

        lifecycle = fixture.root / "docs/impl-guides" / "lifecycle-note.md"
        lifecycle.write_text(
            "# Implementation guide\n\n"
            "### IMPL-1: Lifecycle note\n\n"
            "**Wave:** 1\n"
            "**Source:** `docs/audits/lifecycle-source.md#OP-01`\n\n"
            "#### Scope\n- Files: `src/a.py`\n- New files: none\n\n"
            "## Handoff\n"
            "- Source: `docs/audits/lifecycle-source.md`\n"
            "- Scope: `docs/audits/lifecycle-source.md#OP-01`\n"
            "- State: `planned`\n"
            "- Evidence: `fixture`\n"
            "- Next: `none`\n",
            encoding="utf-8",
        )
        git(fixture.root, "add", "--", "docs/impl-guides/lifecycle-note.md")
        git(fixture.root, "commit", "--quiet", "--message", "lifecycle only")
        lifecycle_head = git(fixture.root, "rev-parse", "HEAD")
        after_lifecycle = collection(lifecycle_head, "lifecycle-base")
        lifecycle_output = fixture.directory / "lifecycle-output"
        result = subject._collect_between_collections(
            root=fixture.root,
            collections=(after_lifecycle,),
            guide=GUIDE_PATH,
            wave=1,
            admitted_head=lifecycle_head,
            output=lifecycle_output,
            toolkit=subject.TOOLKIT_ROOT,
            attempt_base=fixture.base,
        )
        self.assertEqual([after_lifecycle], result)
        self.assertFalse((lifecycle_output / "collection-leading-gap.json").exists())

    def test_collection_start_base_is_the_ancestor_of_every_writer_base(self) -> None:
        fixture = self.fixture(wave_driver_tests.GitFixture)
        later = fixture.root / "src" / "later.py"
        later.write_text("later\n", encoding="utf-8")
        git(fixture.root, "add", "--", "src/later.py")
        git(fixture.root, "commit", "--quiet", "--message", "later")
        later_head = git(fixture.root, "rev-parse", "HEAD")
        git(fixture.root, "checkout", "--quiet", "--detach", fixture.base)
        fork = fixture.root / "src" / "fork.py"
        fork.write_text("fork\n", encoding="utf-8")
        git(fixture.root, "add", "--", "src/fork.py")
        git(fixture.root, "commit", "--quiet", "--message", "fork")
        fork_head = git(fixture.root, "rev-parse", "HEAD")

        def collection(*bases: str) -> Path:
            path = fixture.directory / f"collection-{len(bases)}-{bases[-1][:7]}.json"
            path.write_text(
                json.dumps(
                    {
                        "terminal_records": [
                            {"owner": f"writer-{index}", "expected_base": base}
                            for index, base in enumerate(bases)
                        ]
                    }
                ),
                encoding="utf-8",
            )
            return path

        self.assertEqual(
            fixture.base,
            subject._collection_expected_base(
                fixture.root, collection(later_head, fixture.base)
            ),
        )
        with self.assertRaisesRegex(subject.WaveDriverError, "multiple writer bases"):
            subject._collection_expected_base(
                fixture.root, collection(later_head, fork_head)
            )

    def test_target_iv_replan_initial_feedback_resolves_only_with_unspent_verification(
        self,
    ) -> None:
        from tools import inner_redispatch

        fixture = self.fixture()
        guide_path = (
            fixture.root / "docs/impl-guides" / "replan-impl-guide-20261022-0956.md"
        )
        verification_ref = "docs/impl-guides/replan-verify.md"
        verification_text = (
            "# Verification report\n\n"
            f"**Source:** `{GUIDE_PATH}`, `docs/impl-guides/impl-report.md`, `none`\n\n"
            "## Verification moment\n"
            f"- **Impl guide:** `{GUIDE_PATH}`\n"
            "- **Implementation report:** `docs/impl-guides/impl-report.md`\n"
            "- **Previous verification-chain head:** `none`\n"
            "\n## Handoff\n"
            f"- Source: `{GUIDE_PATH}`, `docs/impl-guides/impl-report.md`, `none`\n"
        )
        guide_path.parent.mkdir(parents=True, exist_ok=True)
        guide_path.write_text(
            "# Replan\n\n"
            "**Source:** `docs/impl-guides/replan-verify.md`\n\n"
            "## Handoff\n"
            "- Source: `docs/impl-guides/replan-verify.md`\n"
            "- Scope: target-IV replan fixture\n"
            "- State: reviewed\n"
            "- Evidence: fixture\n"
            "- Next: none\n",
            encoding="utf-8",
        )
        guide_text = guide_path.read_text(encoding="utf-8")
        (fixture.root / verification_ref).write_text(
            verification_text, encoding="utf-8"
        )
        git(
            fixture.root,
            "add",
            "--",
            "docs/impl-guides/replan-impl-guide-20261022-0956.md",
            verification_ref,
        )
        git(fixture.root, "commit", "--quiet", "--message", "target IV replan fixture")
        feedback = subject._initial_target_iv_feedback(
            fixture.root,
            guide_path,
            guide_text,
            {"feedback": "initial", "record": "execution.md"},
        )
        self.assertEqual(verification_ref, feedback)
        self.assertIsNone(
            subject._initial_target_iv_feedback(
                fixture.root,
                guide_path,
                guide_text,
                {"feedback": verification_ref, "record": "execution.md"},
            )
        )

        operator_guide = "docs/impl-guides/operator-sourced-guide.md"
        operator_source = "docs/audits/operator-findings.md"
        operator_guide_text = f"# Other guide\n\n**Source:** `{operator_source}`\n"
        (fixture.root / operator_source).parent.mkdir(parents=True, exist_ok=True)
        (fixture.root / operator_guide).write_text(
            operator_guide_text, encoding="utf-8"
        )
        (fixture.root / operator_source).write_text(
            "# Operator findings\n", encoding="utf-8"
        )
        git(fixture.root, "add", "--", operator_guide, operator_source)
        git(fixture.root, "commit", "--quiet", "--message", "operator source fixture")
        self.assertIsNone(
            subject._initial_target_iv_feedback(
                fixture.root,
                fixture.root / operator_guide,
                operator_guide_text,
                {"feedback": "initial", "record": "execution.md"},
            )
        )

        ledger_ref = "docs/cycle-state/inner-dispatch.md"
        ledger = fixture.root / ledger_ref
        ledger.parent.mkdir(parents=True, exist_ok=True)
        columns = inner_redispatch.COLUMNS
        cells = [
            "docs/impl-guides/replan-impl-guide-20261022-0956.md",
            verification_ref,
            "1",
            "0",
            "planned",
            "1",
            "1",
            "used-dispatch",
            "",
        ]
        cells[-1] = (
            "launch:"
            + hashlib.sha256(
                json.dumps(cells[:-1], separators=(",", ":")).encode()
            ).hexdigest()
        )
        ledger.write_text(
            f"{inner_redispatch.HEADING}\n\n{inner_redispatch.HEADER}\n"
            f"| {' | '.join('---' for _ in columns)} |\n"
            f"| {' | '.join(cells)} |\n",
            encoding="utf-8",
        )
        git(fixture.root, "add", "--", ledger_ref)
        git(fixture.root, "commit", "--quiet", "--message", "spent replan fixture")
        self.assertIsNone(
            subject._initial_target_iv_feedback(
                fixture.root,
                guide_path,
                guide_text,
                {"feedback": "initial", "record": ledger_ref},
            )
        )

    def test_launch_verify_collect_receives_physical_verification_with_attempt_context(
        self,
    ) -> None:
        from tools import round_evidence

        fixture = self.fixture(
            wave_driver_tests.LaunchVerifyTests,
            "test_launch_verify_reads_canonical_and_physical_paths_under_docs_plumbrule",
        )
        canonical_verification = wave_driver_tests.artifact_layout.identity(
            "docs/impl-guides/previous-verification.md"
        )
        physical_verification = canonical_verification.replace(
            wave_driver_tests.artifact_layout.identity("docs/impl-guides/"),
            "docs/plumbrule/impl-guides/",
        )
        wave_driver_tests.move_fixture_roots_to_legacy(
            fixture.root, GUIDE_PATH, fixture.REPORT
        )
        wave_driver_tests.move_fixture_roots_to_toolkit(
            fixture.root, GUIDE_PATH, fixture.REPORT
        )
        (fixture.root / physical_verification).write_text(
            "# Previous verification\n", encoding="utf-8"
        )
        git(fixture.root, "add", "--all", "--")
        git(fixture.root, "commit", "--quiet", "-m", "physical verification fixture")
        fixture.head = git(fixture.root, "rev-parse", "HEAD")
        context = fixture.directory / "attempt-context.json"
        context.write_text("{}", encoding="utf-8")
        inputs = subject.LaunchVerifyInputs(
            guide=GUIDE_PATH,
            report=fixture.REPORT,
            head=fixture.head,
            wave=2,
            integration_base=fixture.base,
            captures=(fixture.directory / "capture-1.json",),
            collections=(fixture.earlier,),
            required_readings=fixture.readings,
            model="fable",
            effort="high",
            run_nonce="physical-with-context",
            out=fixture.directory / "launch-verify-physical-context",
            target=fixture.target,
            claude_catalogue=fixture.claude_catalogue,
            verification=canonical_verification,
            attempt_context=str(context),
        )
        with (
            patch.object(
                round_evidence,
                "repair_guide_text",
                return_value=wave_driver_tests.LAUNCHABLE_GUIDE,
            ),
        ):
            result = subject.launch_verify(
                root=fixture.root, inputs=inputs, toolkit=fixture.toolkit
            )

        self.assertEqual("ok", result["status"], result)
        collect = next(row for row in result["steps"] if row["step"] == "collect")
        self.assertEqual(0, collect["exit"])
        collect_argv = collect["argv"]
        self.assertIn("--verification", collect_argv)
        self.assertEqual(
            physical_verification,
            collect_argv[collect_argv.index("--verification") + 1],
        )
        self.assertIn("--attempt-context", collect_argv)
        self.assertEqual(
            str(context),
            collect_argv[collect_argv.index("--attempt-context") + 1],
        )

    def test_prepare_reports_model_evidence_expiry_used_by_launch_script(self) -> None:
        fixture = self.fixture(wave_driver_tests.GitFixture)
        result = fixture.prepare(run_id="route-stale-evidence", cards=("IMPL-1",))
        script = Path(result["launch_script"]).read_text(encoding="utf-8")
        expires = launch_entries(script)[0]["modelEvidenceExpiresAt"]
        expected = datetime.fromtimestamp(expires / 1000, UTC).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
        self.assertEqual(expected, result["model_evidence_stale_at"])
        self.assertEqual("Z", result["model_evidence_stale_at"][-1])

    def overlapping_evidence_only_waves(self) -> dict[str, Any]:
        """Two writer-free waves prepared back to back and closed past both bases.

        Wave 1 reserves `r1`, wave 2 reserves `r2` before wave 1 closes, and a
        later reservation lands before either close, so both integration
        captures reach `later` and wave 2's base lies inside wave 1's reach.
        """
        from tools import round_evidence

        fixture = self.fixture(wave_driver_tests.GitFixture)
        root, out = fixture.root, fixture.directory / "overlap"
        out.mkdir()

        def lifecycle_commit(path: str, line: str) -> str:
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("a", encoding="utf-8") as handle:
                handle.write(line + "\n")
            git(root, "add", "--", path)
            git(root, "commit", "--quiet", "--message", line)
            return git(root, "rev-parse", "HEAD")

        def writer(agent: str, owner: str, base: str) -> dict[str, Any]:
            workspace = fixture.directory / f"worktree-{owner}"
            git(root, "worktree", "add", "--quiet", "--detach", str(workspace), base)
            return {
                "agent": agent,
                "owner": owner,
                "terminal_state": "complete",
                "expected_base": base,
                "observed_head": base,
                "committed": True,
                "produced_entries": {},
                "workspace": str(workspace),
                "workspace_closeout": "retained-clean",
                "worktree_list": git(root, "worktree", "list", "--porcelain"),
                "captured_at": datetime.now(UTC).isoformat(),
            }

        def collection(wave: int, card: str, agent: str, base: str, name: str):
            head = git(root, "rev-parse", "HEAD")
            integration = round_evidence.capture(
                root,
                base,
                integration_owner=f"orchestrator:integration-w{wave}-{head[:12]}",
            )
            collected = round_evidence.generate_round(
                root,
                wave_driver_tests.LAUNCHABLE_GUIDE,
                wave,
                [writer(agent, f"writer-{name}", base), integration],
                head,
                [card],
            )
            path = out / f"collect-{name}.json"
            path.write_text(json.dumps(collected), encoding="utf-8")
            return path

        ledger = "docs/cycle-state/ledger.md"
        r1 = lifecycle_commit(ledger, "| reserve wave 1 |")
        r2 = lifecycle_commit(ledger, "| reserve wave 2 |")
        later = lifecycle_commit(ledger, "| reserve a later wave |")
        first = collection(1, "IMPL-1", "Agent 1", r1, "w1")
        second = collection(2, "IMPL-3", "Agent 3", r2, "w2")
        head = lifecycle_commit("docs/impl-guides/round-report.md", "# report")
        final = round_evidence.gap_collection(
            root,
            GUIDE_PATH,
            2,
            later,
            head,
            f"orchestrator:integration-final-{head[:12]}",
            out / "collection-final.json",
        )
        tampered = json.loads(second.read_text(encoding="utf-8"))
        for row in tampered["receipts"]:
            if row["owner"] == "writer-w2":
                row.update(collector_status="normal", actual_changed_paths=["src/c.py"])
        writer_bytes = out / "collect-w2-writer-bytes.json"
        writer_bytes.write_text(json.dumps(tampered), encoding="utf-8")
        return {
            "fixture": fixture,
            "collection": collection,
            "r1": r1,
            "r2": r2,
            "later": later,
            "head": head,
            "first": first,
            "second": second,
            "final": final,
            "writer_bytes": writer_bytes,
        }

    def test_waves_prepared_before_the_previous_close_merge_only_across_lifecycle_records(
        self,
    ) -> None:
        from tools import round_evidence

        case = self.overlapping_evidence_only_waves()
        root = case["fixture"].root

        def merge(*collections: Path) -> list[str]:
            output = case["fixture"].directory / f"merge-{len(collections)}"
            return [
                path.name
                for path in subject._collect_between_collections(
                    root=root,
                    collections=collections,
                    guide=GUIDE_PATH,
                    wave=2,
                    admitted_head=case["head"],
                    output=output,
                    toolkit=subject.TOOLKIT_ROOT,
                )
            ]

        def admit(*paths: Path) -> list[str]:
            admitted = round_evidence.admitted_probe(
                root,
                [json.loads(path.read_text(encoding="utf-8")) for path in paths],
                case["head"],
                required_cards=["IMPL-1", "IMPL-3"],
            )
            return sorted(row["owner"] for row in admitted["writers"])

        self.assertEqual(
            ["collect-w1.json", "collect-w2.json"],
            merge(case["first"], case["second"]),
        )
        self.assertEqual(
            ["writer-w1", "writer-w2"],
            [
                owner
                for owner in admit(case["first"], case["second"], case["final"])
                if owner.startswith("writer-")
            ],
        )
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError, "^missing card receipts: IMPL-1;"
        ):
            admit(case["second"], case["final"])
        with self.assertRaisesRegex(subject.WaveDriverError, "is not an ancestor of"):
            subject.operator_act_commits(root, case["later"], case["r2"])
        with self.assertRaisesRegex(subject.WaveDriverError, "no sequential base"):
            merge(case["first"], case["writer_bytes"])

        (root / "src" / "a.py").write_text("# product\n", encoding="utf-8")
        git(root, "add", "--", "src/a.py")
        git(root, "commit", "--quiet", "--message", "product inside the overlap")
        product = case["collection"](1, "IMPL-1", "Agent 1", case["r1"], "w1p")
        self.assertEqual(
            (True, False),
            (
                subject._lifecycle_overlap(
                    root, case["second"], case["r2"], case["later"]
                ),
                subject._lifecycle_overlap(
                    root, case["second"], case["r2"], git(root, "rev-parse", "HEAD")
                ),
            ),
        )
        with self.assertRaisesRegex(subject.WaveDriverError, "no sequential base"):
            merge(product, case["second"])

    def test_launch_outcome_orders_an_overlapping_writer_free_wave_without_a_reversed_gap(
        self,
    ) -> None:
        case = self.overlapping_evidence_only_waves()
        root, directory = case["fixture"].root, case["fixture"].directory

        ordered = subject._outcome_collections_with_gaps(
            root,
            [case["second"], case["first"]],
            case["head"],
            GUIDE_PATH,
            2,
            directory / "outcome",
        )
        gap = json.loads(ordered[-1].read_text(encoding="utf-8"))
        self.assertEqual(
            (
                ["collect-w1.json", "collect-w2.json", "collection-outcome-gap-3.json"],
                [(case["later"], case["head"])],
            ),
            (
                [path.name for path in ordered],
                [(row["expected_base"], row["final_head"]) for row in gap["receipts"]],
            ),
        )
        with self.assertRaisesRegex(subject.WaveDriverError, "starts before"):
            subject._outcome_collections_with_gaps(
                root,
                [case["first"], case["writer_bytes"]],
                case["head"],
                GUIDE_PATH,
                2,
                directory / "outcome-writer-bytes",
            )


class WaveDriverRefusalRouteTests(unittest.TestCase):
    """`IMPL-16` (OP-03): every refusal of the driver ends with its `Next:` tail."""

    PATH = "tools/wave_driver.py"

    def test_the_driver_holds_no_unswept_refusal_and_its_table_is_complete(
        self,
    ) -> None:
        from tests.test_refusal_route_census import (
            load_route_tables,
            refusal_route_census,
        )

        root = Path(__file__).resolve().parents[1]
        self.assertEqual(
            ([], True),
            (
                [
                    site
                    for site in refusal_route_census(root)
                    if site.startswith(f"{self.PATH}:")
                ],
                load_route_tables()[self.PATH][1],
            ),
        )

    def test_a_reserved_dispatch_and_an_existing_run_name_their_exact_routes(
        self,
    ) -> None:
        """The `InnerRedispatchError` raised here is counted in this file, and
        `DELEGATED_RUN_EXISTS` names a new run ID as `--run-id`'s argument."""

        from tests.test_refusal_route_census import raise_sites

        root = Path(__file__).resolve().parents[1]
        sites = {
            (site.function, site.message, site.tailed)
            for site in raise_sites(root)[self.PATH]
            if site.message.startswith(("INNER_REDISPATCH:", "DELEGATED_RUN_EXISTS:"))
        }
        self.assertEqual(
            {
                (
                    "_unspent_reservation",
                    "INNER_REDISPATCH: dispatch already reserved; use its existing "
                    "execution, do not relaunch; {next_step(_driver('close-round', "
                    "wave, '<the run id that reserved it>', '--workflow-dir <its "
                    "Workflow directory>'))}",
                    True,
                ),
                (
                    "prepare",
                    "DELEGATED_RUN_EXISTS: retain the existing run; choose a new run "
                    "ID; {next_step(_driver('prepare', guide, wave, base, '--run-id "
                    "<new run id>'))}",
                    True,
                ),
            },
            sites,
        )

    def test_a_route_spells_the_resolved_toolkit_path(self) -> None:
        driver = subject.TOOLKIT_ROOT / "tools" / "wave_driver.py"
        self.assertEqual(
            (
                f"Next: python3 {driver} prepare g 1 b --run-id <new run id>",
                f"python3 {subject.TOOLKIT_ROOT / 'tools' / 'round_close.py'}",
            ),
            (
                subject.next_step(
                    subject._driver("prepare", "g", 1, "b", "--run-id <new run id>")
                ),
                subject.ROUND_CLOSE_CLI,
            ),
        )


if __name__ == "__main__":
    unittest.main()
