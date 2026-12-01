# Operator decisions — v159 admitted into the 16.12.58 release, repaired through the P1 route and closed landed

**Generated:** 2026-12-01 17:49:20
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the consumer session travelio (cycle 5, toolkit 16.12.57), whose cycle stops at its round-4 verification; reproduced by v159 on synthetic repositories in both layouts.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-hotfix-16158`, branch `claude/hotfix-16158-v159` (hotfix from main efd071dc, 16.12.57), head `9c28667e7d7e719bec7a85cf92d51255039e33c7`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-424 | Route for `docs/audits/pragmatic-review-report-v159.md#CR-01`, `docs/audits/pragmatic-review-report-v159.md#CR-02` | admitted into the 16.12.58 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 6284 tests in 756.0s across 154 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-424-Q1 | v159 open question 1: route? | P1 under G-162, both patches in one commit (CR-02 calls CR-01's set) | the commit below | coordinator under continuous mode, for Mateusz's review | approved |
| G-424-Q2 | v159 open question 2: release? | a hotfix from main efd071dc as 16.12.58, because travelio cycle 5 stops at its round-4 verification; the delivery branch's layout-differential cycle moves to 16.12.59 and its CR-01 v158 fix to 16.12.60 (Mateusz D2-A order kept) | this hotfix | coordinator under continuous mode, for Mateusz's review; Mateusz asked for it to ship ("no i co z tym travelio bo czekamy na to") | approved |
| G-424-Q3 | v159 open question 3: who owns a fork refusal for a parallel verification of a first or target-IV guide? | queued with G-425 (the admission-parity family from abdiag), not in this hotfix | none | coordinator under continuous mode, for Mateusz's review | approved |
| G-424-Q4 | integrating CR-02 into the delivery branch, where finding_class_errors asks a new verification's IV rows for First found by: | owed at the merge of main into the delivery branch: a correction is read as the original's history, like restated_verification for the admission reader | the merge commit | coordinator under continuous mode, for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v159.md#CR-01` | landed | coordinator under G-162 (G-424) | landed (G-424): one accepted Source reports set, resume's, judges every admission point before commit, and the verifier payload names its authoritative member | a delivery report with a Source reports value resume refuses is committed again | `9c28667e7d7e719bec7a85cf92d51255039e33c7` | `python3 -m unittest tests.test_report_content_contract.SourceReportsAdmissionTests tests.test_source_reports_admission_e2e` from the repository root; the observable is unittest's own result line, an exact structural reading | At `9c28667e7d7e719bec7a85cf92d51255039e33c7^`: `FAILED (errors=2)` (tests absent). At `9c28667e7d7e719bec7a85cf92d51255039e33c7`: `OK (skipped=1)` (the P1 commit's targeted gate, `Ran 6284 tests in 756.0s across 154 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v159.md#CR-02` | landed | coordinator under G-162 (G-424) | landed (G-424): round_close.py correct-source restates a committed verification with only its Source reports line corrected, read as the same attempt | a committed report's Source reports defect again has no correction, or a correction changes any other byte | `9c28667e7d7e719bec7a85cf92d51255039e33c7` | `python3 -m unittest tests.test_source_reports_correction tests.test_source_reports_correction_e2e` from the repository root; the observable is unittest's own result line, an exact structural reading | At `9c28667e7d7e719bec7a85cf92d51255039e33c7^`: `FAILED (errors=2)` (tests absent). At `9c28667e7d7e719bec7a85cf92d51255039e33c7`: `OK` (the P1 commit's targeted gate, `Ran 6284 tests in 756.0s across 154 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v159.md`
- Scope: `docs/audits/pragmatic-review-report-v159.md#CR-01`, `docs/audits/pragmatic-review-report-v159.md#CR-02`
- State: `reviewed`
- Evidence: `9c28667e7d7e719bec7a85cf92d51255039e33c7`
- Next: `none`
