"""Opening cases from an artifact the graph already holds.

The authority to open a case belongs to the document that observed the code,
never to the skill holding it.  `review_ingested` bundles that authority with
the artifact's own registration because a review creates both at once; a
verification or implementation report is registered first and its findings
admitted afterwards, which is what these tests pin.
"""

from __future__ import annotations

import unittest

from lineage import GraphError, ingest_findings, load_graph, resolve, review_case_fingerprint
from lineage.linter import lint
from lineage.model import CASE_OPENING_ARTIFACT_TYPES, append_lifecycle_event

from tests.lineage_test_support import LedgerHarness


def finding(key: str, seed: dict[str, str], title: str) -> dict[str, str]:
    return {
        "producer_key": key,
        "fingerprint": review_case_fingerprint("impl-verify", seed),
        "title": title,
    }


class FindingsIngressTests(unittest.TestCase):
    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def verify_artifact(self, h: LedgerHarness) -> tuple[str, str, str]:
        run_id, artifact_id = h.run_and_artifact(
            "verify-source",
            run_type="verification",
            artifact_type="verification_report",
            refs=h.base_refs,
        )
        return run_id, artifact_id, h.graph.artifacts[artifact_id]["content_digest"]

    def request(self, h: LedgerHarness, artifact_id: str, digest: str, run_id: str, findings: list) -> dict:
        return ingest_findings(
            h.root,
            project_id=h.project["project_id"],
            project_key=h.project["project_key"],
            artifact_id=artifact_id,
            artifact_digest=digest,
            run_id=run_id,
            findings=findings,
            expected_graph_heads=list(h.heads),
        )

    def test_a_verification_report_opens_cases_and_impl_guide_can_plan_them(self) -> None:
        h = self.harness()
        run_id, artifact_id, digest = self.verify_artifact(h)
        result = self.request(
            h,
            artifact_id,
            digest,
            run_id,
            [
                finding(f"{artifact_id}:finding-1", {"n": 1}, "register-artifact does not bind its locator"),
                finding(f"{artifact_id}:finding-2", {"n": 2}, "bootstrap is still two transactions"),
            ],
        )
        self.assertEqual("complete", result["status"], result)
        self.assertTrue(result["appended"])
        self.assertEqual({"new"}, {row["match"] for row in result["case_mapping"]})

        graph = load_graph(h.root)
        opened = sorted(graph.cases)
        self.assertEqual(2, len(opened))
        # The whole point: the cases exist, so planning is a normal continuation
        # rather than a refusal the caller cannot act on.
        planning = resolve(
            h.root,
            h.request(
                "impl-guide",
                opened,
                source_artifact_id=artifact_id,
                source_ref_set=h.base_refs,
            ),
        )
        self.assertEqual("complete", planning["status"], planning)
        self.assertEqual("complete", lint(h.root)["status"])

    def test_the_same_report_admitted_twice_opens_one_case(self) -> None:
        # The producer key and fingerprint are fixed by the contract precisely
        # so a second admission matches instead of forking the case.
        h = self.harness()
        run_id, artifact_id, digest = self.verify_artifact(h)
        rows = [finding(f"{artifact_id}:finding-1", {"n": 7}, "same defect")]
        first = self.request(h, artifact_id, digest, run_id, rows)
        self.assertEqual("complete", first["status"], first)
        second = self.request(h, artifact_id, digest, run_id, rows)
        self.assertEqual("complete", second["status"], second)
        self.assertEqual({"exact"}, {row["match"] for row in second["case_mapping"]})
        # Idempotent, not duplicated: the observation is identified by
        # (artifact, producer_key), so there is nothing left to record.
        self.assertFalse(second["appended"])
        self.assertIn("FINDINGS_ALREADY_ADMITTED", second["warnings"])
        self.assertEqual(1, len(load_graph(h.root).cases))

    def test_a_report_that_gained_rows_admits_only_the_new_ones(self) -> None:
        h = self.harness()
        run_id, artifact_id, digest = self.verify_artifact(h)
        first_rows = [finding(f"{artifact_id}:finding-1", {"n": 1}, "known")]
        self.assertEqual("complete", self.request(h, artifact_id, digest, run_id, first_rows)["status"])
        grown = first_rows + [finding(f"{artifact_id}:finding-2", {"n": 2}, "newly measured")]
        second = self.request(h, artifact_id, digest, run_id, grown)
        self.assertEqual("complete", second["status"], second)
        self.assertTrue(second["appended"])
        self.assertEqual(2, len(load_graph(h.root).cases))
        self.assertEqual("complete", lint(h.root)["status"])

    def test_a_guide_may_not_open_cases(self) -> None:
        # The boundary this feature must not erase: a plan states intent nobody
        # observed against code.
        self.assertNotIn("guide", CASE_OPENING_ARTIFACT_TYPES)
        self.assertNotIn("merged_review", CASE_OPENING_ARTIFACT_TYPES)
        h = self.harness()
        case_id = "case-guide-cannot-open"
        h.open_case(case_id)
        guide = h.guide("guide-no-cases", h.base_refs, case_ids=[case_id])
        artifact = h.graph.artifacts[guide]
        result = ingest_findings(
            h.root,
            project_id=h.project["project_id"],
            project_key=h.project["project_key"],
            artifact_id=guide,
            artifact_digest=artifact["content_digest"],
            run_id=artifact["run_id"],
            findings=[finding("guide:finding-1", {"n": 3}, "a card is not an observation")],
            expected_graph_heads=list(h.heads),
        )
        self.assertEqual("invalid", result["status"], result)
        self.assertIn("ARTIFACT_TYPE_CANNOT_OPEN_CASES:guide", result["reasons"])
        self.assertEqual(1, len(load_graph(h.root).cases))

    def test_a_superseded_digest_opens_nothing(self) -> None:
        h = self.harness()
        run_id, artifact_id, _digest = self.verify_artifact(h)
        before = len(load_graph(h.root).cases)
        result = self.request(
            h, artifact_id, "sha256:" + "ab" * 32, run_id,
            [finding(f"{artifact_id}:finding-1", {"n": 9}, "wrong revision")],
        )
        self.assertEqual("stale", result["status"], result)
        self.assertIn("FINDINGS_OBSERVED_ARTIFACT_DIGEST_MISMATCH", result["reasons"])
        self.assertEqual(before, len(load_graph(h.root).cases))

    def test_a_malformed_finding_list_opens_no_case(self) -> None:
        # Atomicity is the reason this is one event: half a findings table
        # admitted is indistinguishable afterwards from a shorter table.
        h = self.harness()
        run_id, artifact_id, digest = self.verify_artifact(h)
        before = len(load_graph(h.root).cases)
        result = self.request(
            h, artifact_id, digest, run_id,
            [finding(f"{artifact_id}:finding-1", {"n": 4}, "fine"), {"producer_key": "no-fingerprint"}],
        )
        self.assertNotEqual("complete", result["status"])
        self.assertFalse(result["appended"])
        self.assertEqual(before, len(load_graph(h.root).cases))

    def test_the_generic_writer_refuses_the_findings_event(self) -> None:
        h = self.harness()
        with self.assertRaises(GraphError) as raised:
            append_lifecycle_event(
                h.root,
                h.raw_event("evt-findings-refused", "findings_observed", {}),
                h.heads,
            )
        self.assertIn(
            "PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:findings_observed:ingest-findings",
            str(raised.exception),
        )


if __name__ == "__main__":
    unittest.main()
