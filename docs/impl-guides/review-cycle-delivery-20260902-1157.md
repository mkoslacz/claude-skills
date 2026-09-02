# Cycle plan — delivery — stranded work recovery and plan integrity

**Toolkit version:** 12.0.1
**Generated:** 2026-09-02 11:57:57
**Parent cycle:** docs/impl-guides/review-cycle-delivery-20260902-1157.md
**Commit:** 5fb9905552ad7f12295893cccec497bccb7304d7 — docs: independently verify the Node gate browser preflight [IMPL-1]
**Entry artifact:** docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md
**First guide:** docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md
**Adopted guide:** docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md
**Goal doc:** docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939-goal.md
**Severity floor:** low
**Start profile:** default
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope

The operator named an exact committed implementation guide and asked for it to be driven to
completion, then asked for its artifact-naming defect to be fixed first. That is a `delivery` entry
resumed from committed evidence.

The guide carries seven cards over seven distinct original findings across six source reports. It is
unattempted: no implementation or verification report names its stem, its `State` is `planned`, and
its `Next` is still a `/start-impl`. This cycle's fixed target lineage is those seven refs and
nothing else.

**Target lineage (7 refs, all open at emission):**

| Card | Target source ref | Severity | State |
|---|---|---|---|
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1` | `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11` | ⚠️ med. | verification open |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-2` | `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-03` | ⚠️ med. | verification open |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-3` | `docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md#OP-01` | ⚠️ med. | verification open |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-4` | `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-01` | ❌ crit. | not attempted |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-5` | `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-02` | ⚠️ med. | not attempted |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-6` | `docs/audits/operator-findings-20260902-0830-plan-dry-run.md#OP-01` | ❌ crit. | not attempted |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-7` | `docs/audits/operator-findings-20260901-2238-lifecycle-artifact-naming.md#OP-01` | ⚠️ med. | not attempted |

The six ordered original roots for outcome measurement are the six `docs/audits/` reports above, in
the order the guide's own `Source:` row lists them.
`docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0849.md` is the first attempt this
guide replaces; it is history, is cited by no card, and is never a root.

## Why `IMPL-7` runs first, against the guide's own wave order

The guide schedules `IMPL-7` in wave 6. That placement is **file-conflict serialization, not
dependency** — the guide says so itself: "waves 4 to 6 are all `high` and separate for the same
reason", the reason being shared files. `IMPL-7` shares `start-impl/SKILL.md` with `IMPL-1` and
`IMPL-2`, and `references/review-lifecycle.md` and `impl-verify/SKILL.md` with `IMPL-4`. Its own card
records `Blocked by: none` and `Blocks: nothing`.

Running it first and alone preserves every constraint that colouring encodes, because no other agent
runs beside it. The guide's one genuine dependency is untouched: `IMPL-5` still precedes `IMPL-6`.

The reason to reorder is measured, not stylistic. The defect `IMPL-7` fixes is already costing
delivery in two ways recorded in this repository today:

- The preceding cycle could not mint a Goal package at all. Its derived goal-doc path was 174 bytes
  against a worst case of 134, which filled the published `/goal` condition template to 4,036
  characters against its 4,000-character ceiling and returned `GATE_RC=1` from
  `tools/lifecycle_gate_dispatch.py`. That cycle ran without a Goal doc, recorded in
  `docs/impl-guides/review-cycle-delivery-20260902-1023.md`.
- That same lineage has one round of headroom left. Measured: the guide basename is 150 B, its
  implementation report 176 B, its verification report 204 B, and the next artifact computes to
  230 B against the 229 B `PATH_COMPONENT_CEILING_BYTES` that `tests/test_lightweight_contract.py`
  enforces. One repair round would have exhausted it — which is how the four already-stranded card
  identities in `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-01`
  reached their state.

This cycle's own goal-doc path is 72 bytes, so this package is unaffected; the reorder is for the
repository, not for this plan's convenience.

## Goal package and activation

Adopted in place against the exact entry guide, per `references/goal-loop.md` →
`## Adopt-in-place continuation`; all four conditions hold and are recorded in the Goal doc. The
Goal doc is `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939-goal.md`, carrying
`BC-1`..`BC-7`. Claude Code's `/goal` is not available in this session, so the condition is not
activated; the loop is driven directly through
`references/prototype-delivery-phase-machine.md`. `Goal loop available: no`.

## Steps
| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | this plan plus the Goal doc, adopted against the exact existing guide | no | executed |
| 2 | implement | `begin_implementation_attempt` on the exact guide and all seven cards, then `/start-impl docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md` | no | one admitted attempt; all waves run inside it, `IMPL-7` first |
| 3 | verify | `/impl-verify docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md {newer impl report}` | yes | protected independent admission; newer exact implementation evidence required |
| 4 | measure | `/outcome-review {each of the six ordered roots} {closing chain head}` | yes | legal only after cumulative clean; six separate fresh sessions against the same head |
| 5 | re-plan if target work remains | `/impl-guide {newest exact *-verify-report-*.md} low` | no | only for an emitted target `IV-nn`; replaces the current guide and resumes at step 2 |

