# Session wrap-up movement record

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Integration run / receipt artifact:**
  `run_session_wrapup_final_move_20260731` /
  `art_session_wrapup_final_move_20260731`
- **Operation:** `manual_hotfix`, attemptless — `attempt_ids` and `case_ids` are empty.
- **Heads:**
  `sha256:10ddc22831e3da51d1292388c073eee54dd45e1781e5468aa3bd17a35286dbed`
  →
  `sha256:dd945182ddc4fd04479ddc2e21bc32dc731628870d2ac04486b5f85ad6510eda`.
- **Authority:** records only the final session-wrap-up source state. It is not
  an attempt, implementation, verification, release, or case closure.

## Reason

After the release movement, `CLAUDE.md` was re-derived from the live graph and
condensed to preserve a useful fresh-session state. This was a documentation
state update outside a single graph-bound implementation attempt; no repair is
claimed.

## Evidence

The canonical manifest
`.review-lineage/pending/run_session_wrapup_final_move_20260731.snapshot.json`
was taken for `repo_claude_skills` / `toolkit` and verified at
`sha256:dd945182ddc4fd04479ddc2e21bc32dc731628870d2ac04486b5f85ad6510eda`.
The full Python contract suite passed after the `CLAUDE.md` change.

## Boundary

This receipt advances only the graph's code reference. It carries no deployment,
live-verification, or case-resolution assertion.
