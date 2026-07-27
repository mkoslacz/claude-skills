# Integration receipt — pipeline guide, Round 1

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `artifact_pipeline_plan_20260727` @ `sha256:d284f9ad6d06f02e3ffb195f127cdeb3e9e63d5c24dcb16719bcd31bc7bd7d38`
- **Integration run:** `run_r1_integration_20260727`
- **Operation:** `cherry_pick`
- **Date:** 2026-07-27
- **Toolkit version:** 1.16.0

## Heads

- **Expected head set:** `repo_claude_skills`/`toolkit` @ `sha256:55c312bb14ebf150303b7efa38e303707ce1402a606ae39883a9e3fccbd891df`
- **Result ref set:** `repo_claude_skills`/`toolkit` @ `sha256:72e03cdf4a66d4a51e7814213124b45b74e38a2a25d054dedaeb44bcc130b4f6`

Snapshot scope: `lineage/snapshot.py` `DEFAULT_EXCLUSIONS` plus `docs/audits` and
`docs/impl-guides`, which is this project's established review scope. Verified
with `verify-snapshot` → `complete` before this receipt was written.

## Attached attempts

| Attempt | Cases | Result ref set | Latest progress evidence digest |
|---|---|---|---|
| `att_r3_carryforward_20260727` | `case_9c23882cc1a5a775b6be0c59` | `sha256:72e03cdf…` | `sha256:16a8b078079a708e562d853e758865f3971a31b90d273fd806ef6ef1f3393697` |
| `att_r3_cliflag_20260727` | `case_b8c7aeeac886622583362a14` | `sha256:72e03cdf…` | `sha256:5d83b5ba549a90558e5920b54873e32c09bf9b8dfd102c156db83846335f5a7d` |
| `att_r3_contractvocab_20260727` | `case_6c9bf88a7070d0c09810cc66`, `case_912cd9b660292ca51dd47997`, `case_b0433bdebaa03bd2fba94f24` | `sha256:72e03cdf…` | `sha256:2752f7fe30b21e8b7a72bb647584bdb59658f7fb0ac0d99e758faa768bc42b95` |

All three are `work_state: implemented`, `evidence_state: unverified`.

## Case scope

`case_ids` is the exact union of the three attached attempts' case scopes —
**five cases**, computed from the graph before this receipt was written, per
`references/lineage-v4.md` > *So compute the union first, then write the
receipt*. This is the first receipt in this repository authored in that order;
the round-2/3 receipt the contract cites as a counter-example is not amended,
because it is immutable.

1. `case_6c9bf88a7070d0c09810cc66` — IMPL-3
2. `case_912cd9b660292ca51dd47997` — IMPL-6
3. `case_9c23882cc1a5a775b6be0c59` — IMPL-1
4. `case_b0433bdebaa03bd2fba94f24` — IMPL-17
5. `case_b8c7aeeac886622583362a14` — IMPL-8

## What moved the code

Three worktree agent commits, each verified as a descendant of the declared base
`c1c70e63374bf9b399a4042703bbf3a51fe7f928` before it was picked:

| Tag | Agent commit | Landed as | Cards |
|---|---|---|---|
| `impl-save/A` | `1b3543d2d67167cb79d4335996369a7370bc88f1` | `a862200` | IMPL-1 |
| `impl-save/B` | `e3fdf82cc85f9bc27ef1c2526c443967f8e466c3` | `e042142` | IMPL-8 |
| `impl-save/C` | `c3107198ba80c235bc839e5a4c5b06501e73fd1b` | `47eeba9` | IMPL-3, IMPL-6, IMPL-17 |

Round commit `3c5e178` additionally carries the two `references/lineage-v4.md`
sentences Workstream A required in Workstream C's file. They were applied before
any `attempt_progressed` event, so the cross-file obligation is recorded against
the attempt that raised it rather than against a separate deferral attempt.

## Verification evidence

`python3 -m unittest discover -s tests -t .` → **197 tests, OK**. Baseline at the
expected head was **164, OK**; the three workstreams added 7, 6 and 20 tests
respectively, and the totals reconcile exactly. No pre-existing test was deleted
or skipped. One pre-existing test — `tests/test_lineage_v4_hardening.py:310` —
failed against Workstream A's first implementation and was correct to; the
implemented rule is narrower than the card specified as a result.

## Boundary

This receipt records that code moved between two heads and that three attempts
are `implemented`. It is **not** verification: every one of the five cases
remains `open`, no `verification_recorded` event exists for any of them, and
`start-impl` may never emit one. Nothing here is merged to a remote, deployed,
or live-verified. The evidence state on all three attempts is `unverified`.
