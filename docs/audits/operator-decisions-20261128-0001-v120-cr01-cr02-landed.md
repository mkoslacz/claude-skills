# Operator decisions — v120 CR-01 and CR-02 admitted into the 16.12.32 hotfix, repaired inline and closed landed

**Generated:** 2026-11-28 00:01:40
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review. Reported by the NOP consumer cycle `cr-v4-cycle`, blocked on it at 16.12.31; the hotfix ships both.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `da5491847473ef8824ea36d806af344f4a8af3ea`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-359 | Route for `docs/audits/pragmatic-review-report-v120.md#CR-01` | admitted into the 16.12.32 hotfix, repaired inline (inside the bound: `references/review-cycle-phase-contract.py` +3/−1 plus an adds-only test) and closed `landed` | the commit below and its `landed` row | coordinator under G-162 and G-175 | approved |
| G-360 | Route for `docs/audits/pragmatic-review-report-v120.md#CR-02` | admitted into the 16.12.32 hotfix, repaired inline (inside the bound: `references/review-cycle-phase-contract.py` +2/−0 plus an adds-only test) and closed `landed` | the commit below and its `landed` row | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v120.md#CR-01` | landed | coordinator under G-162 (G-359) | landed (G-359): a target-IV replan's carry projection subtracts the held below-floor IVs, as the head's own acceptance filed them; an omitted at-floor carried IV still refuses | a head carrying a held below-floor IV again blocks its replan | `d28a19d16b913bd31496df09e214ec02a6ff83ae` | `python3 -m unittest tests.test_review_cycle_phase_contract.BelowFloorIvTests.test_a_replan_reads_a_carried_below_floor_row_as_its_head_did` from the repository root; the observable is unittest's own result line, an exact structural reading | At `d28a19d16b913bd31496df09e214ec02a6ff83ae^`: `FAILED (errors=1)` (the test is absent). At `d28a19d16b913bd31496df09e214ec02a6ff83ae`: `OK` (the inline commit's targeted gate, `Ran 1261 tests in 135.5s across 30 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v120.md#CR-02` | landed | coordinator under G-162 (G-360) | landed (G-360): a held below-floor IV that a verification keeps as target work (a downgrade) leaves the held set, so observe can name it | a downgrade-promoted IV is again both held and required | `da5491847473ef8824ea36d806af344f4a8af3ea` | `python3 -m unittest tests.test_review_cycle_phase_contract.BelowFloorIvTests.test_a_held_low_iv_a_later_downgrade_names_leaves_the_held_set` from the repository root; the observable is unittest's own result line, an exact structural reading | At `da5491847473ef8824ea36d806af344f4a8af3ea^`: `FAILED (errors=1)` (the test is absent). At `da5491847473ef8824ea36d806af344f4a8af3ea`: `OK` (the inline commit's targeted gate, `Ran 1262 tests in 134.6s across 30 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v120.md`
- Scope: `docs/audits/pragmatic-review-report-v120.md#CR-01`, `docs/audits/pragmatic-review-report-v120.md#CR-02`
- State: `reviewed`
- Evidence: `d28a19d16b913bd31496df09e214ec02a6ff83ae`, `da5491847473ef8824ea36d806af344f4a8af3ea`
- Next: `none`
