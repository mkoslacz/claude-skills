# Operator decisions — v136 admitted into the 16.12.42 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 05:52:39
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the NOP consumer session `szallas-cr-v5-cycle` on 16.12.41.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `34ba8d3950af89d4deeea9857f6d858dd28e7d63`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-385 | Route for `docs/audits/pragmatic-review-report-v136.md#CR-01` | admitted into the 16.12.42 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 208 tests in 1.291s`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v136.md#CR-01` | landed | coordinator under G-162 (G-385) | landed (G-385): repair-preflight --evidence-only binds the evidence-only admission into the attempt context, and the final close of that admitted context runs its gate and readings with zero writer commits; an ordinary repair with no commit still refuses | an admitted evidence-only repair again cannot reach its final close, or an ordinary no-commit repair passes | `34ba8d3950af89d4deeea9857f6d858dd28e7d63` | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_an_evidence_only_repair_s_final_close_runs_its_gates_with_no_writer_commit tests.test_round_close.RoundCloseResumeTests.test_an_evidence_only_admission_is_bound_into_the_attempt_context` from the repository root; the observable is unittest's own result line, an exact structural reading | At `34ba8d3950af89d4deeea9857f6d858dd28e7d63^`: `FAILED (errors=2)` (tests absent). At `34ba8d3950af89d4deeea9857f6d858dd28e7d63`: `OK` (the P1 commit's targeted gate, `Ran 208 tests in 1.291s`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v136.md`
- Scope: `docs/audits/pragmatic-review-report-v136.md#CR-01`
- State: `reviewed`
- Evidence: `34ba8d3950af89d4deeea9857f6d858dd28e7d63`
- Next: `none`
