# Operator decisions — v90: CR-02 repaired inline and closed landed, CR-01 admitted into 16.12.16

**Generated:** 2026-11-16 09:20:00
**Source:** Mateusz's instruction in this session's chat on 2026-11-16, quoted verbatim: "rob ten pragmatic review", applied with the standing instructions G-162 and G-175 by the coordinator; for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `f5a5c343ea157707ef01ebd4acbf65fc7ca2978c`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-254 | Route for `docs/audits/pragmatic-review-report-v90.md#CR-02` | repaired inline (the review measured it inside the bound: byte-neutral protocol sentence plus one adds-only test) and closed `landed` | the commit below and its `landed` row | coordinator under G-162; for Mateusz's review | approved |
| G-255 | Route for `docs/audits/pragmatic-review-report-v90.md#CR-01` | admitted into the next patch version, 16.12.16, through the full route (guide, wave, close-round, verification, closing outcome); not inline (+41 lines in `tools/wave_driver.py`) | CR-01 only | coordinator under G-162 and G-175; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v90.md#CR-02` | landed | coordinator under G-162 (G-254) | landed (G-254): `references/worker-execution-protocol.md` Step 4 tells a worker to block on a backgrounded command with a foreground `until` wait and never end its turn while it runs; `DetachedLaunchBoundaryTests.test_the_protocol_blocks_in_the_foreground_and_keeps_the_turn` pins the clause | a protected owner again ends its turn waiting on a background reading | `f5a5c343ea157707ef01ebd4acbf65fc7ca2978c` | `python3 -m unittest tests.test_skill_behaviour.DetachedLaunchBoundaryTests.test_the_protocol_blocks_in_the_foreground_and_keeps_the_turn` from the repository root; the observable is unittest's own result line, an exact structural reading | At `f5a5c343ea157707ef01ebd4acbf65fc7ca2978c^`: `FAILED (errors=1)` (the test is absent). At `f5a5c343ea157707ef01ebd4acbf65fc7ca2978c`: `OK` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v90.md`
- Scope: `docs/audits/pragmatic-review-report-v90.md#CR-02`
- State: `reviewed`
- Evidence: `f5a5c343ea157707ef01ebd4acbf65fc7ca2978c`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v90.md low --goal`
