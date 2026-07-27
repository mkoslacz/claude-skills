# Integration receipt — out-of-pipeline movement (before code review v4)

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Integration run:** `run_cr_v4_move_20260727`
- **Operation:** `manual_hotfix`
- **Date:** 2026-07-27
- **Toolkit version:** 1.19.0

## Heads

- **Expected head set:** `repo_claude_skills`/`toolkit` @ `sha256:c14427878c7e4da41f28ef4aa13db8d994498111871cec132d7ee590a884f8b7`
- **Result ref set:** `repo_claude_skills`/`toolkit` @ `sha256:cc437f6797a3ebc648c0024484eb54319c08555da3f8f9e30d00640b63c00c3d`

Snapshot scope: `DEFAULT_EXCLUSIONS` plus `docs/audits` and `docs/impl-guides`,
this repository's standing convention. `verify-snapshot` → `complete`, 128 files.

## Why this record exists rather than an identity movement

`references/lineage-v4.md` > `### Out-of-pipeline code movement` distinguishes a
moved head from a stale request by the same error string, so the check was run
before concluding anything: a fresh snapshot of the working tree at the
convention scope is `sha256:cc437f67…`, and `current_refs` is `sha256:c1442787…`.
They differ, so the code genuinely moved. Had they matched, the correct action
would have been to correct the request and append nothing.

## What moved the code

Work done outside `/start-impl` since `evt_wrapup_movement`:

- **`design-prototype/` — a new skill, 12 files, entirely untracked in git.**
  `SKILL.md` (355 lines), six Node tools under `tools/` (`generate-fig.js` 370,
  `render.js` 367, `dump-dom.js` 244, `decode.js` 101, `dump-frames.js` 67,
  `inspect.js` 58, plus `README.md` and `prototype.example.json`) and three
  drop-in templates (`index.html`, `proto-tools.js`, `proto-tools.css`). This is
  the largest single addition in the move and the only part of the repository
  with no test coverage.
- `version.txt` — 1.18.0 → 1.19.0.
- `CHANGELOG.md` — the `[1.19.0] - 2026-07-27` entry.
- `README.md`, `CLAUDE.md`, `AGENTS.md` — skill count 16 → 17 and the
  `design-prototype` rows, tables and Project Intelligence entries.

`python3 -m unittest discover -s tests -t .` → **333 tests, OK** at the result
ref (21.5 s).

## What this record does not claim

It claims no repair, so `attempt_ids` and `case_ids` are both empty. It closes
no case, is not an attempt, and grants no authority. Its entire scope is the ref
set: it makes the graph able to describe the tree that the following code review
audits, and nothing else.

## Ordering note

The code review report for this ref (`docs/audits/code-review-report-v4.md`) was
finalized before this movement was appended, and `docs/audits` is outside the
snapshot scope, so the report's own bytes do not appear in either head. The
review's POST-REPORT `CLAUDE.md` write lands *after* the ingress by the skill's
prescribed order — Known Issues entries need the case IDs that only exist once
ingress has run — so the head recorded here will be one documentation write
behind the tree immediately afterwards. That is the documented consequence in
`CLAUDE.md` > *Every review skill invalidates the snapshot it just admitted*,
not a defect introduced by this record.
