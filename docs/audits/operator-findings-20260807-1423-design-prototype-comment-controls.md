# Operator findings — design-prototype comment controls

**Generated:** 2026-08-07 14:23:02 +0200
**Source:** operator request on 2026-08-07; `docs/impl-guides/operator-findings-20260807-1357-review-cycle-direct-change-brief-impl-guide-20260807-1357.md`
**Target:** `design-prototype` stakeholder comment layer
**Scope relationship:** additive scope for the same delivery cycle; this report does not duplicate or replace the existing Review Cycle finding identities.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | comment placement | Starting comment mode currently calls `showComposer(null, null, ...)`, so the reviewer sees an active textarea and **Post comment** action before choosing a point. That path reaches `store.add()` with `anchor: null`; neither the browser adapter, the Admin adapter, nor `comments.rules` rejects it. Replace this with a dominant, persistent “Click the place on the page where you want to add the comment” selection message, show no composer until a point is selected, and make every write path fail closed on a missing or invalid anchor. A valid anchor that later stops resolving may still become detached; a thread must never be born detached or page-less. |
| OP-02 | medium | authorization and deletion | The only existing Firebase access record is `allowed/{email}`, its contents are ignored, the browser has no role or delete operation, and Firestore denies every thread and message delete. A signed-in user is an owner only when the record for that user's exact verified email contains the string field `user: "owner"`. That owner must be able to delete a complete comment thread, including every reply, while every other user remains denied by both the interface and Firestore. The operation must be retryable, must not leave message subcollections behind, and must disappear through the live update path rather than only after reload. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md#OP-01` | comment placement has a selection-only state and no invalid anchor reaches a write | `cd design-prototype/tools && node --test --test-reporter=tap test/comments/comment-authoring.test.js` | command fails because `test/comments/comment-authoring.test.js` does not exist; the current selection state exposes a working composer with `anchor: null` |
| `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md#OP-02` | exact owners can delete a whole thread while non-owners are denied and all live views remove it | `cd design-prototype/tools && npm run test:comments-owner` | command fails because `test:comments-owner` does not exist; `comments.rules` denies every delete and the client exposes no owner capability |

## Handoff

- Source: `operator request 2026-08-07; docs/impl-guides/operator-findings-20260807-1357-review-cycle-direct-change-brief-impl-guide-20260807-1357.md`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `uncommitted on adacfa115f9a449b7550ee6fb25bdd4a79f35db4; cd design-prototype/tools && node --test --test-reporter=tap test/comments/anchor-navigation.test.js test/comments/config-contract.test.js — 26/26 passed, but neither new path is covered; proto-comments.js can write anchor:null, comments.rules validates no anchor and denies every delete, and the store has no owner or delete operation`
- Next: `/start-impl docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md`
