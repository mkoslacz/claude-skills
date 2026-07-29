# Integration receipt — Known Issues plan-status correction, 2026-07-29

- **Run:** `run_planfix_20260729` (`integration`)
- **Artifact:** `artifact_planfix_20260729` (`integration_receipt`)
- **Operation:** `manual_hotfix` — attemptless movement record
- **Expected head:** `sha256:1c09247181a6c621d614ba0471871c994c8970d0ef2c3fdb873719b84fc6c97c`
- **Result head:** `sha256:0c5c7b8714863b64dd565c25377682c2feb43b8f517ddcd81dadfbf7defef62f`
- **Manifest:** `.review-lineage/pending/run_planfix_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Git commit holding the result tree:** `5309f39`

## What moved the code

One file: `CLAUDE.md`, one bullet in `### Open cases on the graph`.

It said the four prototype stakeholder-loop capability cases were **unplanned**,
in the same sentence that named the guide they close on. The graph says
otherwise: `art_prototype_loop_plan_20260728` is a registered `guide` artifact,
produced by `run_prototype_loop_planning_20260728`, whose `case_ids` are exactly

- `case_064fdb1c5143b09e75a4552e` — the debug menu shows a browsable changelog
- `case_3907d37f34ef2ca7352cecfd` — a project keeps changelog, Figma export and documentation current by itself
- `case_be1f9051273bfbc33cb232ce` — every demo state is also product use-case documentation
- `case_d1906ee0a7f8e27c1a0eaadb` — stakeholders comment on the published prototype and the agent resolves those comments

across 15 cards in six workstreams. All four remain `open` with
`attempt_count: 0` and `work_state: unstarted` — **planned and not started**,
which is a different state from unplanned and points at a different next action.

## How the error survived

The 2026-07-29 implementation run re-derived the *outcomes* of all 105 cases
from `project-cases`, as the Known Issues preamble requires, and carried the
word "unplanned" forward from the previous revision's prose without checking it
against any guide's `case_ids`. The preamble mandates re-deriving outcome and
subject match; it does not mandate re-deriving plan status, and nothing on the
graph was consulted for that claim.

This is the same defect class the run recorded as finding 3 of
`art_impl_20260729` — a claim about state that is not evidence until someone
re-opens the source — applied to `CLAUDE.md`'s own text rather than to a card's
Context section. It is recorded here rather than in that report because the
report's bytes were already bound when the operator's question surfaced it.

## What this receipt asserts, and what it does not

It asserts that code arrived at `sha256:0c5c7b87…` and that a canonical snapshot
in the active root's exact repository/component scope verifies against it. It is
attemptless — `attempt_ids` and `case_ids` are both empty — so it claims no
repair, closes no case, and is not an attempt. One documentation bullet is the
whole of the delta; no source file, test or skill procedure changed.
