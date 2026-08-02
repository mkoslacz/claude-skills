"""Read-only case projection: attempts, first sighting and last ingress match.

Every column these tests defend was previously unfillable from any command, so
the report author's only remaining option was to copy the value forward from a
previous report.  The assertions are therefore about what the graph can *prove*,
including the three cases where the honest answer is an absence with a reason.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from lineage import ingest_review, load_graph, review_case_fingerprint
from lineage.cli import EXIT_BY_STATUS, main
from lineage.model import (
    LOCK_FILE,
    _acquire_local_lock as acquire_local_lock,
    _release_local_lock as release_local_lock,
    events_path,
    graph_heads,
)
from lineage.projection import (
    NO_ATTEMPT_RECORDED,
    NO_INGRESS_MATCH_RECORDED,
    NO_OBSERVATION_RECORDED,
    PROJECT_CASES_SUMMARY_SCHEMA,
    SUMMARY_OMITTED_CASE_FIELDS,
    SUMMARY_RETAINED_CASE_FIELDS,
    TITLE_TRUNCATED,
    project_artifact_bindings,
    project_cases,
    summarize_cases,
)
from lineage.schema import INACTIVE_OUTCOMES

from .lineage_test_support import LedgerHarness, digest, ref_set


def lock_path(root: Path) -> Path:
    return events_path(root).parent / LOCK_FILE


def event_count(root: Path) -> int:
    directory = events_path(root)
    return len(list(directory.glob("*.json"))) if directory.exists() else 0


def case_row(result: dict, case_id: str) -> dict:
    rows = [row for row in result["cases"] if row["case_id"] == case_id]
    if len(rows) != 1:
        raise AssertionError(f"expected exactly one row for {case_id}, got {len(rows)}")
    return rows[0]


def run_cli(argv: list[str]) -> tuple[int, dict]:
    """Invoke the CLI entry point and capture its only output.

    ``main`` prints its JSON result for the CLI's real callers (the ``emit``
    helper in ``lineage/cli.py``); calling it directly from a test dumps that
    JSON onto the suite's own stdout instead. Capturing it here keeps the test
    run readable and hands the printed payload back so callers can assert on
    what was actually emitted, not only the exit code.
    """
    exit_code, raw_stdout = run_cli_raw(argv)
    return exit_code, json.loads(raw_stdout)


def run_cli_raw(argv: list[str]) -> tuple[int, str]:
    """Invoke the CLI and retain its exact stdout bytes as text."""

    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        exit_code = main(argv)
    return exit_code, captured.getvalue()


class CaseProjectionAttemptTests(unittest.TestCase):
    """Attempts per case — the `Attempts` column impl-verify could not fill."""

    def setUp(self) -> None:
        self.h = LedgerHarness()
        self.addCleanup(self.h.close)

    def test_three_attempts_across_two_guides_report_three_distinct_hypotheses(
        self,
    ) -> None:
        refs = self.h.base_refs
        self.h.open_case("case-scoped-wrong")
        self.h.open_case("case-untouched")
        first_guide = self.h.guide("guide-one", refs, case_ids=["case-scoped-wrong"])
        self.h.start_attempt(
            "attempt-one",
            first_guide,
            ["case-scoped-wrong"],
            refs,
            hypothesis="hypothesis-one",
            root_cause="root-cause-one",
        )
        self.h.start_attempt(
            "attempt-two",
            first_guide,
            ["case-scoped-wrong"],
            refs,
            hypothesis="hypothesis-two",
            root_cause="root-cause-two",
        )
        second_guide = self.h.guide("guide-two", refs, case_ids=["case-scoped-wrong"])
        self.h.start_attempt(
            "attempt-three",
            second_guide,
            ["case-scoped-wrong"],
            refs,
            hypothesis="hypothesis-three",
            root_cause="root-cause-three",
        )

        result = project_cases(self.h.root)
        self.assertEqual("complete", result["status"])
        row = case_row(result, "case-scoped-wrong")

        self.assertEqual(3, row["attempt_count"])
        self.assertEqual(3, len(row["attempts"]))
        self.assertEqual(
            ["attempt-one", "attempt-two", "attempt-three"],
            [attempt["attempt_id"] for attempt in row["attempts"]],
        )
        # The scoping escalation names distinct hypotheses; a projection that
        # collapsed them would make three failures look like one retried fix.
        digests = [attempt["hypothesis_digest"] for attempt in row["attempts"]]
        self.assertEqual(3, len(set(digests)))
        self.assertEqual(
            3, len({attempt["root_cause_digest"] for attempt in row["attempts"]})
        )
        # Three attempts spread over two guides: the count is per case, never
        # per guide, per card number, or per report that mentions the case.
        by_guide = [attempt["guide_artifact_id"] for attempt in row["attempts"]]
        self.assertEqual(2, by_guide.count(first_guide))
        self.assertEqual(1, by_guide.count(second_guide))
        for attempt in row["attempts"]:
            self.assertIn("hypothesis_id", attempt)
            self.assertIn("evidence_state", attempt)
        self.assertNotIn(NO_ATTEMPT_RECORDED, row["absent"])

    def test_case_without_attempts_reports_zero_and_an_empty_list_not_a_missing_key(
        self,
    ) -> None:
        self.h.open_case("case-never-attempted")

        row = case_row(project_cases(self.h.root), "case-never-attempted")

        # A missing key reads as "unknown" and invites the carry-forward this
        # command exists to remove.  Absence is stated, never omitted.
        self.assertIn("attempt_count", row)
        self.assertIn("attempts", row)
        self.assertEqual(0, row["attempt_count"])
        self.assertEqual([], row["attempts"])
        self.assertIn(NO_ATTEMPT_RECORDED, row["absent"])

    def test_attempt_progress_is_reflected_in_the_projected_evidence_state(
        self,
    ) -> None:
        refs = self.h.base_refs
        self.h.open_case("case-implemented")
        guide = self.h.guide("guide-progress", refs, case_ids=["case-implemented"])
        self.h.start_attempt("attempt-progress", guide, ["case-implemented"], refs)
        self.h.progress_attempt("attempt-progress", refs)

        row = case_row(project_cases(self.h.root), "case-implemented")

        self.assertEqual("implemented", row["attempts"][0]["work_state"])
        self.assertEqual("unverified", row["attempts"][0]["evidence_state"])

    def test_unknown_case_id_is_unavailable_rather_than_silently_absent(self) -> None:
        self.h.open_case("case-known")

        result = project_cases(self.h.root, ["case-known", "case-never-opened"])

        self.assertEqual("unavailable", result["status"])
        self.assertIn("MISSING_REF:case:case-never-opened", result["reasons"])
        self.assertNotIn("cases", result)

    def test_explicit_case_ids_restrict_the_projection(self) -> None:
        self.h.open_case("case-one")
        self.h.open_case("case-two")

        result = project_cases(self.h.root, ["case-two"])

        self.assertEqual("complete", result["status"])
        self.assertEqual(["case-two"], [row["case_id"] for row in result["cases"]])

    def test_duplicate_case_id_is_invalid(self) -> None:
        self.h.open_case("case-one")

        result = project_cases(self.h.root, ["case-one", "case-one"])

        self.assertEqual("invalid", result["status"])
        self.assertIn("DUPLICATE_CASE_ID", result["reasons"])

    def test_history_incomplete_case_is_warned_about(self) -> None:
        self.h.open_case(
            "case-legacy", history_incomplete=True, legacy_root="legacy-root"
        )

        result = project_cases(self.h.root)

        self.assertEqual("complete", result["status"])
        self.assertIn("HISTORY_INCOMPLETE:case-legacy", result["warnings"])
        self.assertTrue(case_row(result, "case-legacy")["history_incomplete"])

    def test_divergent_frontier_returns_ambiguous_without_case_rows(self) -> None:
        refs = self.h.base_refs
        self.h.open_case("case-parallel")
        guide = self.h.guide("guide-parallel", refs, case_ids=["case-parallel"])
        common_parent = list(self.h.heads)

        def payload(attempt_id: str, hypothesis: str) -> dict:
            return {
                "attempt_id": attempt_id,
                "guide_artifact_id": guide,
                "case_ids": ["case-parallel"],
                "hypothesis_id": hypothesis,
                "hypothesis_digest": digest(hypothesis),
                "root_cause_digest": digest("root-cause-parallel"),
                "base_ref_set": refs,
                "head_ref_set": refs,
                "expected_head_set": refs,
            }

        self.h.unchecked(
            "evt-parallel-a",
            "attempt_started",
            payload("attempt-parallel-a", "hypothesis-a"),
            parents=common_parent,
            scope=self.h.scope(refs),
        )
        self.h.unchecked(
            "evt-parallel-b",
            "attempt_started",
            payload("attempt-parallel-b", "hypothesis-b"),
            parents=common_parent,
            scope=self.h.scope(refs),
        )

        result = project_cases(self.h.root)

        # One branch's materialized state is not the graph's answer.  Reporting
        # it as `complete` would let a report claim an attempt count the graph
        # has not yet decided.
        self.assertEqual("ambiguous", result["status"])
        self.assertNotIn("cases", result)
        self.assertEqual(2, len(result["graph_heads"]))


class CaseProjectionObservationTests(unittest.TestCase):
    """First sighting and last ingress verdict, over real review ingress."""

    project_id = "project-projection"
    project_key = "example/projection"
    repo_id = "repo-projection"
    repo_key = "github.com/example/projection"
    component = "toolkit"

    def workspace(self) -> tuple[tempfile.TemporaryDirectory, Path, Path]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-projection-")
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        artifacts = base / "artifacts"
        artifacts.mkdir()
        return temporary, root, artifacts

    def refs(self) -> list[dict[str, str]]:
        return ref_set(self.repo_id, self.component, "projection-base")

    def ingest(
        self,
        root: Path,
        refs: list[dict[str, str]],
        report: Path,
        *,
        version: str,
        findings: list,
        heads,
    ) -> dict:
        return ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id=f"run-review-{version}",
            artifact_id=f"artifact-review-{version}",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/review-{version}.md",
            findings=findings,
            expected_graph_heads=heads,
        )

    def test_case_observed_in_v1_and_v3_reports_v1_as_earliest(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        long_lived = review_case_fingerprint(
            "extended-code-review", {"area": 5, "problem": "generic writer"}
        )
        late = review_case_fingerprint(
            "extended-code-review", {"area": 12, "problem": "no readout"}
        )

        report_one = artifacts / "review-v1.md"
        report_one.write_text("# v1\n", encoding="utf-8")
        first = self.ingest(
            root,
            refs,
            report_one,
            version="v1",
            findings=[
                {
                    "producer_key": "CR-1",
                    "fingerprint": long_lived,
                    "title": "Generic writer",
                }
            ],
            heads="GENESIS",
        )
        self.assertEqual("complete", first["status"])
        long_lived_case = first["case_mapping"][0]["case_id"]

        report_two = artifacts / "review-v2.md"
        report_two.write_text("# v2\n", encoding="utf-8")
        self.assertEqual(
            "complete",
            self.ingest(
                root,
                refs,
                report_two,
                version="v2",
                findings=[
                    {
                        "producer_key": "CR-1",
                        "fingerprint": long_lived,
                        "title": "Generic writer",
                    }
                ],
                heads=graph_heads(root),
            )["status"],
        )

        report_three = artifacts / "review-v3.md"
        report_three.write_text("# v3\n", encoding="utf-8")
        third = self.ingest(
            root,
            refs,
            report_three,
            version="v3",
            findings=[
                {
                    "producer_key": "CR-1",
                    "fingerprint": long_lived,
                    "title": "Generic writer",
                },
                {"producer_key": "CR-9", "fingerprint": late, "title": "No readout"},
            ],
            heads=graph_heads(root),
        )
        self.assertEqual("complete", third["status"])
        late_case = [
            row for row in third["case_mapping"] if row["producer_key"] == "CR-9"
        ][0]["case_id"]

        result = project_cases(root)
        self.assertEqual("complete", result["status"])

        long_lived_row = case_row(result, long_lived_case)
        self.assertEqual(3, long_lived_row["observation_count"])
        self.assertEqual(
            "artifact-review-v1", long_lived_row["earliest_observation"]["artifact_id"]
        )
        self.assertEqual(
            "run-review-v1", long_lived_row["earliest_observation"]["run_id"]
        )
        self.assertEqual(refs, long_lived_row["earliest_observation"]["ref_set"])
        self.assertNotIn(NO_OBSERVATION_RECORDED, long_lived_row["absent"])

        # A case first seen in the current run reports that run, never a blank
        # the reader would have to fill from a previous report.
        late_row = case_row(result, late_case)
        self.assertEqual("run-review-v3", late_row["earliest_observation"]["run_id"])
        self.assertEqual(
            "artifact-review-v3", late_row["earliest_observation"]["artifact_id"]
        )

    def test_last_ingress_match_is_the_most_recent_verdict_not_the_first(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        fingerprint = review_case_fingerprint(
            "extended-code-review", {"area": 14, "problem": "cas"}
        )

        report_one = artifacts / "review-v1.md"
        report_one.write_text("# v1\n", encoding="utf-8")
        first = self.ingest(
            root,
            refs,
            report_one,
            version="v1",
            findings=[
                {
                    "producer_key": "CR-2",
                    "fingerprint": fingerprint,
                    "title": "CAS not honoured",
                }
            ],
            heads="GENESIS",
        )
        case_id = first["case_mapping"][0]["case_id"]
        self.assertEqual("new", first["case_mapping"][0]["match"])
        self.assertEqual(
            "new", case_row(project_cases(root), case_id)["last_ingress_match"]["match"]
        )

        report_two = artifacts / "review-v2.md"
        report_two.write_text("# v2\n", encoding="utf-8")
        second = self.ingest(
            root,
            refs,
            report_two,
            version="v2",
            findings=[
                {
                    "producer_key": "CR-2",
                    "fingerprint": fingerprint,
                    "title": "CAS still not honoured",
                }
            ],
            heads=graph_heads(root),
        )
        self.assertEqual("exact", second["case_mapping"][0]["match"])

        row = case_row(project_cases(root), case_id)
        # `case_mapping` is returned after the artifact is hashed, so it can
        # never reach the saved report.  This is the only path by which the
        # verdict becomes readable at all.
        self.assertEqual("exact", row["last_ingress_match"]["match"])
        self.assertEqual("artifact-review-v2", row["last_ingress_match"]["artifact_id"])
        self.assertEqual("CR-2", row["last_ingress_match"]["producer_key"])
        self.assertNotIn(NO_INGRESS_MATCH_RECORDED, row["absent"])

    def test_case_without_a_recorded_ingress_verdict_reports_an_absence_with_a_reason(
        self,
    ) -> None:
        # A non-`complete` ingress is atomic: it appends nothing at all, so the
        # only truthful statement the graph can make is that no verdict was
        # recorded.  The consumer must print that, never default to `new`.
        h = LedgerHarness()
        self.addCleanup(h.close)
        h.open_case("case-no-ingress")

        row = case_row(project_cases(h.root), "case-no-ingress")

        self.assertIsNone(row["last_ingress_match"])
        self.assertIn(NO_INGRESS_MATCH_RECORDED, row["absent"])
        self.assertIsNone(row["earliest_observation"])
        self.assertIn(NO_OBSERVATION_RECORDED, row["absent"])

    def test_projection_appends_nothing_and_takes_no_writer_lock(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        fingerprint = review_case_fingerprint(
            "extended-code-review", {"area": 12, "problem": "no readout"}
        )
        report = artifacts / "review-v1.md"
        report.write_text("# v1\n", encoding="utf-8")
        ingested = self.ingest(
            root,
            refs,
            report,
            version="v1",
            findings=[
                {
                    "producer_key": "CR-9",
                    "fingerprint": fingerprint,
                    "title": "No readout",
                }
            ],
            heads="GENESIS",
        )
        case_id = ingested["case_mapping"][0]["case_id"]

        ledger = events_path(root).parent
        before_count = event_count(root)
        before_heads = graph_heads(root)
        before_tree = {
            str(path.relative_to(ledger)): path.read_bytes()
            for path in sorted(ledger.rglob("*"))
            if path.is_file()
        }

        for _ in range(3):
            self.assertEqual("complete", project_cases(root)["status"])
        exit_code, payload = run_cli(["project-cases", "--root", str(root)])
        self.assertEqual(0, exit_code)
        self.assertEqual("complete", payload["status"])
        self.assertEqual([case_id], [row["case_id"] for row in payload["cases"]])

        self.assertEqual(before_count, event_count(root))
        self.assertEqual(before_heads, graph_heads(root))
        # Not just the event files: nothing anywhere under the ledger changed.
        self.assertEqual(
            before_tree,
            {
                str(path.relative_to(ledger)): path.read_bytes()
                for path in sorted(ledger.rglob("*"))
                if path.is_file()
            },
        )
        self.assertEqual(1, len(load_graph(root).cases))

    def test_projection_does_not_wait_on_the_exclusive_writer_lock(self) -> None:
        # The real "takes no writer lock" property: hold the writer's exclusive
        # flock and the read path must still answer.  `flock` is per open-file
        # description, so a projection that acquired it would block here even
        # inside this same process.
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        fingerprint = review_case_fingerprint(
            "extended-code-review", {"area": 12, "problem": "no readout"}
        )
        report = artifacts / "review-v1.md"
        report.write_text("# v1\n", encoding="utf-8")
        self.ingest(
            root,
            refs,
            report,
            version="v1",
            findings=[
                {
                    "producer_key": "CR-9",
                    "fingerprint": fingerprint,
                    "title": "No readout",
                }
            ],
            heads="GENESIS",
        )

        outcome: list[str] = []

        def read_under_lock() -> None:
            outcome.append(project_cases(root)["status"])

        with lock_path(root).open("a+b") as handle:
            acquire_local_lock(handle)
            try:
                worker = threading.Thread(target=read_under_lock, daemon=True)
                worker.start()
                # A bounded local read; the watchdog is orders of magnitude
                # above its runtime and only exists so a regression fails the
                # suite instead of hanging it.
                worker.join(timeout=30)
                self.assertFalse(
                    worker.is_alive(), "project-cases blocked on the writer lock"
                )
            finally:
                release_local_lock(handle)

        self.assertEqual(["complete"], outcome)

    def test_cli_exit_codes_follow_the_shared_status_table(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        fingerprint = review_case_fingerprint(
            "extended-code-review", {"area": 12, "problem": "no readout"}
        )
        report = artifacts / "review-v1.md"
        report.write_text("# v1\n", encoding="utf-8")
        result = self.ingest(
            root,
            refs,
            report,
            version="v1",
            findings=[
                {
                    "producer_key": "CR-9",
                    "fingerprint": fingerprint,
                    "title": "No readout",
                }
            ],
            heads="GENESIS",
        )
        case_id = result["case_mapping"][0]["case_id"]

        exit_code, payload = run_cli(
            ["project-cases", "--root", str(root), "--case-id", case_id]
        )
        self.assertEqual(0, exit_code)
        self.assertEqual("complete", payload["status"])
        self.assertEqual([case_id], [row["case_id"] for row in payload["cases"]])

        exit_code, payload = run_cli(
            ["project-cases", "--root", str(root), "--case-id", "case-absent"]
        )
        self.assertEqual(12, exit_code)
        self.assertEqual("unavailable", payload["status"])
        self.assertIn("MISSING_REF:case:case-absent", payload["reasons"])

    def test_compact_output_preserves_the_full_canonical_projection_externally(
        self,
    ) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        report = artifacts / "review-v1.md"
        report.write_text("# v1\n", encoding="utf-8")
        ingested = self.ingest(
            root,
            refs,
            report,
            version="v1",
            findings=[
                {
                    "producer_key": "CR-compact",
                    "fingerprint": review_case_fingerprint(
                        "extended-code-review", {"area": 12, "problem": "no readout"}
                    ),
                    "title": "No readout",
                }
            ],
            heads="GENESIS",
        )
        case_id = ingested["case_mapping"][0]["case_id"]
        output = artifacts / "nested" / "evidence" / "project-cases.json"
        ledger = events_path(root).parent
        before_tree = {
            str(path.relative_to(ledger)): path.read_bytes()
            for path in sorted(ledger.rglob("*"))
            if path.is_file()
        }

        default_exit, default_stdout = run_cli_raw(
            ["project-cases", "--root", str(root), "--case-id", case_id]
        )
        compact_exit, compact_stdout = run_cli_raw(
            [
                "project-cases",
                "--root",
                str(root),
                "--case-id",
                case_id,
                "--compact-output",
                str(output),
            ]
        )

        self.assertEqual(0, default_exit)
        self.assertEqual(0, compact_exit)
        # The optional path is a transport change only: the durable external
        # evidence is byte-for-byte the JSON older callers still receive.
        self.assertEqual(default_stdout.encode("utf-8"), output.read_bytes())

        receipt = json.loads(compact_stdout)
        self.assertEqual(
            {
                "schema",
                "status",
                "selection",
                "projection_file",
            },
            set(receipt),
        )
        self.assertEqual("lineage-project-cases-compact-receipt/v1", receipt["schema"])
        self.assertEqual("complete", receipt["status"])
        self.assertEqual(
            {
                "mode": "case_ids",
                "requested_case_count": 1,
                "returned_case_count": 1,
            },
            receipt["selection"],
        )
        self.assertEqual(str(output.resolve()), receipt["projection_file"]["path"])
        self.assertEqual(
            "sha256:" + hashlib.sha256(output.read_bytes()).hexdigest(),
            receipt["projection_file"]["content_digest"],
        )
        self.assertEqual(
            len(output.read_bytes()), receipt["projection_file"]["byte_count"]
        )
        self.assertNotIn("cases", receipt)
        self.assertNotIn(case_id, compact_stdout)
        self.assertNotIn("No readout", compact_stdout)
        self.assertLess(len(compact_stdout), len(default_stdout))
        self.assertEqual(
            before_tree,
            {
                str(path.relative_to(ledger)): path.read_bytes()
                for path in sorted(ledger.rglob("*"))
                if path.is_file()
            },
        )

    def test_compact_output_refuses_a_path_inside_the_checkout_before_writing(
        self,
    ) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        report = artifacts / "review-v1.md"
        report.write_text("# v1\n", encoding="utf-8")
        ingested = self.ingest(
            root,
            refs,
            report,
            version="v1",
            findings=[
                {
                    "producer_key": "CR-safe-output",
                    "fingerprint": review_case_fingerprint(
                        "extended-code-review", {"area": 12, "problem": "no readout"}
                    ),
                    "title": "No readout",
                }
            ],
            heads="GENESIS",
        )
        case_id = ingested["case_mapping"][0]["case_id"]
        forbidden = events_path(root).parent / "preserved-projection.json"
        forbidden.write_bytes(b"existing evidence must remain unchanged\n")
        ledger = events_path(root).parent
        before_tree = {
            str(path.relative_to(ledger)): path.read_bytes()
            for path in sorted(ledger.rglob("*"))
            if path.is_file()
        }

        exit_code, raw_stdout = run_cli_raw(
            [
                "project-cases",
                "--root",
                str(root),
                "--case-id",
                case_id,
                "--compact-output",
                str(forbidden),
            ]
        )

        payload = json.loads(raw_stdout)
        self.assertEqual(13, exit_code)
        self.assertEqual("invalid", payload["status"])
        self.assertEqual(
            ["PROJECT_CASES_COMPACT_OUTPUT_MUST_BE_OUTSIDE_ROOT"],
            payload["reasons"],
        )
        self.assertEqual(
            b"existing evidence must remain unchanged\n", forbidden.read_bytes()
        )
        self.assertEqual(
            before_tree,
            {
                str(path.relative_to(ledger)): path.read_bytes()
                for path in sorted(ledger.rglob("*"))
                if path.is_file()
            },
        )

    def test_compact_output_requires_an_absolute_external_path(self) -> None:
        temporary, root, _ = self.workspace()
        self.addCleanup(temporary.cleanup)
        relative = "relative-project-cases.json"

        exit_code, raw_stdout = run_cli_raw(
            [
                "project-cases",
                "--root",
                str(root),
                "--compact-output",
                relative,
            ]
        )

        payload = json.loads(raw_stdout)
        self.assertEqual(13, exit_code)
        self.assertEqual("invalid", payload["status"])
        self.assertEqual(
            ["PROJECT_CASES_COMPACT_OUTPUT_MUST_BE_ABSOLUTE"], payload["reasons"]
        )
        self.assertFalse((Path.cwd() / relative).exists())

    def test_compact_output_refuses_following_an_existing_symlink(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        target = artifacts / "target.json"
        target.write_bytes(b"external evidence remains unchanged\n")
        output = artifacts / "project-cases.json"
        output.symlink_to(target)

        exit_code, raw_stdout = run_cli_raw(
            [
                "project-cases",
                "--root",
                str(root),
                "--compact-output",
                str(output),
            ]
        )

        payload = json.loads(raw_stdout)
        self.assertEqual(13, exit_code)
        self.assertEqual("invalid", payload["status"])
        self.assertEqual(
            ["PROJECT_CASES_COMPACT_OUTPUT_ALREADY_EXISTS:project-cases.json"],
            payload["reasons"],
        )
        self.assertEqual(b"external evidence remains unchanged\n", target.read_bytes())
        self.assertTrue(output.is_symlink())

    def test_compact_output_refuses_an_existing_parent_symlink(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        redirected_parent = artifacts / "redirected-parent"
        external_target = artifacts / "external-target"
        external_target.mkdir()
        redirected_parent.symlink_to(external_target, target_is_directory=True)
        output = redirected_parent / "project-cases.json"

        exit_code, raw_stdout = run_cli_raw(
            [
                "project-cases",
                "--root",
                str(root),
                "--compact-output",
                str(output),
            ]
        )

        payload = json.loads(raw_stdout)
        self.assertEqual(13, exit_code)
        self.assertEqual("invalid", payload["status"])
        self.assertEqual(
            ["PROJECT_CASES_COMPACT_OUTPUT_UNSAFE_PARENT:redirected-parent"],
            payload["reasons"],
        )
        self.assertFalse((external_target / "project-cases.json").exists())
        self.assertFalse((root / "project-cases.json").exists())

    def test_compact_output_parent_swap_after_descriptor_acquisition_fails_closed(
        self,
    ) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        publication_parent = artifacts / "publication-parent"
        publication_parent.mkdir()
        held_parent = artifacts / "held-parent"
        output = publication_parent / "project-cases.json"
        real_link = os.link

        def swap_parent_then_link(
            source: str,
            destination: str,
            *,
            src_dir_fd: int,
            dst_dir_fd: int,
            follow_symlinks: bool,
        ) -> None:
            # The test hook runs after the publisher has acquired every
            # descriptor and immediately before it publishes the hard link.
            # A pathname-based publisher would now follow this route into the
            # checkout. The retained descriptor still points at held_parent.
            self.assertIsInstance(src_dir_fd, int)
            self.assertEqual(src_dir_fd, dst_dir_fd)
            self.assertFalse(follow_symlinks)
            publication_parent.rename(held_parent)
            publication_parent.symlink_to(root, target_is_directory=True)
            real_link(
                source,
                destination,
                src_dir_fd=src_dir_fd,
                dst_dir_fd=dst_dir_fd,
                follow_symlinks=follow_symlinks,
            )

        with mock.patch("lineage.cli.os.link", side_effect=swap_parent_then_link):
            exit_code, raw_stdout = run_cli_raw(
                [
                    "project-cases",
                    "--root",
                    str(root),
                    "--compact-output",
                    str(output),
                ]
            )

        payload = json.loads(raw_stdout)
        self.assertEqual(13, exit_code)
        self.assertEqual("invalid", payload["status"])
        self.assertEqual(
            ["PROJECT_CASES_COMPACT_OUTPUT_PARENT_CHANGED:publication-parent"],
            payload["reasons"],
        )
        self.assertTrue(publication_parent.is_symlink())
        self.assertFalse((root / "project-cases.json").exists())
        self.assertFalse((held_parent / "project-cases.json").exists())
        self.assertEqual([], list(held_parent.glob(".project-cases.json.*.tmp")))

    def test_compact_output_uses_descriptors_for_every_post_acceptance_operation(
        self,
    ) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        output = (
            artifacts
            / "nested-target"
            / "fresh-parent"
            / "final-parent"
            / "project-cases.json"
        )
        operations: dict[str, list[tuple[tuple[object, ...], dict[str, object]]]] = {
            "mkdir": [],
            "open": [],
            "lstat": [],
            "stat": [],
            "unlink": [],
            "fsync": [],
            "link": [],
        }
        real_mkdir = os.mkdir
        real_open = os.open
        real_lstat = os.lstat
        real_stat = os.stat
        real_unlink = os.unlink
        real_fsync = os.fsync
        real_link = os.link
        real_fstat = os.fstat
        armed = False
        accepted_anchor_descriptor: int | None = None
        final_parent_descriptor: int | None = None
        forced_final_parent_fsync_failure = False
        directory_identities: dict[int, tuple[int, int]] = {}
        directory_parents: dict[int, int | None] = {}
        directory_edges: list[tuple[str, int, int]] = []
        temporary_identities: dict[int, tuple[int, int]] = {}
        temporary_names: dict[int, str] = {}
        temporary_parents: dict[int, int] = {}

        def descriptor_identity(descriptor: int) -> tuple[int, int]:
            metadata = real_fstat(descriptor)
            return metadata.st_dev, metadata.st_ino

        def record(
            operation: str, args: tuple[object, ...], kwargs: dict[str, object]
        ) -> None:
            if armed:
                operations[operation].append((args, dict(kwargs)))

        def recording_open(*args: object, **kwargs: object) -> int:
            nonlocal armed, accepted_anchor_descriptor
            # Do not observe caller-path preflight.  Recording starts only
            # after the trusted filesystem-root descriptor was accepted; every
            # later open must therefore be relative to a retained descriptor.
            if not armed and args[0] == output.anchor and kwargs.get("dir_fd") is None:
                descriptor = real_open(*args, **kwargs)
                accepted_anchor_descriptor = descriptor
                directory_identities[descriptor] = descriptor_identity(descriptor)
                directory_parents[descriptor] = None
                armed = True
                return descriptor
            record("open", args, kwargs)
            descriptor = real_open(*args, **kwargs)
            name = args[0]
            parent_descriptor = kwargs.get("dir_fd")
            flags = args[1]
            if not isinstance(name, str):
                self.fail(f"descriptor-relative open used a non-string name: {name!r}")
            if not isinstance(parent_descriptor, int):
                self.fail("post-acceptance open omitted its retained parent descriptor")
            if isinstance(flags, int) and flags & getattr(os, "O_DIRECTORY", 0):
                directory_identities[descriptor] = descriptor_identity(descriptor)
                directory_parents[descriptor] = parent_descriptor
                directory_edges.append((name, parent_descriptor, descriptor))
            else:
                # The sole non-directory descriptor is the private temporary
                # file. Its identity is retained so the fsync assertion below
                # cannot accidentally bless an unrelated integer descriptor.
                temporary_identities[descriptor] = descriptor_identity(descriptor)
                temporary_names[descriptor] = name
                temporary_parents[descriptor] = parent_descriptor
            return descriptor

        def recording_mkdir(*args: object, **kwargs: object) -> None:
            record("mkdir", args, kwargs)
            real_mkdir(*args, **kwargs)

        def recording_lstat(*args: object, **kwargs: object) -> os.stat_result:
            record("lstat", args, kwargs)
            return real_lstat(*args, **kwargs)

        def recording_stat(*args: object, **kwargs: object) -> os.stat_result:
            record("stat", args, kwargs)
            return real_stat(*args, **kwargs)

        def recording_unlink(*args: object, **kwargs: object) -> None:
            record("unlink", args, kwargs)
            real_unlink(*args, **kwargs)

        def recording_link(*args: object, **kwargs: object) -> None:
            nonlocal final_parent_descriptor
            record("link", args, kwargs)
            real_link(*args, **kwargs)
            destination_parent = kwargs.get("dst_dir_fd")
            if isinstance(destination_parent, int):
                final_parent_descriptor = destination_parent

        def recording_fsync(*args: object, **kwargs: object) -> None:
            nonlocal forced_final_parent_fsync_failure
            record("fsync", args, kwargs)
            if args[0] == final_parent_descriptor:
                forced_final_parent_fsync_failure = True
                raise OSError("forced final parent-directory fsync failure")
            real_fsync(*args, **kwargs)

        with (
            mock.patch("lineage.cli.os.mkdir", side_effect=recording_mkdir),
            mock.patch("lineage.cli.os.open", side_effect=recording_open),
            mock.patch("lineage.cli.os.lstat", side_effect=recording_lstat),
            mock.patch("lineage.cli.os.stat", side_effect=recording_stat),
            mock.patch("lineage.cli.os.unlink", side_effect=recording_unlink),
            mock.patch("lineage.cli.os.fsync", side_effect=recording_fsync),
            mock.patch("lineage.cli.os.link", side_effect=recording_link),
        ):
            exit_code, raw_stdout = run_cli_raw(
                [
                    "project-cases",
                    "--root",
                    str(root),
                    "--compact-output",
                    str(output),
                ]
            )

        payload = json.loads(raw_stdout)
        self.assertEqual(12, exit_code)
        self.assertEqual("unavailable", payload["status"])
        self.assertEqual(
            ["PROJECT_CASES_COMPACT_OUTPUT_UNWRITABLE:project-cases.json"],
            payload["reasons"],
        )
        self.assertIsInstance(accepted_anchor_descriptor, int)
        self.assertIsInstance(final_parent_descriptor, int)
        if not isinstance(accepted_anchor_descriptor, int):
            self.fail("publisher never accepted the trusted anchor descriptor")
        if not isinstance(final_parent_descriptor, int):
            self.fail("publisher never retained a final-parent descriptor")
        self.assertTrue(forced_final_parent_fsync_failure)
        self.assertTrue(output.parent.is_dir())
        self.assertFalse(output.exists())
        self.assertEqual([], list(output.parent.glob(".project-cases.json.*.tmp")))

        # Exactly three missing parents are created after the anchor was
        # accepted, so the trace includes the entire descriptor walk rather
        # than just publication into an existing directory.
        self.assertEqual(
            ["nested-target", "fresh-parent", "final-parent"],
            [args[0] for args, _ in operations["mkdir"]],
        )
        self.assertEqual(3, len(operations["mkdir"]))
        self.assertIn(accepted_anchor_descriptor, directory_identities)
        self.assertEqual(None, directory_parents[accepted_anchor_descriptor])
        self.assertEqual(
            len(directory_edges),
            len(directory_identities) - 1,
        )

        # Each directory descriptor is recorded from a successful real open
        # and a real fstat identity. Every descendant must lead back through
        # retained parents to the one accepted filesystem anchor.
        for descriptor, identity in directory_identities.items():
            self.assertIsInstance(identity[0], int)
            self.assertIsInstance(identity[1], int)
            cursor = descriptor
            seen: set[int] = set()
            while directory_parents[cursor] is not None:
                self.assertNotIn(cursor, seen)
                seen.add(cursor)
                parent = directory_parents[cursor]
                self.assertIsInstance(parent, int)
                if not isinstance(parent, int):
                    self.fail("directory provenance omitted a parent descriptor")
                self.assertIn(parent, directory_identities)
                cursor = parent
            self.assertEqual(accepted_anchor_descriptor, cursor)

        at_fdcwd = getattr(os, "AT_FDCWD", -100)
        self.assertIsInstance(at_fdcwd, int)

        def assert_retained_directory_descriptor(
            descriptor: object, *, operation: str
        ) -> None:
            self.assertIsInstance(descriptor, int, operation)
            if not isinstance(descriptor, int):
                self.fail(f"{operation} omitted its directory descriptor")
            self.assertNotEqual(at_fdcwd, descriptor, operation)
            self.assertIn(
                descriptor,
                directory_identities,
                f"{operation} used a descriptor outside the retained chain",
            )

        for operation in ("mkdir", "open", "lstat", "stat", "unlink"):
            self.assertTrue(operations[operation], operation)
            for args, kwargs in operations[operation]:
                with self.subTest(operation=operation, args=args):
                    assert_retained_directory_descriptor(
                        kwargs.get("dir_fd"), operation=operation
                    )
                    if operation == "stat":
                        self.assertFalse(kwargs.get("follow_symlinks"))

        # Four complete retained-chain checks run: after opening the directory
        # chain, before temporary creation, before the hard link, and after it.
        # The final and temporary ownership checks add one stat each.
        self.assertEqual(4 * len(directory_edges) + 2, len(operations["stat"]))
        for name, parent_descriptor, _ in directory_edges:
            self.assertEqual(
                4,
                sum(
                    args[0] == name and kwargs.get("dir_fd") == parent_descriptor
                    for args, kwargs in operations["stat"]
                ),
                (name, parent_descriptor),
            )
        self.assertEqual(1, len(temporary_names))
        temporary_descriptor, temporary_name = next(iter(temporary_names.items()))
        self.assertEqual(
            1,
            sum(
                args[0] == output.name
                and kwargs.get("dir_fd") == final_parent_descriptor
                for args, kwargs in operations["stat"]
            ),
        )
        self.assertEqual(
            1,
            sum(
                args[0] == temporary_name
                and kwargs.get("dir_fd") == final_parent_descriptor
                for args, kwargs in operations["stat"]
            ),
        )
        self.assertEqual(2, len(operations["lstat"]))
        for args, kwargs in operations["lstat"]:
            self.assertEqual(output.name, args[0])
            self.assertEqual(final_parent_descriptor, kwargs.get("dir_fd"))

        self.assertEqual(1, len(operations["link"]))
        for args, kwargs in operations["link"]:
            with self.subTest(operation="link", args=args):
                assert_retained_directory_descriptor(
                    kwargs.get("src_dir_fd"), operation="link source"
                )
                assert_retained_directory_descriptor(
                    kwargs.get("dst_dir_fd"), operation="link destination"
                )
                self.assertEqual(kwargs.get("src_dir_fd"), kwargs.get("dst_dir_fd"))
                self.assertEqual(final_parent_descriptor, kwargs.get("dst_dir_fd"))
                self.assertFalse(kwargs.get("follow_symlinks"))

        self.assertEqual(2, len(operations["fsync"]))
        directory_fsync_descriptors = []
        temporary_fsync_descriptors = []
        for args, kwargs in operations["fsync"]:
            with self.subTest(operation="fsync", args=args):
                self.assertEqual({}, kwargs)
                self.assertEqual(1, len(args))
                self.assertIsInstance(args[0], int)
                if args[0] in directory_identities:
                    assert_retained_directory_descriptor(args[0], operation="fsync")
                    directory_fsync_descriptors.append(args[0])
                elif args[0] in temporary_identities:
                    self.assertEqual(temporary_descriptor, args[0])
                    self.assertEqual(
                        final_parent_descriptor,
                        temporary_parents[args[0]],
                    )
                    temporary_fsync_descriptors.append(args[0])
                else:
                    self.fail("fsync used a descriptor outside the retained trace")
        self.assertEqual([final_parent_descriptor], directory_fsync_descriptors)
        self.assertEqual([temporary_descriptor], temporary_fsync_descriptors)
        unlinked_names = [args[0] for args, _ in operations["unlink"]]
        self.assertEqual([output.name, temporary_name], unlinked_names)
        self.assertTrue(temporary_name.startswith(f".{output.name}."))
        self.assertTrue(temporary_name.endswith(".tmp"))

    def test_compact_output_refuses_replacing_an_existing_external_file(
        self,
    ) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        report = artifacts / "review-v1.md"
        report.write_text("# v1\n", encoding="utf-8")
        ingested = self.ingest(
            root,
            refs,
            report,
            version="v1",
            findings=[
                {
                    "producer_key": "CR-atomic-output",
                    "fingerprint": review_case_fingerprint(
                        "extended-code-review", {"area": 12, "problem": "no readout"}
                    ),
                    "title": "No readout",
                }
            ],
            heads="GENESIS",
        )
        case_id = ingested["case_mapping"][0]["case_id"]
        output = artifacts / "project-cases.json"
        output.write_bytes(b"prior complete projection\n")
        ledger = events_path(root).parent
        before_tree = {
            str(path.relative_to(ledger)): path.read_bytes()
            for path in sorted(ledger.rglob("*"))
            if path.is_file()
        }

        exit_code, raw_stdout = run_cli_raw(
            [
                "project-cases",
                "--root",
                str(root),
                "--case-id",
                case_id,
                "--compact-output",
                str(output),
            ]
        )

        payload = json.loads(raw_stdout)
        self.assertEqual(13, exit_code)
        self.assertEqual("invalid", payload["status"])
        self.assertEqual(
            ["PROJECT_CASES_COMPACT_OUTPUT_ALREADY_EXISTS:project-cases.json"],
            payload["reasons"],
        )
        self.assertEqual(b"prior complete projection\n", output.read_bytes())
        self.assertEqual([], list(artifacts.glob(".project-cases.json.*.tmp")))
        self.assertEqual(
            before_tree,
            {
                str(path.relative_to(ledger)): path.read_bytes()
                for path in sorted(ledger.rglob("*"))
                if path.is_file()
            },
        )

    def test_compact_output_leaves_no_partial_file_when_publication_fails(
        self,
    ) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        report = artifacts / "review-v1.md"
        report.write_text("# v1\n", encoding="utf-8")
        ingested = self.ingest(
            root,
            refs,
            report,
            version="v1",
            findings=[
                {
                    "producer_key": "CR-link-failure",
                    "fingerprint": review_case_fingerprint(
                        "extended-code-review", {"area": 12, "problem": "no readout"}
                    ),
                    "title": "No readout",
                }
            ],
            heads="GENESIS",
        )
        case_id = ingested["case_mapping"][0]["case_id"]
        output = artifacts / "project-cases.json"

        with mock.patch("lineage.cli.os.link", side_effect=OSError("link failed")):
            exit_code, raw_stdout = run_cli_raw(
                [
                    "project-cases",
                    "--root",
                    str(root),
                    "--case-id",
                    case_id,
                    "--compact-output",
                    str(output),
                ]
            )

        payload = json.loads(raw_stdout)
        self.assertEqual(12, exit_code)
        self.assertEqual("unavailable", payload["status"])
        self.assertEqual(
            ["PROJECT_CASES_COMPACT_OUTPUT_UNWRITABLE:project-cases.json"],
            payload["reasons"],
        )
        self.assertFalse(output.exists())
        self.assertEqual([], list(artifacts.glob(".project-cases.json.*.tmp")))

    def test_compact_output_refuses_an_existing_directory_target(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        output = artifacts / "directory-target"
        output.mkdir()

        exit_code, raw_stdout = run_cli_raw(
            [
                "project-cases",
                "--root",
                str(root),
                "--compact-output",
                str(output),
            ]
        )

        payload = json.loads(raw_stdout)
        self.assertEqual(13, exit_code)
        self.assertEqual("invalid", payload["status"])
        self.assertEqual(
            ["PROJECT_CASES_COMPACT_OUTPUT_ALREADY_EXISTS:directory-target"],
            payload["reasons"],
        )
        self.assertTrue(output.is_dir())
        self.assertEqual([], list(output.iterdir()))

    def test_unavailable_ledger_is_reported_not_raised(self) -> None:
        temporary, root, _ = self.workspace()
        self.addCleanup(temporary.cleanup)

        result = project_cases(root / "no-such-ledger")

        self.assertEqual("unavailable", result["status"])
        self.assertNotIn("cases", result)


class CaseProjectionOrderingTests(unittest.TestCase):
    """Earliest sighting is taken from event order, not from list position."""

    def test_earliest_observation_survives_a_reconciled_branch(self) -> None:
        h = LedgerHarness()
        self.addCleanup(h.close)
        refs = h.base_refs
        h.open_case("case-reconciled")
        h.observe("early", "case-reconciled", refs, "open")
        h.observe("later", "case-reconciled", refs, "persists")

        row = case_row(project_cases(h.root), "case-reconciled")

        self.assertEqual(2, row["observation_count"])
        self.assertEqual("artifact-early", row["earliest_observation"]["artifact_id"])
        self.assertEqual("run-early", row["earliest_observation"]["run_id"])
        self.assertEqual("open", row["earliest_observation"]["status"])

    def test_second_repository_component_does_not_disturb_the_projection(self) -> None:
        h = LedgerHarness()
        self.addCleanup(h.close)
        other_refs = ref_set("repo-api", "api", "api-base")
        h.register_repository("repo-api", "github.com/acme/api", other_refs)
        h.open_case("case-cross-repo")
        h.observe("cross", "case-cross-repo", other_refs, "open")

        row = case_row(project_cases(h.root), "case-cross-repo")

        self.assertEqual(other_refs, row["earliest_observation"]["ref_set"])


class CaseCensusTests(unittest.TestCase):
    """The bounded whole-graph census that replaced the full-dump re-derivation.

    Every assertion here defends one of the two properties that make it usable:
    it agrees with the projection it summarizes, and its size is a function of
    how many cases are active — never of how much history they carry.
    """

    def setUp(self) -> None:
        self.h = LedgerHarness()
        self.addCleanup(self.h.close)

    def populate(self) -> None:
        """One case per outcome the census has to tell apart."""

        refs = self.h.base_refs
        self.h.open_case("case-unstarted")
        self.h.open_case("case-implemented")
        self.h.open_case("case-resolved")
        self.h.open_case("case-regressed")
        self.h.open_case("case-deferred")
        guide = self.h.guide(
            "guide-census", refs, case_ids=["case-implemented", "case-resolved"]
        )
        self.h.start_attempt(
            "attempt-implemented", guide, ["case-implemented"], refs, hypothesis="h-1"
        )
        self.h.progress_attempt("attempt-implemented", refs)
        self.h.start_attempt(
            "attempt-resolved", guide, ["case-resolved"], refs, hypothesis="h-2"
        )
        self.h.progress_attempt("attempt-resolved", refs)
        self.h.verify(
            "census-verify",
            guide_artifact_id=guide,
            attempt_ids=["attempt-resolved"],
            refs=refs,
            outcome="passed",
            case_results=[{"case_id": "case-resolved", "result": "resolved"}],
        )
        self.h.observe("census-regression", "case-regressed", refs, "regressed")
        self.h.append(
            "evt-census-deferred",
            "case_outcome_recorded",
            {
                "outcome": "deferred",
                "case_ids": ["case-deferred"],
                "reason": "delivery sequence makes this work intentionally later",
                "review_after": "2026-09-15",
            },
        )

    def test_census_counts_are_the_projection_it_summarizes(self) -> None:
        self.populate()

        census = summarize_cases(self.h.root)
        rows = project_cases(self.h.root)["cases"]

        # Derived from the projection rather than written out, so a census that
        # drifted from the rows fails here rather than in a reader's report.
        expected_outcomes: dict[str, int] = {}
        for row in rows:
            expected_outcomes[row["outcome"]] = (
                expected_outcomes.get(row["outcome"], 0) + 1
            )
        self.assertEqual("complete", census["status"])
        self.assertEqual(len(rows), census["case_count"])
        self.assertEqual(expected_outcomes, census["outcome_counts"])
        expected_active = sorted(
            row["case_id"] for row in rows if row["outcome"] not in INACTIVE_OUTCOMES
        )
        self.assertEqual(
            expected_active,
            sorted(
                case_id
                for group in census["active_cases"].values()
                for case_id in group
            ),
        )
        self.assertEqual(len(expected_active), census["active_case_count"])
        self.assertEqual(
            census["active_case_count"], sum(census["active_case_counts"].values())
        )
        # Each list's own length, beside it — the reader is an agent, and a
        # count read off a key is a fact where a count taken down a list is not.
        self.assertEqual(
            {key: len(group) for key, group in census["active_cases"].items()},
            census["active_case_counts"],
        )

    def test_active_means_not_inactive_never_outcome_equals_open(self) -> None:
        self.populate()

        census = summarize_cases(self.h.root)

        # `regressed` is live work. A census keyed on `outcome == "open"` would
        # drop it silently, which is the one failure the list is read to avoid.
        self.assertIn("regressed/unstarted/failed", census["active_cases"])
        self.assertEqual(
            ["case-regressed"], census["active_cases"]["regressed/unstarted/failed"]
        )
        self.assertEqual(
            ["case-implemented"],
            census["active_cases"]["open/implemented/unverified"],
        )
        self.assertEqual(
            ["case-unstarted"], census["active_cases"]["open/unstarted/unverified"]
        )
        # Both inactive outcomes are counted and neither is listed as active.
        self.assertEqual(1, census["outcome_counts"]["deferred"])
        self.assertEqual(1, census["outcome_counts"]["verified_resolved"])
        self.assertNotIn("case-deferred", json.dumps(census["active_cases"]))
        self.assertNotIn("case-resolved", json.dumps(census["active_cases"]))

    def test_declared_omissions_are_exactly_what_a_full_row_carries(self) -> None:
        self.populate()

        census = summarize_cases(self.h.root)
        rows = project_cases(self.h.root)["cases"]

        # Derived, not listed: a field added to `_project_case` must be either
        # retained or declared omitted, or this fails on the next projection
        # change rather than silently escaping the census contract.
        row_fields = {field for row in rows for field in row}
        self.assertEqual(
            sorted(row_fields - set(SUMMARY_RETAINED_CASE_FIELDS)),
            census["omitted_case_fields"],
        )
        self.assertEqual(
            list(SUMMARY_OMITTED_CASE_FIELDS), census["omitted_case_fields"]
        )
        # And the omission is real, not just declared. Titles, attempt IDs and
        # observation IDs are absent from the whole document, not merely from
        # its top level.
        # Everything but the declaration itself: `omitted_case_fields` names
        # `title`, so leaving it in would let the declaration satisfy the
        # absence check it is supposed to be checked against.
        emitted = json.dumps(
            {
                key: value
                for key, value in census.items()
                if key != "omitted_case_fields"
            }
        )
        for absent in (
            "title",
            "attempt-implemented",
            "observation-",
            "artifact-",
            "run-",
        ):
            with self.subTest(absent=absent):
                self.assertNotIn(absent, emitted)

    def test_census_size_does_not_grow_with_per_case_history(self) -> None:
        refs = self.h.base_refs
        self.h.open_case("case-history")
        guide = self.h.guide("guide-history", refs, case_ids=["case-history"])
        self.h.start_attempt(
            "attempt-1", guide, ["case-history"], refs, hypothesis="h-1"
        )
        self.h.progress_attempt("attempt-1", refs)

        def census_without_the_frontier() -> str:
            # The frontier event legitimately moves with every append; the
            # census body is what must not grow with history.
            census = summarize_cases(self.h.root)
            del census["graph_heads"]
            return json.dumps(census, sort_keys=True)

        before = census_without_the_frontier()
        full_before = json.dumps(project_cases(self.h.root), sort_keys=True)
        self.h.start_attempt(
            "attempt-2", guide, ["case-history"], refs, hypothesis="h-2"
        )
        self.h.progress_attempt("attempt-2", refs)
        self.h.start_attempt(
            "attempt-3", guide, ["case-history"], refs, hypothesis="h-3"
        )
        self.h.progress_attempt("attempt-3", refs)
        after = census_without_the_frontier()
        full_after = json.dumps(project_cases(self.h.root), sort_keys=True)

        # The whole point of the census: two more attempts on the same case in
        # the same state cost the reader nothing, while the full projection
        # grows by every one of them.
        self.assertEqual(before, after)
        self.assertGreater(len(full_after), len(full_before))

    def test_divergent_frontier_reaches_the_census_without_counts(self) -> None:
        refs = self.h.base_refs
        self.h.open_case("case-parallel")
        guide = self.h.guide("guide-parallel", refs, case_ids=["case-parallel"])
        common_parent = list(self.h.heads)

        def payload(attempt_id: str, hypothesis: str) -> dict:
            return {
                "attempt_id": attempt_id,
                "guide_artifact_id": guide,
                "case_ids": ["case-parallel"],
                "hypothesis_id": hypothesis,
                "hypothesis_digest": digest(hypothesis),
                "root_cause_digest": digest("root-cause-parallel"),
                "base_ref_set": refs,
                "head_ref_set": refs,
                "expected_head_set": refs,
            }

        for suffix in ("a", "b"):
            self.h.unchecked(
                f"evt-census-parallel-{suffix}",
                "attempt_started",
                payload(f"attempt-census-{suffix}", f"hypothesis-{suffix}"),
                parents=common_parent,
                scope=self.h.scope(refs),
            )

        census = summarize_cases(self.h.root)

        # A count over a state the graph has not decided would be the one
        # refusal the projection makes, silently answered by its summary.
        self.assertEqual("ambiguous", census["status"])
        self.assertEqual(PROJECT_CASES_SUMMARY_SCHEMA, census["schema"])
        self.assertEqual(2, len(census["graph_heads"]))
        for field in ("case_count", "outcome_counts", "active_cases"):
            with self.subTest(field=field):
                self.assertNotIn(field, census)

    def test_history_incomplete_warning_survives_into_the_census(self) -> None:
        self.h.open_case("case-legacy", history_incomplete=True, legacy_root="root-old")

        census = summarize_cases(self.h.root)

        # The per-case field is omitted; the graph-level warning that names the
        # case is not, or dropping the rows would drop the caveat with them.
        self.assertIn("HISTORY_INCOMPLETE:case-legacy", census["warnings"])
        self.assertIn("history_incomplete", census["omitted_case_fields"])

    def test_missing_ledger_is_unavailable_with_no_graph_heads(self) -> None:
        with tempfile.TemporaryDirectory() as empty:
            census = summarize_cases(Path(empty))

        self.assertEqual("unavailable", census["status"])
        self.assertEqual(PROJECT_CASES_SUMMARY_SCHEMA, census["schema"])
        self.assertTrue(census["reasons"])
        self.assertNotIn("graph_heads", census)


class CaseCensusCommandTests(unittest.TestCase):
    """`--summary` on the command line, including what it refuses to combine."""

    def setUp(self) -> None:
        self.h = LedgerHarness()
        self.addCleanup(self.h.close)
        self.h.open_case("case-cli-census")

    def test_summary_flag_emits_the_census(self) -> None:
        exit_code, payload = run_cli(
            ["project-cases", "--root", str(self.h.root), "--summary"]
        )

        self.assertEqual(0, exit_code)
        self.assertEqual(PROJECT_CASES_SUMMARY_SCHEMA, payload["schema"])
        self.assertEqual(1, payload["case_count"])
        self.assertEqual(
            ["case-cli-census"], payload["active_cases"]["open/unstarted/unverified"]
        )
        self.assertNotIn("cases", payload)

    def test_default_invocation_is_unchanged_by_the_new_flag(self) -> None:
        exit_code, payload = run_cli(["project-cases", "--root", str(self.h.root)])

        # The census is opt-in. Three skills read the all-case rows for titles
        # and attempt counts, so the default staying the full projection is the
        # contract, not an oversight.
        self.assertEqual(0, exit_code)
        self.assertEqual(
            ["case-cli-census"], [row["case_id"] for row in payload["cases"]]
        )
        self.assertNotIn("schema", payload)

    def test_summary_refuses_a_case_id_restriction(self) -> None:
        exit_code, payload = run_cli(
            [
                "project-cases",
                "--root",
                str(self.h.root),
                "--summary",
                "--case-id",
                "case-cli-census",
            ]
        )

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(["PROJECT_CASES_SUMMARY_REJECTS_CASE_ID"], payload["reasons"])

    def test_summary_refuses_the_external_transport_and_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as external:
            output = Path(external) / "project-cases.json"
            exit_code, payload = run_cli(
                [
                    "project-cases",
                    "--root",
                    str(self.h.root),
                    "--summary",
                    "--compact-output",
                    str(output),
                ]
            )

            self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
            self.assertEqual(
                ["PROJECT_CASES_SUMMARY_REJECTS_COMPACT_OUTPUT"], payload["reasons"]
            )
            self.assertFalse(output.exists())


def ingress_reference() -> str:
    """The on-demand ingress companion `references/lineage-v4.md` points at."""

    root = Path(__file__).resolve().parents[1]
    return (root / "references" / "lineage-v4-ingress.md").read_text(encoding="utf-8")


def census_section(raw: str) -> str:
    """Slice `#### The bounded census` out of the contract.

    Scoped for the same reason every other section here is: the enumeration
    above it and the subject-matching section below it both mention the census
    by name, and an unscoped `assertIn` would be satisfied by either mention
    while the rule itself was gone.
    """

    start = raw.index("\n#### The bounded census\n")
    end = raw.index("\n## Routing preflight\n", start)
    return raw[start:end]


def known_issues_bullets(raw: str) -> str:
    """Slice session-wrap-up's Known Issues maintenance bullets."""

    start = raw.index("**Known Issues & Tech Debt** — Actively maintain")
    end = raw.index("**Project Intelligence**", start)
    return raw[start:end]


