# Operator decisions — the 16.12.29 hook-and-interpreter package: its own package, and IMPL-1 parked

**Generated:** 2026-11-27 04:36:15
**Source:** the standing G-162 and G-175 and Mateusz's continuous mode; coordinator defaults, for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `430ca5ce4cb1d9aa2c074dc17bb1cd96b441bd96`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-326 | Where do `docs/audits/pragmatic-review-report-v112.md#CR-02` and `docs/audits/pragmatic-review-report-v113.md#CR-01` get carded, given G-323 queued the first for the unattended-start package's round boundary and G-324 the second for the next 16.12.29 package boundary | one 16.12.29 package of their own, `docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340.md` (parent `docs/impl-guides/review-cycle-delivery-20261127-0340.md`), so both reach the single 16.12.29 release without waiting for the unattended-start repair round, which is parked on Mateusz's Codex `/hooks` trust | this package's two cards only; no other package's card, Definition of Done or Goal doc changes | coordinator in continuous mode; Mateusz's answer pending | proposed |
| G-327 | `docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340.md#IMPL-1` `**Decision needed:**` — when may its commit land, given its two argv tokens make the unattended-start package's IMPL-2 reading `OP-02g` print `'launcher': False` while that package's IMPL-2 Definition of Done and Goal doc BC-2 require `True` | (A) until Mateusz answers: IMPL-1 stays parked, the wave is prepared with `--cards IMPL-2`, the initial implementation report records IMPL-1 `blocked` naming this row, and later rounds park it with `round_evidence.py repair-preflight --parked` this row; (B) or (C) only on Mateusz's answer | IMPL-2 proceeds; IMPL-1 writes nothing | coordinator in continuous mode; Mateusz's answer pending | proposed |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v112.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `430ca5ce4cb1d9aa2c074dc17bb1cd96b441bd96`
- Next: `none`
