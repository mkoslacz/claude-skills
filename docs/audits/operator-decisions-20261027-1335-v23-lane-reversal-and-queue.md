# Operator decisions — 16.9.0: per-wave integration lane reversal and the v23 queue

**Generated:** 2026-10-27 13:35:00
**Source:** `docs/audits/pragmatic-review-report-v23.md` (commit `50559235`).
- Mateusz, in this session on 2026-10-27: "a co z tym aby pełne gaty puszczać nie po fali implementacji tylko po wszystkich falach, to bez sensu chyba". He then confirmed the removal: "tak, dopisz i zrób".
- When the coordinator proposed delivering v23 as direct commits, he answered: "no ale chyba o to chodzi zeby dodac papierologie aby nie zepsuc toolkitu, to dodaj to do fali 2 czy cos".

**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `50559235`

## Context

The 16.9.0 Review Cycle (`docs/impl-guides/review-cycle-delivery-20261027-1057.md`) is in phase `implement`: wave 1 of `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md` is integrated (`8190ee8c`), and wave 2 is not yet prepared. The index is empty.

v23 adds four findings after the guide was committed. A committed guide's card set is closed, so the cards cannot join wave 2. `/add-to-cycle` read the index (empty) and the phase (`implement`), and selected **queue**: the scope stays outside this guide and is admitted at the next round boundary.

v23 is delivered through its own guide with the full card, implementation-report, independent-verification and outcome route, before 16.9.0 is released. The direct-commit `landed` route was proposed and declined by the operator, so it is not used for v23.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-116 | v23 `CR-04`: remove the per-wave integration lane, reversing 16.5.0's B-03 (`OP-07`/`OP-08`)? | yes — remove it | `CR-04` as proposed. A non-final `close-round` runs no `clone` and no `integration-lane`, and the full gate stays only in `close-round --final`. No opt-in flag. | Mateusz (in session, 2026-10-27, quoted above) | approved |
| Q-01 | When does v23 (`CR-01`..`CR-04`) enter 16.9.0? | queued — admitted at the next round boundary of the 16.9.0 cycle | Re-test at each round boundary: `git diff --cached --name-only` prints nothing, and `round_close.py resume` for this cycle reports phase `success` or `blocked`. Then run `/impl-guide docs/audits/pragmatic-review-report-v23.md low --goal` as v23's own guide, delivered through cards (standard and economy cards under X-06), with independent verification and outcome. Until then the default holds: v23's scope stays outside the running guide. 16.9.0 is not released before v23 is delivered. | Mateusz (in session, 2026-10-27, quoted above) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-27`
- Scope: none — this register closes no finding; G-116 answers the v23 lane question and Q-01 queues v23
- State: `reviewed`
- Evidence: `50559235`
- Next: prepare wave 2 of `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md`; at the round boundary, re-test Q-01
