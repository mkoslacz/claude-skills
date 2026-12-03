# Operator decisions — the toolkit-repair skill: name, trigger, consumer side, refusal contract, replay depth, refusal-fix cell, family, attempt-identity module and the 2026-10-09 open items

**Generated:** 2026-12-03 14:40:00
**Source:** Mateusz's answers of 2026-12-03 to the open questions 1–9 of the toolkit-repair specification, "D1-A, D2-A, D3-A, D4-A, D5- A, D6-A, D7-A, D8-A, D9-A", sent with his question whether the plan addresses all three reasons consumers end up on rare paths and the fixing of whole classes of defects, and relayed by the coordinator's brief `…/c30-next-20261116/repair-skill/promote-brief.md`. `D5- A` is not an exact code; it is recorded as the coordinator's continuous-mode default A, which matches his evident intent, for his review.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `b5cefbd5881cc82d3bfc592c2c23566831355cdd`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-444-D1 | toolkit-repair: what is the skill called? | A: `toolkit-repair`, not `fix-toolkit` or `consumer-defects`; the working title `plumbrule-self-changes` was a placeholder | `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-02` and its cycle | Mateusz | approved |
| G-444-D2 | Does the trigger include toolkit defects found while delivering? | A: yes, the same route as a consumer report | `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-02` and `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-07` | Mateusz | approved |
| G-444-D3 | Consumer side: what does a consumer session do when a canonical step refuses and no lawful route is named? | A: stop that branch and report it (P3); continuous mode's "or skips the step it blocks" is replaced (P4) | `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-02` | Mateusz | approved |
| G-444-D4 | How far does the refusal contract reach? | A: every chain-step refusal names its lawful next step, under a census test, phased by consumer hits (P5) | `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03` | Mateusz | approved |
| G-444-D5 | How deep does the pre-release replay on the consumer copy go (G-435 D2-A)? | A: every unprotected step; stop before a paid protected owner and read `resume` and `observe` on the committed bytes | `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-06` | coordinator under continuous mode, for Mateusz's review (typed `D5- A`) | approved |
| G-444-D6 | What is the G-435 D1-A cell when the fix is a refusal? | A: the consumer's shape through the lawful route the refusal now names, to `cycle_complete`, with the refused variant as the cell's negative control (P11) | `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-06` | Mateusz | approved |
| G-444-D7 | Which family does the skill join? | A: `delivery`, with a `gaps` reason, as `add-to-cycle` does (P13) | `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-02` | Mateusz | approved |
| G-444-D8 | Where does the attempt-identity module live? | A: a new `tools/attempt_identity.py`, claimed in an existing step-table row of `review-cycle/SKILL.md` byte-neutrally, as G-429-Q1 did | `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01`, first in the queue under G-435-Q3 | Mateusz | approved |
| G-444-D9 | The 2026-10-09 open items (IMPL-1, IMPL-8, IMPL-9 with IMPL-17, IMPL-10, IMPL-11, IMPL-12, IMPL-14, IMPL-15, IMPL-16) | A: one scoped pragmatic review files them all | `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-07` | Mateusz | approved |
| G-444-P17 | Does the plan remove the first reason consumers walk rare paths (a step admits work a later step refuses after commit)? | Coordinator default: P17 admission parity — every refusal of committed lifecycle bytes is either mirrored before the commit or names a lawful correction route, classified in the same census as P5, phased by consumer hits; added in answer to Mateusz's question "Czy ten plan to zaadresuje?" | `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03` | coordinator under continuous mode, for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/operator-findings-20261203-1439-toolkit-repair.md`
- Scope: none
- State: `reviewed`
- Evidence: `b5cefbd5881cc82d3bfc592c2c23566831355cdd`
- Next: `none`
