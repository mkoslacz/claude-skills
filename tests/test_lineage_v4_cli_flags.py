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

import contextlib
import inspect
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from typing import Any

from lineage.cli import EXIT_BY_STATUS, host_io_reason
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

    def test_the_reason_names_the_operation_without_a_host_path(self) -> None:
        error = PermissionError(13, "Permission denied", "/private/var/x/y.json")
        self.assertEqual(
            "HOST_IO_UNAVAILABLE:PermissionError:y.json", host_io_reason(error)
        )
        self.assertEqual(
            "HOST_IO_UNAVAILABLE:OSError:-", host_io_reason(OSError("no filename"))
        )

    def test_every_handled_family_maps_into_the_declared_exit_codes(self) -> None:
        """The containment direction: no handler may return an undeclared code.

        Asserted over the source of `main()` rather than by invoking every
        subcommand, because the property is about the set of `return` statements
        in that function — a new handler added tomorrow is covered by
        construction, while an enumeration of today's subcommands is not.
        """

        source = inspect.getsource(cli_main)
        returned = set(re.findall(r'EXIT_BY_STATUS\["([a-z]+)"\]', source))
        self.assertTrue(returned, "no EXIT_BY_STATUS return found — matcher broken")
        self.assertTrue(
            returned <= set(EXIT_BY_STATUS),
            f"main() returns undeclared statuses: {returned - set(EXIT_BY_STATUS)}",
        )
        bare_returns = re.findall(
            r"^\s+return (?!SUBCOMMAND_HANDLERS)(\d+)", source, re.M
        )
        self.assertEqual(
            [], bare_returns, f"main() returns raw exit codes: {bare_returns}"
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
