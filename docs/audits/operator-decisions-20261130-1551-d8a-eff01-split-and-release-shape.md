# Operator decisions — D8-A EFF-01 split route, and the 16.12.53 release's consumer-report shapes

**Generated:** 2026-11-30 15:51:11
**Source:** the D8-A EFF-01 replacement guide's `**Decision needed:**` and its `## Open at planning` precondition; coordinator defaults in Mateusz's continuous mode ("ide spac, pracuj w trybie ciaglym", 2026-11-29), recorded for his review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `e36d5e58bcb367b4f82be6890482f6b7a705d544`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-411 | `docs/impl-guides/outcome-review-operator-findings-20261129-2129-consumer-chain-e2e-20261130-1157-impl-guide-20261130-1219.md#IMPL-1`: splitting cannot bring every matrix module to EFF-01's `max_module_seconds` ≤ 150 and cannot bring `added_module_seconds` to 360 s at all. Which does round 4 do: (A) split one chain per matrix module now and accept both residuals until G-408 item 4's per-layout prefix state lands; (B) split nothing and accept the measured cost now by an operator `rejected` row on EFF-01; (C) build G-408 item 4's prefix state now? | A — the planner's recommendation, taken as the coordinator default in continuous mode: it applies G-406 (A) as decided, saves an estimated 65–79 s of gate wall time, keeps Mateusz's "D1-B" queue order (C would reorder it), and leaves the residual to a later operator decision rather than writing a rejection now | IMPL-1 runs as written in round 4 of 20; a successor EFF on the residual is answered by Mateusz (a `rejected` row revisited when G-408 item 4 lands is the proposed shape, not written here) | coordinator under continuous mode, for Mateusz's review | approved |
| G-411-Q1 | The guide's precondition: how does the 16.12.53 release meet the add-a-shape rule for `docs/audits/pragmatic-review-report-v151.md` and `docs/audits/pragmatic-review-report-v152.md`? | two `NO_CHAIN_SHAPE` entries with their reasons, committed through the P1 route as `8c224122` before wave 1 (`Ran 190 tests in 340.6s across 12 modules (0 failed)`); v151 is a wave-structure defect whose exact consumer shape runs in `tests/test_delivery_flow_e2e_5.py`, and v152's path is pinned in `tests/test_resume_closures.py`. The release gate had run before the changelog edit, so the coordinator's release readers now include `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests` after the edit | `8c224122` only | coordinator under continuous mode, for Mateusz's review | approved |
| G-411-Q2 | Should the v152 shape (a landed or rejected closure on a blocked card of an effect branch) become a terminal CHAIN_MATRIX cell? | yes, queued as a follow-up after the D8-A cycle; not part of EFF-01's card | the queue only | coordinator under continuous mode, for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/operator-decisions-20261130-0909-structural-class-queue-and-iv01-carding.md`
- Scope: none
- State: `reviewed`
- Evidence: `e36d5e58bcb367b4f82be6890482f6b7a705d544`
- Next: `none`
