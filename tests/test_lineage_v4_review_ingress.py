"""Public root-review ingress tests: source evidence, matching and blocking."""

from __future__ import annotations

import inspect
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from lineage import (
    ingest_merged_review,
    ingest_review,
    load_graph,
    merge_review_preflight,
    review_case_fingerprint,
    root_review_preflight,
)
from lineage import ingress as ingress_module
from lineage.model import append_event, events_path, graph_heads, init_ledger

from tests.lineage_test_support import ref_set


def event_files(root: Path) -> list[Path]:
    directory = events_path(root)
    return sorted(directory.glob("*.json")) if directory.exists() else []


class ReviewIngressTests(unittest.TestCase):
    project_id = "project-review-ingress"
    project_key = "example/review-ingress"
    repo_id = "repo-review-ingress"
    repo_key = "github.com/example/review-ingress"
    component = "toolkit"

    def workspace(self) -> tuple[tempfile.TemporaryDirectory[str], Path, Path]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-ingress-")
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        report_directory = base / "artifacts"
        report_directory.mkdir()
        return temporary, root, report_directory

    def refs(self) -> list[dict[str, str]]:
        return ref_set(self.repo_id, self.component, "review-ingress-base")

    def request(
        self,
        refs: list[dict[str, str]],
        report: Path,
        *,
        run: str,
        artifact: str,
        findings: list[dict[str, str]],
        expected_graph_heads: object = "GENESIS",
    ):
        return ingest_review(
            report.parent.parent / "repository",
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id=run,
            artifact_id=artifact,
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/{artifact}.md",
            findings=findings,
            expected_graph_heads=expected_graph_heads,
        )

    def competing_case_event(
        self, root: Path, *, event_id: str, fingerprint: str
    ) -> None:
        """Append one valid, unrelated event so the caller's frontier is stale."""

        append_event(
            root,
            {
                "event_id": event_id,
                "event_type": "case_opened",
                "project": {
                    "project_id": self.project_id,
                    "project_key": self.project_key,
                },
                "scope": [],
                "payload": {
                    "case_id": "case-" + event_id.replace("evt-", ""),
                    "fingerprint": fingerprint,
                    "title": "Concurrently recorded case",
                    "history_incomplete": False,
                },
            },
            graph_heads(root),
        )

    def test_graphless_root_ingress_materializes_review_source_and_exact_match(
        self,
    ) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        fingerprint = review_case_fingerprint(
            "extended-code-review", {"area": 5, "problem": "input validation"}
        )
        report_one = artifacts / "code-review.md"
        report_one.write_text("# Code review\n\nFinding CR-1\n", encoding="utf-8")
        result = ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=report_one,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-code-root",
            artifact_id="artifact-code-root",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/code-review.md",
            findings=[
                {
                    "producer_key": "CR-1",
                    "fingerprint": fingerprint,
                    "title": "Input validation is absent",
                }
            ],
            expected_graph_heads="GENESIS",
        )
        self.assertEqual("complete", result["status"])
        self.assertTrue(result["appended"])
        graph = load_graph(root)
        case_id = result["case_mapping"][0]["case_id"]
        self.assertEqual(1, len(graph.runs))
        self.assertEqual(1, len(graph.artifacts))
        self.assertEqual(1, len(graph.cases))
        self.assertEqual(1, len(graph.observations))
        self.assertEqual("new", result["case_mapping"][0]["match"])
        self.assertEqual(
            case_id, graph.review_projections[("artifact-code-root", "CR-1")]["case_id"]
        )

        report_two = artifacts / "code-rerun.md"
        report_two.write_text("# Code review rerun\n\nFinding CR-1\n", encoding="utf-8")
        rerun = ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=report_two,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-code-rerun",
            artifact_id="artifact-code-rerun",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/code-rerun.md",
            findings=[
                {
                    "producer_key": "CR-1",
                    "fingerprint": fingerprint,
                    "title": "Input validation is still absent",
                }
            ],
            expected_graph_heads=graph_heads(root),
        )
        self.assertEqual("complete", rerun["status"])
        self.assertEqual(case_id, rerun["case_mapping"][0]["case_id"])
        self.assertEqual("exact", rerun["case_mapping"][0]["match"])
        self.assertEqual(1, len(load_graph(root).cases))

    def test_library_keeps_source_identity_when_head_verification_is_disabled(
        self,
    ) -> None:
        """The library escape skips checkout currency, never source identity.

        Synthetic callers use ``verify_source_head=False`` to avoid local Git
        reads.  The same caller still has to name this repository/component;
        otherwise it could append source evidence for a different checkout.
        Empty findings remain a legal, explicit review result in both modes.
        """

        cases = (
            ("matching", {}, None),
            (
                "repository-mismatch",
                {"repo_id": "repo-foreign"},
                "SOURCE_REF_SET_REPOSITORY_MISMATCH",
            ),
            (
                "component-mismatch",
                {"component": "foreign-component"},
                "SOURCE_REF_SET_COMPONENT_MISMATCH",
            ),
        )
        for verify_source_head in (False, True):
            for label, changed, expected_reason in cases:
                with self.subTest(
                    verify_source_head=verify_source_head,
                    identity=label,
                ):
                    temporary, root, artifacts = self.workspace()
                    self.addCleanup(temporary.cleanup)
                    report = artifacts / f"{label}-{verify_source_head}.md"
                    report.write_text("# Review\n", encoding="utf-8")
                    refs = self.refs()
                    source_ref_set = [{**refs[0], **changed}]
                    mode = "head-verified" if verify_source_head else "synthetic"

                    with patch.object(
                        ingress_module, "_require_ref_set_matches_checkout"
                    ) as checkout_check:
                        result = ingest_review(
                            root,
                            source_ref_set=source_ref_set,
                            verify_source_head=verify_source_head,
                            artifact_file=report,
                            project_id=self.project_id,
                            project_key=self.project_key,
                            repo_id=self.repo_id,
                            repo_key=self.repo_key,
                            component=self.component,
                            review_run_id=f"run-{label}-{mode}",
                            artifact_id=f"artifact-{label}-{mode}",
                            document_ref=(
                                f"repo:{self.repo_key}@{refs[0]['head']}:"
                                f"docs/audits/{label}.md"
                            ),
                            findings=[],
                            expected_graph_heads="GENESIS",
                        )

                    if expected_reason is None:
                        self.assertEqual("complete", result["status"], result)
                        self.assertTrue(result["appended"])
                        self.assertEqual([], result["case_mapping"])
                        self.assertEqual(
                            int(verify_source_head), checkout_check.call_count
                        )
                    else:
                        self.assertEqual("invalid", result["status"])
                        self.assertFalse(result["appended"])
                        self.assertEqual([expected_reason], result["reasons"])
                        self.assertEqual(0, checkout_check.call_count)
                        self.assertEqual([], event_files(root))

    def test_ambiguous_fingerprint_and_source_unavailable_append_nothing(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        report = artifacts / "report.md"
        report.write_text("# Report\n", encoding="utf-8")
        unavailable = ingest_review(
            root,
            source_ref_set=None,
            verify_source_head=False,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-external-only",
            artifact_id="artifact-external-only",
            document_ref=f"repo:{self.repo_key}@sha256:{'0' * 64}:docs/audits/external.md",
            findings=[],
            expected_graph_heads="GENESIS",
            source_available=False,
        )
        self.assertEqual("unavailable", unavailable["status"])
        self.assertFalse(unavailable["appended"])
        self.assertEqual(("GENESIS",), graph_heads(root))

        fingerprint = review_case_fingerprint("product-review", {"gap": "duplicate"})
        first = self.request(
            refs,
            report,
            run="run-product-root",
            artifact="artifact-product-root",
            findings=[
                {
                    "producer_key": "PR-1",
                    "fingerprint": fingerprint,
                    "title": "Product gap",
                }
            ],
        )
        self.assertEqual("complete", first["status"])
        # The ingress itself prevents duplicates.  Simulate malformed historic
        # data through the append-only model only to prove a later producer
        # refuses to guess between equally plausible cases.
        graph = load_graph(root)
        append_event(
            root,
            {
                "event_id": "evt-duplicate-fingerprint",
                "event_type": "case_opened",
                "project": {
                    "project_id": self.project_id,
                    "project_key": self.project_key,
                },
                "scope": [],
                "payload": {
                    "case_id": "case-duplicate-fingerprint",
                    "fingerprint": fingerprint,
                    "title": "Malformed duplicate",
                    "history_incomplete": False,
                },
            },
            graph.heads,
        )
        second_report = artifacts / "ambiguous.md"
        second_report.write_text("# Ambiguous\n", encoding="utf-8")
        ambiguous = self.request(
            refs,
            second_report,
            run="run-product-ambiguous",
            artifact="artifact-product-ambiguous",
            findings=[
                {
                    "producer_key": "PR-2",
                    "fingerprint": fingerprint,
                    "title": "Product gap again",
                }
            ],
            expected_graph_heads=graph_heads(root),
        )
        self.assertEqual("invalid", ambiguous["status"])
        self.assertIn("AMBIGUOUS_CASE_FINGERPRINT", ambiguous["reasons"])

    def test_non_bootstrap_postflight_degradation_keeps_review_append_truthful(
        self,
    ) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        seed_report = artifacts / "seed.md"
        seed_report.write_text("# Seed\n", encoding="utf-8")
        seed = self.request(
            refs,
            seed_report,
            run="run-postflight-seed",
            artifact="artifact-postflight-seed",
            findings=[],
        )
        self.assertEqual("complete", seed["status"], seed)

        report = artifacts / "degraded.md"
        report.write_text("# Degraded\n", encoding="utf-8")
        run_id = "run-postflight-degraded"
        artifact_id = "artifact-postflight-degraded"
        findings = [
            {
                "producer_key": "CR-POSTFLIGHT-1",
                "fingerprint": review_case_fingerprint(
                    "extended-code-review", {"postflight": 1}
                ),
                "title": "Postflight health is reported after persistence",
            }
        ]
        events_before = len(event_files(root))
        cases_before = len(load_graph(root).cases)
        degraded_lint = {
            "status": "ambiguous",
            "errors": [],
            "warnings": ["INJECTED_REVIEW_POSTFLIGHT_FAILURE"],
        }
        real_lint = ingress_module.lint

        def fail_after_append(lint_root: Path | str) -> dict[str, Any]:
            if artifact_id in load_graph(root).artifacts:
                return degraded_lint
            return real_lint(lint_root)

        with patch.object(ingress_module, "lint", side_effect=fail_after_append):
            result = self.request(
                refs,
                report,
                run=run_id,
                artifact=artifact_id,
                findings=findings,
                expected_graph_heads=graph_heads(root),
            )

        self.assertEqual("unavailable", result["status"])
        self.assertTrue(result["appended"])
        self.assertEqual(["REVIEW_INGRESS_POSTFLIGHT_FAILED"], result["reasons"])
        self.assertEqual(
            {
                "status": "degraded",
                "reason": "REVIEW_INGRESS_POSTFLIGHT_FAILED",
                "lint": degraded_lint,
            },
            result["postflight"],
        )
        graph = load_graph(root)
        self.assertEqual(events_before + 1, len(event_files(root)))
        self.assertEqual(cases_before + 1, len(graph.cases))
        self.assertEqual(result["event_id"], graph.heads[0])
        self.assertEqual(
            graph.events[result["event_id"]]["event_digest"], result["event_digest"]
        )

        events_after = len(event_files(root))
        cases_after = len(graph.cases)
        retry = self.request(
            refs,
            report,
            run=run_id,
            artifact=artifact_id,
            findings=findings,
            expected_graph_heads=graph_heads(root),
        )

        self.assertEqual("ambiguous", retry["status"], retry)
        self.assertFalse(retry["appended"])
        self.assertEqual(events_after, len(event_files(root)))
        self.assertEqual(cases_after, len(load_graph(root).cases))

    def test_root_preflight_accepts_only_explicit_genesis_authority(self) -> None:
        temporary, root, _ = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        request = {
            "flow": "root-review",
            "project_id": self.project_id,
            "project_key": self.project_key,
            "repo_id": self.repo_id,
            "repo_key": self.repo_key,
            "source_ref_set": refs,
            "review_run_id": "run-preflight-root",
            "artifact_id": "artifact-preflight-root",
            "document_ref": f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/root.md",
            "expected_graph_heads": ["GENESIS"],
        }
        self.assertEqual("complete", root_review_preflight(root, request)["status"])
        request["expected_graph_heads"] = ["evt_not_genesis"]
        self.assertEqual("stale", root_review_preflight(root, request)["status"])

    def test_invalid_findings_do_not_initialize_a_graph(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        report = artifacts / "invalid-findings.md"
        report.write_text("# Invalid findings\n", encoding="utf-8")
        result = ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-invalid-findings",
            artifact_id="artifact-invalid-findings",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/invalid-findings.md",
            findings=None,  # type: ignore[arg-type]
            expected_graph_heads="GENESIS",
        )
        self.assertEqual("invalid", result["status"])
        self.assertFalse(result["appended"])
        self.assertEqual(("GENESIS",), graph_heads(root))

    # ---- IMPL-1: the preflight-validated frontier authorizes the append ----

    def test_event_appended_between_preflight_and_ingest_is_stale(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        report = artifacts / "first.md"
        report.write_text("# First\n", encoding="utf-8")
        self.assertEqual(
            "complete",
            self.request(
                refs,
                report,
                run="run-first",
                artifact="artifact-first",
                findings=[
                    {
                        "producer_key": "CR-1",
                        "fingerprint": review_case_fingerprint(
                            "extended-code-review", {"n": 1}
                        ),
                        "title": "First finding",
                    }
                ],
            )["status"],
        )
        asserted_heads = graph_heads(root)

        original = ingress_module.root_review_preflight

        def racing_preflight(
            preflight_root: Any, request: dict[str, Any], **options: Any
        ) -> dict[str, Any]:
            outcome = original(preflight_root, request, **options)
            self.competing_case_event(
                root,
                event_id="evt-race-root",
                fingerprint=review_case_fingerprint("other-producer", {"n": 99}),
            )
            return outcome

        second = artifacts / "second.md"
        second.write_text("# Second\n", encoding="utf-8")
        ingress_module.root_review_preflight = racing_preflight
        self.addCleanup(setattr, ingress_module, "root_review_preflight", original)
        try:
            raced = self.request(
                refs,
                second,
                run="run-second",
                artifact="artifact-second",
                findings=[
                    {
                        "producer_key": "CR-2",
                        "fingerprint": review_case_fingerprint(
                            "extended-code-review", {"n": 2}
                        ),
                        "title": "Second finding",
                    }
                ],
                expected_graph_heads=asserted_heads,
            )
        finally:
            ingress_module.root_review_preflight = original

        self.assertEqual("stale", raced["status"])
        self.assertFalse(raced["appended"])
        self.assertNotIn("artifact-second", load_graph(root).artifacts)

    def test_graph_initialized_between_preflight_and_genesis_ingest_is_stale(
        self,
    ) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        original = ingress_module.root_review_preflight

        def racing_preflight(
            preflight_root: Any, request: dict[str, Any], **options: Any
        ) -> dict[str, Any]:
            outcome = original(preflight_root, request, **options)
            init_ledger(
                root,
                project_id=self.project_id,
                project_key=self.project_key,
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                initial_ref_set=refs,
            )
            self.competing_case_event(
                root,
                event_id="evt-race-genesis",
                fingerprint=review_case_fingerprint("other-producer", {"n": 7}),
            )
            return outcome

        report = artifacts / "genesis-race.md"
        report.write_text("# Genesis race\n", encoding="utf-8")
        ingress_module.root_review_preflight = racing_preflight
        try:
            raced = self.request(
                refs,
                report,
                run="run-genesis-race",
                artifact="artifact-genesis-race",
                findings=[
                    {
                        "producer_key": "CR-1",
                        "fingerprint": review_case_fingerprint(
                            "extended-code-review", {"n": 3}
                        ),
                        "title": "Race finding",
                    }
                ],
            )
        finally:
            ingress_module.root_review_preflight = original

        self.assertEqual("stale", raced["status"])
        self.assertFalse(raced["appended"])
        self.assertNotIn("artifact-genesis-race", load_graph(root).artifacts)

    # ---- IMPL-2: nothing is written until every case operation validates ----

    def test_every_malformed_finding_class_leaves_genesis_untouched(self) -> None:
        duplicate = review_case_fingerprint("extended-code-review", {"n": 1})
        malformed_findings: dict[str, Any] = {
            "not-a-list": None,
            "not-a-mapping": ["CR-1"],
            "missing-producer-key": [{"fingerprint": duplicate, "title": "No key"}],
            "duplicate-producer-key": [
                {"producer_key": "CR-1", "fingerprint": duplicate, "title": "One"},
                {"producer_key": "CR-1", "fingerprint": duplicate, "title": "Two"},
            ],
            "unknown-related-case": [
                {
                    "producer_key": "CR-1",
                    "fingerprint": duplicate,
                    "title": "Relates to nothing",
                    "related_case_ids": ["case-does-not-exist"],
                }
            ],
        }
        for label, findings in malformed_findings.items():
            with self.subTest(malformed=label):
                temporary, root, artifacts = self.workspace()
                self.addCleanup(temporary.cleanup)
                refs = self.refs()
                report = artifacts / f"{label}.md"
                report.write_text(f"# {label}\n", encoding="utf-8")
                result = self.request(
                    refs,
                    report,
                    run="run-malformed",
                    artifact="artifact-malformed",
                    findings=findings,
                )
                self.assertEqual("invalid", result["status"], result)
                self.assertFalse(result["appended"])
                self.assertEqual(("GENESIS",), graph_heads(root))
                self.assertEqual([], event_files(root))

    def test_empty_finding_list_is_a_legal_clean_review(self) -> None:
        # Decision: a review that found nothing is admissible.  It registers
        # the run, the artifact and the exact ref set that was examined, which
        # is the evidence a later delta review needs to say "this head was
        # reviewed and was clean".  It opens no case and records no
        # observation, so it grants no planning authority.
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        report = artifacts / "clean-review.md"
        report.write_text("# Clean review\n\nNo findings.\n", encoding="utf-8")
        result = self.request(
            refs,
            report,
            run="run-clean",
            artifact="artifact-clean",
            findings=[],
        )
        self.assertEqual("complete", result["status"], result)
        self.assertTrue(result["appended"])
        self.assertEqual([], result["case_mapping"])
        graph = load_graph(root)
        self.assertEqual({}, graph.cases)
        self.assertEqual({}, graph.observations)
        self.assertIn("artifact-clean", graph.artifacts)

    def test_malformed_findings_on_an_existing_graph_stay_structured(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        first = artifacts / "existing.md"
        first.write_text("# Existing\n", encoding="utf-8")
        self.assertEqual(
            "complete",
            self.request(
                refs,
                first,
                run="run-existing",
                artifact="artifact-existing",
                findings=[
                    {
                        "producer_key": "CR-1",
                        "fingerprint": review_case_fingerprint(
                            "extended-code-review", {"n": 1}
                        ),
                        "title": "Existing finding",
                    }
                ],
            )["status"],
        )
        before_heads = graph_heads(root)
        before_files = event_files(root)
        second = artifacts / "broken.md"
        second.write_text("# Broken\n", encoding="utf-8")
        result = self.request(
            refs,
            second,
            run="run-broken",
            artifact="artifact-broken",
            findings=[
                {
                    "fingerprint": review_case_fingerprint("x", {"n": 2}),
                    "title": "No producer key",
                }
            ],
            expected_graph_heads=before_heads,
        )
        self.assertEqual("invalid", result["status"])
        self.assertFalse(result["appended"])
        self.assertEqual(["MISSING_REF:review.finding.producer_key"], result["reasons"])
        self.assertEqual(before_heads, graph_heads(root))
        self.assertEqual(before_files, event_files(root))

    # ---- IMPL-3: the frontier is stated by the caller, never invented ----

    def test_ingest_entry_points_declare_no_default_frontier(self) -> None:
        for entry_point in (ingest_review, ingest_merged_review):
            with self.subTest(entry_point=entry_point.__name__):
                parameter = inspect.signature(entry_point).parameters[
                    "expected_graph_heads"
                ]
                self.assertIs(inspect.Parameter.empty, parameter.default)

    def test_omitted_frontier_returns_missing_ref_and_writes_nothing(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        report = artifacts / "no-frontier.md"
        report.write_text("# No frontier\n", encoding="utf-8")
        result = self.request(
            refs,
            report,
            run="run-no-frontier",
            artifact="artifact-no-frontier",
            findings=[],
            expected_graph_heads=None,
        )
        self.assertEqual("unavailable", result["status"])
        self.assertEqual(["MISSING_REF:expected_graph_heads"], result["reasons"])
        self.assertFalse(result["appended"])
        self.assertEqual(("GENESIS",), graph_heads(root))
        self.assertEqual([], event_files(root))

    # ---- IMPL-4: the locator names an admitted revision ----

    def test_document_locator_must_name_the_admitted_repository_and_revision(
        self,
    ) -> None:
        temporary, root, _ = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        base_request = {
            "flow": "root-review",
            "project_id": self.project_id,
            "project_key": self.project_key,
            "repo_id": self.repo_id,
            "repo_key": self.repo_key,
            "source_ref_set": refs,
            "review_run_id": "run-locator",
            "artifact_id": "artifact-locator",
            "document_ref": f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/locator.md",
            "expected_graph_heads": ["GENESIS"],
        }
        self.assertEqual(
            "complete", root_review_preflight(root, base_request)["status"]
        )

        rejected = {
            "DOCUMENT_REF_REVISION_NOT_ADMITTED:document_ref": (
                f"repo:{self.repo_key}@sha256:{'0' * 64}:docs/audits/locator.md"
            ),
            "DOCUMENT_REF_REPOSITORY_NOT_ADMITTED:document_ref": (
                f"repo:github.com/example/other-repository@{refs[0]['head']}:docs/audits/locator.md"
            ),
            "HOST_PATH_FORBIDDEN:document_ref": (
                f"repo:/absolute/example@{refs[0]['head']}:docs/audits/locator.md"
            ),
        }
        for reason, document_ref in rejected.items():
            with self.subTest(document_ref=document_ref):
                outcome = root_review_preflight(
                    root, {**base_request, "document_ref": document_ref}
                )
                self.assertEqual("invalid", outcome["status"])
                self.assertEqual([reason], outcome["reasons"])
                self.assertEqual([], event_files(root))

    def test_unadmitted_locator_revision_blocks_the_ingest(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.refs()
        report = artifacts / "wrong-revision.md"
        report.write_text("# Wrong revision\n", encoding="utf-8")
        result = ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-wrong-revision",
            artifact_id="artifact-wrong-revision",
            document_ref=f"repo:{self.repo_key}@sha256:{'1' * 64}:docs/audits/wrong-revision.md",
            findings=[],
            expected_graph_heads="GENESIS",
        )
        self.assertEqual("invalid", result["status"])
        self.assertEqual(
            ["DOCUMENT_REF_REVISION_NOT_ADMITTED:document_ref"], result["reasons"]
        )
        self.assertFalse(result["appended"])
        self.assertEqual([], event_files(root))


class MergeIngressAdmissionTests(unittest.TestCase):
    """Merge-path admission: verified source bytes, locator and CAS frontier."""

    project_id = "project-merge-admission"
    project_key = "example/merge-admission"
    repo_id = "repo-merge-admission"
    repo_key = "github.com/example/merge-admission"
    component = "toolkit"

    def fixture(
        self,
    ) -> tuple[Path, Path, list[dict[str, str]], dict[str, Path], dict[str, Any]]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-merge-admission-")
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        artifacts = base / "artifacts"
        artifacts.mkdir()
        refs = ref_set(self.repo_id, self.component, "merge-admission-base")

        source_files: dict[str, Path] = {}
        source_artifacts: list[dict[str, Any]] = []
        rows: list[dict[str, Any]] = []
        for index, name in enumerate(("code", "product"), start=1):
            report = artifacts / f"{name}.md"
            report.write_text(
                f"# {name.title()} review\n\nFinding {index}\n", encoding="utf-8"
            )
            result = ingest_review(
                root,
                source_ref_set=refs,
                verify_source_head=False,
                artifact_file=report,
                project_id=self.project_id,
                project_key=self.project_key,
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                review_run_id=f"run-{name}-review",
                artifact_id=f"artifact-{name}-review",
                document_ref=(
                    f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/{name}-review.md"
                ),
                findings=[
                    {
                        "producer_key": f"{name.upper()}-1",
                        "fingerprint": review_case_fingerprint(name, {"n": index}),
                        "title": f"{name} finding",
                    }
                ],
                expected_graph_heads=graph_heads(root),
            )
            self.assertEqual("complete", result["status"], result)
            source_files[result["artifact_id"]] = report
            source_artifacts.append(
                {
                    "artifact_id": result["artifact_id"],
                    "artifact_digest": result["artifact_digest"],
                    "source_run_id": result["review_run_id"],
                    "source_ref_set": refs,
                    "source_file": str(report),
                }
            )
            mapping = result["case_mapping"][0]
            rows.append(
                {
                    "presentation_key": f"MR-{index:02d}",
                    "source_observations": [
                        {
                            "source_artifact_id": result["artifact_id"],
                            "case_id": mapping["case_id"],
                            "observation_id": mapping["observation_id"],
                        }
                    ],
                }
            )

        merged_file = artifacts / "merged.md"
        merged_file.write_text("# Merged review\n", encoding="utf-8")
        request = {
            "project_id": self.project_id,
            "project_key": self.project_key,
            "merge_run_id": "run-merged-review",
            "artifact_id": "artifact-merged-review",
            "document_ref": (
                f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/merged-review.md"
            ),
            "source_ref_set": refs,
            "source_artifacts": source_artifacts,
            "presentation_rows": rows,
            "expected_graph_heads": list(graph_heads(root)),
        }
        return root, merged_file, refs, source_files, request

    def test_intact_sources_merge_and_a_tampered_source_blocks_the_merge(self) -> None:
        root, merged_file, _, source_files, request = self.fixture()
        tampered_root, tampered_merged, _, tampered_sources, tampered_request = (
            self.fixture()
        )

        intact = ingest_merged_review(root, artifact_file=merged_file, **request)
        self.assertEqual("complete", intact["status"], intact)
        self.assertTrue(intact["appended"])

        target = next(iter(tampered_sources.values()))
        target.write_text("# Edited after registration\n", encoding="utf-8")
        before_files = event_files(tampered_root)
        blocked = ingest_merged_review(
            tampered_root, artifact_file=tampered_merged, **tampered_request
        )
        self.assertEqual("invalid", blocked["status"])
        self.assertFalse(blocked["appended"])
        self.assertTrue(
            blocked["reasons"][0].startswith("SOURCE_ARTIFACT_BYTES_MUTATED:")
        )
        self.assertEqual(before_files, event_files(tampered_root))

    def test_postflight_degradation_keeps_merged_review_append_truthful(self) -> None:
        root, merged_file, _, _, request = self.fixture()
        events_before = len(event_files(root))
        cases_before = len(load_graph(root).cases)
        artifact_id = request["artifact_id"]
        degraded_lint = {
            "status": "ambiguous",
            "errors": [],
            "warnings": ["INJECTED_MERGE_POSTFLIGHT_FAILURE"],
        }
        real_lint = ingress_module.lint

        def fail_after_append(lint_root: Path | str) -> dict[str, Any]:
            if artifact_id in load_graph(root).artifacts:
                return degraded_lint
            return real_lint(lint_root)

        with patch.object(ingress_module, "lint", side_effect=fail_after_append):
            result = ingest_merged_review(root, artifact_file=merged_file, **request)

        self.assertEqual("unavailable", result["status"])
        self.assertTrue(result["appended"])
        self.assertEqual(["MERGED_REVIEW_INGRESS_POSTFLIGHT_FAILED"], result["reasons"])
        self.assertEqual(
            {
                "status": "degraded",
                "reason": "MERGED_REVIEW_INGRESS_POSTFLIGHT_FAILED",
                "lint": degraded_lint,
            },
            result["postflight"],
        )
        graph = load_graph(root)
        self.assertEqual(events_before + 1, len(event_files(root)))
        self.assertEqual(cases_before, len(graph.cases))
        self.assertEqual(result["event_id"], graph.heads[0])
        self.assertEqual(
            graph.events[result["event_id"]]["event_digest"], result["event_digest"]
        )
        self.assertEqual(
            len(request["presentation_rows"]), len(graph.merge_projections)
        )

        events_after = len(event_files(root))
        retry = ingest_merged_review(
            root,
            artifact_file=merged_file,
            **{**request, "expected_graph_heads": list(graph_heads(root))},
        )

        self.assertEqual("ambiguous", retry["status"], retry)
        self.assertFalse(retry["appended"])
        self.assertEqual(events_after, len(event_files(root)))
        self.assertEqual(cases_before, len(load_graph(root).cases))

    def test_absent_or_undeclared_source_file_is_unavailable(self) -> None:
        root, merged_file, _, source_files, request = self.fixture()
        before_files = event_files(root)

        undeclared = {
            **request,
            "source_artifacts": [
                {key: value for key, value in source.items() if key != "source_file"}
                for source in request["source_artifacts"]
            ],
        }
        missing_field = ingest_merged_review(
            root, artifact_file=merged_file, **undeclared
        )
        self.assertEqual("unavailable", missing_field["status"])
        self.assertEqual(
            ["MISSING_REF:source_artifact.source_file"], missing_field["reasons"]
        )
        self.assertFalse(missing_field["appended"])

        # Decision: a source registered in another checkout is `unavailable`,
        # never an opt-out.  An "unverified source" merge is indistinguishable
        # in the ledger from a verified one.
        next(iter(source_files.values())).unlink()
        absent = ingest_merged_review(root, artifact_file=merged_file, **request)
        self.assertEqual("unavailable", absent["status"])
        self.assertTrue(
            absent["reasons"][0].startswith("MISSING_REF:source_artifact_file:")
        )
        self.assertFalse(absent["appended"])
        self.assertEqual(before_files, event_files(root))

    def test_event_appended_between_merge_preflight_and_ingest_is_stale(self) -> None:
        root, merged_file, _, _, request = self.fixture()
        original = ingress_module.merge_review_preflight

        def racing_preflight(
            preflight_root: Any, preflight_request: dict[str, Any]
        ) -> dict[str, Any]:
            outcome = original(preflight_root, preflight_request)
            append_event(
                root,
                {
                    "event_id": "evt-race-merge",
                    "event_type": "case_opened",
                    "project": {
                        "project_id": self.project_id,
                        "project_key": self.project_key,
                    },
                    "scope": [],
                    "payload": {
                        "case_id": "case-race-merge",
                        "fingerprint": review_case_fingerprint(
                            "other-producer", {"n": 42}
                        ),
                        "title": "Concurrently recorded case",
                        "history_incomplete": False,
                    },
                },
                graph_heads(root),
            )
            return outcome

        ingress_module.merge_review_preflight = racing_preflight
        try:
            raced = ingest_merged_review(root, artifact_file=merged_file, **request)
        finally:
            ingress_module.merge_review_preflight = original

        self.assertEqual("stale", raced["status"])
        self.assertFalse(raced["appended"])
        self.assertNotIn("artifact-merged-review", load_graph(root).artifacts)

    def test_merged_locator_must_name_an_admitted_revision(self) -> None:
        root, merged_file, _refs, _, request = self.fixture()
        before_files = event_files(root)
        wrong = {
            **request,
            "document_ref": f"repo:{self.repo_key}@sha256:{'2' * 64}:docs/audits/merged-review.md",
        }
        result = ingest_merged_review(root, artifact_file=merged_file, **wrong)
        self.assertEqual("invalid", result["status"])
        self.assertEqual(
            ["DOCUMENT_REF_REVISION_NOT_ADMITTED:document_ref"], result["reasons"]
        )
        self.assertFalse(result["appended"])
        self.assertEqual(before_files, event_files(root))

        preflight = merge_review_preflight(root, {"flow": "merge-reviews", **wrong})
        self.assertEqual("invalid", preflight["status"])
        self.assertEqual(
            ["DOCUMENT_REF_REVISION_NOT_ADMITTED:document_ref"], preflight["reasons"]
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
