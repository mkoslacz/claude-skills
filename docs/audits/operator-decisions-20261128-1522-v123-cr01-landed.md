# Operator decisions — v123 CR-01 admitted into the 16.12.36 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-28 15:22:39
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review. Reported by the NOP consumer cycle `cr-v4-cycle`, whose stalled cycle (O(7) stall, decision D-21, then 24 unrelated refs of its fresh code-review-report-v5) still refuses resume at 16.12.35; the route there is a terminal from a worktree detached at the stopping row (`docs/audits/pragmatic-review-report-v123.md`, question d).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `777f8998a5891d6cacd77ea07e8fdf623ea9bd33`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-368 | Route for `docs/audits/pragmatic-review-report-v123.md#CR-01` | admitted into the 16.12.36 release; the patch (`tools/round_close.py` +67/−21 plus one test file) exceeds `inline_repair_bound`, so it lands through the P1 clause of `references/inline-repair.md` (`--commit-index --targeted-gate`, `Ran 3634 tests in 207.6s across 64 modules (0 failed)`) and closes `landed`; ledgers without a committed snapshot keep the 16.12.35 refusal (operator question 2, option C2, not taken); the coordinator's v122 brief wrongly asked every entered ref to refuse | the commit below and its `landed` row | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v123.md#CR-01` | landed | coordinator under G-162 (G-368) | landed (G-368): after a replay stop with a committed snapshot, refs outside the cycle entering or leaving keep resume blocked on the stop and the terminal attestable; an own change other than an admitted post-stop decision refuses by name, without the observe hint | an unrelated report after a terminal stop again makes resume or terminal refuse | `777f8998a5891d6cacd77ea07e8fdf623ea9bd33` | `python3 -m unittest tests.test_terminal_owner_3.TerminalOwnerStallTests.test_an_unrelated_review_after_the_decision_keeps_the_stall_attestable tests.test_terminal_owner_3.TerminalOwnerStallTests.test_an_unrelated_review_alone_keeps_the_stall_attestable tests.test_terminal_owner_3.TerminalOwnerStallTests.test_an_own_ref_leaving_beside_an_unrelated_review_still_refuses tests.test_terminal_owner_3.TerminalOwnerStallTests.test_a_ref_entering_after_the_stall_still_refuses tests.test_terminal_owner_3.TerminalOwnerStallTests.test_a_decided_target_that_is_no_held_iv_still_refuses` from the repository root; the observable is unittest's own result line, an exact structural reading | At `777f8998a5891d6cacd77ea07e8fdf623ea9bd33^`: `FAILED (errors=3)` (three tests absent). At `777f8998a5891d6cacd77ea07e8fdf623ea9bd33`: `OK` (the P1 commit's targeted gate, `Ran 3634 tests in 207.6s across 64 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v123.md`
- Scope: `docs/audits/pragmatic-review-report-v123.md#CR-01`
- State: `reviewed`
- Evidence: `777f8998a5891d6cacd77ea07e8fdf623ea9bd33`
- Next: `none`
