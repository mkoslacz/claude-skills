# Integration Receipt — Out-of-Pipeline Code Movement (CLAUDE.md drift)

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
| `expected_head_set` (graph's recorded head) | `sha256:535dcf5439cd31e5438b92dbccd43fa47ce8004c9ba9f9d7fc5a800ab0f106ba` |
| `result_ref_set` (verified current snapshot) | `sha256:21604f700f53cfb34c2de5490f4cedf2005c304681c33b747c8f3ad3fc8b9126` |
| Snapshot scope | `repo_claude_skills` / `toolkit`, exclusions `.git`, `.review-lineage`, `docs/audits`, `docs/impl-guides` |
| Snapshot verification | `verify-snapshot` → `complete` |
| Graph frontier before | `evt_v3_guide_20260727` |
| Graph heads | exactly one |

The exclusion set is byte-identical to the one the v2 root review, the v3 root
review and the first movement receipt used, so all four snapshots are
comparable. It is a hand-picked list rather than the protective defaults, which
is the subject of open case `case_8649476f85e85e6bd722eb35` (CR-A07); the choice
here is for comparability, not an endorsement.

## Why the code moved

**One file changed inside the snapshot scope: `CLAUDE.md`.**

The v3 root review's mandatory POST-REPORT step writes CLAUDE.md *after* its own
ingest has already hashed and pinned the tree. `CLAUDE.md` is inside the audited
scope while only `docs/audits` and `docs/impl-guides` are excluded, so the review
invalidated the snapshot it had just admitted. Event timeline, local time:

- 08:54 — first movement record pins `sha256:535dcf54…`
- 09:00 — v3 review ingest admits the report at that same head
- 09:02 — POST-REPORT writes `CLAUDE.md`; the recorded head now describes a tree
  that no longer exists
- 09:07 — the v3 guide is registered, still against `sha256:535dcf54…`

Verified by `find . -newermt` across the snapshot scope: `CLAUDE.md` is the only
in-scope entry newer than the pinned head. No `lineage/`, `tests/`, `references/`
or `*/SKILL.md` file moved.

This is the CLAUDE.md Known Issues entry *"Every review skill invalidates the
snapshot it just admitted"* occurring for the second consecutive audit. It is not
yet a graph case; it was found after v3 was hashed, so it could not enter that
report.

## Case attribution, stated explicitly

**No case's files moved.** `CLAUDE.md` is not the subject file of any of the
thirteen open v3 cases — they concern `lineage/*.py`, `tests/`,
`references/lineage-v4.md` and the pipeline `SKILL.md` files, none of which
changed.

`case_ids` is nevertheless non-empty because `lineage/model.py:1197-1198`
requires it even for an attemptless movement that repaired nothing. The case
named is `case_dd63e4b49cd1fd1df53548cf` (CR-A12) — **the case that records this
exact constraint.** It is named because it *is* the reason the field is
populated, not because the movement touched it and not because it was fixed.
That is the narrowest non-misleading value available under the current model.

IMPL-7 of `artifact_v3_plan_20260727` removes the constraint. Once it lands, a
movement record like this one may carry an empty `case_ids`. This receipt is
immutable and is not retro-validated against that future rule.

## Boundary

- Not merged, not pushed, not deployed, not live-verified.
- The working tree is uncommitted on `main` at the time of this receipt.
- No case outcome changed. No attempt exists. No verification was performed.
- Advancing `current_refs` grants no authority: it makes the graph able to
  describe the tree it is standing on, nothing more.
