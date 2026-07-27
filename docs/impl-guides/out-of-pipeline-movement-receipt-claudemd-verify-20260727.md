# Movement Receipt — CLAUDE.md written before the verification snapshot

**Operation:** `manual_hotfix` (attemptless movement record)
**Date:** 2026-07-27
**Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
**Repository / component:** `repo_claude_skills` / `toolkit`

## What this receipt is

It records that one file inside the snapshot scope changed — `CLAUDE.md` — and
nothing else. It claims no implementation, closes no case, and is not an
attempt. `attempt_ids` and `case_ids` are both empty.

## Refs

| Axis | Value |
|------|-------|
| `expected_head_set` | `sha256:21e3ba4d116265cea750db2475999fc800ef98cde4a667e90955ec9d2504d2f8` |
| `result_ref_set` (verified snapshot) | `sha256:7ae66e02de5099fa96abf007ba6545a480c6f0d376c5d83e3c4937d419dc406f` |
| Snapshot verification | `verify-snapshot` → `complete`, 109 files, 0 bytecode |
| Graph frontier before | `evt_movement_staleref_20260727_integration` |

## Why it exists, and why it is ordered this way

`/impl-verify`'s POST-REPORT step writes CLAUDE.md, and `CLAUDE.md` is inside
the audited tree while only `docs/audits` and `docs/impl-guides` are excluded.
Run in the documented order — report, register, then POST-REPORT — the flow
invalidates the very head it just pinned, and the next skill opens on
`STALE_CODE_HEAD`. That is **PROC-4**, recorded in CLAUDE.md and demonstrated
three times in this repository.

The remedy is ordering, not tooling: CLAUDE.md was written first, this movement
pins the tree that contains it, and the verification then binds a head that
still describes the source when the verification finishes. No case outcome
changes here; the `verification_recorded` event that follows is the only thing
that may close one.

Procedure: `references/lineage-v4.md`, `### Out-of-pipeline code movement`.
