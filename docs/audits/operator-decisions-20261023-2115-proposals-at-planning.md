# Operator decisions — 16.7.0 cycle: proposals answered at planning

**Generated:** 2026-10-23 21:15:00
**Source:** Mateusz's answers in this session (`claude-code:7bc9d4b7-c8e0-487e-95a8-e850291067ab`), 2026-10-23 ~21:14, to two questions asked while the first guide was being planned
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `d92a3953`

## Context

Root 1 (`docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md`) records one unanswered proposal under its `G-DECISION` gate, and root 2 (`docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md`) records three. Neither report promotes them. Each was asked once.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-72 | Root 1's P1: when the toolkit is its own delivery target, run the cycle's pipeline from a pinned clone of the released tag and have `wave_driver.py` refuse the worktree under change? | no — unchanged | The proposal stays outside 16.7.0 and is not carried to a later release; mid-cycle pipeline repairs keep taking effect immediately. | Mateusz ("Nie, bez zmian") | approved |
| G-73 | Root 2's proposals: what joins the evidence cleanup beyond the line `Evidence status: closed` an orchestrator writes by hand? | the automatic marker and the waves root | Root 2's P1 (Review Cycle writes `Evidence status: closed` into its evidence run's state file when a cycle ends) and P3 (`~/.local/share/plumbrule/waves`, the default records root of `wave_driver.py`, is covered by the same list/prune command) join 16.7.0 through one new operator-findings source report admitted as a further root of this cycle before its first guide is committed. Root 2's P2 (a pointer file at the evidence root) is not taken. | Mateusz (selected "Auto-marker w review-cycle" and "Także ~/.local/share/plumbrule/waves") | approved |

## Handoff
- Source: `operator answers in session, 2026-10-23`
- Scope: none — this register decides no finding; G-73 admits two proposals as new source findings to be authored
- State: `reviewed`
- Evidence: `d92a3953`
- Next: `/operator-brief` for the G-73 source report, then `/impl-guide docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md low --goal` over every root
