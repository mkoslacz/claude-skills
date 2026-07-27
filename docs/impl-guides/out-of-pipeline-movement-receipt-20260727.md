# Integration Receipt — Out-of-Pipeline Code Movement

**Operation:** `manual_hotfix` (attemptless movement record)
**Date:** 2026-07-27
**Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
**Repository / component:** `repo_claude_skills` / `toolkit`

## What this receipt is

This records that the working tree moved to a head the lineage graph had never
received. It is a **movement record only**. It claims no implementation, closes
no case, and is not an attempt. Nothing in it may be read as evidence that any
finding was repaired — only `/impl-verify` may resolve a case.

Procedure: `references/lineage-v4.md` → `### Out-of-pipeline code movement`.

## Refs

| Axis | Value |
|------|-------|
| `expected_head_set` (graph's recorded head) | `sha256:8a1d389e8339ea8bffcf1e3420bec6bb0195874f93774703dafd580451ab09d5` |
| `result_ref_set` (verified current snapshot) | `sha256:535dcf5439cd31e5438b92dbccd43fa47ce8004c9ba9f9d7fc5a800ab0f106ba` |
| Snapshot scope | `repo_claude_skills` / `toolkit`, exclusions `.git`, `.review-lineage`, `docs/audits`, `docs/impl-guides` |
| Snapshot verification | `verify-snapshot` → `complete` |
| Graph frontier before | `evt_root_code_review_v2_successor_guide` |

The exclusion set matches the one the v2 root review used, so the two snapshots
are comparable. It is a hand-picked list rather than the protective defaults,
which is the subject of open case `case_8649476f85e85e6bd722eb35` (CR-A07); the
choice here is for comparability, not an endorsement.

## Why the code moved

Two changes, neither of which entered through `/start-impl`, so neither produced
an attempt or an integration at the time:

1. **`docs/impl-guides/chain-lineage-tracking-impl-guide.md` was executed
   directly.** The guide instructed exactly that — it had no artifact ID, no
   case IDs and no lineage block, so `/start-impl` would have refused it. 13 of
   its 14 cards landed across the skills, the shared references and the
   top-level documents. Assessed in
   `chain-lineage-tracking-impl-guide-assessment-2026-07-27.md`, which appended
   nothing to the graph because there was no attempt to verify.
2. **The routing gap this receipt exists to close was fixed in the same tree.**
   `references/lineage-v4.md` gained `### Out-of-pipeline code movement` and its
   routing-table row, and all nine graph-touching skills gained the one-line
   carve-out that reaches it.

## Case attribution, stated explicitly

`case_ids` names `case_800bf52e2ea77617c8e0ac57` (CR-A09, *skill instructions
prescribe contradictory artifact finalization order* — `impl-guide/SKILL.md`,
`start-impl/SKILL.md`, `impl-verify/SKILL.md`). That case is named because the
movement demonstrably rewrote those exact three files, which is the narrowest
honest attribution available.

It is named **because its files moved, not because it was fixed.** Whether the
finalization-order contradiction still holds is a question for the review that
follows this receipt, and for `/impl-verify` after that. The other eight open
cases are not named: they concern `lineage/` Python code, and this movement did
not touch `lineage/` at all.

The model requires `case_ids` to be non-empty even for an attemptless movement
that repairs nothing (`lineage/model.py:1197-1198`), while the contract's CAS
section warns against attributing a target ref to an unrelated fix. Those two
rules pull against each other; this receipt resolves the tension by naming the
narrowest touched case and saying plainly that the attribution is about file
movement. The underlying constraint is recorded in CLAUDE.md Known Issues as a
code card.

## Boundary

- Not merged, not pushed, not deployed, not live-verified.
- The working tree is uncommitted on `main` at the time of this receipt.
- No case outcome changed. No attempt exists. No verification was performed.
