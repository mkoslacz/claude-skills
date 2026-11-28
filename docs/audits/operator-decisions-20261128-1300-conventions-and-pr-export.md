# Operator decisions — conventions up front and clean PR export: Mateusz's answers and the promotion's defaults

**Generated:** 2026-11-28 13:00:25
**Source:** Mateusz's answers in this coordinator session on 2026-11-28 to two /guide-me walkthroughs, quoted verbatim per row; the source report `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `f6d3508416782705d8b88335e3a2624a738de63d`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-365 | Close the two convention gaps (writers get convention fit before writing; impl-verify judges intent-revealing names, new unnamed inline values and unshared repeats per card)? | "D1-A": yes, as a separate toolkit cycle after the queue | `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-01`, `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-02` | Mateusz | approved |
| G-366 | Add a skill and a read-only tool that prepare a clean PR for a company repository (cut Plumbrule paths derived from the toolkit's readers, local clean branch, leak scan, push only on command, never force)? | "D2-A": yes | `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-03` | Mateusz | approved |
| G-367 | The promotion's open questions (thirteen defaults: the worker-protocol sentence instead of start-impl; a two-pass re-record; readability as convention-fit check 4 with its exemptions; names `pr-export` / `tools/pr_export.py`; plan/build semantics; one squashed commit per build and fast-forward `--update`; cut rules for both roots; the four leak kinds and the exit-2 refusals; push printed, run only on command; registration; severities medium, floor low); P1–P6 not promoted | the recommended defaults as written in the source report | `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md` | coordinator in continuous mode; for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `f6d3508416782705d8b88335e3a2624a738de63d`
- Next: `none`
