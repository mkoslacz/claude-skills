# Cycle plan — delivery — flow-speed delivery, chapters 2 to 5

**Toolkit version:** 12.0.1
**Generated:** 2026-09-02 21:59:52 CEST
**Parent cycle:** docs/impl-guides/review-cycle-delivery-20260902-2159.md
**Commit:** 38f254661abe0660e4ff136ad599c8b0d9b15a8c — docs: restore two session-learnings reports parked out of the tree
**Entry artifact:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md
**First guide:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md
**Adopted guide:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md
**Goal doc:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-goal.md
**Severity floor:** low
**Start profile:** default
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope

The operator named three committed implementation guides and asked for each to be driven to
completion in a stated order. This is the third and largest: a `delivery` entry resumed from
committed evidence, carrying **75 cards over 75 distinct original refs** in four sequential chapters.
The two preceding cycles are closed — the Node gate browser preflight (`IMPL-1`, verified) and the
seven-card stranded-work recovery (all seven verified, two `IV-nn` open and out of this cycle's
target lineage).

The guide's full target lineage is its own `## Handoff` `Scope:` row, which enumerates all 75 refs
across 25 source reports; it is not restated here, because a plan that retypes an immutable guide's
scope creates a second copy that can drift from it. **This cycle's target lineage is exactly that
row.**

Its stated precondition is met and was checked rather than assumed: the guide requires the target-IV
guide carrying `IMPL-78` to complete first, and
`docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md`
records `IMPL-78` `verified` at `076a2db`, so the guide corpus sweep is live and protects
everything this guide writes.

### Round 1 admits all 75 cards; chapter 2's eleven run first

The eleven below are the first wave group, and all eleven refs were open at emission

| Card | Target source ref | Severity | State at `O(0)` |
|---|---|---|---|
| `#IMPL-8` | `docs/audits/operator-findings-20260831-1626-learning-ingest.md#OP-01` | ⚠️ med. | verification open |
| `#IMPL-9` | `docs/audits/operator-findings-20260831-1626-learning-ingest.md#OP-02` | ⚠️ med. | verification open |
| `#IMPL-10` | `docs/audits/operator-findings-20260831-1626-learning-ingest.md#OP-03` | ⚠️ med. | verification open |
| `#IMPL-11` | `docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-01` | ⚠️ med. | verification open |
| `#IMPL-12` | `docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-04` | ⚠️ med. | verification open |
| `#IMPL-13` | `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-04` | ⚠️ med. | verification open |
| `#IMPL-80` | `docs/audits/operator-findings-20260901-1656-runtime-detection-and-delegation-scope.md#OP-01` | ⚠️ med. | not attempted |
| `#IMPL-81` | `docs/audits/operator-findings-20260901-1656-runtime-detection-and-delegation-scope.md#OP-02` | ⚠️ med. | not attempted |
| `#IMPL-82` | `docs/audits/operator-findings-20260901-1656-runtime-detection-and-delegation-scope.md#OP-03` | ⚠️ med. | not attempted |
| `#IMPL-83` | `docs/audits/operator-findings-20260901-1656-runtime-detection-and-delegation-scope.md#OP-05` | ⚠️ med. | not attempted |
| `#IMPL-85` | `docs/audits/operator-findings-20260901-1754-gate-reader-deadlock.md#OP-01` | ❌ crit. | not attempted |

Card refs are shorthand against the adopted guide, whose exact path is the header's
`**Adopted guide:**`. All eleven were confirmed open by `finding_guard.py open` at the baseline
commit — a verdict re-confirmed at emission rather than carried from the guide's own `Evidence` row.

**The admitted attempt is all 75 cards, not these eleven.** The guide states each chapter is its own
round; the phase machine cannot express that, and the Goal doc's `## Why round 1 admits all 75
cards` carries the measurement. In one line: `required_implementation_cards` returns the whole
target set on an initial attempt, so an eleven-card selection raises `ScopeViolation` while all 75
returns ACCEPTED at `delivery_round 1/12`. The chapters survive as ordered wave groups inside that
one attempt, which is what the operator's own cadence — one `/impl-verify` per delivery round, not
per wave — already asked for.

## Why the chapter-2 wave order departs from the guide's own plan

The Goal doc's `## Wave order` section owns the measurement and the corrected composition; it is not
duplicated here. In one line: the guide schedules `IMPL-13`, the chapter's single owner of the
`tests/fixtures/skill-behaviour/context-budget.json` re-record, in wave 4 of 7, while `IMPL-82`
(wave 5) and `IMPL-85` (wave 7) both add bytes to a file that sits on a family maximum — so the
committed order ends the chapter with a byte-exact fixture assertion red and no card owning the
repair. This cycle runs `IMPL-13` last and collapses seven single-agent waves into three on the
guide's own declared file ownership and dependencies. The deviation is recorded in the round's
implementation report; the guide is not edited.

