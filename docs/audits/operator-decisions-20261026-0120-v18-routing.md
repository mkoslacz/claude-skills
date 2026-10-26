# Operator decisions — 16.8.0 cycle: routing pragmatic review v18 into this release

**Generated:** 2026-10-26 01:20:00
**Source:** Mateusz's mandate for this cycle (verbatim, 2026-10-25): "uruchom nową sesję claude code opus 5.5 high, bypass permissions i remote controllktóra zrobi 16.8.0 zgodnie z zakresem powyżej, za pomocą review cycle delegując standard i niżej do luny i będzie przyjmować nowe zgłoszenia tak jak ta (pragmatic review i add to cycle)"; standing instruction "nie pytaj tylko działaj"; `docs/audits/pragmatic-review-report-v18.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `38262297`

## Context

The first guide's wave 1 `close-round --final` stopped at its full gate with one failure, `tests.test_brain_memory_contract`'s bounded-retrieval test, which began failing on 2026-10-26 on every tree because its fixture notes are dated 2026-09-10 and it inherits the 45-day freshness default. Pragmatic review v18 removes the wall clock from the test's input by passing the CLI's own `--stale-days` bound to both calls. The file is no card's file in this guide, and the defect blocks the wave close and the release gate; the cut-off G-64 has not started (no protected verification is launched).

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-103 | How does pragmatic review v18's finding enter 16.8.0? | admitted by add-to-cycle: one integration-owner commit before the wave 1 close is rerun, closed `landed` at that commit | `docs/audits/pragmatic-review-report-v18.md#CR-01`: v18's patch (`tests/test_brain_memory_contract.py`, +5 lines, no production change) is committed by the integration owner through `lifecycle_gate_dispatch.py --commit-index` after the corpus-sweep reader `tests.test_lightweight_contract` passed on the patched tree, then the wave 1 `close-round --final` is rerun. It closes by a `landed` row whose reading is v18's own `Read how` at that commit. | Mateusz (mandate quoted above; standing instruction; 16.7.0 G-83, G-86, G-89, G-91, G-93 precedent) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-25`
- Scope: none — this register decides no finding; G-103 routes v18's finding into this cycle's delivery
- State: `reviewed`
- Evidence: `38262297`; `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v18/`
- Next: `lifecycle_gate_dispatch.py --commit-index` for v18's patch, then `wave_driver.py close-round 1 attempt1-wave1 --final`
