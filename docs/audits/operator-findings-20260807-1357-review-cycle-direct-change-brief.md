# Operator findings — Review Cycle direct change brief

**Toolkit version:** 7.1.1
**Generated:** 2026-08-07 13:57:45 +0200
**Source:** Operator request from 2026-08-07: a command such as “change X and Y, add A and B, then use Review Cycle to implement and verify” must work without first selecting an existing review.
**Target:** `review-cycle/SKILL.md` at `40447cb824c5c50ecef20a55093ea2fa9b4504e1`, plus the uncommitted candidate whose SHA-256 is `0908e8f1a5e4d940e134e8c43f832bec6830f3f7c0d5d6c225617eda56498595`.
**Related evidence:** `docs/audits/latest-changes-review-20260807-1305.md` records defects in the narrower capability-entry candidate and its first Goal handoff.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | entry routing | Review Cycle has no complete entry for a free-form operator change brief. The current candidate routes a request that adds a feature through `capability`, then blocks unless the operator also supplies a separate reference contract. A target plus explicit requested changes and checkable outcomes must be sufficient; an existing review and a reference contract must both be optional. |
| OP-02 | medium | lifecycle ingress | The requested changes need their own lifecycle identity before implementation. Review Cycle must persist one independently verifiable `OP-nn` row per requested outcome in a normal operator-findings report with executable expected effects and a complete Handoff, then use that exact report as the first `/impl-guide` source. Pre-existing open findings remain integrity evidence and cannot silently become work in this change set. |
| OP-03 | medium | bounded delivery | The emitted manual or Goal handoff must carry the new source through the standard `/impl-guide` → `/start-impl` → `/impl-verify` → `/outcome-review` chain. When target work remains, the next iteration must run normal `/impl-guide` on the latest verification report, make its output the current guide, surface exact `O(n)`, `left(n)`, and `entered(n)` identities, and stop only on the declared success, stall, bound, or operator gate. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#OP-01` | direct-change entry works without a review or reference contract | `python3 -m unittest tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_a_direct_change_brief_needs_no_review_or_reference` | command errors because `tests.test_review_cycle_change_brief_contract` does not exist; the independent forward test stops on the missing reference contract |
| `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#OP-02` | requested outcomes become distinct canonical findings while legacy refs remain outside planning scope | `python3 -m unittest tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_each_requested_outcome_gets_a_source_identity` | command errors because `tests.test_review_cycle_change_brief_contract` does not exist; no direct-change source contract is guarded |
| `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#OP-03` | the direct-change handoff contains the complete iterative delivery route and transcript-visible set deltas | `python3 -m unittest tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_the_handoff_replans_from_the_latest_verification` | command errors because `tests.test_review_cycle_change_brief_contract` does not exist; the previous handoff contains no `verify-report` re-plan step |

## Handoff

- Source: `operator request 2026-08-07; docs/audits/latest-changes-review-20260807-1305.md`
- Scope: `OP-01, OP-02, OP-03`
- State: `reviewed`
- Evidence: `forward test against review-cycle/SKILL.md; 9 targeted contracts with 4 failures; review-cycle/SKILL.md 30,220 B`
- Next: `/impl-guide docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md medium`
