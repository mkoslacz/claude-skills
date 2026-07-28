# Out-of-pipeline code movement receipt — `artifact_cr_v5_move_20260728`

Recorded by `/redo-code-review` while running the shared routing preflight in
`references/lineage-v4.md` (`## Routing preflight` → `### Out-of-pipeline code
movement`). It records that code arrived. It claims no repair, names no case,
carries no attempt, and closes nothing.

## Trigger

The `redo-code-review` preflight returned:

```text
status:  stale
reasons: ["STALE_CODE_HEAD:audited_ref_set"]
```

with exactly one graph head (`evt_v4_verification_recorded`), so the three
distinguishing conditions were checked before concluding the code had moved:

| Condition | Observed |
|---|---|
| Number of graph heads | 1 — `evt_v4_verification_recorded` |
| Graph `current_refs` | `sha256:10a57318af1cec7d48f019b26396b9230dbbdb758ae74d62ec7a2b5c87049338` |
| Verified snapshot of the working tree | `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a` |
| Identity movement? | No — the two differ |

The snapshot was taken in the active root's exact repository/component scope
(`repo_claude_skills` / `toolkit`) with this project's convention exclusions —
the canonical defaults ∪ `docs/audits` ∪ `docs/impl-guides` — and
`verify-snapshot` returned `complete` against it (140 in-scope entries).

## What moved

Uncommitted working-tree edits on top of `69d0a62a0c9c7627db05bd4415af81b96154bcfc`,
made after the round-2 verification (`evt_v4_verification_recorded`) recorded its
outcome at `sha256:10a57318…`:

| Path | Change |
|---|---|
| `CLAUDE.md` | −31/+13 lines. The "Opened by code review v4 — 16 cases" block was curated out after all 16 closed as `verified_resolved`; two conventions were added under *Writing Skills* (the `version-display.md` citation rule, and the rule that a DoD binds every measurement a finding names). |
| `docs/pipeline-notes.md` | −2/+3 lines. |

This is the mandated POST-REPORT documentation write that every review and
verification skill performs *after* its ingest, over a `CLAUDE.md` that sits
inside the audited tree while only `docs/audits` and `docs/impl-guides` are
excluded. It is the known, expected shape recorded in `CLAUDE.md` under *Known
Issues* ("Every review skill invalidates the snapshot it just admitted"), not an
anomaly.

## Boundary

- `operation: manual_hotfix`
- `attempt_ids: []` and `case_ids: []` — a movement record claims no repair, so
  it names no case. The model accepts an empty `case_ids` exactly when
  `attempt_ids` is empty.
- No work state, evidence state, release state or case outcome is asserted or
  changed by this event.
- Only `/impl-verify` may resolve a case. This receipt cannot and does not.

## Refs

- `expected_head_set`: `sha256:10a57318af1cec7d48f019b26396b9230dbbdb758ae74d62ec7a2b5c87049338`
- `result_ref_set`: `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
- Integration run: `run_cr_v5_move_20260728`
- Integration receipt artifact: `artifact_cr_v5_move_20260728` (this document)
