# Operator decisions — two reporting-gap refs closed as won't-do

*claude-skills v5.9.0*

The 2140 dual-guide round closed with ten open refs. Reviewing them, the operator confirmed exactly
these two as won't-do, in this conversation, and no others: two `💡 low` reporting gaps inside an
artifact the immutability guard forbids repairing.

The distinction that made both the same decision: **neither names work that would change the
toolkit's behaviour.** Each names a state of the record, in a committed report that can never be
edited, so a card could only assert that some *later* artifact says what this one omitted — the
class `outcome-review/SKILL.md` documents as a defect of the finding rather than of the
implementation.

The operator's framing, which is the reason these are rejections rather than deferrals: *"aby
domknąć wersję i zacząć używać a nie poprawiać bez znaczącego improvu w nieskończoność"*.

## The third ref the operator asked to close, and why no row appears for it

The operator also directed that
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-01`
be closed as won't-do. **The checker refused it**, and the refusal is correct:

```
ERROR: docs/audits/operator-decisions-20260804-0832.md: decision on …-2053.md#IV-01 conflicts
with …-2140.md#IMPL-1, …-2140.md#IMPL-4; a rejection closes only work no active guide plans
```

That ref is the `**Source:**` of two cards in the 2140 Guide B. `IMPL-1` is independently
`verified`; `IMPL-4`, the round-integration card, is `partial` over a reporting gap in an immutable
artifact — the same gap the second row below rejects. So the finding cannot be rejected (a guide
planned it), and it cannot be verified either, because the DoD bullet `IMPL-4` misses names text
that must appear in a committed report no one may edit.

No row is written, the ref stays open, and the deadlock is recorded as a finding in
`docs/audits/operator-findings-20260804-0832.md` rather than worked around here. This is the
enforcement `IMPL-1` shipped, doing its job on its first real use against its own author.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-01` | rejected | Mateusz Koślacz | The gate block was run in full and was green; the finding is that Guide B's implementation report did not *name* the Node block's status among its recorded commands. The status itself is recorded for the round in the sibling report's Handoff Evidence, and the Node block was genuinely not required — `git diff d68dbf6..ab66266` touches no path under `design-prototype/`. Both reports are committed and immutable, so no repair is legal; a card could only assert that a later artifact says what this one omitted. | An implementation report omits a gate-block result whose substance was *not* independently confirmed elsewhere, so the omission hides an unrun gate rather than an unnamed one. |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-02` | rejected | Mateusz Koślacz | A cross-reference in an immutable report points at a section that lives in the concurrent guide's report rather than its own. The target exists and is committed; only the pointer's wording is wrong, and the artifact carrying it can never be edited. The reusable half of the lesson — cite a sibling report by path, never by "below" — is worth keeping, but it belongs in a convention, not in a card that re-states a broken pointer. | Two guides again share one integration pass and the shared record cannot be located from either report by path. |

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-verify-report-20260804-0030.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-01`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-02`
- State: `decided`
- Evidence: `operator-confirmed in this conversation on 2026-08-04; two refs rejected, no card planned for either by any active guide; a third the operator directed was refused by the checker (a guide plans it) and is recorded as a finding instead; measured open count 10 before, 8 after`
- Next: `none — these two refs are closed; the remaining open work is carded by the 20260804-0832 guide`
