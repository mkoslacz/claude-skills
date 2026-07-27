# Integration Receipt — Rounds 2 and 3, artifact_v3_plan_20260727

**Operation:** `cherry_pick` (two attempt commits plus one sequential integration pass)
**Date:** 2026-07-27
**Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
**Repository / component:** `repo_claude_skills` / `toolkit`

## What this receipt is

It records that three implemented attempts moved onto one code head. It proves
how code moved and nothing about whether any finding is gone. Evidence state on
all three attempts stays `unverified`, every case stays `open`, and
`/impl-verify` remains the only gate that can change that.

## Refs

| Axis | Value |
|------|-------|
| `expected_head_set` (graph's recorded head) | `sha256:12aade7a71be64b93d976eeb85950d5512c39a906e26a3c64611eccc113a3439` |
| `result_ref_set` (verified snapshot) | `sha256:0178023d0e031ca98cec2a067054bc583efac5be06899ae4e4b89499cd1b2e58` |
| Snapshot scope | `repo_claude_skills` / `toolkit` |
| Effective exclusions | `.git`, `.review-lineage`, `__pycache__`, `docs/audits`, `docs/impl-guides` |
| Snapshot verification | `verify-snapshot` → `complete`, 134 files |
| Graph frontier before | `evt_progress_wsg_round23` |
| Evidence | `docs/impl-guides/code-review-report-v3-round23-evidence-20260727.md` @ `sha256:4a8658775eea754383b6f216d18cdf05aba1c49f20c918fb6138d159575c3e17` |

## Attempts integrated

| Attempt | Scope | Cases | Commit |
|---|---|---|---|
| `attempt_v3_wse_20260727` | IMPL-11 | 1 | `bd8e2e0` (from `3fc89d2`) |
| `attempt_v3_wsf_20260727` | IMPL-12, IMPL-13 | 2 | `ac4156c` (from `b69a319`) |
| `attempt_v3_wsg_20260727` | deferred cross-file DoD | 7 | `fde0aba` |

`case_ids` is the exact union of the three attempts' case scopes — ten of the
thirteen. It records what was worked on, not what was fixed.

## How the code moved

Both Round 2 agents received worktrees based on the commit *before* Round 1
rather than current `main`. Both detected this themselves and fast-forwarded
before writing a line; had either not checked, it would have implemented against
a tree that no longer existed and produced a commit that cherry-picks cleanly
onto contradictory code. Their commits then applied without conflict.

Round 3 is a sequential pass by the orchestrator, not an agent: it applies the
paragraphs that Rounds 1 and 2 could only report, because the files that
document those behaviours belonged to other workstreams. It also corrects one
contract assertion that the same round's writer change made false.

Agent worktrees under `.claude/worktrees/` were removed before the snapshot.
`snapshot` walks the filesystem rather than the git index, so leaving them in
place records nested repository copies as the audited head — measured at 738
entries against a true 128 during Round 1.

## Version

`1.14.0` → `1.15.0`, with a `CHANGELOG.md` entry, on the operator's decision.
Minor rather than major: `append` refuses seven event types it previously
accepted and `init` now requires `--confirm-standalone-init`, but both are
toolkit commands whose only callers are this toolkit's own skills, each updated
in the same round.

## Boundary

- Not merged to any upstream, not pushed, not deployed, not live-verified.
- All three attempts: `work_state` `implemented`, `evidence_state` `unverified`.
- No case outcome changed. No case is claimed fixed.
- Suite at this head: 143 tests, all passing (original baseline 68). `lint`
  `complete`. `./install.sh` exit 0. 16/16 `references` symlinks resolve.
