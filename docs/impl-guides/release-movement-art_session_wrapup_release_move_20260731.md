# Release movement record

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Integration run / receipt artifact:**
  `run_session_wrapup_release_move_20260731` /
  `art_session_wrapup_release_move_20260731`
- **Operation:** `manual_hotfix`, attemptless — `attempt_ids` and `case_ids` are empty.
- **Heads:**
  `sha256:5e2dd3f3b123c24f90ec4c607ffa7c2450a2bf7c5f05fc13abff20edfb426d5c`
  →
  `sha256:10ddc22831e3da51d1292388c073eee54dd45e1781e5468aa3bd17a35286dbed`.
- **Authority:** records only that the merged release tree reached the graph.
  It is not an attempt, implementation, verification, release, or case closure.

## Reason

`main` received the completed quality and terminal implementation through merge
commit `a78adb3bc33665367bddb94d035e464f0ce3fa8b`, with release metadata for
`v1.31.0`, outside a single graph-bound implementation attempt. No repair is
claimed by this movement record.

## Evidence

The canonical manifest
`.review-lineage/pending/run_session_wrapup_release_move_20260731.snapshot.json`
was taken for `repo_claude_skills` / `toolkit` and verified at
`sha256:10ddc22831e3da51d1292388c073eee54dd45e1781e5468aa3bd17a35286dbed`.
The final merge tree passed the Python unit, Ruff, mypy, coverage, Node test,
format, and lint gates before this record was written.

## Boundary

This receipt advances only the graph's code reference. The annotated `v1.31.0`
tag is a Git release fact; this graph event does not assert deployment,
live verification, or case resolution.
