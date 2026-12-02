# Operator decisions — v162 admitted into the 16.12.62 release, repaired through the P1 route and closed landed

**Generated:** 2026-12-02 11:53:55
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the consumer session abdiag (toolkit 16.12.61), whose repair round stops at its spent cap after Mateusz approved one more dispatch from the saved patch; reproduced by v162 on synthetic repositories in both layouts.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-hotfix-16162`, branch `claude/hotfix-16162-v162` (hotfix from main 2e0c7cc5, 16.12.61), head `acb77de70530fd308be0f7b1f95cf71d4d456616`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-433 | Route for `docs/audits/pragmatic-review-report-v162.md#CR-01` | admitted into the 16.12.62 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 6344 tests in 735.5s across 160 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-433-Q1 | v162: route and scope? | P1 under G-162 and G-426 blocker mode, as the 16.12.62 hotfix from main 2e0c7cc5, with instance 8 (operator continuation for any repair attempt, limit 9) added; G-431 (Mateusz all-recommended: D2-A, D3-A) | this hotfix | Mateusz (G-431) | approved |
| G-433-Q2 | v162 open questions 2-4 (a rejected row when a later verification verifies the same work; whether abdiag publishes its round-2 verification; whether amend accepts an option picked in a question tool) | queued as G-425 follow-ups, not in this hotfix; today amend accepts only an operator-typed message | none | coordinator under continuous mode, for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v162.md#CR-01` | landed | coordinator under G-162 (G-433) | landed (G-433): every point deciding a repair-round object reads that object's one predicate and the earliest refusal names the lawful fix; a spent repair attempt continues under the operator's committed grant (instance 8, the consumer's blocker); instances 1-7 are pinned by tests.test_admission_parity_e2e_4 and _5, run in the same P1 targeted gate | a repair-round object is again admitted at one point and refused at a later one, or a spent repair attempt has no operator route | `acb77de70530fd308be0f7b1f95cf71d4d456616` | `python3 -m unittest tests.test_inner_redispatch.RepairAttemptGrantTests tests.test_admission_parity_e2e_6` from the repository root; the observable is unittest's own result line, an exact structural reading | At `acb77de70530fd308be0f7b1f95cf71d4d456616^`: `FAILED (errors=2)` (tests absent). At `acb77de70530fd308be0f7b1f95cf71d4d456616`: `OK` (the P1 commit's targeted gate, `Ran 6344 tests in 735.5s across 160 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v162.md`
- Scope: `docs/audits/pragmatic-review-report-v162.md#CR-01`
- State: `reviewed`
- Evidence: `acb77de70530fd308be0f7b1f95cf71d4d456616`
- Next: `none`
