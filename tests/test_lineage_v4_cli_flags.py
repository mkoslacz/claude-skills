"""CLI flag-vocabulary tests: --expect and --expected-heads on every CAS writer.

`append`, `register-artifact` and `impl-verify-batch` all gate their CAS
append on the same precondition that the contract, every request schema and
every error string call `expected_graph_heads`, while the CLI itself
originally accepted only the abbreviated `--expect`
(docs/audits/pipeline-review-20260727.md#8). These tests prove the
`--expected-heads` alias actually reaches each writer and advances the graph
-- not just that argparse accepts the flag -- that `--expect` keeps working,
that passing both spellings with the same value is accepted, and that passing
them with different values is refused rather than silently resolved.
"""

from __future__ import annotations

import ast
import contextlib
import inspect
import io
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from lineage.cli import (
    EXIT_BY_STATUS,
    SUBCOMMAND_HANDLERS,
    HostIOError,
    emit_unread_request_key_refusal,
    host_io_reason,
    load_json,
    refuse_missing_request_keys,
)
from lineage.cli import main as cli_main
from lineage.digests import file_digest
from lineage.linter import lint

from tests.lineage_test_support import LedgerHarness, ref_set


def run_cli(*argv: str) -> tuple[int, str]:
    """Invoke the shared launcher's entry point and capture its only output."""

    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        exit_code = cli_main(list(argv))
    return exit_code, captured.getvalue()