class CensusContractTests(unittest.TestCase):
    """`references/lineage-v4.md` states what the census is and is not."""

    def setUp(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.raw = (root / "references" / "lineage-v4.md").read_text(encoding="utf-8")
        self.section = census_section(self.raw)

    def test_the_active_set_is_defined_as_the_complement_not_as_open(self) -> None:
        for fragment in (
            "every case whose outcome is **not** in\nthe graph's inactive set",
            'Active is that set complement, not `outcome == "open"`',
            "a census that dropped it would silently\ntruncate the list it is read for",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_the_schema_and_the_declared_omissions_are_stated(self) -> None:
        for fragment in (
            "names\nevery per-case field it drops in `omitted_case_fields`",
            "`lineage-project-cases-summary/v1`",
            "census rather than a projection with the rows left out",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_both_refusals_are_named_with_their_reason_codes(self) -> None:
        for fragment in (
            "`PROJECT_CASES_SUMMARY_REJECTS_CASE_ID`",
            "`PROJECT_CASES_SUMMARY_REJECTS_COMPACT_OUTPUT`",
            "a divergent frontier is `ambiguous` with\nno counts attached",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_the_measurement_carries_the_date_it_was_taken(self) -> None:
        # A byte count with no date is a claim that ages into a false one.
        self.assertIn(
            "Measured on this\ntoolkit's own ledger on 2026-07-31: 4,629 bytes against the full "
            "projection's\n479,563 for the same 248 cases.",
            self.section,
        )

    def test_the_subject_match_refusal_lives_where_the_check_is(self) -> None:
        # Containment direction: the census section points at the subject match,
        # but the refusal itself must sit in the section that runs that check —
        # or a reader arriving from the Known Issues re-derivation never sees it.
        refusal = "**The bounded census cannot stand in here.**"
        self.assertIn(refusal, subject_matching_section(ingress_reference()))
        self.assertNotIn(refusal, self.section)


class CensusConsumerContractTests(unittest.TestCase):
    """session-wrap-up reads the census, not the dump, when it re-derives."""

    def setUp(self) -> None:
        root = Path(__file__).resolve().parents[1]
        raw = (root / "session-wrap-up" / "SKILL.md").read_text(encoding="utf-8")
        self.bullets = known_issues_bullets(raw)

    def test_the_re_derivation_bullet_names_the_census_command(self) -> None:
        self.assertIn(
            "`python3 references/lineage-v4.py project-cases --root . --summary`",
            self.bullets,
        )

    def test_the_bullet_forbids_the_full_dump_for_this_read(self) -> None:
        for fragment in (
            "Do not read the full-graph projection for this",
            "~480 KB to answer what the census answers in ~5 KB",
            "`## Matching a described subject to a case`"
            " (`references/lineage-v4-ingress.md`), which the census cannot answer",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.bullets)

    def test_a_non_complete_census_blocks_rather_than_degrades(self) -> None:
        self.assertIn(
            "A non-`complete` census blocks the update and is reported as its own status",
            self.bullets,
        )


def subject_matching_section(raw: str) -> str:
    """Slice `## Matching a described subject to a case` out of the companion.

    The check moved to `references/lineage-v4-ingress.md` in the contract diet;
    it is a read a skill performs when it arrives without a case ID, not part of
    the entry-point contract. Still scoped between the heading and the end of
    the file, because the operating contract cross-references this section by
    name — an unscoped `assertIn` would be satisfied by that pointer while the
    rule itself was gone.
    """
    start = raw.index("\n## Matching a described subject to a case\n")
    return raw[start:]


class SubjectToCaseMatchingTests(unittest.TestCase):
    """The one consumer that arrives without a case ID and must find one.

    Every other `project-cases` caller passes `--case-id`. The Known Issues
    re-derivation asks the reverse — *does a case already exist for this
    described subject* — and `title` is the only text on the graph that can
    answer it: no event type carries a `problem` or a `location` field.
    """

    def setUp(self) -> None:
        self.h = LedgerHarness()
        self.addCleanup(self.h.close)

    def test_a_subject_is_matchable_from_projection_output_alone(self) -> None:
        # The honest check named by the contract: read every title from the
        # full-graph form and match the subject, with no source report opened.
        self.h.open_case(
            "case-symlink", title="Broken symlinks are silent in a worktree checkout"
        )
        self.h.open_case("case-unrelated", title="Cherry-pick mints a new hash")

        result = project_cases(self.h.root)

        hits = [
            row["case_id"]
            for row in result["cases"]
            if "symlink" in row["title"].lower()
        ]
        self.assertEqual(["case-symlink"], hits)
        # And the negative half is answerable too, with a denominator.
        misses = [r for r in result["cases"] if "monorepo guidance" in r["title"]]
        self.assertEqual([], misses)
        self.assertEqual(2, len(result["cases"]))

    def test_a_truncated_title_is_flagged_inconclusive_not_returned_as_a_miss(
        self,
    ) -> None:
        # The false negative this marker exists to prevent: the wording that
        # would have matched sits in the part the ingesting skill dropped.
        self.h.open_case(
            "case-cut-short",
            title="A DoD item may name a graph command an agent is forbidden to…",
        )

        row = case_row(project_cases(self.h.root), "case-cut-short")

        self.assertIn(TITLE_TRUNCATED, row["absent"])

    def test_three_dot_truncation_is_flagged_as_well(self) -> None:
        # Nothing in this package writes the ellipsis, so both forms an
        # ingesting skill might use have to count.
        self.h.open_case(
            "case-dots", title="The resolver refuses a dynamic ref because..."
        )

        self.assertIn(
            TITLE_TRUNCATED, case_row(project_cases(self.h.root), "case-dots")["absent"]
        )

    def test_a_complete_title_is_never_flagged_however_long_it_is(self) -> None:
        # The predicate is the ellipsis, never a length threshold. Measured on
        # this project's own ledger, one *untruncated* title is exactly as long
        # as the 20 truncated ones, so a threshold would misreport it — and
        # would break the moment a skill chose a different width.
        cut = "A DoD item may name a graph command an agent is forbidden to run. IMPL-2 and IMPL-5 both required `lineage-v4.…"
        whole = "A DoD item may name a graph command an agent is forbidden to run, and IMPL-2 with IMPL-5 both required it here."
        self.assertEqual(len(cut), len(whole))
        self.h.open_case("case-cut", title=cut)
        self.h.open_case("case-whole", title=whole)

        result = project_cases(self.h.root)

        self.assertIn(TITLE_TRUNCATED, case_row(result, "case-cut")["absent"])
        self.assertNotIn(TITLE_TRUNCATED, case_row(result, "case-whole")["absent"])

    def test_the_marker_does_not_disturb_the_other_three_absences(self) -> None:
        # `absent` is additive: a consumer testing membership for its own
        # reason must not start seeing a different answer.
        self.h.open_case(
            "case-bare", title="No attempt, no observation, no verdict, and cut…"
        )

        row = case_row(project_cases(self.h.root), "case-bare")

        for marker in (
            NO_ATTEMPT_RECORDED,
            NO_OBSERVATION_RECORDED,
            NO_INGRESS_MATCH_RECORDED,
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, row["absent"])
        self.assertIn(TITLE_TRUNCATED, row["absent"])

    def test_title_is_returned_for_every_case(self) -> None:
        # The field the contract's enumeration omitted for two rounds while the
        # code returned it, which is what made the check look unanswerable.
        self.h.open_case("case-titled", title="A stated title")

        self.assertEqual(
            "A stated title",
            case_row(project_cases(self.h.root), "case-titled")["title"],
        )


class SubjectMatchingContractTests(unittest.TestCase):
    """`references/lineage-v4-ingress.md` states the check the graph can run."""

    def setUp(self) -> None:
        self.raw = ingress_reference()
        self.section = subject_matching_section(self.raw)

    def test_title_is_named_in_the_project_cases_enumeration(self) -> None:
        # The enumeration stayed in the operating contract; the check that reads
        # it moved. Both halves must survive the split, so this one asserts
        # across the boundary on purpose.
        root = Path(__file__).resolve().parents[1]
        contract = (root / "references" / "lineage-v4.md").read_text(encoding="utf-8")
        self.assertIn(
            "It returns,\nper case, the case `title`, the current `outcome`, `attempt_count` and the",
            contract,
        )

    def test_the_graph_stores_no_problem_or_location_text(self) -> None:
        for fragment in (
            "`title` is the only subject text the graph stores.",
            "No event type carries a\n`problem` or a `location` field",
            "never what it was about",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_the_comparison_is_stated_as_wording_not_identity(self) -> None:
        for fragment in (
            "**The comparison is of wording, and the answer is reported as such.**",
            "a subject filed as unobserved has no finding row anywhere",
            "claiming it would be false precision",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_the_negative_answer_must_carry_a_denominator(self) -> None:
        self.assertIn("with the number of titles compared", self.section)
        self.assertIn(
            "a re-derivation naming no\ndenominator is indistinguishable from one that skipped",
            self.section,
        )

    def test_a_truncated_title_is_inconclusive_never_a_miss(self) -> None:
        for fragment in (
            "reports `TITLE_TRUNCATED` in that case's\n`absent` list",
            "**inconclusive, never a miss**",
            "settle it by opening that case's\n`earliest_observation` artifact",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_the_census_is_refused_for_this_check_with_its_reason(self) -> None:
        for fragment in (
            "**The bounded census cannot stand in here.**",
            "`--summary` drops `title`, which is\nthe only text there is to compare",
            "This is the\none consumer that keeps the full-graph read",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_the_enumeration_cross_reference_is_outside_this_scope(self) -> None:
        # The `project-cases` enumeration points forward to this subsection by
        # name. That pointer must sit outside the scoped slice, or every
        # assertion above could be satisfied by the cross-reference alone —
        # the exact failure this repository has hit twice.
        root = Path(__file__).resolve().parents[1]
        contract = (root / "references" / "lineage-v4.md").read_text(encoding="utf-8")
        pointer = "Asking the reverse\nquestion — does a case already exist for this described subject"
        self.assertIn(pointer, contract)
        self.assertNotIn(pointer, self.section)


class ArtifactBindingProjectionTests(unittest.TestCase):
    """Artifact retrieval bindings are projected without becoming case state."""

    def setUp(self) -> None:
        self.h = LedgerHarness()
        self.addCleanup(self.h.close)

    def test_original_and_effective_binding_are_always_explicit(self) -> None:
        _run_id, artifact_id = self.h.run_and_artifact(
            "binding-projection",
            run_type="implementation",
            artifact_type="implementation_report",
            refs=self.h.base_refs,
        )

        result = project_artifact_bindings(self.h.root, [artifact_id])

        self.assertEqual("complete", result["status"])
        self.assertEqual(1, len(result["artifact_bindings"]))
        row = result["artifact_bindings"][0]
        self.assertEqual(artifact_id, row["artifact_id"])
        self.assertEqual(row["original_binding"], row["effective_binding"])
        self.assertEqual([], row["correction_event_ids"])
        self.assertEqual(
            self.h.graph.artifacts[artifact_id]["document_ref"],
            row["original_binding"]["document_ref"],
        )

    def test_missing_or_duplicate_artifact_ids_are_not_silently_projected(self) -> None:
        _run_id, artifact_id = self.h.run_and_artifact(
            "binding-projection-errors",
            run_type="implementation",
            artifact_type="implementation_report",
            refs=self.h.base_refs,
        )

        duplicate = project_artifact_bindings(self.h.root, [artifact_id, artifact_id])
        missing = project_artifact_bindings(self.h.root, ["artifact-not-recorded"])

        self.assertEqual("invalid", duplicate["status"])
        self.assertEqual(["DUPLICATE_ARTIFACT_ID"], duplicate["reasons"])
        self.assertEqual("unavailable", missing["status"])
        self.assertEqual(
            ["MISSING_REF:artifact:artifact-not-recorded"], missing["reasons"]
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