`{PROFILE}` is the empty suffix throughout: Start profile is `default`.

## Runtime checkpoints
| Value | Resolution |
|---|---|
| source reports | the six exact `docs/audits/` paths in `## Scope`, ordered as the guide lists them |
| baseline commit | `5fb9905552ad7f12295893cccec497bccb7304d7`; `git cat-file -t` returned `commit` |
| current guide | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`, exact at plan emission |
| Goal package identity | Goal doc + First guide + this plan as Parent cycle, as in the header; copied into every in-loop guide and report |
| start profile | `default`; one `economy` card, two `standard`, four `high`, so no promoted projection anywhere |
| pending implementation attempt | admission printed before agents; `none` once its report is accepted |
| original roots | the six reports above; never a projection, and never the replaced first attempt |
| resume artifact | the entry guide |
| resumed phase/evidence | `implement`; the guide is unattempted, so there is no chain to replay |
| cost | per executable `/start-impl` → fresh-verify attempt; all seven cards stay inside round 1 |
| invocation interface | open — named interface cards independently verified, phase tests green |

## Termination
| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the global open set between `O(n)` observations | this plan |
| stall window K | 2 | goal-loop default |
| round bound | 5 implementation → fresh-verify attempts, cycle-wide; no round spent at emission; block only before `/start-impl` attempt 6 | this plan |
| severity floor | low | the guide's `Severity filter: low` |
| subject recurrence | measured per entering ref from the first `O(n)` observation onward | `impl-guide` Step 1 |
| success | all seven target cards cumulatively `verified`, no open target `IV-nn`, all global gates complete, `BC-1`..`BC-7` recorded pass, each of the six roots measured by `/outcome-review` against the same clean chain head, and a drained effect queue | this plan |

Success is scoped to the seven target refs. The other 169 open refs remain reported and open; they
are not a success condition and adopting one would fire the scope gate.

## Open set at emission
`O(0)` holds 176 refs; `python3 references/finding_guard.py open --root .` prints them all, and its
first line reads `open findings: 176 / 879`. The target subset at emission is the seven refs in
`## Scope`, each open.

The immediately preceding observation `O(-1)` held 177 refs at `e71907a`. Therefore
`left(0) = {docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md#IV-01}`,
closed by an independently `verified` card in
`docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232-verify-report-20260902-1141.md`,
and `entered(0)` is empty. That verification emitted no `IV-nn`, so no scope gate fires.

Every other open ref is legacy integrity evidence outside this cycle's planning scope.

## Operator gates
| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged`, or `landed` row a skill proposes | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change | approve or decline the release act |
| scope change | `entered(n)` contains a ref outside the seven-ref target lineage | include it or leave it outside; never card it first |
| decision-needed card | the guide marks a card as needing a decision | answer the card's exact question |
| non-converging subject | recurrence reaches the recorded threshold | decide whether to change scope or stop |

No gate fires at emission. The wave reorder is **not** a scope change: the target lineage, the seven
cards and the six roots are exactly the guide's own, and no ref is added or removed. It is recorded
here and in the Goal doc as a plan deviation, and the implementation report records it again.

## Cost

No round is spent at emission.

- Round 1: `/start-impl` with seven agents over seven cards, one card per agent as the guide
  composes it, plus one fresh no-history verification. `attempt_cost(1) = 2 + 7 = 9` sessions.
- Each dirty repair round: `attempt_cost = 2 + implementation_agents(round)`; the agent count is
  resolved at the pre-implementation checkpoint from the exact repair selection, never invented here.
- Outcome: 6 fresh sessions, one per ordered original root, run only after cumulative clean.
- `bytes(guide)`: 45,545 B (`wc -c` on the entry guide). No byte ceiling applies.

Measured gate wall clocks at the preceding commit, for the rounds that follow: `python3
tools/concurrent_test_run.py` 146.1 s on a quiet machine (1920 tests, 47 modules, 2 pre-existing
failures); `npm run test` 66.6 s; `npm run test:coverage` ~22 s; the staged-role dispatcher 6–8 min
for a lifecycle-only plan and longer for a mixed one. Tokens and money are `unavailable` from this
runtime.

## Iteration ledger — one row per open-set observation, accumulated for one terminal artifact
`Iter` is the `O(n)` observation, never the delivery-round counter. The accumulated rows are written
exactly once, at the terminator, to
`docs/impl-guides/review-cycle-delivery-20260902-1157-ledger-YYYYMMDD-HHMM.md`, and never appended
to this plan.

| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0/5 | implement | 176 refs, enumerated by `finding_guard.py open --root .` at `5fb9905` | the one `…-2152.md#IV-01` ref closed by the preceding cycle | none | the 7 refs above | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md` | none spent | baseline | none fired | none |
