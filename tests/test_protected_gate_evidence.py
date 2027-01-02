"""Same-HEAD mechanical evidence: real Git, native producer, no model launch."""

from __future__ import annotations

import copy
from datetime import UTC, datetime, timedelta
import hashlib
import io
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from tools import context_packet, protected_codex, protected_gate_evidence as subject
from tools import protected_workspace, round_evidence


class SameHeadGateEvidenceTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="same-head-gate-")
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name).resolve()
        self.root = self.directory / "source"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Gate evidence fixture")
        self.git("config", "user.email", "gate@example.invalid")
        (self.root / ".plumbrule").mkdir()
        (self.root / ".plumbrule/full-gate-boundary.json").write_text(
            json.dumps(
                {
                    "schema": round_evidence.FULL_GATE_BOUNDARY_SCHEMA,
                    "unread": ["docs/impl-guides/"],
                    "reason": "test report records a completed gate run",
                }
            )
        )
        (self.root / "input.md").write_bytes(b"original\n")
        (self.root / "docs/impl-guides").mkdir(parents=True)
        (self.root / "docs/impl-guides/standing.md").write_text("# Unread\n")
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")
        self.head = self.git("rev-parse", "HEAD")
        self.past = (datetime.now(UTC) - timedelta(seconds=10)).isoformat()
        self.writer = {
            "owner": "writer:fixture",
            "final_head": self.head,
            "joined_at": self.past,
            "terminal_state": "complete",
            "workspace_closeout": "clean",
        }
        self.command = ["/bin/sh", "-c", "printf 'native gate output\\n'"]
        self.identity_directory = self.directory / "identity-empty"
        self.identity_directory.mkdir()
        self.before = self.capture()
        self.log = self.directory / "gate.log"
        self.record = round_evidence.full_gate_run(
            self.root,
            ["full regression", "quality gates"],
            self.command,
            pythons=[sys.executable],
            log=self.log,
        )
        self.record_path = self.directory / "record.json"
        self.write_record()
        self.descriptor = subject.bind(
            self.root, self.before, self.record_path, self.log
        )
        self.context = {
            "protected_dispatch": {
                "schema": "protected-dispatch-request-v1",
                "root": str(self.root),
                "toolkit_root": str(Path(subject.__file__).resolve().parents[1]),
                "expected_base": self.head,
                "instruction": "/outcome-review input.md input.md",
                "source_paths": ["input.md"],
                "envelope": {
                    subject.ENVELOPE_KEY: self.descriptor,
                    "protected_execution": {"evidence_directory": str(self.directory)},
                },
            }
        }
        self.admission = {
            "schema": "direct-protected-admission-v2",
            "admission_started_at": datetime.now(UTC).isoformat(),
            "admitted_writer_rows": [self.writer],
            "verifier_resolved_model": "gpt-6-astra",
            "verifier_resolved_effort": "ultra",
            "direct_launch_receipt": {
                "accepted_model": "gpt-6-astra",
                "accepted_effort": "ultra",
                "admitted_writer_owners": [self.writer["owner"]],
                "execution_owner": "verifier:fixture",
                "verdict_owner": "verifier:fixture",
                "expected_base": self.head,
                "issued_at": "",
                "no_history_run_id": "verifier:fixture",
            },
        }
        self.admission["direct_launch_receipt"]["issued_at"] = self.admission[
            "admission_started_at"
        ]
        self.rebind()

    def git(self, *arguments: str) -> str:
        return subprocess.run(
            ["git", "-C", str(self.root), *arguments],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    def capture(self) -> dict:
        # Collection provenance has its own executable coverage; this fixture
        # isolates the reader with an explicitly synthetic admitted writer row.
        with mock.patch.object(
            round_evidence, "admitted_probe", return_value={"writers": [self.writer]}
        ):
            return subject.snapshot(
                self.root, [{}], "producer:fixture", self.identity_directory
            )

    def write_record(self) -> None:
        self.record_path.write_text(json.dumps(self.record) + "\n")

    def test_snapshot_waits_for_a_writer_joined_in_the_current_second(self) -> None:
        second = datetime(2026, 1, 1, tzinfo=UTC)
        now = second + timedelta(milliseconds=200)
        joined = second + timedelta(milliseconds=100)
        self.writer["joined_at"] = joined.isoformat()
        state_times = []
        read_state = subject._state

        def sleep(seconds):
            nonlocal now
            now += timedelta(seconds=seconds)

        def state(root):
            state_times.append(now)
            return read_state(root)

        with (
            mock.patch.object(subject, "datetime") as clock,
            mock.patch("time.sleep", side_effect=sleep) as sleeping,
            mock.patch.object(subject, "_state", side_effect=state),
        ):
            clock.now.side_effect = lambda _: now
            captured = self.capture()
        sleeping.assert_called_once_with(0.8)
        captured_at = subject._instant(captured["captured_at"])
        self.assertGreater(captured_at, joined)
        self.assertEqual(captured_at, state_times[-1])

    def test_snapshot_refuses_a_future_writer_without_waiting(self) -> None:
        now = datetime(2026, 1, 1, tzinfo=UTC) + timedelta(milliseconds=100)
        self.writer["joined_at"] = (now + timedelta(milliseconds=100)).isoformat()
        with (
            mock.patch.object(subject, "datetime") as clock,
            mock.patch("time.sleep") as sleeping,
            self.assertRaisesRegex(ValueError, "writer must join before gate snapshot"),
        ):
            clock.now.return_value = now
            self.capture()
        sleeping.assert_not_called()

    def rebind(self) -> None:
        _, binding = context_packet.protected_payload(
            self.context["protected_dispatch"]
        )
        self.admission["dispatch_payload_binding"] = binding

    def read(self, **overrides) -> dict:
        arguments = {
            "gate": "full regression",
            "command": shlex.join(self.command),
            "executables": [],
            "pythons": [sys.executable],
            "environment": [],
        }
        return subject.read(self.context, self.admission, **{**arguments, **overrides})

    def test_native_producer_log_is_read_but_gate_argv_is_never_replayed(self) -> None:
        native_run = subprocess.run

        def forbid_gate_argv(command, *args, **kwargs):
            if list(command) == self.command:
                raise AssertionError("recorded gate argv was replayed")
            return native_run(command, *args, **kwargs)

        with (
            mock.patch.object(
                round_evidence,
                "full_gate_run",
                side_effect=AssertionError("gate replay"),
            ),
            mock.patch.object(subprocess, "run", side_effect=forbid_gate_argv),
        ):
            result = self.read()
        self.assertEqual("native gate output\n", result["full_log"])
        self.assertEqual(0, result["native_exit"])
        self.assertTrue(result["mechanical_evidence_only"])
        self.assertFalse(result["reusable_verdict"])
        self.assertNotEqual(result["execution_owner"], result["verdict_owner"])

    def test_v2_descriptor_stays_compact_for_ten_and_ten_thousand_inputs(self) -> None:
        for count in (10, 10_000):
            with self.subTest(count=count):
                state = copy.deepcopy(self.before["state"])
                state["tracked_inputs"] = {
                    f"synthetic-{index:05d}.md": {
                        "mode": "100644",
                        "sha256": "a" * 64,
                        "git_blob": "b" * 40,
                    }
                    for index in range(count)
                }
                before = copy.deepcopy(self.before)
                before["state"] = state
                with mock.patch.object(subject, "_state", return_value=state):
                    descriptor = subject.bind(
                        self.root, before, self.record_path, self.log
                    )
                compact = json.dumps(
                    descriptor["before"], separators=(",", ":"), ensure_ascii=False
                )
                self.assertLessEqual(len(compact), 1000)
                self.assertEqual(
                    count, descriptor["before"]["state"]["tracked_input_count"]
                )

    def test_v1_descriptor_remains_readable(self) -> None:
        self.descriptor["schema"] = subject.LEGACY_SCHEMA
        self.descriptor["before"] = copy.deepcopy(self.before)
        self.descriptor.pop("environment", None)
        self.rebind()
        self.assertEqual(self.head, self.read()["measured"])

    def test_v2_without_environment_sidecar_uses_the_current_environment(self) -> None:
        environment_path = self.log.with_name(self.log.name + ".environment.json")
        original = environment_path.read_bytes()
        environment_path.unlink()
        self.descriptor.pop("environment", None)
        self.rebind()
        try:
            self.assertEqual(self.head, self.read()["measured"])
        finally:
            environment_path.write_bytes(original)

    def test_recorded_environment_drives_protected_identity_and_gate_reuse(
        self,
    ) -> None:
        from tests.test_round_evidence import full_gate_section

        environment_path = self.log.with_name(self.log.name + ".environment.json")
        values, refused = round_evidence.recorded_environment(
            environment_path, self.record
        )
        self.assertEqual([], refused)
        self.assertIsNone(subject.recorded_environ({"PATH": None}).get("PATH"))
        recorded = subject.recorded_environ(values)
        with mock.patch.dict(
            os.environ, {"PATH": "/fixture-prefix:" + os.environ["PATH"]}
        ):
            reading = self.read()
            self.assertEqual(self.head, reading["measured"])
            identity = subject._identity(
                self.root,
                [self.command[0]],
                [sys.executable],
                [],
                self.before["identity_directory"],
                environ=recorded,
            )
            self.assertEqual(
                {
                    key: self.record[key]
                    for key in ("executables", "pythons", "environment")
                },
                identity,
            )
            report = self.root / "docs/impl-guides/evidence-report.md"
            report.parent.mkdir(parents=True, exist_ok=True)
            report.write_text(full_gate_section(self.record))
            self.git("add", "docs/impl-guides/evidence-report.md")
            self.git("commit", "-qm", "bind fixture gate report")
            report_head = self.git("rev-parse", "HEAD")
            admitted = round_evidence.full_gate_reuse(
                self.root,
                self.head,
                report_head,
                implementation_report="docs/impl-guides/evidence-report.md",
                gate="full regression",
                command=shlex.join(self.command),
                environment=environment_path,
            )
        self.assertTrue(admitted["reusable"], admitted["reasons"])
        self.assertEqual([], admitted["identity"]["mismatches"])
        sidecar = json.loads(environment_path.read_text())
        sidecar["environment"]["PATH"] = "/forged:" + str(
            sidecar["environment"].get("PATH")
        )
        environment_path.write_text(json.dumps(sidecar))
        _, changed_refused = round_evidence.recorded_environment(
            environment_path, self.record
        )
        self.assertTrue(changed_refused)
        rejected = round_evidence.full_gate_reuse(
            self.root,
            self.head,
            report_head,
            implementation_report="docs/impl-guides/evidence-report.md",
            gate="full regression",
            command=shlex.join(self.command),
            environment=environment_path,
        )
        self.assertFalse(rejected["reusable"])
        self.assertTrue(
            any(
                "does not re-derive the recorded digest" in reason
                for reason in rejected["reasons"]
            ),
            rejected["reasons"],
        )

    def test_native_second_precision_allows_equal_start_and_end(self) -> None:
        self.record["ended_at"] = self.record["started_at"]
        self.write_record()
        self.descriptor = subject.bind(
            self.root, self.before, self.record_path, self.log
        )
        self.context["protected_dispatch"]["envelope"][subject.ENVELOPE_KEY] = (
            self.descriptor
        )
        self.admission["admission_started_at"] = self.descriptor["bound_at"]
        self.admission["direct_launch_receipt"]["issued_at"] = self.descriptor[
            "bound_at"
        ]
        self.rebind()
        self.assertEqual(0, self.read()["native_exit"])

    def test_changed_unbound_external_pointer_is_refused(self) -> None:
        original = self.log.read_bytes()
        other = self.directory / "other.log"
        other.write_bytes(original)
        self.descriptor["log"]["path"] = str(other)
        with self.assertRaisesRegex(ValueError, "not bound"):
            self.read()

    def test_changed_log_or_record_bytes_are_refused(self) -> None:
        for path in (self.log, self.record_path):
            with self.subTest(path=path.name):
                original = path.read_bytes()
                path.write_bytes(original + b" ")
                with self.assertRaisesRegex(ValueError, "bound evidence bytes changed"):
                    self.read()
                path.write_bytes(original)

    def test_independent_command_gate_runtime_and_environment_must_match(self) -> None:
        for override in (
            {"command": "/bin/true"},
            {"gate": "acceptance sweep"},
            {"executables": ["/bin/true"]},
            {"pythons": []},
            {"environment": ["UNDECLARED_GATE_SELECTOR"]},
        ):
            with self.subTest(override=override), self.assertRaises(ValueError):
                self.read(**override)

    def test_a_record_with_an_empty_interpreter_section_is_refused_at_bind(
        self,
    ) -> None:
        self.record = {**self.record, "pythons": {}}
        self.write_record()
        with self.assertRaisesRegex(ValueError, "empty pythons identity section"):
            subject.bind(self.root, self.before, self.record_path, self.log)

    def test_changed_environment_sidecar_is_refused(self) -> None:
        environment_path = self.log.with_name(self.log.name + ".environment.json")
        original = environment_path.read_bytes()
        changed = json.loads(original)
        changed["environment"]["PATH"] = "/forged:" + str(
            changed["environment"].get("PATH")
        )
        environment_path.write_text(json.dumps(changed))
        try:
            with self.assertRaisesRegex(
                ValueError, "environment evidence bytes changed"
            ):
                self.read()
        finally:
            environment_path.write_bytes(original)

    def test_document_commit_cannot_reuse_same_head_reading(self) -> None:
        (self.root / "report.md").write_bytes(b"new report\n")
        self.git("add", "report.md")
        self.git("commit", "-qm", "new report")
        with self.assertRaises(ValueError):
            self.read()

    def test_dirty_and_assume_unchanged_input_bytes_are_refused(self) -> None:
        (self.root / "input.md").write_bytes(b"changed\n")
        with self.assertRaises(ValueError):
            self.read()
        self.git("update-index", "--assume-unchanged", "input.md")
        with self.assertRaisesRegex(ValueError, "tracked bytes differ"):
            subject._state(self.root)

    def test_another_physical_checkout_is_not_same_head_evidence(self) -> None:
        linked = self.directory / "linked"
        self.git("worktree", "add", "--detach", str(linked), self.head)
        self.addCleanup(lambda: self.git("worktree", "remove", str(linked)))
        self.context["protected_dispatch"]["root"] = str(linked)
        self.rebind()
        with self.assertRaisesRegex(ValueError, "physical checkout changed"):
            self.read()

    def test_missing_dirty_or_different_writer_union_is_refused(self) -> None:
        cases = [
            [],
            [{**self.writer, "workspace_closeout": "dirty"}],
            [{**self.writer, "owner": "different:writer"}],
        ]
        for writers in cases:
            with self.subTest(writers=writers):
                self.descriptor["before"]["writers"] = writers
                self.rebind()
                with self.assertRaises(ValueError):
                    self.read()

    def test_live_writer_and_producer_verdict_overlap_are_refused(self) -> None:
        for change in (
            {
                "writers": [
                    {**self.writer, "joined_at": self.admission["admission_started_at"]}
                ]
            },
            {"producer_id": "verifier:fixture", "execution_owner": "verifier:fixture"},
        ):
            original = copy.deepcopy(self.descriptor["before"])
            with self.subTest(change=change):
                self.descriptor["before"].update(change)
                self.rebind()
                with self.assertRaises(ValueError):
                    self.read()
            self.descriptor["before"] = original

    def test_native_nonzero_result_and_retrospective_snapshot_are_refused(self) -> None:
        self.record["exit"] = 23
        self.write_record()
        with self.assertRaisesRegex(ValueError, "exit 23"):
            subject.bind(self.root, self.before, self.record_path, self.log)
        self.record["exit"] = 0
        self.write_record()
        self.before["captured_at"] = (
            datetime.now(UTC) + timedelta(seconds=10)
        ).isoformat()
        with self.assertRaisesRegex(ValueError, "outside snapshot bounds"):
            subject.bind(self.root, self.before, self.record_path, self.log)

    def test_native_record_log_binding_is_independently_checked(self) -> None:
        self.record["log_bytes"] += 1
        self.write_record()
        self.descriptor["record"]["sha256"] = hashlib.sha256(
            self.record_path.read_bytes()
        ).hexdigest()
        self.rebind()
        with self.assertRaisesRegex(ValueError, "full log bytes"):
            self.read()

    def test_symlinked_external_evidence_is_refused(self) -> None:
        alias = self.directory / "alias.log"
        alias.symlink_to(self.log)
        with self.assertRaisesRegex(ValueError, "canonical"):
            subject.bind(self.root, self.before, self.record_path, alias)

    def test_macos_var_root_alias_is_normalized_while_symlinks_stay_refused(
        self,
    ) -> None:
        if sys.platform != "darwin" or not str(self.record_path).startswith(
            ("/private/var/", "/private/tmp/")
        ):
            self.skipTest("macOS /private/{var,tmp} root alias test")
        var_record = Path(str(self.record_path).removeprefix("/private"))
        var_log = Path(str(self.log).removeprefix("/private"))
        descriptor = subject.bind(self.root, self.before, var_record, var_log)
        self.assertEqual(descriptor["record"]["path"], str(self.record_path))
        self.assertEqual(descriptor["log"]["path"], str(self.log))
        # A symlink inside the same /var directory is still refused.
        alias = self.directory / "var-alias.log"
        alias.symlink_to(self.log)
        var_alias = Path(str(alias).removeprefix("/private"))
        with self.assertRaisesRegex(ValueError, "canonical"):
            subject.bind(self.root, self.before, var_record, var_alias)

    def test_public_reader_requires_actual_admission_path(self) -> None:
        context = self.directory / "context.json"
        admission = self.directory / "admission.json"
        context.write_text(json.dumps(self.context))
        admission.write_text(json.dumps(self.admission))
        arguments = [
            "read",
            "--context",
            str(context),
            "--admission",
            str(admission),
            "--gate",
            "full regression",
            "--command",
            shlex.join(self.command),
            "--python",
            sys.executable,
        ]
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(0, subject.main(arguments))
        self.assertEqual(self.head, json.loads(output.getvalue())["measured"])
        foreign = self.directory / "draft.json"
        foreign.write_bytes(admission.read_bytes())
        arguments[arguments.index(str(admission))] = str(foreign)
        with redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(1, subject.main(arguments))
        self.assertIn("actual broker-owned admission", errors.getvalue())

    def test_launch_context_read_commands_keep_the_published_command_independent(self):
        context = self.directory / "launch context.json"
        admission = self.directory / "admission.json"
        log = self.directory / "additional-identities.log"
        with mock.patch.dict(os.environ, {"EXTRA_GATE_SELECTOR": "fixture"}):
            self.record = round_evidence.full_gate_run(
                self.root,
                ["full regression", "quality gates"],
                self.command,
                pythons=[sys.executable, "python3"],
                executables=["/bin/echo"],
                environment=["EXTRA_GATE_SELECTOR"],
                log=log,
            )
        self.write_record()
        envelope = self.context["protected_dispatch"]["envelope"]
        envelope[subject.ENVELOPE_KEY] = subject.bind(
            self.root, self.before, self.record_path, log
        )
        execution = protected_codex._protected_execution(
            envelope, self.root, context, self.directory
        )
        envelope["protected_execution"] = execution
        started = datetime.now(UTC).isoformat()
        self.admission["admission_started_at"] = started
        self.admission["direct_launch_receipt"]["issued_at"] = started
        self.rebind()
        context.write_text(json.dumps(self.context))
        admission.write_text(json.dumps(self.admission))
        commands = execution["gate_evidence_read"]
        self.assertEqual(len(self.record["gates"]), len(commands))
        for gate, command in zip(self.record["gates"], commands, strict=True):
            arguments = shlex.split(command)
            self.assertEqual(
                [sys.executable, "-B", str(Path(subject.__file__).resolve()), "read"],
                arguments[:4],
            )
            self.assertEqual(str(context), arguments[arguments.index("--context") + 1])
            self.assertEqual(
                str(admission), arguments[arguments.index("--admission") + 1]
            )
            self.assertEqual(
                ["EXTRA_GATE_SELECTOR"],
                [
                    value
                    for option, value in zip(arguments, arguments[1:], strict=False)
                    if option == "--env"
                ],
            )
            command_index = arguments.index("--command") + 1
            self.assertEqual(
                "<published gate command you read yourself>", arguments[command_index]
            )
            self.assertEqual(gate, arguments[arguments.index("--gate") + 1])
            arguments[command_index] = shlex.join(self.command)
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(0, subject.main(arguments[3:]))
            self.assertEqual(self.head, json.loads(output.getvalue())["measured"])
            arguments[command_index] = "/bin/false"
            with redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(1, subject.main(arguments[3:]))
            self.assertIn("independently supplied published command", errors.getvalue())

    def test_absent_or_unreadable_descriptor_keeps_the_original_launch_instructions(
        self,
    ):
        context = self.directory / "context.json"
        unmodified = {
            "route": "fresh-app-server-stdio",
            "evidence_directory": str(self.directory),
            "instructions": "First call plumbrule_admission with no arguments. Use its native record and state in the report. "
            + protected_workspace.PROMPT_BRIDGE,
        }
        corrupt = {
            **self.descriptor,
            "record": {**self.descriptor["record"], "sha256": "0" * 64},
        }
        for envelope in (
            {},
            {subject.ENVELOPE_KEY: {}},
            {subject.ENVELOPE_KEY: corrupt},
        ):
            with self.subTest(envelope=envelope):
                self.assertEqual(
                    unmodified,
                    protected_codex._protected_execution(
                        envelope, self.root, context, self.directory
                    ),
                )

    @unittest.skipUnless(sys.platform == "darwin", "needs a native macOS sandbox")
    def test_native_read_only_shell_reads_full_evidence_without_temp_writes(
        self,
    ) -> None:
        context = self.directory / "context.json"
        admission = self.directory / "admission.json"
        context.write_text(json.dumps(self.context))
        admission.write_text(json.dumps(self.admission))
        result = subprocess.run(
            [
                "/usr/bin/sandbox-exec",
                "-p",
                '(version 1) (allow default) (deny file-write*) (allow file-write* (literal "/dev/null"))',
                sys.executable,
                "-B",
                str(Path(subject.__file__).resolve()),
                "read",
                "--context",
                str(context),
                "--admission",
                str(admission),
                "--gate",
                "full regression",
                "--command",
                shlex.join(self.command),
                "--python",
                sys.executable,
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        reading = json.loads(result.stdout)
        self.assertEqual("native gate output\n", reading["full_log"])
        self.assertEqual([], list(self.identity_directory.iterdir()))


if __name__ == "__main__":
    unittest.main()
