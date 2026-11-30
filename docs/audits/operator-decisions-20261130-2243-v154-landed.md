# Operator decisions — v154 admitted into the 16.12.56 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-30 22:43:04
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Operator-requested class sweep G-413 (Mateusz, 'tak, dopisz', register bc649d24) after v138, v142 and v153; reproduced by v154 on synthetic repositories in both layouts.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `09e8774690079488349feb318216829d07d3f95d`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-416 | Route for `docs/audits/pragmatic-review-report-v154.md#CR-01` | admitted into the 16.12.56 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 4693 tests in 591.5s across 96 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-416-Q1 | v154 open question 1: the staged EFF guide gate (I5) — keep it as an exception, or let the dispatcher's gated commit pass the outcome reports and accounting to the oracle? | A, keep the exception: dispatch now refuses a mis-carded EFF guide before any round, and G-274's route recovers a committed one | none | coordinator under continuous mode, for Mateusz's review | approved |
| G-416-Q2 | v154 open question 2: give launch-outcome the outcome's mode (closing or scoped) so it can be judged (I4), or leave the launch unjudged? | leave it unjudged for now: observe still refuses before anything is recorded, and the launch spends no delivery round; queued as a follow-up with its mode flag | none | coordinator under continuous mode, for Mateusz's review | approved |
| G-416-Q3 | v154 open question 3: add the final-close check to codex_wave close, or require an attempt context for Codex repairs? | queued: the dispatch-time bound already refuses an out-of-selection card on the Codex route; the final-close parity follows with a Codex-route parity cell | none | coordinator under continuous mode, for Mateusz's review | approved |
| G-416-Q4 | v154 open question 4: route? | P1 under G-162 and G-413 | the commit below | coordinator under continuous mode, for Mateusz's review | approved |
| G-416-Q5 | v154 open question 5: release note for the behaviour change? | yes: an EFF guide's first pass now needs --attempt-context with the repair-preflight JSON, and a context-free repair that leaves out a dirty card stops at its final close | CHANGELOG 16.12.56 | coordinator under continuous mode, for Mateusz's review | approved |
| G-416-Q6 | v154 open question 6: how does the release meet the add-a-shape rule? | the NO_CHAIN_SHAPE entry the patch adds, reworded to the shapes actually fixed | tests/test_consumer_chain_e2e.py | coordinator under continuous mode, for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v154.md#CR-01` | landed | coordinator under G-162 (G-416) | landed (G-416): repair dispatch, a context-free repair's final close and an EFF replan's first pass now ask the phase oracle and refuse before their round what observe would refuse after it; a census fails on any unclassified admission entry point | an admission point again accepts a dispatch, close or guide that observe then refuses, or a new tool subcommand ships unclassified | `09e8774690079488349feb318216829d07d3f95d` | `python3 -m unittest tests.test_admission_parity_e2e tests.test_admission_parity_e2e_2 tests.test_admission_parity_e2e_3 tests.test_admission_parity_census` from the repository root; the observable is unittest's own result line, an exact structural reading | At `09e8774690079488349feb318216829d07d3f95d^`: `FAILED (errors=4)` (tests absent). At `09e8774690079488349feb318216829d07d3f95d`: `OK` (the P1 commit's targeted gate, `Ran 4693 tests in 591.5s across 96 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v154.md`
- Scope: `docs/audits/pragmatic-review-report-v154.md#CR-01`
- State: `reviewed`
- Evidence: `09e8774690079488349feb318216829d07d3f95d`
- Next: `none`
