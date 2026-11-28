# Operator decisions — v129 admitted into the 16.12.38 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-28 23:33:49
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the consumer session 'Software factory workflow' for Mateusz (his D3-B: wait for the toolkit fix).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `130445e0929d4741ed3da12dbc0b31926f592868`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-378 | Route for `docs/audits/pragmatic-review-report-v129.md#CR-01` | admitted into the 16.12.38 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 3983 tests in 705.1s across 67 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v129.md#CR-01` | landed | coordinator under G-162 (G-378) | landed (G-378): a global-gate resumption act may keep the blocked report's verdicts and repair only dirty cards when quality gates alone read NOT RUN and the act binds the declared gate path and its adding commit; a FAIL keeps the wipe | an undeclared-gate NOT RUN again wipes verified cards, or a FAIL keeps verdicts | `130445e0929d4741ed3da12dbc0b31926f592868` | `python3 -m unittest tests.test_global_gate_resumption.KeptVerdictResumptionTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `130445e0929d4741ed3da12dbc0b31926f592868^`: `FAILED (errors=1)` (tests absent). At `130445e0929d4741ed3da12dbc0b31926f592868`: `OK` (the P1 commit's targeted gate, `Ran 3983 tests in 705.1s across 67 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v129.md`
- Scope: `docs/audits/pragmatic-review-report-v129.md#CR-01`
- State: `reviewed`
- Evidence: `130445e0929d4741ed3da12dbc0b31926f592868`
- Next: `none`
