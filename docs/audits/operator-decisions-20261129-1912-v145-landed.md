# Operator decisions — v145 admitted into the 16.12.49 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 19:12:39
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the consumer session `szallas-cr-v5-cycle` (code-review-report-v5 CR-06, IMPL-24 failed and IMPL-29 partial under operator answer D2-C) on 16.12.47; the row shape was confirmed by Mateusz there (their register D-40).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `9a63b91ef1f810a1b2550f90f0428080c1840c95`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-397 | Route for `docs/audits/pragmatic-review-report-v145.md#CR-01` | admitted into the 16.12.49 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 208 tests in 1.203s`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v145.md#CR-01` | landed | coordinator under G-162 (G-397) | landed (G-397): a discharged row admits one verified card beside every planning card that cannot converge (partial or failed), and resume releases each residue card; live work and a sole failed card are still refused | a finding whose remaining planning cards an operator decision forecloses again has no admissible discharged row | `9a63b91ef1f810a1b2550f90f0428080c1840c95` | `python3 -m unittest tests.test_finding_guard_2.FindingGuardTestsShard2.test_a_discharge_names_every_card_one_decision_forecloses tests.test_resume_closures.DischargedCardResumeTests.test_a_discharge_naming_every_foreclosed_card_closes_each_of_them` from the repository root; the observable is unittest's own result line, an exact structural reading | At `9a63b91ef1f810a1b2550f90f0428080c1840c95^`: `FAILED (errors=2)` (tests absent). At `9a63b91ef1f810a1b2550f90f0428080c1840c95`: `OK` (the P1 commit's targeted gate, `Ran 208 tests in 1.203s`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v145.md`
- Scope: `docs/audits/pragmatic-review-report-v145.md#CR-01`
- State: `reviewed`
- Evidence: `9a63b91ef1f810a1b2550f90f0428080c1840c95`
- Next: `none`
