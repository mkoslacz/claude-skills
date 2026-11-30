# Operator decisions — v155 admitted into the 16.12.55 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-30 21:35:36
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the travelio-creative security-cycle session at 16.12.54 (cycle 3, repair round 2) and reproduced by v155 on synthetic repositories in both layouts.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `c027e047e51b2bc291338979e5e45c24cbbb3f15`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-415 | Route for `docs/audits/pragmatic-review-report-v155.md#CR-01` | admitted into the 16.12.55 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 3817 tests in 536.5s across 82 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-415-Q1 | v155 open question 1: route for CR-01? | P1 — coordinator default in continuous mode under G-162, recorded for Mateusz's review | the commit below | coordinator under continuous mode, for Mateusz's review | approved |
| G-415-Q2 | v155 open question 2: leave the producers (report-kit signer, verifier payload) writing a guessed label, or have report-kit print the derived round? | A, leave them: after CR-01 the label decides nothing in resume; progress may still display a wrong committed label; deriving at report time needs a resume replay per round and is queued as a follow-up | none | coordinator under continuous mode, for Mateusz's review | approved |
| G-415-Q3 | v155 open question 3: replace v118's pin that a re-measurement naming another delivery round stays refused? | yes: a re-measurement is placed in its implementation's round | the commit below | coordinator under continuous mode, for Mateusz's review | approved |
| G-415-Q4 | v155 open question 4: how does a release linking this consumer-labelled report meet the add-a-shape rule? | a NO_CHAIN_SHAPE entry with its reason, in the same commit | tests/test_consumer_chain_e2e.py | coordinator under continuous mode, for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v155.md#CR-01` | landed | coordinator under G-162 (G-415) | landed (G-415): resume derives every attempt's delivery round from the attempt chain, so a repair whose reports carry the previous round's label records its observation and resumes as the next round | resume again refuses a ledger because a report's Delivery round label disagrees with the attempt order | `c027e047e51b2bc291338979e5e45c24cbbb3f15` | `python3 -m unittest tests.test_repair_round_label_e2e tests.test_repair_round_label_e2e_2 tests.test_round_close_2.AttemptRoundsTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `c027e047e51b2bc291338979e5e45c24cbbb3f15^`: `FAILED (errors=3)` (tests absent). At `c027e047e51b2bc291338979e5e45c24cbbb3f15`: `OK` (the P1 commit's targeted gate, `Ran 3817 tests in 536.5s across 82 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v155.md`
- Scope: `docs/audits/pragmatic-review-report-v155.md#CR-01`
- State: `reviewed`
- Evidence: `c027e047e51b2bc291338979e5e45c24cbbb3f15`
- Next: `none`