class LineageV4CliFlagsTests(unittest.TestCase):
    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def write_json(self, path: Path, value: Any) -> str:
        path.write_text(json.dumps(value), encoding="utf-8")
        return str(path)

    def test_append_accepts_either_spelling_alone(self) -> None:
        """The old and new spellings each work standalone on the generic writer."""

        h = self.harness()

        expect_refs = ref_set(
            h.primary_repo_id, h.primary_component, "cli-flags-append-expect"
        )
        expect_event = self.write_json(
            h.root / "append-expect.json",
            h.raw_event(
                "evt-run-cli-flags-expect",
                "run_recorded",
                {
                    "run_id": "run-cli-flags-expect",
                    "run_type": "integration",
                    "ref_set": expect_refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
                scope=h.scope(expect_refs),
            ),
        )
        exit_code, output = run_cli(
            "append",
            "--root",
            str(h.root),
            "--event",
            expect_event,
            "--expect",
            ",".join(h.heads),
        )
        self.assertEqual(0, exit_code)
        self.assertIn('"status": "complete"', output)

        expected_heads_refs = ref_set(
            h.primary_repo_id, h.primary_component, "cli-flags-append-expected-heads"
        )
        expected_heads_event = self.write_json(
            h.root / "append-expected-heads.json",
            h.raw_event(
                "evt-run-cli-flags-expected-heads",
                "run_recorded",
                {
                    "run_id": "run-cli-flags-expected-heads",
                    "run_type": "integration",
                    "ref_set": expected_heads_refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
                scope=h.scope(expected_heads_refs),
            ),
        )
        exit_code, output = run_cli(
            "append",
            "--root",
            str(h.root),
            "--event",
            expected_heads_event,
            "--expected-heads",
            ",".join(h.heads),
        )
        self.assertEqual(0, exit_code)
        self.assertIn('"status": "complete"', output)

    def test_expect_and_expected_heads_are_interchangeable_across_a_real_cas_chain(
        self,
    ) -> None:
        """Walk append -> register-artifact -> append with a different spelling
        at each step, proving both writers accept both names and genuinely
        advance the graph, not just argparse.

        Step 3 passes both flags together with the *same* value: the two
        flags name one field, so stating it twice consistently is treated as
        explicit, not ambiguous (the deliberate decision the card leaves
        open).
        """

        h = self.harness()
        case_id = "case-cli-flag-alias"
        h.open_case(case_id)
        moved = ref_set(
            h.primary_repo_id, h.primary_component, "moved-through-cli-flags"
        )

        # Step 1 -- append, using --expect alone.
        run_event = self.write_json(
            h.root / "flags-run.json",
            h.raw_event(
                "evt-run-cli-flags",
                "run_recorded",
                {
                    "run_id": "run-cli-flags",
                    "run_type": "implementation",
                    "ref_set": moved,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
                scope=h.scope(moved),
            ),
        )
        exit_code, output = run_cli(
            "append",
            "--root",
            str(h.root),
            "--event",
            run_event,
            "--expect",
            ",".join(h.heads),
        )
        self.assertEqual(0, exit_code)
        self.assertIn('"status": "complete"', output)

        # Step 2 -- register-artifact, using --expected-heads alone.
        report = h.root / "flags-report.md"
        report.write_text("# cli flags implementation report\n", encoding="utf-8")
        content_digest = file_digest(report)
        artifact_event = self.write_json(
            h.root / "flags-artifact.json",
            h.raw_event(
                "evt-artifact-cli-flags",
                "artifact_registered",
                {
                    "artifact_id": "artifact-cli-flags",
                    "artifact_type": "implementation_report",
                    # `register_finalized_artifact` binds the locator: its
                    # repository key must be a registered `repo_key` and its
                    # revision the `head` of one admitted ref.
                    "document_ref": (
                        f"repo:{h.graph.repositories[h.primary_repo_id]['repo_key']}"
                        f"@{moved[0]['head']}:docs/cli-flags.md"
                    ),
                    "content_digest": content_digest,
                    "ref_set": moved,
                    "run_id": "run-cli-flags",
                    "based_on": [],
                },
                scope=h.scope(moved),
            ),
        )
        exit_code, output = run_cli(
            "register-artifact",
            "--root",
            str(h.root),
            "--event",
            artifact_event,
            "--expected-heads",
            ",".join(h.heads),
            "--artifact-file",
            str(report),
        )
        self.assertEqual(0, exit_code)
        self.assertIn('"status": "complete"', output)

        # Step 3 -- the movement record through the generic append, using both
        # spellings with the same value. `integration_recorded` is an ordinary
        # lifecycle event in the lean root, so the same subcommand carries it.
        frontier = ",".join(h.heads)
        integration_event = self.write_json(
            h.root / "flags-integration.json",
            h.raw_event(
                "evt-integration-cli-flags",
                "integration_recorded",
                {
                    "operation": "manual_hotfix",
                    "expected_head_set": h.base_refs,
                    "result_ref_set": moved,
                    "attempt_ids": [],
                    "attempt_source_ref_sets": [],
                    "case_ids": [],
                    "reason": "cli flag alias coverage, both spellings, same value",
                },
                scope=h.scope(moved),
            ),
        )
        exit_code, output = run_cli(
            "append",
            "--root",
            str(h.root),
            "--event",
            integration_event,
            "--expect",
            frontier,
            "--expected-heads",
            frontier,
        )
        self.assertEqual(0, exit_code)
        self.assertIn('"status": "complete"', output)

        graph = h.graph
        self.assertEqual(
            moved[0]["head"],
            graph.current_refs[(h.primary_repo_id, h.primary_component)]["head"],
        )
        self.assertEqual("open", graph.cases[case_id]["outcome"])
        self.assertEqual("complete", lint(h.root)["status"])

    def test_expected_heads_alias_reaches_the_dedicated_impl_verify_writer(
        self,
    ) -> None:
        """The third subcommand carrying this flag was not named by the
        source finding's list, but it is the identical flag in the same
        file, so it gets the same alias rather than being left the one
        writer where --expected-heads still fails.
        """

        h = self.harness()
        case_id = "case-cli-flag-alias-verify"
        h.open_case(case_id)
        guide = h.guide("guide-cli-flag-alias", h.base_refs, case_ids=[case_id])
        h.start_attempt("attempt-cli-flag-alias", guide, [case_id], h.base_refs)
        h.progress_attempt("attempt-cli-flag-alias", h.base_refs)
        report = h.root / "verify-cli-flag-alias.md"
        report.write_text("# verification\n\nNone.\n", encoding="utf-8")
        repo_key = h.graph.repositories[h.primary_repo_id]["repo_key"]
        request_file = self.write_json(
            h.root / "verify-cli-flag-alias-batch.json",
            {
                "run_event": h.raw_event(
                    "evt-run-cli-flag-alias-verify",
                    "run_recorded",
                    {
                        "run_id": "run-cli-flag-alias-verify",
                        "run_type": "verification",
                        "ref_set": h.base_refs,
                        "input_artifact_ids": [],
                        "status": "completed",
                    },
                    scope=h.scope(h.base_refs),
                ),
                "artifact_event": h.raw_event(
                    "evt-artifact-cli-flag-alias-verify",
                    "artifact_registered",
                    {
                        "artifact_id": "artifact-cli-flag-alias-verify",
                        "artifact_type": "verification_report",
                        "document_ref": (
                            f"repo:{repo_key}@{h.base_refs[0]['head']}"
                            ":docs/verify-cli-flag-alias.md"
                        ),
                        "content_digest": file_digest(report),
                        "ref_set": h.base_refs,
                        "run_id": "run-cli-flag-alias-verify",
                        "based_on": [],
                    },
                    scope=h.scope(h.base_refs),
                ),
                "observation_events": [
                    h.raw_event(
                        "evt-observation-cli-flag-alias",
                        "observation_recorded",
                        {
                            "observation_id": "observation-cli-flag-alias",
                            "artifact_id": "artifact-cli-flag-alias-verify",
                            "run_id": "run-cli-flag-alias-verify",
                            "case_id": case_id,
                            "status": "not_observed",
                            "ref_set": h.base_refs,
                        },
                        scope=h.scope(h.base_refs),
                    )
                ],
                "verification_event": h.raw_event(
                    "evt-cli-flag-alias-verify",
                    "verification_recorded",
                    {
                        "verify_artifact_id": "artifact-cli-flag-alias-verify",
                        "verification_run_id": "run-cli-flag-alias-verify",
                        "guide_artifact_id": guide,
                        "attempt_ids": ["attempt-cli-flag-alias"],
                        "verified_ref_set": h.base_refs,
                        "outcome": "passed",
                        "case_results": [{"case_id": case_id, "result": "resolved"}],
                    },
                    scope=h.scope(h.base_refs),
                ),
            },
        )
        exit_code, output = run_cli(
            "impl-verify-batch",
            "--root",
            str(h.root),
            "--request",
            request_file,
            "--artifact-file",
            str(report),
            "--expected-heads",
            ",".join(h.heads),
        )
        self.assertEqual(0, exit_code)
        self.assertIn('"status": "complete"', output)
        self.assertEqual("verified_resolved", h.graph.cases[case_id]["outcome"])

    def test_missing_both_spellings_is_refused_not_defaulted(self) -> None:
        """Omitting the precondition entirely is a usage error, never an
        implied GENESIS or an implied current frontier.
        """

        with tempfile.TemporaryDirectory(prefix="lineage-v4-cli-flags-") as raw_root:
            root = Path(raw_root)
            event_file = self.write_json(
                root / "event.json",
                {
                    "event_id": "evt-missing-heads",
                    "event_type": "run_recorded",
                    "project": {},
                    "scope": [],
                    "payload": {},
                },
            )
            exit_code, output = run_cli(
                "append", "--root", str(root), "--event", event_file
            )
            self.assertEqual(13, exit_code)
            self.assertIn("MISSING_ARGUMENT", output)

    def test_conflicting_spellings_are_refused_rather_than_silently_resolved(
        self,
    ) -> None:
        """Two different values for the one CAS precondition must fail loudly:
        a silent pick between them is exactly the kind of CAS mistake this
        precondition exists to catch.
        """

        with tempfile.TemporaryDirectory(prefix="lineage-v4-cli-flags-") as raw_root:
            root = Path(raw_root)
            event_file = self.write_json(
                root / "event.json",
                {
                    "event_id": "evt-conflicting-heads",
                    "event_type": "run_recorded",
                    "project": {},
                    "scope": [],
                    "payload": {},
                },
            )
            exit_code, output = run_cli(
                "append",
                "--root",
                str(root),
                "--event",
                event_file,
                "--expect",
                "evt-one",
                "--expected-heads",
                "evt-two",
            )
            self.assertEqual(13, exit_code)
            self.assertIn("CONFLICTING_EXPECTED_HEADS", output)

    def test_help_text_names_the_canonical_field_on_every_cas_subcommand(self) -> None:
        """`--help` on each of the three writers must name `expected_graph_heads`
        so an operator reading only the CLI, not the contract, still learns
        the canonical spelling.
        """

        for command in (
            "append",
            "register-artifact",
            "impl-verify-batch",
        ):
            captured = io.StringIO()
            with (
                contextlib.redirect_stdout(captured),
                self.assertRaises(SystemExit) as raised,
            ):
                cli_main([command, "--help"])
            self.assertEqual(0, raised.exception.code)
            help_text = captured.getvalue()
            self.assertIn(
                "expected_graph_heads",
                help_text,
                f"{command} --help must name the canonical field expected_graph_heads",
            )
            self.assertIn("--expect ", help_text)
            self.assertIn("--expected-heads", help_text)


class JsonInputAndBrokenPipeTests(unittest.TestCase):
    """IMPL-8 — request failures and closed stdout stay inside the CLI contract."""

    REPOSITORY_ROOT = Path(__file__).resolve().parent.parent

    def test_load_json_separates_host_read_decode_and_parse_failures(self) -> None:
        with tempfile.TemporaryDirectory(prefix="lineage-json-failures-") as directory:
            root = Path(directory)
            request = root / "request.json"
            read_error = PermissionError(13, "Permission denied", str(request))
            with (
                mock.patch.object(Path, "read_text", side_effect=read_error),
                self.assertRaises(HostIOError) as refusal,
            ):
                load_json(str(request))
            self.assertEqual(
                "HOST_IO_UNAVAILABLE:PermissionError:request.json",
                host_io_reason(refusal.exception),
            )

            request.write_bytes(b"\xff")
            with self.assertRaisesRegex(ValueError, "^INVALID_UTF8:request\\.json$"):
                load_json(str(request))

            request.write_text("{", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "^INVALID_JSON:request\\.json$"):
                load_json(str(request))

    def test_request_read_failure_returns_the_unavailable_status(self) -> None:
        with tempfile.TemporaryDirectory(prefix="lineage-json-hostio-") as directory:
            root = Path(directory)
            event = root / "event.json"
            read_error = PermissionError(13, "Permission denied", str(event))
            with mock.patch.object(Path, "read_text", side_effect=read_error):
                exit_code, output = run_cli(
                    "append",
                    "--root",
                    str(root),
                    "--event",
                    str(event),
                    "--expect",
                    "GENESIS",
                )

        self.assertEqual(EXIT_BY_STATUS["unavailable"], exit_code)
        payload = json.loads(output)
        self.assertEqual("unavailable", payload["status"])
        self.assertEqual(
            ["HOST_IO_UNAVAILABLE:PermissionError:event.json"], payload["reasons"]
        )

    def test_closed_stdout_keeps_the_actual_child_exit_code_declared(self) -> None:
        """Use a readerless pipe, then inspect the child directly — no shell
        pipeline can replace the producer's exit code with `head`'s success.
        """

        script = """
import os
import sys
from lineage.cli import main

reader, writer = os.pipe()
os.close(reader)
os.dup2(writer, sys.stdout.fileno())
os.close(writer)
exit_code = main(["lint", "--root", sys.argv[1]])
sink = os.open(os.devnull, os.O_WRONLY)
os.dup2(sink, sys.stdout.fileno())
os.close(sink)
raise SystemExit(exit_code)
"""
        with tempfile.TemporaryDirectory(prefix="lineage-broken-pipe-") as directory:
            completed = subprocess.run(
                [sys.executable, "-u", "-B", "-c", script, directory],
                cwd=self.REPOSITORY_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(EXIT_BY_STATUS["unavailable"], completed.returncode)
        self.assertEqual("", completed.stderr)


def request_default_sites(source: str) -> list[tuple[str, str, int]]:
    """Inventory every two-argument `request.get` by handler and source line."""

    tree = ast.parse(source)
    sites = []
    for function in ast.walk(tree):
        if not isinstance(function, ast.FunctionDef):
            continue
        for call in ast.walk(function):
            if not (
                isinstance(call, ast.Call)
                and isinstance(call.func, ast.Attribute)
                and call.func.attr == "get"
                and isinstance(call.func.value, ast.Name)
                and call.func.value.id == "request"
                and len(call.args) == 2
                and isinstance(call.args[0], ast.Constant)
                and isinstance(call.args[0].value, str)
            ):
                continue
            sites.append((function.name, call.args[0].value, call.lineno))
    return sorted(sites)


def required_request_key_calls(source: str) -> list[tuple[str, str, int]]:
    """Read every literal key guarded by the shared missing-key boundary."""

    tree = ast.parse(source)
    calls = []
    for function in ast.walk(tree):
        if not isinstance(function, ast.FunctionDef):
            continue
        for call in ast.walk(function):
            if not (
                isinstance(call, ast.Call)
                and isinstance(call.func, ast.Name)
                and call.func.id == "refuse_missing_request_keys"
            ):
                continue
            calls.extend(
                (function.name, key.value, call.lineno)
                for key in call.args[1:]
                if isinstance(key, ast.Constant) and isinstance(key.value, str)
            )
    return sorted(calls)


class IngressRequestKeyCoverageTests(unittest.TestCase):
    """IMPL-11 — every request default is either required or explicitly intentional."""

    CLI_SOURCE = Path(__file__).resolve().parent.parent / "lineage" / "cli.py"
    INTENTIONAL_DEFAULTS = {
        # A registered document route derives findings from its bytes, so it
        # deliberately arrives without `findings` in the JSON request.
        ("run_ingest_findings", "findings"),
        # This is a second spelling, not a caller value dropped by a default.
        ("run_ingest_proposal", "expected_graph_heads"),
    }

    def setUp(self) -> None:
        self.source = self.CLI_SOURCE.read_text(encoding="utf-8")
        self.defaults = request_default_sites(self.source)
        self.required = required_request_key_calls(self.source)

    def test_the_inventory_covers_every_live_request_default(self) -> None:
        live = {(function, key) for function, key, _ in self.defaults}
        self.assertEqual(
            {
                ("run_ingest_review", "findings"),
                ("run_ingest_review", "source_available"),
                ("run_ingest_proposal", "items"),
                ("run_ingest_proposal", "expected_graph_heads"),
                ("run_ingest_proposal", "source_available"),
                ("run_ingest_findings", "findings"),
                ("run_ingest_merged_review", "source_artifacts"),
                ("run_ingest_merged_review", "presentation_rows"),
                ("run_ingest_merged_review", "source_available"),
            },
            live,
        )

        guarded = {(function, key) for function, key, _ in self.required}
        for function, key, default_line in self.defaults:
            subject = (function, key)
            if subject in self.INTENTIONAL_DEFAULTS:
                continue
            with self.subTest(subject=subject):
                self.assertIn(subject, guarded)
                self.assertTrue(
                    any(
                        guarded_function == function
                        and guarded_key == key
                        and guard_line < default_line
                        for guarded_function, guarded_key, guard_line in self.required
                    ),
                    f"{subject} is guarded only after its default is read",
                )

    def test_the_inventory_classifier_detects_a_new_default(self) -> None:
        mutated = self.source + (
            "\n\ndef run_ingest_escape(args):\n"
            "    request = load_json(args.request)\n"
            "    return request.get('rows', [])\n"
        )
        self.assertIn(
            ("run_ingest_escape", "rows"),
            {(function, key) for function, key, _ in request_default_sites(mutated)},
        )

    def test_missing_defaulted_ingress_keys_are_refused_before_any_write(self) -> None:
        cases = (
            (
                "ingest-review",
                {"expected_graph_heads": ["GENESIS"], "source_available": True},
                "findings",
            ),
            (
                "ingest-review",
                {"expected_graph_heads": ["GENESIS"], "findings": []},
                "source_available",
            ),
            (
                "ingest-proposal",
                {"expected_graph_heads": ["GENESIS"], "source_available": True},
                "items",
            ),
            (
                "ingest-proposal",
                {"expected_graph_heads": ["GENESIS"], "items": []},
                "source_available",
            ),
            (
                "ingest-merged-review",
                {"presentation_rows": [], "source_available": True},
                "source_artifacts",
            ),
            (
                "ingest-merged-review",
                {"source_artifacts": [], "source_available": True},
                "presentation_rows",
            ),
            (
                "ingest-merged-review",
                {"source_artifacts": [], "presentation_rows": []},
                "source_available",
            ),
        )
        with tempfile.TemporaryDirectory(prefix="lineage-request-keys-") as directory:
            root = Path(directory)
            artifact = root / "artifact.md"
            artifact.write_text("# artifact\n", encoding="utf-8")
            for number, (command, request, missing) in enumerate(cases):
                with self.subTest(command=command, missing=missing):
                    request_file = root / f"request-{number}.json"
                    request_file.write_text(json.dumps(request), encoding="utf-8")
                    exit_code, output = run_cli(
                        command,
                        "--root",
                        str(root),
                        "--request",
                        str(request_file),
                        "--artifact-file",
                        str(artifact),
                    )
                    self.assertEqual(EXIT_BY_STATUS["unavailable"], exit_code)
                    payload = json.loads(output)
                    self.assertEqual("unavailable", payload["status"])
                    self.assertEqual([f"MISSING_REF:{missing}"], payload["reasons"])
                    self.assertFalse(payload["appended"])

    def test_explicit_empty_lists_remain_distinct_from_missing_fields(self) -> None:
        for request, keys in (
            (
                {"findings": [], "source_available": True},
                ("findings", "source_available"),
            ),
            ({"items": [], "source_available": True}, ("items", "source_available")),
            (
                {
                    "source_artifacts": [],
                    "presentation_rows": [],
                    "source_available": True,
                },
                ("source_artifacts", "presentation_rows", "source_available"),
            ),
        ):
            with self.subTest(request=request):
                captured = io.StringIO()
                with contextlib.redirect_stdout(captured):
                    self.assertIsNone(refuse_missing_request_keys(request, *keys))
                self.assertEqual("", captured.getvalue())


class HostIoStaysInsideTheStatusContractTests(unittest.TestCase):
    """IMPL-2 — `case_2ac682b7662ff5255ffe70a0`.

    `main()` converts five exception families into a status plus an
    `EXIT_BY_STATUS` code, and `OSError` was not one of them.  `run_gc` unlinks
    staging files outside a `try`, so a permission-denied directory escaped as a
    traceback with nothing on stdout and exit `1` — a code the contract does not
    define.  Reproduced before the fix on this repository.

    Both assertions are required together: a test that only checks "it did not
    raise" passes against a handler that prints nothing and returns an
    undefined code, which is the defect itself.
    """

    @unittest.skipIf(
        getattr(os, "geteuid", lambda: -1)() == 0,
        "root bypasses directory permission bits; the mocked test below is portable",
    )
    def test_gc_on_an_unwritable_staging_directory_reports_unavailable(self) -> None:
        with tempfile.TemporaryDirectory(prefix="lineage-hostio-") as directory:
            root = Path(directory)
            staging = root / ".review-lineage" / "pending"
            staging.mkdir(parents=True)
            (staging / "request.json").write_text("{}", encoding="utf-8")
            staging.chmod(0o500)
            try:
                exit_code, output = run_cli("gc", "--root", str(root))
            finally:
                # Restore before the temporary directory unwinds: an unwritable
                # directory would make its own cleanup the next failure.
                staging.chmod(0o700)
        self.assertEqual(EXIT_BY_STATUS["unavailable"], exit_code)
        payload = json.loads(output)
        self.assertEqual("unavailable", payload["status"])
        self.assertEqual(1, len(payload["reasons"]))
        reason = payload["reasons"][0]
        self.assertTrue(
            reason.startswith("HOST_IO_UNAVAILABLE:"),
            f"reason must be a named host-io code, got {reason!r}",
        )
        self.assertIn("request.json", reason)
        self.assertNotIn(str(root), reason)  # no absolute host path in a reason

    def test_gc_permission_error_is_tested_without_host_permission_semantics(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory(prefix="lineage-hostio-mocked-") as directory:
            root = Path(directory)
            staging = root / ".review-lineage" / "pending"
            staging.mkdir(parents=True)
            request = staging / "request.json"
            request.write_text("{}", encoding="utf-8")
            original_unlink = Path.unlink

            def denied_unlink(path: Path, *args: Any, **kwargs: Any) -> None:
                if path == request:
                    raise PermissionError(13, "Permission denied", str(path))
                original_unlink(path, *args, **kwargs)

            with mock.patch.object(
                Path, "unlink", autospec=True, side_effect=denied_unlink
            ):
                exit_code, output = run_cli("gc", "--root", str(root))

        self.assertEqual(EXIT_BY_STATUS["unavailable"], exit_code)
        payload = json.loads(output)
        self.assertEqual("unavailable", payload["status"])
        self.assertEqual(
            ["HOST_IO_UNAVAILABLE:PermissionError:request.json"], payload["reasons"]
        )

    def test_the_reason_names_the_operation_without_a_host_path(self) -> None:
        error = PermissionError(13, "Permission denied", "/private/var/x/y.json")
        self.assertEqual(
            "HOST_IO_UNAVAILABLE:PermissionError:y.json", host_io_reason(error)
        )
        self.assertEqual(
            "HOST_IO_UNAVAILABLE:OSError:-", host_io_reason(OSError("no filename"))
        )

    @staticmethod
    def _return_nodes(source: str) -> list[ast.Return]:
        return [
            node
            for node in ast.walk(ast.parse(textwrap.dedent(source)))
            if isinstance(node, ast.Return)
        ]

    @staticmethod
    def _exit_status_lookup(value: ast.expr) -> tuple[bool, str | None]:
        if not (
            isinstance(value, ast.Subscript)
            and isinstance(value.value, ast.Name)
            and value.value.id == "EXIT_BY_STATUS"
        ):
            return False, None
        if isinstance(value.slice, ast.Constant) and isinstance(value.slice.value, str):
            return True, value.slice.value
        return True, None

    @staticmethod
    def _is_main_handler_dispatch(value: ast.expr) -> bool:
        """Recognize exactly the only non-status-return in ``main``."""

        if not (
            isinstance(value, ast.Call)
            and len(value.args) == 1
            and isinstance(value.args[0], ast.Name)
            and value.args[0].id == "args"
            and isinstance(value.func, ast.Call)
            and isinstance(value.func.func, ast.Attribute)
            and value.func.func.attr == "get"
            and isinstance(value.func.func.value, ast.Name)
            and value.func.func.value.id == "SUBCOMMAND_HANDLERS"
        ):
            return False
        return (
            len(value.func.args) == 2
            and isinstance(value.func.args[0], ast.Attribute)
            and isinstance(value.func.args[0].value, ast.Name)
            and value.func.args[0].value.id == "args"
            and value.func.args[0].attr == "command"
            and isinstance(value.func.args[1], ast.Name)
            and value.func.args[1].id == "run_lint"
        )

    @classmethod
    def _invalid_return_sites(
        cls, source: str, *, is_main: bool
    ) -> list[tuple[int, str]]:
        """Return any CLI return expression outside the declared mechanisms."""

        invalid = []
        for node in cls._return_nodes(source):
            if node.value is None:
                invalid.append((node.lineno, "None"))
                continue
            is_lookup, status = cls._exit_status_lookup(node.value)
            if is_lookup:
                if status is not None and status not in EXIT_BY_STATUS:
                    invalid.append((node.lineno, ast.unparse(node.value)))
                continue
            if type(node.value) is ast.Constant and type(node.value.value) is int:
                if node.value.value not in EXIT_BY_STATUS.values():
                    invalid.append((node.lineno, ast.unparse(node.value)))
                continue
            if isinstance(node.value, ast.Name) and node.value.id == "refusal":
                continue
            if (
                isinstance(node.value, ast.Call)
                and isinstance(node.value.func, ast.Name)
                and node.value.func.id == "emit_unread_request_key_refusal"
            ):
                continue
            if is_main and cls._is_main_handler_dispatch(node.value):
                continue
            invalid.append((node.lineno, ast.unparse(node.value)))
        return invalid

    def test_every_cli_handler_returns_only_declared_exit_codes(self) -> None:
        """Every real return delegates or selects a value from the status map.

        New subcommands enter ``SUBCOMMAND_HANDLERS``; iterating its values
        grows the assertion with the CLI. The AST checks actual return nodes,
        including dynamic ``EXIT_BY_STATUS[result[\"status\"]]`` lookups, rather
        than merely looking for the few literal status names in source text.
        """

        functions = {"main": cli_main, **SUBCOMMAND_HANDLERS}
        status_lookups = []
        for name, function in functions.items():
            with self.subTest(handler=name):
                source = inspect.getsource(function)
                return_nodes = self._return_nodes(source)
                self.assertTrue(return_nodes, f"{name} has no return to inspect")
                self.assertEqual(
                    [],
                    self._invalid_return_sites(source, is_main=name == "main"),
                )
                status_lookups.extend(
                    node
                    for node in return_nodes
                    if node.value is not None
                    and self._exit_status_lookup(node.value)[0]
                )

        self.assertTrue(status_lookups, "no EXIT_BY_STATUS return was inspected")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(
                EXIT_BY_STATUS["unavailable"],
                refuse_missing_request_keys({}, "required"),
            )
            self.assertEqual(
                EXIT_BY_STATUS["invalid"],
                emit_unread_request_key_refusal(["INVALID_REQUEST"]),
            )

    def test_the_exit_return_classifier_is_not_vacuous(self) -> None:
        self.assertEqual(
            [(2, "99")],
            self._invalid_return_sites(
                "def escaped():\n    return 99\n", is_main=False
            ),
        )
        self.assertEqual(
            [(2, "EXIT_BY_STATUS['escaped']")],
            self._invalid_return_sites(
                "def escaped():\n    return EXIT_BY_STATUS['escaped']\n",
                is_main=False,
            ),
        )

    def test_oserror_is_caught_after_the_named_families(self) -> None:
        """Ordering guard: a named family must never fall into the host-io clause."""

        source = inspect.getsource(cli_main)
        self.assertLess(
            source.index("except (GraphError, DigestError, GitHeadError, ValueError)"),
            source.index("except OSError"),
            "OSError must be the last clause so no named family is shadowed",
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
