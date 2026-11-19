# Operator decisions — v94 CR-01 and CR-02 admitted into 16.12.20 and closed landed

**Generated:** 2026-11-19 11:49:40
**Source:** the standing operator instructions G-162 and G-175, applied by the coordinator on the Spa.cz mobile API session's report (cycles MR1 to MR4, 16.12.18 and 16.12.19); and Mateusz's answer in this session's chat on 2026-11-19 to a /guide-me walkthrough, quoted verbatim: "D1-A" (v94 CR-02 through the P1 targeted-gate route)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `d335c1eca3fca1dd4d64bc3469cc25d427bda526`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-263 | Route for `docs/audits/pragmatic-review-report-v94.md#CR-01` | admitted into 16.12.20, repaired inline (inside the bound: +3/−3 in one file plus one adds-only test) and closed `landed`; it is the consumer's only recovery for MR2 (v94 `recovery.md`) | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |
| G-264 | Route for `docs/audits/pragmatic-review-report-v94.md#CR-02`, outside the inline bound (+11/−1) | an operator-confirmed `landed` fix through `--commit-index --targeted-gate` (the P1 clause of `references/inline-repair.md`), in 16.12.20 with CR-01 (D1-A) | the commit below and its `landed` row | Mateusz ("D1-A", 2026-11-19) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v94.md#CR-01` | landed | coordinator under G-162 (G-263) | landed (G-263): `_guide_segments` admits a report naming its guide's own Source for an IV replan as it already did for an EFF replan; `tests.test_round_close_2.RoundCloseReplanResumeTests.test_a_target_iv_replan_report_may_name_its_guide_s_own_source` drives the real resume over an IV replan whose verification names the predecessor verification | an IV replan's verification naming its guide's Source is again refused | `f422babce760b21f210790b3564b1dceb6ecc39e` | `python3 -m unittest tests.test_round_close_2.RoundCloseReplanResumeTests.test_a_target_iv_replan_report_may_name_its_guide_s_own_source` from the repository root; the observable is unittest's own result line, an exact structural reading | At `f422babce760b21f210790b3564b1dceb6ecc39e^`: `FAILED (errors=1)` (the test is absent). At `f422babce760b21f210790b3564b1dceb6ecc39e`: `OK` (the inline commit's targeted gate, `Ran 3692 tests in 3753.9s across 69 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v94.md#CR-02` | landed | Mateusz (G-264, "D1-A") | landed (G-264): close-round's stage step passes `git add -A` only the paths that are indexed or on disk and records `ok` when none remain, so a writer's own `git rm` no longer fails it with exit 128; `tests.test_wave_driver_2.CloseRoundTests.test_a_deletion_the_writer_already_staged_does_not_fail_the_stage_step` runs the real close-round over a writer-staged deletion | close-round's stage step again fails on a writer-staged deletion | `d335c1eca3fca1dd4d64bc3469cc25d427bda526` | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_a_deletion_the_writer_already_staged_does_not_fail_the_stage_step` from the repository root; the observable is unittest's own result line, an exact structural reading | At `d335c1eca3fca1dd4d64bc3469cc25d427bda526^`: `FAILED (errors=1)` (the test is absent). At `d335c1eca3fca1dd4d64bc3469cc25d427bda526`: `OK` (the commit's targeted gate, `Ran 4553 tests in 4254.9s across 75 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v94.md`
- Scope: `docs/audits/pragmatic-review-report-v94.md#CR-01`, `docs/audits/pragmatic-review-report-v94.md#CR-02`
- State: `reviewed`
- Evidence: `f422babce760b21f210790b3564b1dceb6ecc39e`, `d335c1eca3fca1dd4d64bc3469cc25d427bda526`
- Next: `none`
