# Operator decisions — v163 admitted into the 16.12.63 release, repaired through the P1 route and closed landed

**Generated:** 2026-12-02 13:29:44
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the consumer session abdiag (toolkit 16.12.62), whose repair attempt's report-kit refuses its two waves; reproduced by v163 on synthetic repositories in both layouts.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-hotfix-16163`, branch `claude/hotfix-16163-v163` (hotfix from main b10d60b6, 16.12.62), head `f01510b19c4cb2a812dcfccd992794f9f99fe64d`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-434 | Route for `docs/audits/pragmatic-review-report-v163.md#CR-01` | admitted into the 16.12.63 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 5014 tests in 724.9s across 111 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-434-Q1 | v163: route? | P1 under G-162 and G-426 blocker mode, as the 16.12.63 hotfix from main b10d60b6, because abdiag's implementation report cannot be built; the delivery branch's G-423 cycle moves to 16.12.64 | this hotfix | coordinator under continuous mode, for Mateusz's review | approved |
| G-434-Q2 | v163 census deviation: the defect is recorded in NO_CHAIN_SHAPE, not CHAIN_MATRIX (the matrix requires cells ending at terminal; this one ends at launch-verify), as v153-v162 | accepted | none | coordinator under continuous mode, for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v163.md#CR-01` | landed | coordinator under G-162 (G-434) | landed (G-434): every point that compares a repair attempt's context reads one predicate, the SHA-256 of its canonical JSON; one attempt's waves are one attempt whatever path each saved its context at, and different contexts still refuse naming paths, digests and the fix | an attempt context is again compared by path, or one attempt's waves are refused or split by where their context was saved | `f01510b19c4cb2a812dcfccd992794f9f99fe64d` | `python3 -m unittest tests.test_attempt_context_identity_e2e tests.test_report_kit.ReportKitTests.test_one_attempt_context_at_two_paths_is_one_context tests.test_wave_driver_2.AttemptContextIdentityTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `f01510b19c4cb2a812dcfccd992794f9f99fe64d^`: `FAILED (errors=3)` (tests absent). At `f01510b19c4cb2a812dcfccd992794f9f99fe64d`: `OK` (the P1 commit's targeted gate, `Ran 5014 tests in 724.9s across 111 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v163.md`
- Scope: `docs/audits/pragmatic-review-report-v163.md#CR-01`
- State: `reviewed`
- Evidence: `f01510b19c4cb2a812dcfccd992794f9f99fe64d`
- Next: `none`
