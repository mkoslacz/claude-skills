# Operator decisions — pragmatic review v112: hook-trust routes for IV-01

**Generated:** 2026-11-27 01:05:36
**Source:** the standing G-162 and G-175 and Mateusz's continuous mode ("ide spac wiec pracuj w trybie ciaglym"); coordinator defaults, for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `357a34589c966a9e90c408282709daf147cd4bec`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-322 | Route for `docs/audits/pragmatic-review-report-v112.md#CR-01` (setup.sh +3/−1 plus an added-only test; `inline_repair_bound` returns `None`) | admitted into 16.12.29 as an inline repair (G-64 admission taken by default) | the commit below and its `landed` row | coordinator under G-162 in continuous mode; for Mateusz's review | approved |
| G-323 | Route for `docs/audits/pragmatic-review-report-v112.md#CR-02` and for `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261126-2335.md#IV-01` | CR-02 stays open and is queued for the unattended-start cycle's next round boundary (a card: `--disable hooks` on the Codex guardian spawn). IV-01's cycle-launch half is Mateusz's one attended trust act (v112 Q4: `/hooks` in an attended `codex`, then the `hooks.state` read-back); automatic trust (route b) is not admitted, under `fc996608`'s rule. Repair round 2 waits for that act | no card written and no round admitted by this row | coordinator in continuous mode; Mateusz's answer pending | proposed |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v112.md#CR-01` | landed | coordinator under G-162 (G-322) | landed (G-322): setup prints the Codex `/hooks` reminder only after it writes `hooks.json` | a second Codex apply that writes no hook again prints the reminder | `357a34589c966a9e90c408282709daf147cd4bec` | From the repository root run `python3 -m unittest tests.test_brain_memory_setup_contract.BrainMemorySetupContractTests.test_a_second_codex_apply_that_writes_no_hook_drops_the_hooks_reminder` — an exact structural reading: unittest's own result line | At `357a34589c966a9e90c408282709daf147cd4bec^`: `FAILED (errors=1)` (the test is absent). At `357a34589c966a9e90c408282709daf147cd4bec`: `OK` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v112.md`
- Scope: `docs/audits/pragmatic-review-report-v112.md#CR-01`, `docs/audits/pragmatic-review-report-v112.md#CR-02`
- State: `reviewed`
- Evidence: `357a34589c966a9e90c408282709daf147cd4bec`
- Next: `none`
