# Operator decisions — 16.9.0: admitting the second guide (v23–v30)

**Generated:** 2026-10-28 09:30:00
**Source:** `docs/audits/pragmatic-review-report-v30.md` (commit `cbd711f07502e8e2af6e225719ad33cefff755b6`), beside `docs/audits/operator-decisions-20261027-1335-v23-lane-reversal-and-queue.md` (Q-01), `docs/audits/operator-decisions-20261027-1945-v24-v28-queue.md` (Q-02) and `docs/audits/operator-decisions-20261028-0500-v29-measure-only-retain.md` (Q-03).
- Mateusz, in this session on 2026-10-28: "to przygotuj już karty do implementacji jak tam idzie ten outcome w tle".
- Standing rule, carried verbatim in this session's launch prompt: "nie pytaj tylko działaj".

**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `cbd711f07502e8e2af6e225719ad33cefff755b6`

## Context

The first guide of the 16.9.0 Review Cycle (`docs/impl-guides/review-cycle-delivery-20261027-1057.md`) is complete: `round_close.py resume` reports `cycle_complete: true` after the closing outcome `docs/audits/outcome-review-pragmatic-review-report-v22-20261028-0727.md` (19 of 19 achieved). The index is empty, so Q-01, Q-02 and Q-03 re-test as admitted. v30 was written after Q-02 and needs its own admission row.

The second guide's planner packed sixteen cards into one wave of two agents. The cap of twelve cards per agent could not hold. `tests/test_worker_terminal_record.py` imports `tests/test_runtime_execution_contract.py` at module scope, so the v25 `CR-01` card (first wave, at Litoralul's request) and the v28 `CR-01` card share an agent, and the smallest legal agent holds fourteen cards. A two-wave layout keeps fourteen cards in one agent and adds a wave.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| Q-04 | When does v30 (`CR-01`, `CR-02`) enter 16.9.0? | admitted now, as one more ordered root of the second guide | The Q-02 route: one guide over v23–v30, standard cards under X-06, independent verification and outcome. 16.9.0 is not released before it is delivered. | Mateusz (in session, 2026-10-28, quoted above) | approved |
| G-120 | Accept one agent of fifteen cards in the second guide's only wave, above the twelve-card cap? | yes — one wave, fifteen cards for Agent 1 | The cap bounds one agent's serial run. Here a test-import relation forces at least fourteen cards together, and a second wave adds a close without shortening that run. Agent 1 runs v25 `CR-01` first. | Mateusz (standing instruction; recommended option taken by the coordinator) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-28`
- Scope: none — this register closes no finding; Q-04 admits v30 and G-120 accepts one agent above the cap
- State: `reviewed`
- Evidence: `cbd711f07502e8e2af6e225719ad33cefff755b6`
- Next: commit the second guide's package and launch its wave
