# Operator decisions — v153 admitted into the 16.12.54 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-30 16:04:43
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the travelio-creative security-cycle session at 16.12.53 and reproduced by v153 on synthetic repositories in both layouts; it also closes the coordinator's queued partial-card replan candidate.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `a040fbbe06dbe7b9e29579229708920366aa758e`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-412 | Route for `docs/audits/pragmatic-review-report-v153.md#CR-01` | admitted into the 16.12.54 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 3707 tests in 415.0s across 72 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-412-Q1 | v153 open question 1: route for CR-01? | P1 — coordinator default in continuous mode under G-162, recorded for Mateusz's review; the review's new test modules land renamed tests/test_replan_admission_e2e.py and _2.py, because the committed D8-A EFF-01 guide (e36d5e58) reserves tests/test_consumer_chain_e2e_7.py to _10.py | the commit below | coordinator under continuous mode, for Mateusz's review | approved |
| G-412-Q2 | v153 open question 2: close the consumer's stuck cycle through its decision register (G-274 option A) or build option B, a supersession transition that lets its ledger record O(3)? | A — coordinator default; with CR-01 a new guide can no longer reach the stuck state, so a second transition would serve only committed history. The consumer's own operator confirms its closing row; this register writes nothing for the consumer | none in this repository | coordinator under continuous mode, for Mateusz's review | approved |
| G-412-Q3 | v153 open question 3: reword impl-guide's "Blocked-round re-carding route" heading, which the consumer read as a round blocked at close? | not now — the skill has 47 B of target headroom and any edit moves recorded context figures; queued for the next impl-guide edit | none | coordinator under continuous mode, for Mateusz's review | approved |
| G-412-Q4 | v153 open question 4: how does a release linking this consumer-labelled report meet the add-a-shape rule? | a NO_CHAIN_SHAPE entry with its reason, in the same commit | tests/test_consumer_chain_e2e.py | coordinator under continuous mode, for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v153.md#CR-01` | landed | coordinator under G-162 (G-412) | landed (G-412): admission refuses at prepare what the phase oracle refuses at observe for a replan's first dispatch, and the ledger scan reads plan identities in both layouts; the re-card and partial-card replans now stop before their round | a target-IV replan again passes prepare and spends a round that observe then refuses, or the ledger scan again misses a layout-new ledger | `a040fbbe06dbe7b9e29579229708920366aa758e` | `python3 -m unittest tests.test_replan_admission_e2e tests.test_replan_admission_e2e_2 tests.test_inner_redispatch.InnerRedispatchTests.test_cycle_ledger_scan_compares_the_plan_identity_in_both_layouts` from the repository root; the observable is unittest's own result line, an exact structural reading | At `a040fbbe06dbe7b9e29579229708920366aa758e^`: `FAILED (errors=3)` (tests absent). At `a040fbbe06dbe7b9e29579229708920366aa758e`: `OK` (the P1 commit's targeted gate, `Ran 3707 tests in 415.0s across 72 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v153.md`
- Scope: `docs/audits/pragmatic-review-report-v153.md#CR-01`
- State: `reviewed`
- Evidence: `a040fbbe06dbe7b9e29579229708920366aa758e`
- Next: `none`
