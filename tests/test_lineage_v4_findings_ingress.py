"""Opening cases from an artifact the graph already holds.

The authority to open a case belongs to the document that observed the code,
never to the skill holding it.  `review_ingested` bundles that authority with
the artifact's own registration because a review creates both at once; a
verification or implementation report is registered first and its findings
admitted afterwards, which is what these tests pin.

The window in which that is possible is the second subject here.  A report is
registered at the ref it observed and every pipeline step moves the head, so a
strict-currency gate left `ingest-findings` working at exactly one frontier.
Both gates it must pass — the ingress precheck and `_apply_observation`, which
also decides a standalone `observation_recorded` — now admit a ref the head
chain carries forward, and both still refuse one reachable only through a
`revert`.
"""

from __future__ import annotations

import ast
import inspect
import unittest
from unittest.mock import patch

from lineage import (
    GraphError,
    ingest_findings,
    load_graph,
    register_finalized_artifact,
    resolve,
    review_case_fingerprint,
)
from lineage import ingress as ingress_module
from lineage.linter import lint
from lineage.model import (
    CASE_OPENING_ARTIFACT_TYPES,
    StaleGraphHead,
    append_lifecycle_event,
)
from lineage.snapshot import file_digest

from tests.lineage_test_support import LedgerHarness, ref_set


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

    def request(
        self,
        h: LedgerHarness,
        artifact_id: str,
        digest: str,
        run_id: str,
        findings: list,
    ) -> dict:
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

    def register_unreadable_findings_document(self, h: LedgerHarness) -> str:
        """Register a review whose ``Area`` header cannot open cases.

        This deliberately uses the ordinary finalized-artifact writer instead
        of a synthetic graph projection: the linter can only report an artifact
        after its locator and digest both bind to a real document.
        """

        relative_path = "docs/audits/area-headed-findings.md"
        document = h.root.joinpath(*relative_path.split("/"))
        document.parent.mkdir(parents=True, exist_ok=True)
        document.write_text(
            "# Review\n\n## Findings\n\n"
            "| # | Area | Severity | Location | Problem |\n"
            "|---|------|----------|----------|---------|\n"
            "| 1 | lineage | medium | `lineage/linter.py` | header cannot open a case |\n",
            encoding="utf-8",
        )
        refs = h.base_refs
        run_id = "run-area-headed-findings"
        artifact_id = "artifact-area-headed-findings"
        h.append(
            "evt-run-area-headed-findings",
            "run_recorded",
            {
                "run_id": run_id,
                "run_type": "review",
                "ref_set": refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            scope=h.scope(refs),
        )
        repository = h.graph.repositories[refs[0]["repo_id"]]
        register_finalized_artifact(
            h.root,
            h.raw_event(
                "evt-artifact-area-headed-findings",
                "artifact_registered",
                {
                    "artifact_id": artifact_id,
                    "artifact_type": "review",
                    "document_ref": f"repo:{repository['repo_key']}@{refs[0]['head']}:{relative_path}",
                    "content_digest": file_digest(document),
                    "ref_set": refs,
                    "run_id": run_id,
                    "based_on": [],
                },
                scope=h.scope(refs),
            ),
            h.heads,
            document,
        )
        return artifact_id

    def test_lint_names_the_area_headed_findings_artifact(self) -> None:
        h = self.harness()
        artifact_id = self.register_unreadable_findings_document(h)

        result = lint(h.root)

        self.assertEqual("complete", result["status"], result)
        self.assertEqual(1, result["unadmitted_findings"]["columns_unreadable"])
        self.assertEqual([artifact_id], result["unreadable_findings_artifacts"])
        self.assertEqual([], result["unadmitted_findings_rows"])

    def test_every_lint_return_with_the_findings_census_names_unreadable_artifacts(
        self,
    ) -> None:
        # This guard discovers the return sites from the implementation source.
        # A future ambiguous branch that exposes the census cannot silently omit
        # the parallel artifact locator field.
        source = ast.parse(inspect.getsource(lint))
        census_returns = []
        for node in ast.walk(source):
            if not isinstance(node, ast.Return) or not isinstance(node.value, ast.Dict):
                continue
            keys = {
                key.value
                for key in node.value.keys
                if isinstance(key, ast.Constant) and isinstance(key.value, str)
            }
            if "unadmitted_findings" in keys:
                census_returns.append(keys)

        self.assertGreater(
            len(census_returns), 0, "return-site matcher must not be vacuous"
        )
        for keys in census_returns:
            self.assertIn("unreadable_findings_artifacts", keys)

    def test_a_verification_report_opens_cases_and_impl_guide_can_plan_them(
        self,
    ) -> None:
        h = self.harness()
        run_id, artifact_id, digest = self.verify_artifact(h)
        result = self.request(
            h,
            artifact_id,
            digest,
            run_id,
            [
                finding(
                    f"{artifact_id}:finding-1",
                    {"n": 1},
                    "register-artifact does not bind its locator",
                ),
                finding(
                    f"{artifact_id}:finding-2",
                    {"n": 2},
                    "bootstrap is still two transactions",
                ),
            ],
        )
        self.assertEqual("complete", result["status"], result)
        self.assertTrue(result["appended"])
        self.assertEqual({"new"}, {row["match"] for row in result["case_mapping"]})

        graph = load_graph(h.root)
        opened = sorted(graph.cases)
        self.assertEqual(2, len(opened))
        self.assertEqual(
            graph.events[result["event_id"]]["event_digest"], result["event_digest"]
        )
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

    def test_postflight_degradation_keeps_findings_append_truthful_and_idempotent(
        self,
    ) -> None:
        h = self.harness()
        run_id, artifact_id, digest = self.verify_artifact(h)
        rows = [finding(f"{artifact_id}:finding-1", {"n": 8}, "postflight fault")]
        events_before = len(load_graph(h.root).events)
        degraded_lint = {
            "status": "ambiguous",
            "errors": [],
            "warnings": ["INJECTED_FINDINGS_POSTFLIGHT_FAILURE"],
        }

        with patch.object(ingress_module, "lint", return_value=degraded_lint):
            result = self.request(h, artifact_id, digest, run_id, rows)

        self.assertEqual("unavailable", result["status"])
        self.assertTrue(result["appended"])
        self.assertEqual(["FINDINGS_INGRESS_POSTFLIGHT_FAILED"], result["reasons"])
        self.assertEqual(
            {
                "status": "degraded",
                "reason": "FINDINGS_INGRESS_POSTFLIGHT_FAILED",
                "lint": degraded_lint,
            },
            result["postflight"],
        )
        graph = load_graph(h.root)
        self.assertEqual(events_before + 1, len(graph.events))
        self.assertEqual(result["event_id"], graph.heads[0])
        self.assertEqual(
            graph.events[result["event_id"]]["event_digest"], result["event_digest"]
        )
        self.assertEqual(1, len(graph.cases))

        events_after = len(graph.events)
        retry = self.request(h, artifact_id, digest, run_id, rows)

        self.assertEqual("complete", retry["status"], retry)
        self.assertFalse(retry["appended"])
        self.assertIn("FINDINGS_ALREADY_ADMITTED", retry["warnings"])
        self.assertEqual(events_after, len(load_graph(h.root).events))
        self.assertEqual(1, len(load_graph(h.root).cases))

    def test_a_report_that_gained_rows_admits_only_the_new_ones(self) -> None:
        h = self.harness()
        run_id, artifact_id, digest = self.verify_artifact(h)
        first_rows = [finding(f"{artifact_id}:finding-1", {"n": 1}, "known")]
        self.assertEqual(
            "complete",
            self.request(h, artifact_id, digest, run_id, first_rows)["status"],
        )
        grown = first_rows + [
            finding(f"{artifact_id}:finding-2", {"n": 2}, "newly measured")
        ]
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
            findings=[
                finding("guide:finding-1", {"n": 3}, "a card is not an observation")
            ],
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
            h,
            artifact_id,
            "sha256:" + "ab" * 32,
            run_id,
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
            h,
            artifact_id,
            digest,
            run_id,
            [
                finding(f"{artifact_id}:finding-1", {"n": 4}, "fine"),
                {"producer_key": "no-fingerprint"},
            ],
        )
        self.assertNotEqual("complete", result["status"])
        self.assertFalse(result["appended"])
        self.assertEqual(before, len(load_graph(h.root).cases))

    def move_head(
        self,
        h: LedgerHarness,
        prefix: str,
        expected,
        result,
        *,
        operation: str = "manual_hotfix",
    ) -> None:
        """Advance the graph head the way an out-of-pipeline movement does.

        Attemptless on purpose: it asserts that code moved and nothing else,
        which is exactly the shape that used to close a report's admission
        window the moment it was recorded.
        """

        h.integrate(
            prefix,
            operation=operation,
            expected_refs=expected,
            result_refs=result,
            reason=f"{operation} for {prefix}",
        )

    def test_a_report_the_head_chain_carries_forward_still_admits_its_findings(
        self,
    ) -> None:
        # The defect in one test: the report is registered, the head then moves
        # for reasons that have nothing to do with it, and its findings used to
        # become permanently inadmissible.
        h = self.harness()
        run_id, artifact_id, digest = self.verify_artifact(h)
        moved = ref_set(h.primary_repo_id, h.primary_component, "carried-forward")
        self.move_head(h, "carry-1", h.base_refs, moved)
        self.assertNotEqual(h.base_refs, list(h.graph.current_refs.values()))

        result = self.request(
            h,
            artifact_id,
            digest,
            run_id,
            [
                finding(
                    f"{artifact_id}:finding-1",
                    {"n": 11},
                    "observed before the head moved",
                )
            ],
        )
        self.assertEqual("complete", result["status"], result)
        self.assertTrue(result["appended"])

        graph = load_graph(h.root)
        self.assertEqual(1, len(graph.cases))
        opened = next(iter(graph.cases.values()))
        self.assertEqual("open", opened["outcome"])
        self.assertEqual("complete", lint(h.root)["status"])

    def test_a_report_reachable_only_through_a_revert_is_refused(self) -> None:
        # `revert` removes work rather than carrying it, so the observation no
        # longer describes the tree and the refusal must survive the widening.
        h = self.harness()
        run_id, artifact_id, digest = self.verify_artifact(h)
        undone = ref_set(h.primary_repo_id, h.primary_component, "work-later-reverted")
        after_revert = ref_set(h.primary_repo_id, h.primary_component, "after-revert")
        self.move_head(h, "revert-forward", h.base_refs, undone)
        self.move_head(h, "revert-back", undone, after_revert, operation="revert")

        before = len(load_graph(h.root).cases)
        result = self.request(
            h,
            artifact_id,
            digest,
            run_id,
            [
                finding(
                    f"{artifact_id}:finding-1",
                    {"n": 12},
                    "measured in code that was removed",
                )
            ],
        )
        self.assertEqual("stale", result["status"], result)
        self.assertEqual(["STALE_CODE_HEAD:artifact.ref_set"], result["reasons"])
        self.assertFalse(result["appended"])
        self.assertEqual(before, len(load_graph(h.root).cases))

    def test_the_model_gate_replays_a_carried_forward_admission(self) -> None:
        # The ingress precheck is only the first of two gates; `_apply_observation`
        # runs on every `load_graph`. A ledger that admitted at a carried-forward
        # ref must keep loading after the head moves again, or the widening only
        # ever held for one call.
        h = self.harness()
        run_id, artifact_id, digest = self.verify_artifact(h)
        first = ref_set(h.primary_repo_id, h.primary_component, "replay-first")
        self.move_head(h, "replay-1", h.base_refs, first)
        admitted = self.request(
            h,
            artifact_id,
            digest,
            run_id,
            [
                finding(
                    f"{artifact_id}:finding-1",
                    {"n": 13},
                    "still present two moves later",
                )
            ],
        )
        self.assertEqual("complete", admitted["status"], admitted)

        second = ref_set(h.primary_repo_id, h.primary_component, "replay-second")
        self.move_head(h, "replay-2", first, second)

        graph = load_graph(h.root)
        self.assertEqual(1, len(graph.observations))
        observation = next(iter(graph.observations.values()))
        self.assertEqual("open", observation["status"])
        self.assertEqual(h.base_refs, observation["ref_set"])
        self.assertEqual("complete", lint(h.root)["status"])

    def test_a_standalone_observation_relaxes_the_same_way(self) -> None:
        # The written decision this card demands: `_apply_observation` is one
        # gate reached by three routes, and the claim it checks — the defect is
        # present in code that still exists — is the same claim in all three, so
        # the relaxation is not threaded per route.
        h = self.harness()
        case_id = "case-standalone-observation"
        h.open_case(case_id)
        moved = ref_set(h.primary_repo_id, h.primary_component, "standalone-carried")
        h.observe("standalone-source", case_id, h.base_refs, "open")
        self.move_head(h, "standalone-1", h.base_refs, moved)

        run_id, artifact_id = h.run_and_artifact(
            "standalone-later",
            run_type="review",
            artifact_type="review",
            refs=h.base_refs,
        )
        h.append(
            "evt-observation-standalone-later",
            "observation_recorded",
            {
                "observation_id": "observation-standalone-later",
                "artifact_id": artifact_id,
                "run_id": run_id,
                "case_id": case_id,
                "status": "persists",
                "ref_set": h.base_refs,
            },
            scope=h.scope(h.base_refs),
        )
        self.assertEqual("open", load_graph(h.root).cases[case_id]["outcome"])
        self.assertEqual("complete", lint(h.root)["status"])

    def test_a_standalone_observation_behind_a_revert_is_still_refused(self) -> None:
        h = self.harness()
        case_id = "case-standalone-reverted"
        h.open_case(case_id)
        undone = ref_set(h.primary_repo_id, h.primary_component, "standalone-undone")
        after_revert = ref_set(
            h.primary_repo_id, h.primary_component, "standalone-after-revert"
        )
        run_id, artifact_id = h.run_and_artifact(
            "standalone-removed",
            run_type="review",
            artifact_type="review",
            refs=h.base_refs,
        )
        self.move_head(h, "standalone-forward", h.base_refs, undone)
        self.move_head(h, "standalone-back", undone, after_revert, operation="revert")

        with self.assertRaises(StaleGraphHead) as raised:
            h.append(
                "evt-observation-standalone-removed",
                "observation_recorded",
                {
                    "observation_id": "observation-standalone-removed",
                    "artifact_id": artifact_id,
                    "run_id": run_id,
                    "case_id": case_id,
                    "status": "open",
                    "ref_set": h.base_refs,
                },
                scope=h.scope(h.base_refs),
            )
        self.assertIn("STALE_CODE_HEAD:observation", str(raised.exception))

    def test_a_carried_forward_observation_cannot_reopen_a_verified_case(self) -> None:
        # The boundary the widening must not cross. A merge carries work forward
        # whether it landed a fix or something unrelated, so carry-forward alone
        # would let a report written before the fix reopen the case the fix
        # closed. `tests/test_lineage_v4_hardening.py` owns the full guide →
        # attempt → verify path; this pins the same refusal as a property of the
        # carry-forward rule, which is where it would silently be lost.
        h = self.harness()
        case_id = "case-verified-then-observed"
        h.open_case(case_id)
        _, source = h.observe("verified-source", case_id, h.base_refs, "open")
        guide = h.guide(
            "verified-guide", h.base_refs, inputs=[source], case_ids=[case_id]
        )
        fixed = ref_set(h.primary_repo_id, h.primary_component, "verified-fixed")
        h.start_attempt("attempt-verified", guide, [case_id], h.base_refs)
        h.progress_attempt("attempt-verified", fixed)
        h.integrate(
            "merge-verified",
            operation="merge",
            expected_refs=h.base_refs,
            result_refs=fixed,
            attempt_ids=["attempt-verified"],
        )
        h.verify(
            "verify-verified",
            guide_artifact_id=guide,
            attempt_ids=["attempt-verified"],
            refs=fixed,
            outcome="passed",
            case_results=[{"case_id": case_id, "result": "resolved"}],
        )
        self.assertEqual("verified_resolved", h.graph.cases[case_id]["outcome"])
        # `merge` is a carry-forward operation, so the chain does reach the old
        # ref — the refusal has to come from the case outcome, not the walk.
        old_run, old_artifact = h.run_and_artifact(
            "written-before-the-fix",
            run_type="review",
            artifact_type="review",
            refs=h.base_refs,
        )
        with self.assertRaises(StaleGraphHead):
            h.append(
                "evt-observation-before-the-fix",
                "observation_recorded",
                {
                    "observation_id": "observation-before-the-fix",
                    "artifact_id": old_artifact,
                    "run_id": old_run,
                    "case_id": case_id,
                    "status": "persists",
                    "ref_set": h.base_refs,
                },
                scope=h.scope(h.base_refs),
            )
        self.assertEqual("verified_resolved", h.graph.cases[case_id]["outcome"])

    def test_the_implementation_report_admits_its_process_findings_mid_chain(
        self,
    ) -> None:
        """The case that motivated this change, in fixture shape.

        Fifteen process findings measured by running the pipeline, recorded in
        an implementation report registered four carry-forward moves back from
        the current head, were refused `STALE_CODE_HEAD:artifact.ref_set` while
        the ledger already recorded the chain that reaches them.
        """

        h = self.harness()
        chain = [h.base_refs] + [
            ref_set(h.primary_repo_id, h.primary_component, f"chain-{index}")
            for index in range(1, 9)
        ]
        report_refs = chain[4]
        for index in range(4):
            self.move_head(h, f"chain-{index}", chain[index], chain[index + 1])

        run_id, artifact_id = h.run_and_artifact(
            "v3-impl-report",
            run_type="implementation",
            artifact_type="implementation_report",
            refs=report_refs,
        )
        digest = h.graph.artifacts[artifact_id]["content_digest"]
        for index in range(4, 8):
            self.move_head(h, f"chain-{index}", chain[index], chain[index + 1])

        rows = [
            finding(f"{artifact_id}:PROC-{number}", {"proc": number}, f"PROC-{number}")
            for number in range(1, 16)
        ]
        result = self.request(h, artifact_id, digest, run_id, rows)
        self.assertEqual("complete", result["status"], result)
        self.assertTrue(result["appended"])
        self.assertEqual(15, len(result["case_mapping"]))
        self.assertEqual({"new"}, {row["match"] for row in result["case_mapping"]})

        graph = load_graph(h.root)
        self.assertEqual(15, len(graph.cases))
        self.assertEqual({"open"}, {case["outcome"] for case in graph.cases.values()})
        self.assertEqual({"implementation"}, {graph.runs[run_id]["run_type"]})
        # Planning these cases is a separate gate in the resolver, and it used
        # to be the half that stayed shut: `_resolve_guide` accepted no
        # `implementation_report` source and checked `source_ref_set` for strict
        # currency, so this admission opened cases no guide could name a source
        # for. Both are fixed and owned by
        # `tests/test_lineage_v4_planning_window.py`; admission is still what
        # *this* card unblocks, which is why the assertion here stays scoped to
        # it.
        self.assertEqual("complete", lint(h.root)["status"])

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
