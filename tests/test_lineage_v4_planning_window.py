"""The window in which an admitted finding can still be planned.

Admission and planning are two gates over the same question — *does the code
this document observed still exist* — and they disagreed.  `ingest_findings`
and `Graph._apply_observation` were widened to accept a ref the recorded head
chain carries forward; `_resolve_guide` kept asking for strict equality on
`source_ref_set` and kept `implementation_report` out of its accepted source
types.  Between them those two gaps produced a graph that would open a case
from a report and then refuse every guide that named that report as its source.

Both halves were demonstrated against this repository's own ledger before they
were changed, so these tests are written as the behaviour rather than as the
diff:

- a source ref the head chain carries forward is plannable, and one reachable
  only through a `revert` is not;
- every artifact type that may open a case may also be planned from;
- and the three ref sets that assert something about the head a caller is
  *acting on now* stay strict, which is the regression this widening could
  most easily have caused.
"""

from __future__ import annotations

import unittest

from lineage import resolve
from lineage.linter import lint
from lineage.model import CASE_OPENING_ARTIFACT_TYPES
from lineage.resolver import GUIDE_SOURCE_ARTIFACT_TYPES

from tests.lineage_test_support import LedgerHarness, ref_set


class PlanningWindowTests(unittest.TestCase):
    """`_resolve_guide`'s currency gate, and what it must not take with it."""

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def move_head(
        self,
        h: LedgerHarness,
        prefix: str,
        expected,
        result,
        *,
        operation: str = "manual_hotfix",
    ) -> None:
        h.integrate(
            prefix,
            operation=operation,
            expected_refs=expected,
            result_refs=result,
            reason=f"{operation} for {prefix}",
        )

    def source_with_one_case(
        self, h: LedgerHarness, prefix: str, *, artifact_type: str = "review"
    ) -> tuple[str, str]:
        """A registered source artifact at `h.base_refs` with one open case."""

        case_id = f"case-{prefix}"
        h.open_case(case_id)
        run_type = {
            "review": "review",
            "verification_report": "verification",
            "implementation_report": "implementation",
            "proposal": "proposal",
        }[artifact_type]
        run_id, artifact_id = h.run_and_artifact(
            prefix, run_type=run_type, artifact_type=artifact_type, refs=h.base_refs
        )
        h.append(
            f"evt-observation-{prefix}",
            "observation_recorded",
            {
                "observation_id": f"observation-{prefix}",
                "artifact_id": artifact_id,
                "run_id": run_id,
                "case_id": case_id,
                "status": "open",
                "ref_set": h.base_refs,
            },
            scope=h.scope(h.base_refs),
        )
        return case_id, artifact_id

    def plan(self, h: LedgerHarness, case_id: str, artifact_id: str) -> dict:
        return resolve(
            h.root,
            h.request(
                "impl-guide",
                [case_id],
                source_artifact_id=artifact_id,
                source_ref_set=h.base_refs,
            ),
        )

    def test_a_source_the_head_chain_carries_forward_can_still_be_planned_from(
        self,
    ) -> None:
        # The defect in one test. The report is registered, the head then moves
        # for reasons that have nothing to do with it, and planning used to
        # become permanently impossible while admission had already succeeded.
        h = self.harness()
        case_id, artifact_id = self.source_with_one_case(h, "carried-source")
        moved = ref_set(
            h.primary_repo_id, h.primary_component, "planning-carried-forward"
        )
        self.move_head(h, "plan-carry-1", h.base_refs, moved)

        result = self.plan(h, case_id, artifact_id)

        self.assertEqual("complete", result["status"], result)
        self.assertEqual(h.base_refs, result["source_ref_set"])
        self.assertEqual("complete", lint(h.root)["status"])

    def test_two_moves_later_it_is_still_plannable(self) -> None:
        # One hop could be satisfied by a special case for "the previous head".
        # The chain is a walk, so more than one hop is the honest check.
        h = self.harness()
        case_id, artifact_id = self.source_with_one_case(h, "twice-moved-source")
        first = ref_set(h.primary_repo_id, h.primary_component, "planning-first")
        second = ref_set(h.primary_repo_id, h.primary_component, "planning-second")
        self.move_head(h, "plan-chain-1", h.base_refs, first, operation="cherry_pick")
        self.move_head(h, "plan-chain-2", first, second, operation="merge")

        self.assertEqual("complete", self.plan(h, case_id, artifact_id)["status"])

    def test_a_source_reachable_only_through_a_revert_is_refused(self) -> None:
        # `revert` removes work rather than carrying it, so the observation no
        # longer describes the tree and planning from it would plan against
        # code that is gone. The refusal must survive the widening, and it must
        # keep the error string every skill's movement carve-out matches on.
        h = self.harness()
        case_id, artifact_id = self.source_with_one_case(h, "reverted-source")
        undone = ref_set(h.primary_repo_id, h.primary_component, "planning-undone")
        after_revert = ref_set(
            h.primary_repo_id, h.primary_component, "planning-after-revert"
        )
        self.move_head(h, "plan-revert-forward", h.base_refs, undone)
        self.move_head(h, "plan-revert-back", undone, after_revert, operation="revert")

        result = self.plan(h, case_id, artifact_id)

        self.assertEqual("stale", result["status"], result)
        self.assertEqual(["STALE_CODE_HEAD:source_ref_set"], result["reasons"])

    def test_the_refusal_still_returns_both_ref_sets(self) -> None:
        # A caller distinguishes "the head moved" from "my request is old" by
        # comparing a fresh snapshot against `actual_ref_set`. Dropping either
        # field turns the movement carve-out into a guess that appends an
        # identity movement to an append-only ledger.
        h = self.harness()
        case_id, artifact_id = self.source_with_one_case(h, "refusal-fields")
        undone = ref_set(h.primary_repo_id, h.primary_component, "fields-undone")
        after_revert = ref_set(
            h.primary_repo_id, h.primary_component, "fields-after-revert"
        )
        self.move_head(h, "plan-fields-forward", h.base_refs, undone)
        self.move_head(h, "plan-fields-back", undone, after_revert, operation="revert")

        result = self.plan(h, case_id, artifact_id)

        self.assertEqual(h.base_refs, result["expected_ref_set"])
        self.assertEqual(after_revert, result["actual_ref_set"])

    def test_an_implementation_report_can_be_named_as_a_planning_source(self) -> None:
        # `CASE_OPENING_ARTIFACT_TYPES` has held `implementation_report` since
        # findings ingress existed, so such a report could open cases that no
        # guide was allowed to name a source for. Ten real findings sat in that
        # state on this repository's own graph.
        h = self.harness()
        case_id, artifact_id = self.source_with_one_case(
            h, "impl-report-source", artifact_type="implementation_report"
        )

        result = self.plan(h, case_id, artifact_id)

        self.assertEqual("complete", result["status"], result)
        self.assertEqual(artifact_id, result["source_artifact_id"])

    def test_a_guide_is_still_not_a_planning_source(self) -> None:
        # The widening is one type wide. A plan states intent nobody observed
        # against code, so planning from a guide would reconstruct lineage from
        # an artifact that never looked at the tree.
        h = self.harness()
        case_id, _ = self.source_with_one_case(h, "guide-source-check")
        guide = h.guide("not-a-source", h.base_refs, case_ids=[case_id])

        result = self.plan(h, case_id, guide)

        self.assertEqual("invalid", result["status"], result)
        self.assertEqual(["GUIDE_SOURCE_ARTIFACT_TYPE_MISMATCH"], result["reasons"])

    def test_every_case_opening_type_is_a_planning_source(self) -> None:
        # The containment that caused the defect, asserted as containment rather
        # than as a list. Adding a type to one set and forgetting the other is
        # exactly how a case became unplannable, and equality would be the wrong
        # assertion: `merged_review` and `legacy` are plannable without opening
        # cases.
        self.assertLessEqual(
            set(CASE_OPENING_ARTIFACT_TYPES),
            set(GUIDE_SOURCE_ARTIFACT_TYPES),
            "an artifact type can open a case that no guide may be planned from",
        )

    def test_the_write_path_admits_every_type_the_preflight_admits(self) -> None:
        # The containment above was true and the route was still dead, because
        # the decision lived in a *third* place: `_apply_artifact` gated it on
        # its own inline set that knew neither `proposal` nor
        # `implementation_report`. The preflight returned `complete` and the
        # write that followed returned `GUIDE_SOURCE_ARTIFACT_TYPE_MISMATCH`, so
        # the operator-proposal route could open capability cases and never
        # register the plan that delivered them.
        #
        # Asserting that the constant is imported where it is used today would
        # pass against a fourth site added tomorrow, and a textual search for
        # the type names cannot tell a rival *set* from a legitimate comparison
        # against one type. So this drives the write path itself, once per type
        # the resolver admits: whatever a preflight accepts, a registration
        # accepts. `merged_review` is excluded because its own ingress owns it
        # (`MERGED_REVIEW_REQUIRES_INGRESS`) and `legacy` because it registers
        # with no run.
        for artifact_type in sorted(
            GUIDE_SOURCE_ARTIFACT_TYPES - {"merged_review", "legacy"}
        ):
            with self.subTest(artifact_type=artifact_type):
                h = self.harness()
                case_id, artifact_id = self.source_with_one_case(
                    h, f"write-path-{artifact_type}", artifact_type=artifact_type
                )

                self.assertEqual(
                    "complete", self.plan(h, case_id, artifact_id)["status"]
                )
                # The assertion: this is the call that used to raise.
                h.guide(
                    f"plan-{artifact_type}",
                    h.base_refs,
                    inputs=[artifact_id],
                    case_ids=[case_id],
                )
                self.assertEqual("complete", lint(h.root)["status"])


