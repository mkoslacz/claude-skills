# Integration receipt — out-of-pipeline movement (session wrap-up)

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Integration run:** `run_wrapup_move_20260727`
- **Operation:** `manual_hotfix`
- **Date:** 2026-07-27
- **Toolkit version:** 1.18.0

## Heads

- **Expected head set:** `repo_claude_skills`/`toolkit` @ `sha256:fe56c778127806913f08a8aa128bf0d581074a3af693cc334950a94aaa54d5d9`
- **Result ref set:** `repo_claude_skills`/`toolkit` @ `sha256:c14427878c7e4da41f28ef4aa13db8d994498111871cec132d7ee590a884f8b7`

Snapshot scope: `DEFAULT_EXCLUSIONS` plus `docs/audits` and `docs/impl-guides`.
`verify-snapshot` → `complete`. Taken after every write of the wrap-up.

## What moved the code

`/session-wrap-up`, and only documentation and configuration:

- `CLAUDE.md` — Known Issues cut from 32 entries to 11 (the three v3 cases still
  open, plus eight not-graph-cases a fresh session needs); the resolved entries
  removed; one new gotcha folded into Project Intelligence.
- `docs/tech-debt.md` — new. The low and cosmetic items moved out of Known
  Issues. **Inside the audited tree**, unlike `docs/audits` and
  `docs/impl-guides`, which is part of why this record exists.
- `.claude/settings.json` — eleven allowlist entries this session used
  repeatedly.
- `references/baseline-allowlist.md` — `python3 -m unittest*`,
  `python3 --version*`, `git cherry*` and `git merge-base*` promoted to the
  shared baseline.

No source file changed. `python3 -m unittest discover -s tests -t .` → **333
tests, OK** both before and after.

## Why a second movement record in one session

The first (`evt_verify_findings_movement`) covered the verification's POST-REPORT
write and the four hand-made fixes. This one covers the wrap-up's own writes,
which land after it by construction: `/session-wrap-up` updates `CLAUDE.md` and
the allowlist as its normal work, and both are inside the audited tree.

That is the known ordering problem, now demonstrated a fourth time, and it is
worth stating plainly rather than treating as noise: **a skill whose job is to
write documentation about a tree cannot also be the last thing to touch that
tree.** For `/start-impl` the fix is ordering (IMPL-12). For `/impl-verify` and
`/session-wrap-up` there is no ordering escape, so the honest answer is this
record.

## Boundary

`attempt_ids` and `case_ids` are both empty. The record moves the head and
asserts nothing else — no repair, no case closure, no verification. Nothing here
is deployed or live-verified.
