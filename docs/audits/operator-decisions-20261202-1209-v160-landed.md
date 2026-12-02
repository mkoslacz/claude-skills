# Operator decisions — v160 repaired by a one-commit integration inside G-423 wave 2 and closed landed

**Generated:** 2026-12-02 12:09:24
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's answer D1-A of 2026-12-02 (G-432: a one-commit waiver of the no-commits-between-prepare-and-close rule for the v160 fix inside G-423 wave 2).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `1c29e89b6416826cc816a3203327d345d647b6b8`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-432 | May the v160 fix be committed between wave 2's prepare and its close, so the wave's executor report can be collected? | D1-A: yes, exactly one commit (`7e603de43e6ed4b3b8c9f672ed9ba42011fb1ee1`), declared to close-round 2 and the final close as an integration path with its repair reason; the rule applies again from the next commit | the commit `7e603de43e6ed4b3b8c9f672ed9ba42011fb1ee1` only | Mateusz | approved |
| G-432-Q1 | Route for `docs/audits/pragmatic-review-report-v160.md#CR-01` | P1 inside the running cycle: `--commit-index --targeted-gate` (`Ran 732 tests in 115.6s across 12 modules (0 failed)`), released with 16.12.63; outside `inline_repair_bound` | the commit above and its `landed` row | coordinator under G-162 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v160.md#CR-01` | landed | coordinator under G-162 (G-432) | landed (G-432): `_executor_report_lines`, `_all_measure_only` and the generated workflow's cardRows read a card's status only at the first line its ID leads, so a later card-led readings line no longer refuses the whole executor report | a delegated executor report is again refused for a readings line its card leads | `7e603de43e6ed4b3b8c9f672ed9ba42011fb1ee1` | `python3 -m unittest tests.test_delegated_pipeline_integrity.ExecutorOutcomeTests.test_completed_reads_each_card_at_its_status_position tests.test_delegated_pipeline_integrity.GeneratedRouteTests.test_generated_route_and_stage_due_agree_past_card_led_readings tests.test_delegated_pipeline_integrity.IntegrationTableAndCloseTests.test_close_admits_a_report_whose_readings_its_cards_lead tests.test_workflow_codex_reports.ExecutorReportTests.test_all_measure_only_reads_each_card_status_position_once tests.test_workflow_codex_reports.DelegatedCardAdmissionTests.test_generated_workflow_counts_a_repeated_measure_only_status_once` from the repository root; the observable is unittest's own result line, an exact structural reading | At `7e603de43e6ed4b3b8c9f672ed9ba42011fb1ee1^`: `FAILED (errors=5)` (tests absent). At `7e603de43e6ed4b3b8c9f672ed9ba42011fb1ee1`: `OK` (the P1 commit's targeted gate, `Ran 732 tests in 115.6s across 12 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v160.md`
- Scope: `docs/audits/pragmatic-review-report-v160.md#CR-01`
- State: `reviewed`
- Evidence: `7e603de43e6ed4b3b8c9f672ed9ba42011fb1ee1`
- Next: `none`