class ActingRefSetsStayStrictTests(unittest.TestCase):
    """The three gates the widening must not have touched.

    `source_ref_set` says where an immutable artifact was written, which never
    stops being true.  `expected_head_set`, `verified_ref_set` and
    `audited_ref_set` each assert something about the head the caller is acting
    on *now* — where an attempt opens, what a verification observed, what a
    re-review audited — and a carried-forward answer there is a wrong answer,
    not an old document.  A blanket relaxation would have been the easy version
    of this change and the wrong one.
    """

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def moved_graph(self, h: LedgerHarness, prefix: str):
        """Advance the head so `h.base_refs` is carried-forward but not current."""

        moved = ref_set(h.primary_repo_id, h.primary_component, f"strict-{prefix}")
        h.integrate(
            f"strict-{prefix}",
            operation="cherry_pick",
            expected_refs=h.base_refs,
            result_refs=moved,
            reason=f"advance the head for {prefix}",
        )
        return moved

    def test_start_impl_expected_head_set_stays_strict(self) -> None:
        h = self.harness()
        case_id = "case-strict-attempt"
        h.open_case(case_id)
        h.observe("strict-attempt-source", case_id, h.base_refs, "open")
        guide = h.guide("strict-attempt-guide", h.base_refs, case_ids=[case_id])
        self.moved_graph(h, "attempt")

        result = resolve(
            h.root,
            h.request(
                "start-impl",
                [case_id],
                guide_artifact_id=guide,
                mode="create",
                attempt_id="attempt-strict",
                expected_head_set=h.base_refs,
            ),
        )

        self.assertEqual("stale", result["status"], result)
        self.assertEqual(["STALE_CODE_HEAD:expected_head_set"], result["reasons"])

    def test_impl_verify_verified_ref_set_stays_strict(self) -> None:
        h = self.harness()
        case_id = "case-strict-verify"
        h.open_case(case_id)
        h.observe("strict-verify-source", case_id, h.base_refs, "open")
        guide = h.guide("strict-verify-guide", h.base_refs, case_ids=[case_id])
        h.start_attempt("attempt-strict-verify", guide, [case_id], h.base_refs)
        h.progress_attempt("attempt-strict-verify", h.base_refs)
        self.moved_graph(h, "verify")

        result = resolve(
            h.root,
            h.request(
                "impl-verify",
                [case_id],
                guide_artifact_id=guide,
                attempt_ids=["attempt-strict-verify"],
                verified_ref_set=h.base_refs,
                verification_run_id="run-strict-verify",
                verify_artifact_id="artifact-strict-verify",
                verification_phase="prepare",
            ),
        )

        self.assertEqual("stale", result["status"], result)
        self.assertEqual(["STALE_CODE_HEAD:verified_ref_set"], result["reasons"])

    def test_redo_review_audited_ref_set_stays_strict(self) -> None:
        h = self.harness()
        case_id = "case-strict-redo"
        h.open_case(case_id)
        _, previous = h.observe("strict-redo-source", case_id, h.base_refs, "open")
        self.moved_graph(h, "redo")

        result = resolve(
            h.root,
            h.request(
                "redo-code-review",
                [case_id],
                previous_review_artifact_id=previous,
                audited_ref_set=h.base_refs,
            ),
        )

        self.assertEqual("stale", result["status"], result)
        self.assertEqual(["STALE_CODE_HEAD:audited_ref_set"], result["reasons"])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
