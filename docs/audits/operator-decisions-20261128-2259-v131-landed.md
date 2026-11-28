# Operator decisions — v131 admitted into the 16.12.38 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-28 22:59:13
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Found by the coordinator: two protected verification drafts of `docs/impl-guides/operator-findings-20261128-2007-flat-role-directories-impl-guide-20261128-2010.md` passed preflight and were refused by the staged gate; the second (`…-verify-report-20261128-2205.md`) commits after this fix.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `9b9feb376ba96dd84504ea5e751a70ebefa0c251`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-375 | Route for `docs/audits/pragmatic-review-report-v131.md#CR-01`, `docs/audits/pragmatic-review-report-v131.md#CR-02` | admitted into the 16.12.38 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 3417 tests in 230.2s across 62 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v131.md#CR-01` | landed | coordinator under G-162 (G-375) | landed (G-375): draft preflight runs the staged gate's four card-cell readers in a child process, so a draft they refuse is refused before publication | a draft again passes preflight and fails a staged card-cell reader | `9b9feb376ba96dd84504ea5e751a70ebefa0c251` | `python3 -m unittest tests.test_report_preflight.CardCellReaderPreflightTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `9b9feb376ba96dd84504ea5e751a70ebefa0c251^`: `FAILED (errors=1)` (tests absent). At `9b9feb376ba96dd84504ea5e751a70ebefa0c251`: `OK` (the P1 commit's targeted gate, `Ran 3417 tests in 230.2s across 62 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v131.md#CR-02` | landed | coordinator under G-162 (G-375) | landed (G-375): card_result_reading_errors pairs Evidence mappings with guide readings by key set, an underivable reading displaces none, and a dict changed after assignment promises no key set | a faithful card Evidence cell is again refused for its mapping order | `9b9feb376ba96dd84504ea5e751a70ebefa0c251` | `python3 -m unittest tests.test_report_content_contract.CardResultReadingTests.test_an_underivable_reading_quoted_first_displaces_no_guide_reading tests.test_report_content_contract.CardResultReadingTests.test_a_dict_changed_after_its_assignment_promises_no_key_set` from the repository root; the observable is unittest's own result line, an exact structural reading | At `9b9feb376ba96dd84504ea5e751a70ebefa0c251^`: `FAILED (errors=2)` (tests absent). At `9b9feb376ba96dd84504ea5e751a70ebefa0c251`: `OK` (the P1 commit's targeted gate, `Ran 3417 tests in 230.2s across 62 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v131.md`
- Scope: `docs/audits/pragmatic-review-report-v131.md#CR-01`, `docs/audits/pragmatic-review-report-v131.md#CR-02`
- State: `reviewed`
- Evidence: `9b9feb376ba96dd84504ea5e751a70ebefa0c251`
- Next: `none`
