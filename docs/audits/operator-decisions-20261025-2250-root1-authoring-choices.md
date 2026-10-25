# Operator decisions — 16.8.0 root 1 authoring choices

**Generated:** 2026-10-25 22:50:00
**Source:** the open questions and proposal of the root 1 specification `docs/specs/eff-decision-closure-and-refused-workstream-20261025-2217.md` (commit `b590e9e1`), each answered with its recommended option under Mateusz's standing instruction "nie pytaj tylko działaj" (carried verbatim in this session's launch prompt, SHA-256 `26bfb80669c3acf75627b045f7147c01f57791f3e7269cb90a0d86703affe933`) and his rule "Bez efektu produkcyjnego nie ma zmiany"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `0464327b349b117e332b380ed258e08a616b406b`

## Context

Root 1 of the 16.8.0 cycle is `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md` (OP-01 EFF decision closure, OP-02 a wholly refused delegated workstream, OP-03 receiptless `blocked` cards, reported by asystent-2 before planning). Its specification left four questions and one proposal; the coordinator took the recommended option for each.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-98 | Is "this cycle itself reaches `cycle_complete: true`" OP-01's expected effect? | no — it is this cycle's own `floor met` acceptance | OP-01's expected effect stays the three-arm replay of the 16.7.0 chain; this cycle's own `round_close.py resume` reaching `cycle_complete: true` is the cycle's terminator and a production observation recorded in OP-01's card and the closing ledger, never a fabricated emission value | Mateusz (standing instruction; recommended option taken by the coordinator) | approved |
| G-99 | When does a committed decision row close a queued `EFF-nn`? | under the held target-IV rule unchanged | An EFF closed by a `rejected`, `discharged` or `landed` row leaves the effect queue at the first observation that omits it, read from a decision report already committed when that observation was first written, through the existing decision-closure reader; no second mechanism; a decision committed after the last observation closes nothing until the next observation; an EFF with no row, or with a row the canonical reader refuses, stays pending | Mateusz (standing instruction; recommended option taken by the coordinator) | approved |
| G-100 | Which of OP-02's two admitted routes is delivered? | `close` derives the card selection itself when `--cards` is absent | `wave_driver.py close` / `close-round` without `--cards` drops a wholly refused delegated workstream's capture and selects the remaining workstreams' cards, records the refused cards as not admitted, and reaches `collect` ok (status `partial`); OP-02's reading still admits either route | Mateusz (standing instruction; recommended option taken by the coordinator) | approved |
| G-101 | Where does OP-01's `--outcome-accounting` input live? | a byte copy in this cycle's evidence root | `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/inputs/outcome-accounting-16.7.0.json`, SHA-256 equal to the 16.7.0 original, so pruning the closable 16.7.0 evidence root cannot destroy OP-01's reading | Mateusz (standing instruction; recommended option taken by the coordinator) | approved |
| G-102 | Admit proposal P1 (a workstream admitted only for a measure-only card while a sibling card is refused after committing bytes)? | no — defer | Not carded in 16.8.0: no consumer has met the shape and there is no production effect; it enters through `/pragmatic-review` → `/add-to-cycle` the first time a consumer meets it | Mateusz (standing instruction "Bez efektu produkcyjnego nie ma zmiany"; recommended option taken by the coordinator) | approved |

## Handoff
- Source: `docs/specs/eff-decision-closure-and-refused-workstream-20261025-2217.md`
- Scope: none — this register decides no finding; it binds how root 1's cards are planned
- State: `reviewed`
- Evidence: `0464327b349b117e332b380ed258e08a616b406b`
- Next: `/impl-guide docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md low --goal`
