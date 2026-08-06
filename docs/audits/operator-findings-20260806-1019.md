# Operator Findings — the re-measurement closure path is documented nowhere a skill reads

**Toolkit version:** 6.0.1
**Generated:** 2026-08-06 10:19:00
**Commit:** `a3cc30e` — docs: re-measurement closes the three partial cards — 19/19 verified, 92/92 DoD
**Source:** operator request, stated in conversation on 2026-08-06
**Reviewer:** Claude (impl-guide skill, Step 1.1 — a conversation item is persisted before it is planned)

## Why this report exists

`impl-guide` may not bind a card to a finding that does not exist, and the checker refuses a card
with no exact source reference. The operator raised one actionable item directly in conversation
rather than through a review, so it is written down here first, with its own stable ID, and planned
from this file like any other finding. One item, one row — nothing is summarised into it.

## Findings

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| OP-01 | Process gap | ⚠️ med. | operator | `impl-verify/SKILL.md`, `review-cycle/SKILL.md` | `CLAUDE.md` documents a short closure path for a card that came out `partial` for a reason a later commit repaired: run `impl-verify` on the **original** guide a second time, re-measuring that card's own DoD against the current tree. It writes a new minute-stamped report, never an edit of the earlier one, and never a decision row — `discharged` would not authorise a card that can still converge. The path is measured working: it closed `IMPL-1`, `IMPL-6` and `IMPL-7` in `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-1005.md`, moving the open set 191 → 190. **No skill knows about it.** `grep -c "re-measur" impl-verify/SKILL.md review-cycle/SKILL.md` returns `0` and `0`, so `impl-verify` documents only the first-verification case, and `review-cycle`'s `delivery` pipeline loops `/impl-guide → /start-impl → /impl-verify → /outcome-review` unconditionally. A goal loop whose only open work is three convergeable `partial` cards therefore pays for a whole planning round, a whole implementation round and a whole new guide to reach a measurement it could have taken directly | Add the branch to both skills, and make the branch state its own boundary in both: re-measurement closes a card that **can still converge**; a finding no card plans, and a card that `failed` on a blocker, still need a new guide. Guard the addition with a contract assertion that reads both files and fails when either states the branch without its boundary — text that ships with no guard is the weakest shape `CLAUDE.md` names |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260806-1019.md#OP-01` | whether `impl-verify` and `review-cycle` name the re-measurement branch in their own instructions, and whether any test pins it | `grep -c "re-measur" impl-verify/SKILL.md review-cycle/SKILL.md`, then `grep -rn "re-measur" tests/` | `impl-verify/SKILL.md:0` and `review-cycle/SKILL.md:0`; the `tests/` sweep returns no hit either — measured at `a3cc30e`. `review-cycle/SKILL.md:100-103` states the `delivery` pipeline as the unconditional four-step chain `/impl-guide → /start-impl → /impl-verify → /outcome-review` with no branch of any kind |

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `uncommitted` — measured at `a3cc30e`; `grep -c "re-measur" impl-verify/SKILL.md review-cycle/SKILL.md` → `0`, `0`
- Next: `/start-impl docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025.md`
