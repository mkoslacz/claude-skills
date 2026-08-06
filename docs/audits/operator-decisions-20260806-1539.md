# Operator decisions — the three rejections proposed by the Scope B guide

**Toolkit version:** 6.0.1
**Generated:** 2026-08-06 15:39
**Source:** operator confirmation in conversation, 2026-08-06
**Proposed by:** `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md`

`docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md` proposed three
rejections with a reason and a `Revisit when` trigger each, and planned no card for any of them. The
operator confirmed all three in conversation. The rows below are that confirmation; this report is the
conversation identity, unique per round and immutable.

All three clear the rule that a rejection closes only work no active guide plans: none of the three is
carried by a card in that guide or in any other.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#IV-09` | rejected | operator | the finding's own measurement is that none of the three template-owned external scripts references any `rp-*` class, so the blind spot is empty; the limit matches `IMPL-6`'s declared scope rather than falling short of it, and widening the sweep guards a call site that does not exist | any `rp-*` class token appears in `proto-comments.js`, `proto-discussion.js` or `proto-tools.js` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#IV-10` | rejected | operator | both probes ran at the same commit against the same tree state and are recorded in the same table, so the property is not in doubt; the row that would be repaired lives in a committed immutable report no tree change can reach, leaving only a general instruction with no defect behind it | a second round records a card's required probe under a sibling card without cross-referencing it, making the practice a pattern rather than one instance |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#IV-11` | rejected | operator | the finding's own analysis concludes the outcome is substantively correct — the +78 B is sibling card `IMPL-5`'s legitimate change to a file on `delivery`'s mandatory path, `measured_max_skill` stayed `start-impl`, and the fixture's rationale attributes the move correctly; its recommendation opens "No corrective action needed on the shipped tree" | a DoD bullet pinning a shared cross-card invariant causes an actual hand-back or a wrong outcome, rather than a literal-reading discrepancy resolved correctly at integration |

## Handoff
- Source: `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md`
- Scope: `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#{IV-09,IV-10,IV-11}`
- State: `reviewed`
- Evidence: `5b21317` — operator confirmation in conversation; no active guide plans any of the three
- Next: `none`
