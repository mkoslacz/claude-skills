# Integration receipt — out-of-pipeline head move, 2026-07-29

- **Run:** `run_headmove_20260729` (`integration`)
- **Artifact:** `artifact_headmove_20260729` (`integration_receipt`)
- **Operation:** `manual_hotfix` — attemptless movement record
- **Expected head:** `sha256:60c004f5d1ec6d55650b71ea92d72089d536593852e907776789a65864114f41`
- **Result head:** `sha256:c79ce43e1c3ca2ca9e38b1b795f5fad18cda7463889408030489a6dad2925eef`
- **Manifest:** `.review-lineage/pending/run_headmove_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Git commit holding the result tree:** `036e86fde1810e6d52fae3ac807b54ab5f6d2057`

## What moved the code

The 2026-07-29 planning session wrote its own context updates **after** the
proposal ingress at `art_findings_graph_proposal_20260729` captured
`sha256:60c004f5…`. Two in-scope files changed:

| File | Change |
|---|---|
| `CLAUDE.md` | Known Issues re-derived over 105 cases: 12 open, 8 planned across the three 2026-07-29 guides; the *Not graph cases* keyword-hit episode compressed into `docs/pipeline-notes.md` |
| `docs/pipeline-notes.md` | One gotcha added — an item can sit on the *Not graph cases* list while a case for it exists, and only the title comparison finds it |

The three guides themselves and the ten ingress events are **not** part of this
delta: `docs/impl-guides` is a recorded snapshot exclusion and `.review-lineage`
is a `DEFAULT_EXCLUSIONS` member, so neither moves the head.

## What this receipt asserts, and what it does not

It asserts that code arrived at `sha256:c79ce43e…` and that a canonical snapshot
in the active root's exact repository/component scope verifies against it. It is
attemptless — `attempt_ids` and `case_ids` are both empty — so it claims no
repair, closes no case, and is not an attempt. Documentation state is the whole
of the delta; no source file changed.

Recorded by `/start-impl` under `### Out-of-pipeline code movement`
(`references/lineage-v4.md`) so the three 2026-07-29 guides' attempts can open at
the head the tree actually holds.