## Steps
| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | this plan plus the Goal doc, adopted against the exact existing guide | no | executing |
| 2 | implement | `begin_implementation_attempt` on the exact guide and all 75 cards — ACCEPTED at `delivery_round 1/12` — then `/start-impl docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md` | no | one admitted attempt; every wave group runs inside it, chapters in order, `IMPL-13` last within chapter 2 |
| 3 | verify | `/impl-verify docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md {newer impl report}` | yes | protected independent admission; the writer must not be this orchestrator |
| 4 | repair | steps 2–3 again on the exact dirty selection only | no | each dirty repair → fresh verify is the next round; a clean verification consumes none |
| 5 | measure | `/outcome-review {each ordered root} {closing chain head}` | yes | legal only after cumulative clean |
| 6 | re-plan if target work remains | `/impl-guide {newest exact *-verify-report-*.md} low` | no | only for an emitted target `IV-nn`; replaces the current guide and resumes at step 2 |

`{PROFILE}` is the empty suffix throughout: Start profile is `default`.

## Runtime checkpoints
| Value | Resolution |
|---|---|
| source reports | the guide's own `## Handoff` `Scope:` row — 25 distinct reports; never restated here |
| baseline commit | `38f254661abe0660e4ff136ad599c8b0d9b15a8c`; `git cat-file -t` returned `commit` |
| current guide | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`, exact at plan emission |
| Goal package identity | Goal doc + First guide + this plan as Parent cycle, as in the header; copied into every in-loop guide and report |
| start profile | `default`; chapter 2 is 2 `economy` and 9 `standard`, so no promoted projection anywhere |
| pending implementation attempt | ACCEPTED, guide as above, 75 cards, `delivery_round 1/12`, printed before any agent launched; `none` once its report is accepted |
| original roots | the guide's 25 source reports; `docs/audits/merged-review-v5.md` is an entry projection and is evidence, never an effect source |
| resume artifact | the entry guide |
| resumed phase/evidence | `implement`; the guide is unattempted, so there is no chain to replay |
| cost | per executable `/start-impl` → fresh-verify attempt; all 75 cards stay inside round 1 |
| artifact naming | stem-minted per `references/review-lifecycle.md` → `## Artifact names`: stem `merged-review-v5`, so this round's report is `docs/impl-guides/merged-review-v5-impl-report-YYYYMMDD-HHMM.md` |
| invocation interface | open — named interface cards independently verified, phase tests green |
| known-red baseline | `tests.test_skill_behaviour` (10) and `tests.test_dependency_contract` (1), operator-declared; anything else red belongs to this cycle |

## Termination
| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the global open set between `O(n)` observations | this plan |
| stall window K | 2 | goal-loop default |
| round bound | 12 implementation → fresh-verify attempts, cycle-wide; round 1 spent at admission; block only before `/start-impl` attempt 13 | this plan — one full attempt plus an eleven-round repair budget |
| severity floor | low | the guide's `Severity filter: low`, and the operator's mandate to drive the guide to completion |

## Cost, stated before implementation starts

```text
attempt_cost(round) = 2 + implementation_agents(round)
round 1  all 75 cards in one admitted attempt, four ordered wave groups
         chapter 2  11 cards   8 agent slots over 3 waves
         chapter 3   6 cards   4 agent slots
         chapter 4  52 cards  20 agent slots
         chapter 5   6 cards   3 agent slots
         implementation_agents(1) = 35                     -> 37
guide_sessions   = 1  (this package; the guide already exists)
outcome_sessions = 25 (one per ordered original root, after cumulative clean)
sessions(delivery, no repair) = 1 + 37 + 25 = 63
```

That is the floor, not the estimate: every dirty verification adds another `attempt_cost` round.
With all 75 cards inside round 1, the remaining eleven rounds of the bound are entirely repair
budget — which is the right shape, because a 75-card verification is where dirt is found, not
avoided.

## Operator gates armed

| Gate | Armed for | What stops |
|---|---|---|
| proposed decision row | any `rejected`, `discharged` or `landed` proposal | only an operator-confirmed row closes a finding |
| version bump | `CHANGELOG.md` and `version.txt` | operator act outside card scope |
| scope change | anything outside the guide's 75 refs | the five `OP-nn` findings this session filed are open backlog, **not** in this cycle's lineage |
| card needing a decision | any card the guide marks so | copied into the gate table when it fires |
| subject not converging | a subject re-entering under a fresh ID | `impl-guide` Step 1 supplies the count |

## Open-set ledger

| Iter | Observation | `left(n)` | `entered(n)` | open-set size | Notes |
|---|---|---|---|---|---|
| 0 | `O(0)` at `38f254661abe0660e4ff136ad599c8b0d9b15a8c` | — | — | 179 | all 11 chapter-2 target refs open; package emitted, no round spent |
