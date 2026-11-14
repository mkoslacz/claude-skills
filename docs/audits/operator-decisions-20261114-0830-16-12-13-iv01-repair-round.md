# Operator decisions — 16.12.13 repairs IV-01 in a second round before release

**Generated:** 2026-11-14 08:30:00
**Source:** Mateusz's answer in this session's chat on 2026-11-14 through AskUserQuestion, quoted verbatim: "Repair round for IV-01 first"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `7414b709d4784fe50bb21b5afea5873d1cf3dfa4`

## Context

The 16.12.13 round-1 verification `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md` verified IMPL-1 (v83 CR-01) and emitted `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md#IV-01` (💡 low): `tools/report_preflight.py` `wave_gate_status_errors` reads agent entries' cards without the bound-entry table, so a selective-repair report on the spa-24 guide marking `wave 2: not attempted` is refused at preflight. Its prototype fix (+5 lines in two hunks) is outside `references/inline-repair.md`'s bound. The operator was asked whether to release 16.12.13 now with IV-01 open, repair it first, or reject it.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-230 | Route for `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md#IV-01` before the 16.12.13 release | repair round first: one direct target-IV replan guide carding IV-01, delivered and verified in round 2, then one 16.12.13 release with v83 CR-01 and IV-01 | `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md#IV-01` only | Mateusz ("Repair round for IV-01 first", 2026-11-14) | approved |

## Handoff
- Source: `Mateusz's answer of 2026-11-14 in this session's chat`
- Scope: none — this register decides no finding; it routes the round-1 target IV to a repair round
- State: `reviewed`
- Evidence: `7414b709d4784fe50bb21b5afea5873d1cf3dfa4`
- Next: `/impl-guide docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md low`
