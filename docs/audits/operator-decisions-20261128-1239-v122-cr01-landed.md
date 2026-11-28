# Operator decisions — v122 CR-01 admitted into the 16.12.35 hotfix, repaired through the P1 route and closed landed

**Generated:** 2026-11-28 12:39:10
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review. Reported by the NOP consumer cycle `cr-v4-cycle`, whose stalled cycle (O(7) stall, then decision D-21 rejecting its only target) can neither observe, resume nor be attested at 16.12.34; the only route there is a terminal from a worktree detached before the decision (`docs/audits/pragmatic-review-report-v122.md`, question d).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `b610c3a75856241d76ac24dcf248d4d5b9c4644a`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-364 | Route for `docs/audits/pragmatic-review-report-v122.md#CR-01` | admitted into the 16.12.35 hotfix; the patch (`tools/round_close.py` +111/−12 plus two test files) exceeds `inline_repair_bound`, so it lands through the P1 clause of `references/inline-repair.md` (`--commit-index --targeted-gate`, `Ran 3631 tests in 216.7s across 64 modules (0 failed)`) and closes `landed`; B2 (one decision-only O(n+1) after a stop) was rejected because it needs a new contract transition and a change to the frozen v1 attestation; refs entering after a stop and non-target decisions stay refused (open questions in the report) | the commit below and its `landed` row | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v122.md#CR-01` | landed | coordinator under G-162 (G-364) | landed (G-364): after a replay stop, a live open set that differs from the stopping row only by held target refs closed through an admitted decision first written after that row keeps resume blocked on the stop and the terminal attestable; every other post-stop difference still refuses | a decision after a terminal stop again makes resume or terminal refuse | `b610c3a75856241d76ac24dcf248d4d5b9c4644a` | `python3 -m unittest tests.test_terminal_owner_3.TerminalOwnerStallTests.test_a_decision_after_the_stall_keeps_the_stall_attestable tests.test_terminal_owner_3.TerminalOwnerStallTests.test_a_decided_target_that_is_no_held_iv_still_refuses tests.test_terminal_owner_3.TerminalOwnerStallTests.test_a_ref_entering_after_the_stall_still_refuses tests.test_terminal_owner_3.TerminalOwnerStallTests.test_a_decision_the_stalling_row_still_holds_refuses tests.test_resume_closures.EffectDecisionResumeTests.test_a_stalled_history_is_not_sent_to_observe` from the repository root; the observable is unittest's own result line, an exact structural reading | At `b610c3a75856241d76ac24dcf248d4d5b9c4644a^`: `FAILED (errors=4)` (four tests absent, one pin expecting the refusal). At `b610c3a75856241d76ac24dcf248d4d5b9c4644a`: `OK` (the P1 commit's targeted gate, `Ran 3631 tests in 216.7s across 64 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v122.md`
- Scope: `docs/audits/pragmatic-review-report-v122.md#CR-01`
- State: `reviewed`
- Evidence: `b610c3a75856241d76ac24dcf248d4d5b9c4644a`
- Next: `none`
