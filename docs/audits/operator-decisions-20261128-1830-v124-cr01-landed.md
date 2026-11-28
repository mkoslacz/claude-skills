# Operator decisions — v124 CR-01 admitted into the 16.12.36 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-28 18:30:39
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (operator question 1: P1; question 2: wait for CR-01 and record O(3) with the outcome, so EFF-01 enters and leaves in the ledger). Found by the coordinator closing the canonical-layout cycle: its committed closing outcome `docs/audits/outcome-review-operator-findings-20261126-2225-canonical-layout-20261128-1326.md` (dd814f4f) has two Measurements rows for OP-01, and observe O(3) refused it, blocking Mateusz's D3-A.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `29040f6d2b092439ced4d02d1ef74815b60ff5b3`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-369 | Route for `docs/audits/pragmatic-review-report-v124.md#CR-01` | admitted into the 16.12.36 release; the patch (`tools/round_close.py`, `tools/outcome_measurement_recovery.py` plus two test files) exceeds `inline_repair_bound`, so it lands through the P1 clause of `references/inline-repair.md` (`--commit-index --targeted-gate`, `Ran 3658 tests in 267.5s across 66 modules (0 failed)`) and closes `landed`; no contract text changes | the commit below and its `landed` row | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v124.md#CR-01` | landed | coordinator under G-162 (G-369) | landed (G-369): a closing outcome measuring one finding on several Observables gets one class per finding (its one non-achieved row, else achieved); resume, observe and recovery admit it, while an identical repeated row, one Observable with two classes and two non-achieved rows for one finding still refuse | a committed outcome with one class per finding is again refused as a duplicate | `29040f6d2b092439ced4d02d1ef74815b60ff5b3` | `python3 -m unittest tests.test_resume_closures.MeasuredClassesTests.test_each_finding_gets_one_class_from_its_rows tests.test_resume_closures.SeveralMeasurementRowsResumeTests.test_an_achieved_row_beside_an_unmet_acceptance_queues_its_effect_and_a_rejection_completes tests.test_resume_closures.SeveralMeasurementRowsResumeTests.test_two_achieved_rows_on_distinct_observables_complete_without_an_effect tests.test_resume_closures.SeveralMeasurementRowsResumeTests.test_a_repeated_row_or_two_unmet_rows_for_one_finding_refuse tests.test_outcome_measurement_recovery_refusals.PartialSourceEligibilityRefusalTests.test_a_second_observable_for_one_finding_is_no_duplicate` from the repository root; the observable is unittest's own result line, an exact structural reading | At `29040f6d2b092439ced4d02d1ef74815b60ff5b3^`: `FAILED (errors=5)` (tests absent). At `29040f6d2b092439ced4d02d1ef74815b60ff5b3`: `OK` (the P1 commit's targeted gate, `Ran 3658 tests in 267.5s across 66 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v124.md`
- Scope: `docs/audits/pragmatic-review-report-v124.md#CR-01`
- State: `reviewed`
- Evidence: `29040f6d2b092439ced4d02d1ef74815b60ff5b3`
- Next: `none`
