# Integration receipt — pipeline contract remediation, round 2 (rebound)

- **Artifact:** `artifact_pc_r2_rebound_20260728`
- **Run:** `run_pc_r2_integration_20260728` (`run_type: integration`)
- **Operation:** `cherry_pick`
- **Guide:** `artifact_pipeline_contract_plan_20260728`
- **Supersedes:** `artifact_pc_r2_integration_20260728`, which is registered, unmutated and **never used by an integration** — see below
- **Toolkit version:** 1.23.0

## Why a second receipt exists

The first receipt named the attempts this round actually opened and worked under:
`attempt_pc_d_proposal_root` and `attempt_pc_e_ingress_clock`. Its bytes were
registered before the integration was attempted, and the integration was then
**refused** with `INTEGRATION_ATTEMPT_HEAD_MISMATCH`.

The first receipt is not edited and not withdrawn. Its bytes still verify
(`verify-artifact` → `complete`); it simply describes an integration that could not
be appended. This document is the revision that could.

## The refusal, and why nothing could satisfy it

Those two attempts opened at `sha256:d2e489a9…`, which was `current_refs` at the
time. Before this integration could be appended, a **concurrent session** recorded
`evt_planning_source_movement`, advancing `current_refs` to `sha256:c0f1d442…`.

`_apply_integration` imposes two conditions that a concurrent head move separates:

| Site | Condition |
|---|---|
| `lineage/projection_handlers.py:1034` | the integration's `expected_head_set` must equal `current_refs` |
| `lineage/projection_handlers.py:1067` | it must also equal **every attached attempt's** `expected_head_set` |

Once a third party advances the head, no value satisfies both, and nothing can
rejoin them. The two original attempts are `implemented` on the graph and
**permanently unintegrable** — through no fault of the work.

**This is a defect in the contract's concurrency model, and it has no case yet.** It
is the same class as the review's row 4 — a mandated step made unsatisfiable by two
individually-correct gates — reached by a different mechanism: *the
attempt→integration window is not concurrency-safe, and any other writer advancing
the head strands every attempt open at that moment.* A review must observe it before
it can be planned.

## Attempts bound

| Attempt | Card | Cases | Carries |
|---|---|---|---|
| `attempt_pc_d_proposal_root_at_current` | IMPL-4 | 1 | identical hypothesis + root-cause digests to `attempt_pc_d_proposal_root` |
| `attempt_pc_e_ingress_clock_at_current` | IMPL-5 | 1 | identical hypothesis + root-cause digests to `attempt_pc_e_ingress_clock` |

`case_ids` is the exact union: **2 cases**. IMPL-9 is round 3.

**No code was re-run and none changed.** Commit `9f04acb` is the same tree either
way; these attempts re-bind the same hypotheses to the head the graph actually
holds, and carry the stranded attempts' evidence verbatim. The stranded pair is
deliberately left on the graph rather than hidden — it is the truthful record that
this work was done under a head a third party moved.

## Heads

| | Ref set |
|---|---|
| `expected_head_set` (graph `current_refs`) | `sha256:c0f1d44225785e7823e32da9ce6f77b76bd6e9ee928fc181f767441d575440cb` |
| `result_ref_set` (verified snapshot at the round commit) | `sha256:0b5138afcf3aa981db8e8c84e9cd032c8ef16a9b1b7e705a6d650f3c7cf1d227` |

Round-2 merge commit `9f04acb`, on `main`. `verify-snapshot` → `complete`.

## What the round did

**IMPL-4** added `proposal` as a fifth `ROOT_BOOTSTRAP_SOURCE_KINDS` member. Before,
a caller could not declare the marker at all —
`UNKNOWN_ROOT_BOOTSTRAP_SOURCE_KIND:proposal` — so a graph rooted on operator intent
alone was indistinguishable from one rooted on a full review. After, it carries
`ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:proposal`, surfaced by the resolver on both
the `impl-guide` and `root-review` flows and by `lint`. All fourteen consumers of the
constant were enumerated and every one is generic over the string, so no other
production file changed.

**IMPL-5** carried the movement-delivered `recorded_at` escape on a real attempt and
found the guard insufficient: both existing tests assert **shape** only, and deleting
the threading from `ingest_findings` left five of six green. A behavioural test now
writes a head two hours ahead of true UTC, shows the ingress refused, and shows the
same request accepted once the parent's instant is restated.

**It also corrected this session's own diagnosis, by measurement.** The card offered
"make the pipeline write true UTC" as an option; `utc_now()` is `datetime.now(UTC)`
and always was — measured `11:40:51Z` against a `13:40:51+0200` local clock. Every
skewed stamp on this ledger came from a **hand-authored `--event` document**, not from
the pipeline, so that option would have prevented nothing. The decision taken instead:
`recorded_at` is an instant whose offset must be true, `Z` means UTC and nothing else,
and a writer preferring its wall clock carries the real offset — which
`RFC3339_PATTERN` already admits and `_instant` already compares, so the decision
needed no code to be implementable, only to be findable.

Two incidental defects were found and fixed while carrying it: a docstring at the
refusal site still claimed the ingress has no `recorded_at` field — false since the
movement, and the exact advice that cost 1h50m — and an `if __name__ == "__main__"`
block sat above a class appended later, so a module-direct run collected 19 of 25
tests and neither ingress test among them.

## Evidence

- `python3 -m unittest discover -s tests -t .` → **445 tests, OK** (baseline 435)
- `ruff` clean · `mypy` clean, 13 source files
- `coverage report` → **76.7%**, exit 0 against `fail_under=73`
- `lint --root .` → `complete`
- 9 hand mutation probes across the two workstreams, all caught

**The round's own appends honoured the convention it decided.** True UTC was behind
the parent's stamp, so every `attempt_progressed` restated the parent's instant
rather than inventing a later one — the documented remedy, applied mechanically.

## Cross-file work applied at merge

- `references/lineage-v4.md` — the contract said **nothing** about the clock, only an
  example timestamp. The decided convention, the reason wall-clock-labelled-`Z` is
  never legal, and the four-step procedure for meeting a head stamped in the future
  now sit beside the event-envelope description. Raised by E, whose round-2 sibling
  owned the file.

## Boundary

**Unverified.** No `/impl-verify` has run; both cases remain `open`. Merged to local
`main` only — not pushed, not deployed, not live.
