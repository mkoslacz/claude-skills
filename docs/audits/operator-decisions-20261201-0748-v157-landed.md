# Operator decisions — v157 admitted into the 16.12.57 release, repaired through the P1 route and closed landed

**Generated:** 2026-12-01 07:48:31
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Found in the toolkit's own G-408 item-1 cycle (records c30-ptc-*) and reproduced by v157 on synthetic repositories in both layouts.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `247a143e2a5ad4981834c3e6456772fc91d348c6`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-420 | Route for `docs/audits/pragmatic-review-report-v157.md#CR-01` | admitted into the 16.12.57 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 6275 tests in 485.0s across 151 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-420-Q1 | v157 open question 1: should close-round --final also capture or check between-wave commits when it discovers its earlier collections itself? | queued as a follow-up: with CR-01 an unadopted commit is refused at launch-verify, after the final close's gate and report but before the verifier; moving the check into the final close is a separate change | none | coordinator under continuous mode, for Mateusz's review | approved |
| G-420-Q2 | v157 open question 2: route? | P1 under G-162 | the commit below | coordinator under continuous mode, for Mateusz's review | approved |
| G-420-Q3 | v157 open question 3: launch the cycle's outcome through the no-change route or wait for the fix? | the no-change route: the round-1 launch-verify gap collection was added ahead of wave 3's; the outcome was committed as e427b7ce and the cycle completed | none | coordinator under continuous mode, for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v157.md#CR-01` | landed | coordinator under G-162 (G-420) | landed (G-420): one gap predicate serves launch-verify and launch-outcome, so an integration commit the final close adopted reaches the closing outcome and an unadopted one stops before the verifier | launch-verify and launch-outcome again disagree about a commit between waves | `247a143e2a5ad4981834c3e6456772fc91d348c6` | `python3 -m unittest tests.test_integration_gap_e2e tests.test_wave_driver_2.LaunchOutcomeTests.test_launch_outcome_derives_a_gap_over_an_adopted_integration_commit` from the repository root; the observable is unittest's own result line, an exact structural reading | At `247a143e2a5ad4981834c3e6456772fc91d348c6^`: `FAILED (errors=2)` (tests absent). At `247a143e2a5ad4981834c3e6456772fc91d348c6`: `OK` (the P1 commit's targeted gate, `Ran 6275 tests in 485.0s across 151 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v157.md`
- Scope: `docs/audits/pragmatic-review-report-v157.md#CR-01`
- State: `reviewed`
- Evidence: `247a143e2a5ad4981834c3e6456772fc91d348c6`
- Next: `none`
