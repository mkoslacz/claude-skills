# Integration Receipt — Round 1, artifact_v3_plan_20260727

**Operation:** `cherry_pick` (four attempt commits onto `main`)
**Date:** 2026-07-27
**Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
**Repository / component:** `repo_claude_skills` / `toolkit`

## What this receipt is

It records that four implemented attempts moved onto one code head. It is an
integration record: it proves how code moved, and nothing about whether any
finding is gone. Evidence state on all four attempts stays `unverified`, every
case stays `open`, and `/impl-verify` remains the only gate that can change
that.

## Refs

| Axis | Value |
|------|-------|
| `expected_head_set` (graph's recorded head) | `sha256:21604f700f53cfb34c2de5490f4cedf2005c304681c33b747c8f3ad3fc8b9126` |
| `result_ref_set` (verified snapshot) | `sha256:12aade7a71be64b93d976eeb85950d5512c39a906e26a3c64611eccc113a3439` |
| Snapshot scope | `repo_claude_skills` / `toolkit` |
| Effective exclusions | `.git`, `.review-lineage`, `__pycache__`, `docs/audits`, `docs/impl-guides` |
| Snapshot verification | `verify-snapshot` → `complete`, 128 files |
| Graph frontier before | `evt_progress_wsd_round1` |
| Evidence | `docs/impl-guides/code-review-report-v3-round1-evidence-20260727.md` @ `sha256:1ae619f2f8fc8af47123b0730cb800365db230a697de79b29fadc5021b447e67` |

## Attempts integrated

| Attempt | Cards | Cases | Commit |
|---|---|---|---|
| `attempt_v3_wsa_20260727` | IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5 | 5 | `3e7ad05` (from `c32030b`) |
| `attempt_v3_wsb_20260727` | IMPL-6, IMPL-7, IMPL-8 | 3 | `dc4c39a` (from `26586df`) |
| `attempt_v3_wsc_20260727` | IMPL-9 | 1 | `7d6cff9` (from `526174e`) |
| `attempt_v3_wsd_20260727` | IMPL-10 | 1 | `c953a61` (from `3668f84`) |

All ten cases named in `case_ids` are exactly the union of the four attempts'
case scopes. Naming them records what was worked on, not what was fixed.

## How the code moved

Each agent ran in an isolated worktree branched from committed `0d3d3d9` and
committed + tagged its own work. The main tree carried 25 files of uncommitted
1.14.0 work, so cherry-pick had no clean base: that state was first checked in
unchanged as `567255a`, giving git a real three-way merge base instead of a
silent overwrite.

- `7d6cff9`, `dc4c39a` — applied clean.
- `c953a61` — one conflict in `impl-verify/SKILL.md`, where 1.14.0 had
  renumbered steps 7/8 → 8/9 and renamed `**Normal V4 only:**` to
  `**Normal graph flow only:**` while the attempt inserted a finalization-order
  block at the same point. Both sides kept.
- `3e7ad05` — applied clean; two unowned test files then needed one
  `source_file` line each, committed as the round commit `48a8e36`.

Four ephemeral agent worktrees under `.claude/worktrees/` were removed before
the snapshot. They are not repository content, and `snapshot` walks the
filesystem rather than the git index, so leaving them in place inflated the tree
from 128 to 738 entries and would have recorded four nested repository copies as
the audited head.

## Boundary

- Not merged to any upstream, not pushed, not deployed, not live-verified.
- All four attempts: `work_state` `implemented`, `evidence_state` `unverified`.
- No case outcome changed. No case is claimed fixed.
- Suite at this head: 101 tests, all passing (baseline 68). `lint` `complete`.
  `./install.sh` exit 0.
