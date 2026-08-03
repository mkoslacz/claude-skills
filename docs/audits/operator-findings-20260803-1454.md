# Operator findings — a decided-against finding has no way to close

*claude-skills v5.6.0*

Operator challenge, 2026-08-03, on reading
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`'s Triage decisions section:
*if they are not worth doing, they have to be closed as rejected — and if we have no such mechanism,
the skills need one, always confirmed by the user.*

Correct, and the gap is measured below. This is the mirror image of the guarantee the lifecycle
already gives: it makes sure nothing disappears silently, and provides no way to make something
disappear **loudly**.

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| OP-01 | ⚠️ | `references/review-lifecycle.md:9-16,45,56-58`; `references/finding_guard.py:308,314,629-659`; `impl-guide/SKILL.md` (Step 1.4, triage) | There is no way to close a finding the operator has decided not to fix. The vocabularies are closed and contain nothing for it — implementation outcomes are `implemented/failed/skipped/blocked`, verification outcomes `verified/partial/failed/not checked/blocked`, and only `verified` closes. `open` derives exactly three open states (`unplanned`, `not attempted`, `verification open`), so a decided-against finding reports as `unplanned` forever, indistinguishable from one nobody has looked at. Measured now: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md` triaged 21 lows one by one and rejected five with written reasons (`CR-27`, `CR-30`, `CR-35`, `CR-41`, `CR-43`); those reasons live in a guide's prose, create no state, and the five refs will pollute every future `open` derivation, every `open-threads` snapshot, and every backlog count until somebody re-litigates them. The reasoning was the expensive part and the lifecycle throws it away. Worse, the only route to closure that exists — plan, implement, verify — means the cheapest way to clear a finding you judged not worth doing is to do it. | A **decision row**, in the shape the repository already uses for reviewed exceptions in `npm-audit-policy.json`: mandatory attributed fields, checker-enforced. (1) A `## Finding decisions` table whose rows carry an exact `path#ID` ref (never a bare ID — IDs collide across reports), the single decision word `rejected`, who confirmed it, the reason, and **`Revisit when:` — the fact that reopens it**, not a calendar date; a trigger reopens on reality, an expiry forces re-litigation on a schedule. (2) `finding_guard.py` parses it, rejects any row missing a field or using a bare ID, and stops listing the finding in `open`. (3) `references/review-lifecycle.md` states that `rejected` is the only non-verification closure, that it requires explicit operator confirmation recorded in the row, and that it is valid only for a finding no active guide plans — otherwise the escape hatch could silently drop planned work. (4) `impl-guide` stops writing triage rejections as prose: it **proposes** them and writes decision rows only for what the operator confirms in that conversation. Reversal follows the existing rule — a committed decision is immutable, so reopening mints a new finding identity in a later report, exactly like any other correction. |

## Boundary

This adds one parsed section and one closed word, not a state machine. It does not touch the
`verified`-only rule for cards, does not introduce a registry, event log or sidecar, and does not
give any skill authority to close a finding on its own — the operator's confirmation is the whole
point, and an unconfirmed rejection must be impossible to write rather than merely discouraged.

The measured failure this closes is the one the repository's own rule demands before adding
machinery: five findings, reasoned and decided, with no representable outcome.

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `measured at 9a73b83: references/finding_guard.py:308,314 hold closed outcome vocabularies with no rejection word; :629-659 derives three open states, none of them decided-against; finding_guard.py open --root . reports 5 unplanned refs (CR-27, CR-30, CR-35, CR-41, CR-43) whose reasons exist only as prose in the 1430 guide`
- Next: `/impl-guide docs/audits/operator-findings-20260803-1454.md`
