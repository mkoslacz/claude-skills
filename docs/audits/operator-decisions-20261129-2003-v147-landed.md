# Operator decisions — v147 admitted into the 16.12.50 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 20:03:54
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Mateusz's D10-A (G-399) admitted the opt-in staged-gate dry run and its wiring; v147 question 2 (route) is answered by G-399's approved scope.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `0ce843aa470c86494760f219f922c5ac1fbd57e6`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-400 | Route for `docs/audits/pragmatic-review-report-v147.md#CR-01`, `docs/audits/pragmatic-review-report-v146.md#CR-01` | admitted into the 16.12.50 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 208 tests in 1.280s`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-400-Q1 | v147 open question 1: is the partial signer-stage dry run acceptable (an unsigned implementation draft is always refused REPORT_UNSIGNED_DRAFT, so the runtime reader is read only at publication)? | yes — coordinator default in continuous mode, recorded for Mateusz's review; the alternative exempts REPORT_UNSIGNED_DRAFT inside the publication gate's runner, which v146 and v147 both declined | the brief's one named expected refusal; no change to `_run_fixed` | coordinator under continuous mode, for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v147.md#CR-01` | landed | coordinator under G-162 (G-400) | landed (G-400): the staged-gate dry run exists and all seven producer routes (signer brief, verifier and outcome envelopes, two references) run their last preflight with it, pinned by reading every generated instruction | a report-producer route again publishes without a --staged-gate dry run, or the dry run writes to the target repository | `0ce843aa470c86494760f219f922c5ac1fbd57e6` | `python3 -m unittest tests.test_report_preflight.StagedGateProducerRouteTests tests.test_report_preflight.StagedGateDryRunTests tests.test_report_kit.ReportKitTests.test_the_signer_brief_dry_runs_its_publication_gate_before_returning tests.test_wave_driver_2.LaunchOutcomeTests.test_both_protected_payloads_dry_run_their_publication_gate` from the repository root; the observable is unittest's own result line, an exact structural reading | At `0ce843aa470c86494760f219f922c5ac1fbd57e6^`: `FAILED (errors=4)` (tests absent). At `0ce843aa470c86494760f219f922c5ac1fbd57e6`: `OK` (the P1 commit's targeted gate, `Ran 208 tests in 1.280s`) |
| `docs/audits/pragmatic-review-report-v146.md#CR-01` | landed | coordinator under G-162 (G-400) | landed (G-400): v146's mechanism landed verbatim inside the v147 patch (Mateusz D10-A reopened G-363 for this opt-in form only), so the publication-gate rules preflight did not run are now dry-runnable before commit | a report-producer route again publishes without a --staged-gate dry run, or the dry run writes to the target repository | `0ce843aa470c86494760f219f922c5ac1fbd57e6` | `python3 -m unittest tests.test_report_preflight.StagedGateProducerRouteTests tests.test_report_preflight.StagedGateDryRunTests tests.test_report_kit.ReportKitTests.test_the_signer_brief_dry_runs_its_publication_gate_before_returning tests.test_wave_driver_2.LaunchOutcomeTests.test_both_protected_payloads_dry_run_their_publication_gate` from the repository root; the observable is unittest's own result line, an exact structural reading | At `0ce843aa470c86494760f219f922c5ac1fbd57e6^`: `FAILED (errors=4)` (tests absent). At `0ce843aa470c86494760f219f922c5ac1fbd57e6`: `OK` (the P1 commit's targeted gate, `Ran 208 tests in 1.280s`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v147.md`
- Scope: `docs/audits/pragmatic-review-report-v147.md#CR-01`, `docs/audits/pragmatic-review-report-v146.md#CR-01`
- State: `reviewed`
- Evidence: `0ce843aa470c86494760f219f922c5ac1fbd57e6`
- Next: `none`
