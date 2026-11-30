# Operator decisions — v151 admitted into the 16.12.53 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-30 11:20:36
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the travelio-creative security-cycle session at 16.12.52 and reproduced by v151 on synthetic repositories in both layouts; Subject B was measured on this repository's D8-A round 1 (c30-cce-w2 final close).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `89bf9f5126d412c66761ada2b8127f6dc374f1b6`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-409 | Route for `docs/audits/pragmatic-review-report-v151.md#CR-01`, `docs/audits/pragmatic-review-report-v151.md#CR-02`, `docs/audits/pragmatic-review-report-v151.md#CR-03` | admitted into the 16.12.53 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 6210 tests in 373.4s across 133 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-409-Q1 | v151 open question 1: route for CR-01..CR-03 (none fits the inline bound)? | all three through one P1 commit — coordinator default in continuous mode under G-162, recorded for Mateusz's review | the commit below and its landed rows | coordinator under continuous mode, for Mateusz's review | approved |
| G-409-Q2 | v151 open question 2: keep CR-02's code reading of the plan's Record-only mark, or move re-cards to Files: none prose? | keep the code reading — coordinator default; committed consumer guides that name files under a Record-only mark would otherwise stay blocked, and the prose route edits a mandatory-path file | CR-02 as patched | coordinator under continuous mode, for Mateusz's review | approved |
| G-409-Q3 | v151 open question 3: should a selective first attempt's Codex final close read the attempt's cards, which needs an input the route does not hold today? | not in this repair — queued as a separate candidate review; the measured consumer and D8-A shapes are covered | none | coordinator under continuous mode, for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v151.md#CR-01` | landed | coordinator under G-162 (G-409) | landed (G-409): the stop, the required readings, the handover's --cards and the Codex final readings read every wave of the attempt; a code card whose attempt delivered nothing and a delivering run of another attempt still end blocked | a final close again reads only the closing wave's runs, or a multi-wave attempt whose last waves are record-only is refused a final close | `89bf9f5126d412c66761ada2b8127f6dc374f1b6` | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_a_final_close_reads_every_wave_of_its_attempt tests.test_codex_wave.CodexWaveCloseTests.test_a_repair_s_final_close_reads_every_card_its_attempt_admitted tests.test_delivery_flow_e2e_5` from the repository root; the observable is unittest's own result line, an exact structural reading | At `89bf9f5126d412c66761ada2b8127f6dc374f1b6^`: `FAILED (errors=3)` (tests absent). At `89bf9f5126d412c66761ada2b8127f6dc374f1b6`: `OK` (the P1 commit's targeted gate, `Ran 6210 tests in 373.4s across 133 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v151.md#CR-02` | landed | coordinator under G-162 (G-409) | landed (G-409): the no-writer-commit stop reads the plan's Record-only mark, so a record-only card naming files owns none; a code card with no commit beside it still refuses | a plan-marked record-only card again blocks a close as a file owner, or a code card with no commit stops refusing | `89bf9f5126d412c66761ada2b8127f6dc374f1b6` | `python3 -m unittest tests.test_wave_driver.NoWriterCommitTests.test_a_card_its_plan_marks_record_only_is_no_owner` from the repository root; the observable is unittest's own result line, an exact structural reading | At `89bf9f5126d412c66761ada2b8127f6dc374f1b6^`: `FAILED (errors=1)` (tests absent). At `89bf9f5126d412c66761ada2b8127f6dc374f1b6`: `OK` (the P1 commit's targeted gate, `Ran 6210 tests in 373.4s across 133 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v151.md#CR-03` | landed | coordinator under G-162 (G-409) | landed (G-409): the non-final handover skips the cardless Integration wave instead of naming it for prepare | a handover again names a wave with no cards for prepare | `89bf9f5126d412c66761ada2b8127f6dc374f1b6` | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_a_cardless_integration_wave_is_not_handed_to_prepare` from the repository root; the observable is unittest's own result line, an exact structural reading | At `89bf9f5126d412c66761ada2b8127f6dc374f1b6^`: `FAILED (errors=1)` (tests absent). At `89bf9f5126d412c66761ada2b8127f6dc374f1b6`: `OK` (the P1 commit's targeted gate, `Ran 6210 tests in 373.4s across 133 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v151.md`
- Scope: `docs/audits/pragmatic-review-report-v151.md#CR-01`, `docs/audits/pragmatic-review-report-v151.md#CR-02`, `docs/audits/pragmatic-review-report-v151.md#CR-03`
- State: `reviewed`
- Evidence: `89bf9f5126d412c66761ada2b8127f6dc374f1b6`
- Next: `none`
