# Integration receipt — the planning-source types moved into one home

- **Artifact:** `art_planning_source_move_20260728`
- **Run:** `run_planning_source_move_20260728` (`run_type: integration`)
- **Operation:** `manual_hotfix` — attemptless movement record
- **Toolkit version:** 1.23.0

## What this receipt is

Code arrived in the working tree outside the pipeline. `attempt_ids` and
`case_ids` are both empty: this record claims **no repair, no case and no
closure**, per `### Out-of-pipeline code movement`.

It shares the unusual property of `artifact_ingress_clock_move_20260728`, and
for a related reason: the change it records *is* a repair, and the contract is
explicit that a movement record never stands in for work. It is recorded this
way because the defect sat on the last step of the route that would have planned
it — a proposal could open a case and no guide naming that proposal could ever
be registered — and the operator asked for it fixed in the same session that hit
it. The honest ledger is therefore this event, and a real attempt over the same
defect if a review opens one.

## Heads

| | Ref set |
|---|---|
| `expected_head_set` (graph `current_refs`) | `sha256:d2e489a9167e2f40885b8da26a4789cccc0afab65eb10027e786371f1a592f64` |
| `result_ref_set` (verified snapshot) | `sha256:c0f1d44225785e7823e32da9ce6f77b76bd6e9ee928fc181f767441d575440cb` |

Commit `d646b8c`. Snapshot `.review-lineage/pending/prototype-loop-postfix.snapshot.json`,
`verify-snapshot` → `complete`. Exclusions: `DEFAULT_EXCLUSIONS` unioned with this
run's `docs/audits` and `docs/impl-guides`.

## What moved

`lineage/schema.py`, `lineage/model.py`, `lineage/resolver.py`,
`lineage/projection_handlers.py`, `tests/test_lineage_v4_planning_window.py`.

`GUIDE_SOURCE_ARTIFACT_TYPES` moves to `lineage/schema.py` — the layer both
readers may import, since `projection_handlers.py` cannot import `resolver.py`
without an upward import — and is re-exported through `model.py` and
`resolver.py` so every existing import site is unchanged. `_apply_artifact`
reads that constant instead of its own literal.

## Why it could not go through the pipeline

The set of artifact types a guide may be planned from existed in three places.
`lineage/resolver.py` admitted `{implementation_report, legacy, merged_review,
proposal, review, verification_report}`; `_apply_artifact` gated the same
decision on an inline `{"review", "merged_review", "verification_report",
"legacy"}`. A preflight therefore returned `complete` and the registration that
followed returned:

```
GUIDE_SOURCE_ARTIFACT_TYPE_MISMATCH
```

`tests/test_lineage_v4_planning_window.py` already asserted the containment
direction between `CASE_OPENING_ARTIFACT_TYPES` and the resolver's set, and
passed throughout: nothing compared either against the projection's literal.
This is the third recurrence of the repository's own recorded gotcha — *a fix
that names its sites will be incomplete, and the guard is an absence test*.

The consequence was that the operator-proposal route was dead at its last step:
`ingest-proposal` opened capability cases, `resolve` returned
`create_plan_only`, and `register-artifact` refused the plan. Two proposal
artifacts and four capability cases were already on this ledger when it was
found. `implementation_report` was dead the same way and nobody had exercised it.

## Verification

Measured before the change on an isolated copy of this ledger: the same
`artifact_registered` event returned `GUIDE_SOURCE_ARTIFACT_TYPE_MISMATCH`
unpatched and `complete` patched, with the copied ledger linting clean. In the
main tree afterwards: `python3 -m unittest discover -s tests -t .` — 436 tests,
OK; `python3 -m ruff check .` — all checks passed; `python3 -m mypy` — no issues
in 13 source files.

The new test drives the write path once per type the resolver admits, rather
than searching for the literal: a textual search cannot tell a rival set from a
legitimate comparison against one type, and asserting the constant is imported
where it is used today would pass against a fourth site added tomorrow.
Mutation-checked — reinstating the old literal fails it on exactly
`proposal` and `implementation_report`, and on nothing else.

## What this receipt does not claim

No case is named and no attempt is attached. `version.txt` and `CHANGELOG.md`
are deliberately untouched: a second session was mid-round on this repository
when this landed, and two sessions claiming one version is the failure the
release step exists to avoid. Whoever integrates that round carries this change
into its release.
