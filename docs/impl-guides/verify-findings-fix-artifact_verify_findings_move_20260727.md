# Integration receipt — out-of-pipeline movement

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Integration run:** `run_verify_findings_move_20260727`
- **Operation:** `manual_hotfix`
- **Date:** 2026-07-27
- **Toolkit version:** 1.18.0

## Heads

- **Expected head set:** `repo_claude_skills`/`toolkit` @ `sha256:dc80d9d7812f0ce7235ad85164a2256d5b2e1dd71bd0edced5fe7e9f36007f84`
- **Result ref set:** `repo_claude_skills`/`toolkit` @ `sha256:fe56c778127806913f08a8aa128bf0d581074a3af693cc334950a94aaa54d5d9`

Snapshot scope: `DEFAULT_EXCLUSIONS` plus `docs/audits` and `docs/impl-guides`.
`verify-snapshot` → `complete`.

This snapshot follows every in-scope write of the work it records — `CLAUDE.md`,
`version.txt` and `CHANGELOG.md` were all written before it was taken.

## What moved the code

Two things, in this order.

**1. The POST-REPORT step of `/impl-verify`.** After the verification events were
appended at `sha256:dc80d9d7…`, the mandated CLAUDE.md update wrote inside the
audited tree. That is the third recorded occurrence of *every review skill
invalidates the snapshot it just admitted*, and `/impl-verify` has no ordering
escape from it: its `verified_ref_set` must equal the head the graph already
holds, so it cannot pull its own documentation write ahead of the ref it
verifies without verifying a tree that is not on disk.

**2. The four findings that verification raised, fixed by hand.** No guide, no
attempt, no case — the operator asked for them to be fixed directly rather than
routed through a new review, and this record claims nothing about them beyond
the fact that code arrived:

- `lineage/resolver.py` — `source_ref_set` now uses the carry-forward currency
  test (`_carried_forward_ref_gate`); `expected_head_set`, `verified_ref_set`
  and `audited_ref_set` stay strict.
- `lineage/resolver.py` — `GUIDE_SOURCE_ARTIFACT_TYPES` adds
  `implementation_report`, so every case-opening artifact type is plannable.
- `references/lineage-v4.md` — new `### Artifact document names`, the single
  owner of `{subject-slug}-{artifact_id}.md`; `start-impl/SKILL.md` and
  `impl-verify/SKILL.md` now point at it, and `impl-verify`'s two *lookup* sites
  resolve an implementation report by artifact ID and `document_ref` instead of
  by filename pattern.
- `CHANGELOG.md` / `CLAUDE.md` — "eight attempts" corrected to nine.
- `tests/test_lineage_v4_planning_window.py` and
  `tests/test_lineage_v4_artifact_names.py` — 18 new tests. Suite 315 → 333, OK.

## Evidence

`python3 -m unittest discover -s tests -t .` → **333 tests, OK**. `./install.sh`
succeeds and all 16 skills resolve `references` as a symlink. `lint` →
`complete`. Each of the five behavioural changes was mutation-checked: reverting
it individually turns its owning module red.

## Boundary

**This record moves the code head and asserts nothing else.** `attempt_ids` and
`case_ids` are both empty. It is not an attempt, it claims no repair, it closes
no case, and it is not verification — the fixes above are recorded here as
*code that arrived*, not as work the graph has proof of. Nothing is pushed to a
remote, deployed, or live-verified.

Where a movement carried somebody's hand-made repair, the honest ledger is this
event **plus** a real attempt and verification afterwards. That has not happened
for these four fixes: the route is a review that observes them, then a guide,
then an attempt.
