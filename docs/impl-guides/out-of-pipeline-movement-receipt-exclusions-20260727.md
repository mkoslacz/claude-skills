# Movement Receipt — snapshot exclusions, warning routing, head-chain carry-forward

**Operation:** `manual_hotfix` (attemptless movement record)
**Date:** 2026-07-27
**Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
**Repository / component:** `repo_claude_skills` / `toolkit`

## What this receipt is

It records that the working tree moved outside the pipeline, and nothing else.
It claims no implementation, closes no case, and is not an attempt. No case
outcome changes, no attempt is created, and every one of the thirteen v3 cases
stays `open` with `evidence_state: unverified`. Only `/impl-verify` may change
that.

## Refs

| Axis | Value |
|------|-------|
| `expected_head_set` (graph's recorded head) | `sha256:0178023d0e031ca98cec2a067054bc583efac5be06899ae4e4b89499cd1b2e58` |
| `result_ref_set` (verified snapshot) | `sha256:817dbaffcd8f45093aaf00814ad640d9c33a49f789f29a078e3bfc6affc56585` |
| Snapshot scope | `repo_claude_skills` / `toolkit` |
| Effective exclusions | `.claude/worktrees`, `.git`, `.pytest_cache`, `.review-lineage`, `__pycache__`, `docs/audits`, `docs/impl-guides` |
| Snapshot verification | `verify-snapshot` → `complete`, **109 files, 0 bytecode** |
| Graph frontier before | `evt_v3_impl_report_r2_artifact` |
| Commits | `9b88228`, `f35f7f5` on `main` |

## What moved the code

Three defects, each found by running `/impl-verify` against this repository and
each demonstrated rather than reasoned. None had an attempt: they were found by
verification, not planned by a guide, so this is movement and not repair.

1. **The partial-root recommendation reached only the flows that go through
   `resolve_graph`.** `resolve` routes `root-review` and `merge-reviews` to
   their own root-aware preflights, which never reach the injection point, so
   the five skills that could *cure* a partial root by running the review it
   recommends were the ones never told to. Attachment moved to `resolve`.
2. **Nine of ten `SKILL.md` files carried no instruction to surface that
   warning.** Obtaining it and showing it are different obligations, and only
   the second can be dropped silently. One identical sentence each, pinned by a
   contract test in the shape of the `STALE_CODE_HEAD` carve-out assertion.
3. **A bare exclusion name matched only at the repository root**, so
   `__pycache__` was inert everywhere Python actually writes bytecode. The
   previous recorded head, `sha256:0178023d…`, is 134 files of which **26 are
   `.pyc`** — it moved whenever the suite ran under a different interpreter or
   runner, which is how one `pytest` run broke `verify-snapshot` against a head
   nobody had touched. A name without a separator is now a directory kind and
   matches at any depth; a path with one stays a single location.
   `.pytest_cache` and `.claude/worktrees` joined the defaults.

## Why the head is smaller

134 files → **109**, and the difference is not deletion of source. 26 `.pyc`
files and the `.pytest_cache` directory left the audited scope because they
never belonged in it. The new head is the first one in this ledger that
describes only reviewable source, which is the property every ref in it was
supposed to have.

## What this receipt deliberately does not record

The fourth defect fixed in these two commits — verification refusing an attempt
whose integration result was superseded by a later round — needed **no event at
all**. The graph already recorded every head move as
`expected_head_set → result_ref_set`, and the chain here is unbroken:
`21604f70 → 12aade7a → 0178023d`. The resolver now walks it. Writing an
`integration_recorded` naming seven attempts for a head produced mostly by
unrelated work would have put a misleading provenance claim into an append-only
ledger to compensate for a resolver that was not reading its own data.

Procedure: `references/lineage-v4.md`, `### Out-of-pipeline code movement`.
