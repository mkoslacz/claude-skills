# Operator decisions — v126 CR-01 admitted as the 16.12.37 hotfix, repaired through the P1 route and closed landed

**Generated:** 2026-11-28 19:34:33
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (operator question 1: decided OP targets after a stop stay refused, unchanged; question 2: P1). Reported by the NOP consumer session `szallas-cr-v5-cycle`: at 16.12.36 `resume` of the stalled design-token cycle still refused, because D-21 rejects IV-03, the Source of the cycle's target-IV replan, which the post-stop admission did not count as held.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `2f8f865ecbc0251bd4a194494cd630e76c68cf52`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-373 | Route for `docs/audits/pragmatic-review-report-v126.md#CR-01` | admitted as the 16.12.37 hotfix; the patch (`tools/round_close.py` +2 plus one test file) fits `inline_repair_bound`, and a toolkit CR takes the P1 clause of `references/inline-repair.md` (`--commit-index --targeted-gate`, `Ran 3643 tests in 258.3s across 64 modules (0 failed)`) as for v123/v124 and closes `landed`; a decided OP target after a stop stays refused | the commit below and its `landed` row | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v126.md#CR-01` | landed | coordinator under G-162 (G-373) | landed (G-373): after a stall, an IV the stopping O(n) targets, including a target-IV replan's Source IV, counts as held, so a decision first written after the stop closes it while the stop stays terminal truth; a decision written before the stop, a row appended to an earlier report and an edit beside a new decision still refuse | a post-stop decision closing a replan source IV is again refused by resume or terminal | `2f8f865ecbc0251bd4a194494cd630e76c68cf52` | `python3 -m unittest tests.test_round_close_2.ReplanSourceDecisionAfterStallTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `2f8f865ecbc0251bd4a194494cd630e76c68cf52^`: `FAILED (errors=1)` (tests absent). At `2f8f865ecbc0251bd4a194494cd630e76c68cf52`: `OK` (the P1 commit's targeted gate, `Ran 3643 tests in 258.3s across 64 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v126.md`
- Scope: `docs/audits/pragmatic-review-report-v126.md#CR-01`
- State: `reviewed`
- Evidence: `2f8f865ecbc0251bd4a194494cd630e76c68cf52`
- Next: `none`
