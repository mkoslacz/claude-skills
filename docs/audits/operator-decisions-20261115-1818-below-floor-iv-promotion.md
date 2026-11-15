# Operator decisions — a below-floor IV named in a target subset is promoted, not refused

**Generated:** 2026-11-15 18:18:00
**Source:** the coordinator session, applying `docs/audits/operator-decisions-20261114-1911-v86-questions.md#G-242` (Mateusz, "all-recommended", D5-A, 2026-11-14: a `low` `IV-nn` under a `medium` floor stays open and visible and does not block the floor terminator) to a measured conflict found at integration; Mateusz's standing instruction G-162 ("decyzje odkladaj na pozniej, a teraz rob co trzeba")
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `85a68e89adf0295d1f1e9cd45a72e73e53cf8b25`

## Context

The 16.12.14 second package's IMPL-1 first implemented G-242 by refusing any observation whose target subset names an `IV-nn` held below the package floor. The integrated whole-tree gate at `2f3a6ae9` then failed three `tests.test_asystent_round18_flow` tests: replaying the real frozen Asystent history refused `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260924-1115.md#IV-24`, a `low` IV that a committed observation had targeted under a `medium` floor. G-242 asks that a below-floor IV not block the floor terminator; it does not ask that an operator or planner be forbidden to target one.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-250 | What an observation or replan does when its target subset names an `IV-nn` held below the package floor | promotes it to target work from that observation on (it joins the target lineage with its card binding); only a below-floor IV nobody targets is held, open and visible, without blocking the floor terminator; delivered as IMPL-1's repair cycle 1 (`c28-v86-w1b-native`, integrated `85a68e89`) | the 16.12.14 second package's IMPL-1 only | coordinator under G-242 and G-162; for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/operator-decisions-20261114-1911-v86-questions.md#G-242`
- Scope: none — this register decides no finding; it records how the package applies G-242
- State: `reviewed`
- Evidence: `85a68e89adf0295d1f1e9cd45a72e73e53cf8b25`
- Next: `none`
