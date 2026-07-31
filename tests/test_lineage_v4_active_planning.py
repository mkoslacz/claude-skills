"""Contract tests for the detached, read-only active-planning-set projection."""

from __future__ import annotations

import contextlib
import copy
import io
import json
import unittest

import lineage
from lineage import project_active_planning_set
from lineage.active_planning import ACTIVE_PLANNING_SCHEMA
from lineage.active_planning import (
    project_active_planning_set as direct_active_planning_set,
)
from lineage.cli import main as cli_main
from lineage.projection import project_cases
from lineage.resolver import resolve

from .lineage_test_support import LedgerHarness, digest, ref_set


def current_ref_set(harness: LedgerHarness) -> list[dict]:
    graph = harness.graph
    return [graph.current_refs[key] for key in sorted(graph.current_refs)]


def run_cli(argv: list[str]) -> tuple[int, dict]:
    exit_code, raw = run_cli_bytes(argv)
    return exit_code, json.loads(raw)


def run_cli_bytes(argv: list[str]) -> tuple[int, str]:
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        exit_code = cli_main(argv)
    return exit_code, captured.getvalue()


def event_bytes(harness: LedgerHarness) -> dict[str, bytes]:
    """The read-only projection must leave every sealed event byte unchanged."""

    events = harness.root / ".review-lineage" / "v4" / "events"
    return {path.name: path.read_bytes() for path in sorted(events.glob("*.json"))}


def canonical_bytes(value: object) -> bytes:
    """Compare projected read output as bytes rather than Python identity."""

    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


