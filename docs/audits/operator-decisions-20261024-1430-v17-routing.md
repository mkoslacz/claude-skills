# Operator decisions — 16.7.0 cycle: routing pragmatic review v17 into this release

**Generated:** 2026-10-24 14:30:00
**Source:** Mateusz's rule for this cycle (verbatim, 2026-10-23): "naprawiając znalezione po drodze nowe problemy od razu odsiewając je przez pragmatic review i dodając przez add to cycle"; standing instruction "nie pytaj tylko działaj"; `docs/audits/pragmatic-review-report-v17.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `a5d698a6`

## Context

The first guide's `wave_driver.py launch-verify` stopped at `before-verifier`: `card IMPL-6 is attributed to more than one writer … sequential delivery before the next writer base is unproven`. Pragmatic review v17 found the cause in `tools/round_evidence.py` `_writer_precedes`: wave 2's per-card close admitted IMPL-6 ahead of IMPL-5 (refused at that pass), so the two cards' cherry-picks of shared files landed in reverse order and both delta proofs refused, although every byte of the earlier writer is present before the re-delivery's base. The fix replaces both proofs with one reading — some commit on the ancestry path from the earlier base to the later base holds exactly the earlier writer's final entry for every path it produced. The file is wave 2 Agent 2's card file (IMPL-3/IMPL-5), whose redispatch is spent; the defect blocks the protected verification.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-93 | How does pragmatic review v17's finding enter 16.7.0? | by one integration-owner commit before the protected verification, closed `landed` at that commit | `docs/audits/pragmatic-review-report-v17.md#CR-01`: v17's patch (`tools/round_evidence.py` +13/−51, `tests/test_round_evidence.py`) is committed by the integration owner through `lifecycle_gate_dispatch.py --commit-index` after the implementation report and before `launch-verify`, which names both paths with `--integration-path` and `--integration-repair`. The IMPL-15 tests that admitted a writer "picked twice" or "out of order" are replaced by the reorder fixture and a control that refuses a writer whose bytes never all coexist at one commit. It closes by a `landed` row whose reading is v17's own `Read how` at that commit. | Mateusz (cycle rule quoted above; standing instruction; G-83, G-86, G-89, G-91 precedent) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: none — this register decides no finding; G-93 routes v17's finding into this cycle's delivery
- State: `reviewed`
- Evidence: `a5d698a6`; `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/v17/`
- Next: `lifecycle_gate_dispatch.py --commit-index` for v17's patch, then `wave_driver.py launch-verify`
