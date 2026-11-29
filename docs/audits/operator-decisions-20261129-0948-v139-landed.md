# Operator decisions — v139 admitted into the 16.12.45 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 09:48:14
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Found by the v138 reviewer from the NOP consumer's v5r2-w19 handover.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `e88e11134fc763c395265661d52b88c6235bf580`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-389 | Route for `docs/audits/pragmatic-review-report-v139.md#CR-01` | admitted into the 16.12.45 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 4532 tests in 214.9s across 70 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v139.md#CR-01` | landed | coordinator under G-162 (G-389) | landed (G-389): the final close of a multi-wave repair attempt hands launch-verify every wave's collection in wave order, derived from the attempt's own run records, or names every earlier wave when a run is missing | a repair round's final handover again hands over only its own collection | `e88e11134fc763c395265661d52b88c6235bf580` | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_a_repair_round_s_final_handover_hands_each_wave_s_collection_in_wave_order` from the repository root; the observable is unittest's own result line, an exact structural reading | At `e88e11134fc763c395265661d52b88c6235bf580^`: `FAILED (errors=1)` (tests absent). At `e88e11134fc763c395265661d52b88c6235bf580`: `OK` (the P1 commit's targeted gate, `Ran 4532 tests in 214.9s across 70 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v139.md`
- Scope: `docs/audits/pragmatic-review-report-v139.md#CR-01`
- State: `reviewed`
- Evidence: `e88e11134fc763c395265661d52b88c6235bf580`
- Next: `none`