class ActivePlanningSetTests(unittest.TestCase):
    """Every disposition is total, provenance-bound and side-effect free."""

    def setUp(self) -> None:
        self.h = LedgerHarness()
        self.addCleanup(self.h.close)
        self.refs = self.h.base_refs
        self.case_ids = {
            "new": "case-active-new",
            "existing": "case-active-existing",
            "verify": "case-active-verify",
            "foreign": "case-active-foreign",
            "owner": "case-active-owner",
        }
        self.observations: dict[str, str] = {}
        for label, case_id in self.case_ids.items():
            self.h.open_case(case_id)
            self.h.observe(f"active-{label}", case_id, self.refs, "open")
            self.observations[label] = f"observation-active-{label}"
        self.review_run = "run-active-companion"
        self.review_artifact = "artifact-active-companion"
        self.review_event = self.h.append(
            "evt-active-companion-ingested",
            "review_ingested",
            {
                "run": {
                    "run_id": self.review_run,
                    "run_type": "review",
                    "ref_set": self.refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
                "artifact": {
                    "artifact_id": self.review_artifact,
                    "artifact_type": "review",
                    "document_ref": (
                        f"repo:github.com/acme/web@{self.refs[0]['head']}:docs/active-companion.md"
                    ),
                    "content_digest": digest("artifact:active-companion"),
                    "ref_set": self.refs,
                    "run_id": self.review_run,
                    "based_on": [],
                },
                "case_operations": [],
            },
            scope=self.h.scope(self.refs),
        )
        self.existing_guide = self.h.guide(
            "active-existing-guide", self.refs, case_ids=[self.case_ids["existing"]]
        )
        self.verify_guide = self.h.guide(
            "active-verify-guide", self.refs, case_ids=[self.case_ids["verify"]]
        )
        self.verify_attempt = "attempt-active-verify"
        self.h.start_attempt(
            self.verify_attempt, self.verify_guide, [self.case_ids["verify"]], self.refs
        )
        self.h.progress_attempt(self.verify_attempt, self.refs)

    def test_package_public_api_is_the_projection_implementation(self) -> None:
        self.assertIs(project_active_planning_set, direct_active_planning_set)
        self.assertIn("project_active_planning_set", lineage.__all__)

    def request(self) -> dict:
        local_target = {
            "kind": "local",
            "repo_id": self.h.primary_repo_id,
            "component": self.h.primary_component,
            "measurement": "current",
            "measurement_ref_set": current_ref_set(self.h),
        }
        return {
            "schema": ACTIVE_PLANNING_SCHEMA,
            "producer": "extended-code-review",
            "review": {
                "artifact_id": self.review_artifact,
                "content_digest": self.h.graph.artifacts[self.review_artifact][
                    "content_digest"
                ],
                "run_id": self.review_run,
                "artifact_type": "review",
                "document_ref": self.h.graph.artifacts[self.review_artifact][
                    "document_ref"
                ],
                "ref_set": self.refs,
                "ingress_event_id": self.review_event["event_id"],
                "ingress_event_digest": self.review_event["event_digest"],
            },
            "graph_heads": list(self.h.heads),
            "current_ref_set": current_ref_set(self.h),
            "rows": [
                {
                    "case_id": self.case_ids["owner"],
                    "source_observation_id": self.observations["owner"],
                    "target": {"kind": "external", "measurement": "external"},
                    "disposition": "owner_carry",
                    "receipt": {
                        "owner": "external harness owner",
                        "required_evidence": "runtime receipt",
                        "return_trigger": "owner supplies the receipt",
                    },
                },
                {
                    "case_id": self.case_ids["foreign"],
                    "source_observation_id": self.observations["foreign"],
                    "target": {
                        "kind": "foreign",
                        "repo_id": "repo-target",
                        "component": "toolkit",
                        "measurement": "unavailable",
                    },
                    "disposition": "scoped_target_review",
                    "receipt": {
                        "review_scope": "target repository current tree",
                        "prerequisite": "fresh target measurement",
                    },
                },
                {
                    "case_id": self.case_ids["verify"],
                    "source_observation_id": self.observations["verify"],
                    "target": dict(local_target),
                    "disposition": "verification_handoff",
                    "receipt": {
                        "attempt_id": self.verify_attempt,
                        "missing_evidence": "independent DoD verification",
                    },
                },
                {
                    "case_id": self.case_ids["existing"],
                    "source_observation_id": self.observations["existing"],
                    "target": dict(local_target),
                    "disposition": "existing_guide",
                    "receipt": {"guide_artifact_id": self.existing_guide},
                },
                {
                    "case_id": self.case_ids["new"],
                    "source_observation_id": self.observations["new"],
                    "target": dict(local_target),
                    "disposition": "new_local_guide",
                    "receipt": {"guide_subject": "current local repair"},
                },
            ],
        }

    def test_all_five_dispositions_are_resolved_sorted_and_read_only(self) -> None:
        request = self.request()
        before_events = event_bytes(self.h)
        before_heads = self.h.heads
        before_cases = canonical_bytes(project_cases(self.h.root))

        result = project_active_planning_set(self.h.root, request)

        self.assertEqual("complete", result["status"], result)
        self.assertEqual(before_events, event_bytes(self.h))
        self.assertEqual(before_heads, self.h.heads)
        self.assertEqual(before_cases, canonical_bytes(project_cases(self.h.root)))
        self.assertEqual(
            sorted(self.case_ids.values()), [row["case_id"] for row in result["rows"]]
        )
        self.assertEqual(
            {
                "new_local_guide",
                "existing_guide",
                "verification_handoff",
                "scoped_target_review",
                "owner_carry",
            },
            {row["disposition"] for row in result["rows"]},
        )
        for row in result["rows"]:
            self.assertIn("artifact_id", row["source"])
            self.assertIn("content_digest", row["source"])
            self.assertIn("document_ref", row["source"])
            self.assertIn("run_id", row["source"])
            self.assertIn("ref_set", row["source"])
            self.assertIn("work_state", row["case"])
            self.assertIn("evidence_state", row["case"])
        verify_row = next(
            item
            for item in result["rows"]
            if item["case_id"] == self.case_ids["verify"]
        )
        self.assertIn("document_ref", verify_row["attempts"][0]["guide"])
        existing_row = next(
            item
            for item in result["rows"]
            if item["case_id"] == self.case_ids["existing"]
        )
        self.assertIn("source_artifact_ids", existing_row["registered_guides"][0])

    def test_completed_sidecar_revalidates_without_trusting_rendered_facts(
        self,
    ) -> None:
        first = project_active_planning_set(self.h.root, self.request())

        repeated = project_active_planning_set(self.h.root, first)

        self.assertEqual("complete", repeated["status"], repeated)
        forged = copy.deepcopy(first)
        forged["rows"][0]["source"]["artifact_id"] = "artifact-forged"
        rejected = project_active_planning_set(self.h.root, forged)
        self.assertEqual("invalid", rejected["status"])
        self.assertIn("ACTIVE_PLANNING_SOURCE_MISMATCH:source", rejected["reasons"])

        forged_review = copy.deepcopy(first)
        forged_review["review"]["ref_set"][0]["head"] = "git:" + "0" * 40
        rejected_review = project_active_planning_set(self.h.root, forged_review)
        self.assertEqual("invalid", rejected_review["status"])
        self.assertIn(
            "ACTIVE_PLANNING_REVIEW_MISMATCH:ref_set", rejected_review["reasons"]
        )

    def test_missing_or_duplicate_active_case_fails_without_mutation(self) -> None:
        request = self.request()
        request["rows"].pop()
        before_events = len(self.h.graph.events)

        missing = project_active_planning_set(self.h.root, request)

        self.assertEqual("invalid", missing["status"])
        self.assertTrue(
            missing["reasons"][0].startswith("MISSING_ACTIVE_PLANNING_CASE:")
        )
        self.assertEqual(before_events, len(self.h.graph.events))

        duplicate_request = self.request()
        duplicate_request["rows"].append(copy.deepcopy(duplicate_request["rows"][0]))
        duplicate = project_active_planning_set(self.h.root, duplicate_request)
        self.assertEqual("invalid", duplicate["status"])
        self.assertIn("DUPLICATE_ACTIVE_PLANNING_CASE", duplicate["reasons"])

    def test_stale_graph_frontier_fails_closed(self) -> None:
        sidecar = project_active_planning_set(self.h.root, self.request())
        self.h.append(
            "evt-active-planning-movement",
            "run_recorded",
            {
                "run_id": "run-active-planning-movement",
                "run_type": "implementation",
                "ref_set": self.refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            scope=self.h.scope(self.refs),
        )

        stale = project_active_planning_set(self.h.root, sidecar)

        self.assertEqual("stale", stale["status"])
        self.assertIn("STALE_ACTIVE_PLANNING_FRONTIER", stale["reasons"])

    def test_blind_retry_route_for_an_implemented_attempt_is_refused(self) -> None:
        request = self.request()
        row = next(
            item
            for item in request["rows"]
            if item["case_id"] == self.case_ids["verify"]
        )
        row["disposition"] = "new_local_guide"
        row["receipt"] = {"guide_subject": "retry implementation"}

        result = project_active_planning_set(self.h.root, request)

        self.assertEqual("invalid", result["status"])
        self.assertIn(
            "ACTIVE_PLANNING_IMPLEMENTED_CASE_REQUIRES_VERIFICATION_HANDOFF",
            result["reasons"],
        )

    def test_registered_guide_requires_the_existing_guide_disposition(self) -> None:
        request = self.request()
        row = next(
            item
            for item in request["rows"]
            if item["case_id"] == self.case_ids["existing"]
        )
        row["disposition"] = "new_local_guide"
        row["receipt"] = {"guide_subject": "duplicate an already planned guide"}

        result = project_active_planning_set(self.h.root, request)

        self.assertEqual("invalid", result["status"])
        self.assertIn(
            "ACTIVE_PLANNING_REGISTERED_GUIDE_REQUIRES_EXISTING_GUIDE_DISPOSITION",
            result["reasons"],
        )

    def test_stale_local_target_routes_to_a_scoped_review_instead_of_a_fake_repair(
        self,
    ) -> None:
        request = self.request()
        row = next(
            item for item in request["rows"] if item["case_id"] == self.case_ids["new"]
        )
        row["target"]["measurement"] = "stale"
        row["target"]["measurement_ref_set"] = ref_set(
            self.h.primary_repo_id, self.h.primary_component, "stale-local-target"
        )
        row["disposition"] = "scoped_target_review"
        row["receipt"] = {
            "review_scope": "re-measure the local source tree",
            "prerequisite": "fresh local checkout measurement",
        }

        result = project_active_planning_set(self.h.root, request)

        self.assertEqual("complete", result["status"], result)
        routed = next(
            item for item in result["rows"] if item["case_id"] == self.case_ids["new"]
        )
        self.assertEqual("scoped_target_review", routed["disposition"])
        self.assertEqual("stale", routed["target"]["measurement"])

    def test_unavailable_local_target_routes_without_an_invented_measurement(
        self,
    ) -> None:
        request = self.request()
        row = next(
            item for item in request["rows"] if item["case_id"] == self.case_ids["new"]
        )
        row["target"] = {
            "kind": "local",
            "repo_id": self.h.primary_repo_id,
            "component": self.h.primary_component,
            "measurement": "unavailable",
        }
        row["disposition"] = "scoped_target_review"
        row["receipt"] = {
            "review_scope": "measure the unavailable local target",
            "prerequisite": "restore a measurable checkout",
        }
        before_events = event_bytes(self.h)

        result = project_active_planning_set(self.h.root, request)

        self.assertEqual("complete", result["status"], result)
        routed = next(
            item for item in result["rows"] if item["case_id"] == self.case_ids["new"]
        )
        self.assertEqual("scoped_target_review", routed["disposition"])
        self.assertEqual("unavailable", routed["target"]["measurement"])
        self.assertNotIn("measurement_ref_set", routed["target"])
        self.assertEqual(before_events, event_bytes(self.h))

    def test_invalid_producer_and_missing_local_measurement_are_refused_without_writes(
        self,
    ) -> None:
        invalid_producer = self.request()
        invalid_producer["producer"] = "product-review"
        before_events = len(self.h.graph.events)

        producer_result = project_active_planning_set(self.h.root, invalid_producer)

        self.assertEqual("invalid", producer_result["status"])
        self.assertIn("INVALID_ACTIVE_PLANNING_PRODUCER", producer_result["reasons"])
        self.assertEqual(before_events, len(self.h.graph.events))

        missing_measurement = self.request()
        row = next(
            item
            for item in missing_measurement["rows"]
            if item["case_id"] == self.case_ids["new"]
        )
        del row["target"]["measurement_ref_set"]

        measurement_result = project_active_planning_set(
            self.h.root, missing_measurement
        )

        self.assertNotEqual("complete", measurement_result["status"])
        self.assertEqual(before_events, len(self.h.graph.events))

    def test_foreign_current_target_is_refused_until_a_target_review_can_measure_it(
        self,
    ) -> None:
        request = self.request()
        row = next(
            item
            for item in request["rows"]
            if item["case_id"] == self.case_ids["foreign"]
        )
        row["target"]["measurement"] = "current"
        row["target"]["measurement_ref_set"] = current_ref_set(self.h)

        result = project_active_planning_set(self.h.root, request)

        self.assertEqual("invalid", result["status"])
        self.assertIn(
            "ACTIVE_PLANNING_FOREIGN_TARGET_REQUIRES_UNAVAILABLE_MEASUREMENT",
            result["reasons"],
        )

    def test_redo_producer_has_the_same_complete_projection_contract(self) -> None:
        extended = project_active_planning_set(self.h.root, self.request())
        redo_request = self.request()
        redo_request["producer"] = "redo-code-review"

        redo = project_active_planning_set(self.h.root, redo_request)

        self.assertEqual("complete", redo["status"], redo)
        self.assertEqual(extended["rows"], redo["rows"])

    def test_delta_receipt_can_use_findings_observed_when_it_binds_the_same_review(
        self,
    ) -> None:
        delta_receipt = self.h.append(
            "evt-active-companion-delta-findings",
            "findings_observed",
            {
                "artifact_id": self.review_artifact,
                "run_id": self.review_run,
                "artifact_digest": self.h.graph.artifacts[self.review_artifact][
                    "content_digest"
                ],
                "ref_set": self.refs,
                "case_operations": [],
            },
            scope=self.h.scope(self.refs),
        )
        request = self.request()
        request["producer"] = "redo-code-review"
        request["review"]["ingress_event_id"] = delta_receipt["event_id"]
        request["review"]["ingress_event_digest"] = delta_receipt["event_digest"]

        result = project_active_planning_set(self.h.root, request)

        self.assertEqual("complete", result["status"], result)
        self.assertEqual(
            delta_receipt["event_id"], result["review"]["ingress_event_id"]
        )

    def test_parallel_frontier_is_ambiguous_without_a_projection(self) -> None:
        current_head = self.h.heads[0]
        parent = self.h.graph.events[current_head]["parents"][0]
        self.h.unchecked(
            "evt-active-planning-parallel",
            "run_recorded",
            {
                "run_id": "run-active-planning-parallel",
                "run_type": "implementation",
                "ref_set": self.refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            parents=[parent],
            scope=self.h.scope(self.refs),
        )

        result = project_active_planning_set(self.h.root, self.request())

        self.assertEqual("ambiguous", result["status"])
        self.assertIn("PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION", result["reasons"])

    def test_cli_emits_the_same_read_only_complete_projection(self) -> None:
        request_path = self.h.root / "active-planning-request.json"
        request_path.write_text(json.dumps(self.request()), encoding="utf-8")
        before_events = len(self.h.graph.events)

        exit_code, result = run_cli(
            [
                "active-planning-set",
                "--root",
                str(self.h.root),
                "--request",
                str(request_path),
            ]
        )

        self.assertEqual(0, exit_code)
        self.assertEqual("complete", result["status"], result)
        self.assertEqual(before_events, len(self.h.graph.events))

    def test_cli_maps_a_moved_frontier_to_the_stale_exit(self) -> None:
        sidecar = project_active_planning_set(self.h.root, self.request())
        self.h.append(
            "evt-active-planning-cli-movement",
            "run_recorded",
            {
                "run_id": "run-active-planning-cli-movement",
                "run_type": "implementation",
                "ref_set": self.refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            scope=self.h.scope(self.refs),
        )
        request_path = self.h.root / "active-planning-stale.json"
        request_path.write_text(json.dumps(sidecar), encoding="utf-8")

        exit_code, result = run_cli(
            [
                "active-planning-set",
                "--root",
                str(self.h.root),
                "--request",
                str(request_path),
            ]
        )

        self.assertEqual(11, exit_code)
        self.assertEqual("stale", result["status"])


class ActivePlanningCoverageRegressionTests(unittest.TestCase):
    """The 6-new / 16-historical census cannot hide a mixed-source guide."""

    def setUp(self) -> None:
        self.h = LedgerHarness()
        self.addCleanup(self.h.close)
        self.old_refs = self.h.base_refs
        self.new_from_old = [
            f"case-active-old-new-{index:02d}" for index in range(1, 4)
        ]
        self.existing_cases = [
            f"case-active-existing-{index:02d}" for index in range(1, 9)
        ]
        for case_id in [*self.new_from_old, *self.existing_cases]:
            self.h.open_case(case_id)
        self.old_source, self.old_observations = self._observe_source(
            "active-coverage-old-source",
            [*self.new_from_old, *self.existing_cases],
            self.old_refs,
        )
        self.existing_guide = self.h.guide(
            "active-coverage-existing-guide",
            self.old_refs,
            inputs=[self.old_source],
            case_ids=self.existing_cases,
        )

        self.current_refs = ref_set(
            self.h.primary_repo_id,
            self.h.primary_component,
            "active-coverage-current",
        )
        self.h.integrate(
            "active-coverage-carry-forward",
            operation="manual_hotfix",
            expected_refs=self.old_refs,
            result_refs=self.current_refs,
            reason="carry the prior review source to the current local target",
        )

        self.new_from_current = [
            f"case-active-current-new-{index:02d}" for index in range(1, 4)
        ]
        self.verify_cases = [f"case-active-verify-{index:02d}" for index in range(1, 9)]
        for case_id in [*self.new_from_current, *self.verify_cases]:
            self.h.open_case(case_id)
        self.current_source, self.current_observations = self._observe_source(
            "active-coverage-current-source",
            [*self.new_from_current, *self.verify_cases],
            self.current_refs,
        )
        self.verify_guide = self.h.guide(
            "active-coverage-verify-guide",
            self.current_refs,
            inputs=[self.current_source],
            case_ids=self.verify_cases,
        )
        self.verify_attempt = "attempt-active-coverage-verify"
        self.h.start_attempt(
            self.verify_attempt,
            self.verify_guide,
            self.verify_cases,
            self.current_refs,
        )
        self.h.progress_attempt(self.verify_attempt, self.current_refs)

        self.review_run = "run-active-coverage-companion"
        self.review_artifact = "artifact-active-coverage-companion"
        self.review_event = self.h.append(
            "evt-active-coverage-companion-ingested",
            "review_ingested",
            {
                "run": {
                    "run_id": self.review_run,
                    "run_type": "review",
                    "ref_set": self.current_refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
                "artifact": {
                    "artifact_id": self.review_artifact,
                    "artifact_type": "review",
                    "document_ref": (
                        f"repo:github.com/acme/web@{self.current_refs[0]['head']}:"
                        "docs/active-coverage-companion.md"
                    ),
                    "content_digest": digest("artifact:active-coverage-companion"),
                    "ref_set": self.current_refs,
                    "run_id": self.review_run,
                    "based_on": [],
                },
                "case_operations": [],
            },
            scope=self.h.scope(self.current_refs),
        )

    def _observe_source(
        self,
        prefix: str,
        case_ids: list[str],
        refs: list[dict[str, str]],
    ) -> tuple[str, dict[str, str]]:
        run_id, artifact_id = self.h.run_and_artifact(
            prefix,
            run_type="review",
            artifact_type="review",
            refs=refs,
        )
        observations: dict[str, str] = {}
        for index, case_id in enumerate(case_ids, start=1):
            observation_id = f"observation-{prefix}-{index}"
            self.h.append(
                f"evt-{prefix}-observation-{index}",
                "observation_recorded",
                {
                    "observation_id": observation_id,
                    "artifact_id": artifact_id,
                    "run_id": run_id,
                    "case_id": case_id,
                    "status": "open",
                    "ref_set": refs,
                },
                scope=self.h.scope(refs),
            )
            observations[case_id] = observation_id
        return artifact_id, observations

    def request(self, producer: str) -> dict:
        local_target = {
            "kind": "local",
            "repo_id": self.h.primary_repo_id,
            "component": self.h.primary_component,
            "measurement": "current",
            "measurement_ref_set": current_ref_set(self.h),
        }
        rows = (
            [
                {
                    "case_id": case_id,
                    "source_observation_id": self.old_observations[case_id],
                    "target": dict(local_target),
                    "disposition": "new_local_guide",
                    "receipt": {"guide_subject": "old-source local repair"},
                }
                for case_id in self.new_from_old
            ]
            + [
                {
                    "case_id": case_id,
                    "source_observation_id": self.current_observations[case_id],
                    "target": dict(local_target),
                    "disposition": "new_local_guide",
                    "receipt": {"guide_subject": "current-source local repair"},
                }
                for case_id in self.new_from_current
            ]
            + [
                {
                    "case_id": case_id,
                    "source_observation_id": self.old_observations[case_id],
                    "target": dict(local_target),
                    "disposition": "existing_guide",
                    "receipt": {"guide_artifact_id": self.existing_guide},
                }
                for case_id in self.existing_cases
            ]
            + [
                {
                    "case_id": case_id,
                    "source_observation_id": self.current_observations[case_id],
                    "target": dict(local_target),
                    "disposition": "verification_handoff",
                    "receipt": {
                        "attempt_id": self.verify_attempt,
                        "missing_evidence": "independent capability verification",
                    },
                }
                for case_id in self.verify_cases
            ]
        )
        artifact = self.h.graph.artifacts[self.review_artifact]
        return {
            "schema": ACTIVE_PLANNING_SCHEMA,
            "producer": producer,
            "review": {
                "artifact_id": self.review_artifact,
                "content_digest": artifact["content_digest"],
                "run_id": self.review_run,
                "artifact_type": "review",
                "document_ref": artifact["document_ref"],
                "ref_set": self.current_refs,
                "ingress_event_id": self.review_event["event_id"],
                "ingress_event_digest": self.review_event["event_digest"],
            },
            "graph_heads": list(self.h.heads),
            "current_ref_set": current_ref_set(self.h),
            "rows": rows,
        }

    def test_total_two_producer_census_partitions_sources_without_writing(self) -> None:
        before_events = event_bytes(self.h)
        before_cases_exit, before_cases = run_cli_bytes(
            ["project-cases", "--root", str(self.h.root)]
        )
        self.assertEqual(0, before_cases_exit)
        projections: dict[str, dict] = {}
        for producer in ("extended-code-review", "redo-code-review"):
            with self.subTest(producer=producer):
                result = project_active_planning_set(
                    self.h.root, self.request(producer)
                )
                self.assertEqual("complete", result["status"], result)
                self.assertEqual(22, len(result["rows"]))
                self.assertEqual(
                    sorted(row["case_id"] for row in result["rows"]),
                    [row["case_id"] for row in result["rows"]],
                )
                self.assertEqual(
                    6,
                    sum(
                        row["disposition"] == "new_local_guide"
                        for row in result["rows"]
                    ),
                )
                self.assertEqual(
                    8,
                    sum(
                        row["disposition"] == "existing_guide" for row in result["rows"]
                    ),
                )
                self.assertEqual(
                    8,
                    sum(
                        row["disposition"] == "verification_handoff"
                        for row in result["rows"]
                    ),
                )
                projections[producer] = result

        self.assertEqual(
            projections["extended-code-review"]["rows"],
            projections["redo-code-review"]["rows"],
        )
        extended = projections["extended-code-review"]
        request_path = self.h.root / "active-coverage-sidecar.json"
        request_path.write_text(json.dumps(extended), encoding="utf-8")
        cli_exit, cli_result = run_cli(
            [
                "active-planning-set",
                "--root",
                str(self.h.root),
                "--request",
                str(request_path),
            ]
        )
        self.assertEqual(0, cli_exit)
        self.assertEqual(extended, cli_result)

        partitions: dict[tuple[str, str, str, str], list[dict]] = {}
        for row in extended["rows"]:
            if row["disposition"] != "new_local_guide":
                continue
            source = row["source"]
            key = (
                source["artifact_id"],
                source["content_digest"],
                source["run_id"],
                json.dumps(source["ref_set"], sort_keys=True),
            )
            partitions.setdefault(key, []).append(row)
        self.assertEqual(2, len(partitions))
        self.assertEqual([3, 3], sorted(len(rows) for rows in partitions.values()))
        for rows in partitions.values():
            source = rows[0]["source"]
            response = resolve(
                self.h.root,
                self.h.request(
                    "impl-guide",
                    sorted(row["case_id"] for row in rows),
                    source_artifact_id=source["artifact_id"],
                    source_ref_set=source["ref_set"],
                ),
            )
            self.assertEqual("complete", response["status"], response)

        old_rows = [
            row
            for rows in partitions.values()
            for row in rows
            if row["source"]["artifact_id"] == self.old_source
        ]
        mixed = resolve(
            self.h.root,
            self.h.request(
                "impl-guide",
                sorted([*self.new_from_old, *self.new_from_current]),
                source_artifact_id=old_rows[0]["source"]["artifact_id"],
                source_ref_set=old_rows[0]["source"]["ref_set"],
            ),
        )
        self.assertEqual("unavailable", mixed["status"])
        self.assertIn(
            f"MISSING_REF:source_observation:{self.new_from_current[0]}",
            mixed["reasons"],
        )

        after_cases_exit, after_cases = run_cli_bytes(
            ["project-cases", "--root", str(self.h.root)]
        )
        self.assertEqual(0, after_cases_exit)
        self.assertEqual(before_events, event_bytes(self.h))
        self.assertEqual(before_cases, after_cases)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
