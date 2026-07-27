# Movement Receipt — both sides of `STALE_CODE_HEAD`

**Operation:** `manual_hotfix` (attemptless movement record)
**Date:** 2026-07-27
**Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
**Repository / component:** `repo_claude_skills` / `toolkit`

## What this receipt is

It records that the working tree moved outside the pipeline, and nothing else.
It claims no implementation, closes no case, and is not an attempt. All thirteen
v3 cases stay `open` at `evidence_state: unverified`, and no attempt exists that
did not exist before. Only `/impl-verify` may change that.

## Refs

| Axis | Value |
|------|-------|
| `expected_head_set` (graph's recorded head) | `sha256:817dbaffcd8f45093aaf00814ad640d9c33a49f789f29a078e3bfc6affc56585` |
| `result_ref_set` (verified snapshot) | `sha256:21e3ba4d116265cea750db2475999fc800ef98cde4a667e90955ec9d2504d2f8` |
| Snapshot scope | `repo_claude_skills` / `toolkit` |
| Effective exclusions | `.claude/worktrees`, `.git`, `.pytest_cache`, `.review-lineage`, `__pycache__`, `docs/audits`, `docs/impl-guides` |
| Snapshot verification | `verify-snapshot` → `complete`, 109 files, 0 bytecode |
| Graph frontier before | `evt_movement_exclusions_20260727_integration` |
| Commit | `f6376b3` on `main` |

## What moved the code

One defect, found by re-running the v3 verification prompt verbatim against the
repaired graph and watching how it failed.

`STALE_CODE_HEAD` covers two states whose remedies are opposites:

1. the graph's head is behind the tree — record a movement;
2. the caller's stated ref is behind the graph's head — the request is old, so
   correct it and append nothing.

The resolver returned the same opaque string for both, while the neighbouring
`STALE_GRAPH_HEAD` has always returned `actual_graph_heads` and is therefore
self-correcting. A skill following `### Out-of-pipeline code movement` in state
2 takes a snapshot, finds it already equal to `current_refs`, and — with nothing
telling it to compare — appends an identity movement whose `expected_head_set`
equals its `result_ref_set`. The model accepts that, verified against a scratch
ledger. An append-only ledger then keeps a permanent record that code moved when
it did not.

The resolver now returns `expected_ref_set` and `actual_ref_set` on every
`STALE_CODE_HEAD`, and the contract lists state 2 with the check that separates
them: compare a fresh snapshot against `actual_ref_set` before concluding the
code moved.

The defect had no attempt — it was found by verification, not planned by a
guide — so this is movement, not repair.

Procedure: `references/lineage-v4.md`, `### Out-of-pipeline code movement`.
