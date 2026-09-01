# Cycle plan — delivery — merged-review-v5 chapter 1

**Toolkit version:** 12.0.1
**Generated:** 2026-09-01 15:32:43
**Parent cycle:** docs/impl-guides/review-cycle-delivery-20260901-1532.md
**Commit:** 1be48718b9aa2991d71a3c67f9285bbcce2b164e — docs: record merged-review-v5 implementation
**Entry artifact:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md
**First guide:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md
**Goal doc:** none — not adopted; see `## Goal package and activation`
**Severity floor:** low
**Start profile:** default
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope

The operator named an exact implementation report and asked for verification, any repairs it
requires, an outcome review, and any repairs that requires. That is a `delivery` entry resumed from
committed evidence, not a new planning request.

The named guide carries 77 cards in five sequential chapters. Delivery round 1 admitted and
attempted exactly the eight chapter-1 cards; the implementation report's routing receipt records
`begin_implementation_attempt` accepting that eight-card selection as round 1 of bound 5. This
cycle's fixed target lineage is therefore chapter 1 and nothing else. Chapters 2 to 5 are planned
but unattempted work on the same guide, outside this cycle's target subset and outside its success
condition.

**Target lineage (8 refs, all open at emission):**

| Card | Target source ref | Severity | Round-1 implementation outcome |
|---|---|---|---|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1` | `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01` | ⚠️ med. | implemented |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2` | `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11` | ⚠️ med. | implemented |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3` | `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-12` | 💡 low | implemented |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4` | `docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-06` | 💡 low | implemented |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5` | `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-01` | ⚠️ med. | implemented |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6` | `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-02` | ⚠️ med. | implemented |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7` | `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-03` | ⚠️ med. | implemented |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77` | `docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md#OP-01` | ⚠️ med. | **failed** |

**Ordered original roots.** The guide's `## Delivery provenance` records 26 ordered original report
paths for all 77 cards. `docs/audits/merged-review-v5.md` is the `entry_projection` and `work_source`
only; it is never a root and never an effect source.

Five of those 26 roots own the eight chapter-1 findings and are therefore this cycle's outcome
queue, in the guide's own order:

1. `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md`
2. `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md`
3. `docs/audits/operator-findings-20260901-0751-learning-ingest.md`
4. `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md`
5. `docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md`

The remaining 21 roots own only chapters 2 to 5, none of whose cards this round attempted. No
finding of theirs closed here, so `/outcome-review` has nothing to measure on them and they stay
`outcome_pending` for the chapter that actually delivers them. Measuring them now against this
chain head would record a non-measurement as a result.

**Legacy boundary.** `finding_guard.py open --root .` reports 169 open refs at emission. The 161
outside the table above are legacy integrity evidence. They stay visible in every global `O(n)`
observation and never become target cards without an operator-confirmed scope change, which would
end this run `blocked`.

## Steps
| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | none — resumed from committed evidence | no | the guide already exists and is immutable; no `/impl-guide` runs until a target `IV-nn` or an effect branch requires one |
| 2 | implement | `{preflight: begin_implementation_attempt on docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md for the exact repair set; repair: /start-impl docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md {repair IDs} {exact verify report}}` | no | round 1 is already spent and accepted; the next admission is round 2 |
| 3 | verify | `/impl-verify docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md {newer impl report}` | yes | round 1's verification runs against `…-impl-report-20260901-1411.md`, previous chain head `none` |
| 4 | measure | `/outcome-review {root source report path} {closing verification-chain head}` | yes | legal only after cumulative clean; one fresh session per chapter-1 root, all against the same head |
| 5 | re-plan if target work remains | `/impl-guide {newest exact *-verify-report-*.md} low` | no | only for an emitted target `IV-nn`; its output replaces the current guide and resumes at step 2 |
| 6 | code re-review | not applicable — `delivery` runs no `/redo-code-review` | — | — |

`{PROFILE}` is the empty suffix throughout: Start profile is `default`.

A `Fresh session: yes` row is executed by a launched no-history agent whose brief begins with the
validated exact stdout of
`python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/context_packet.py full-prefix --toolkit-root /Users/botmateusz/workspaces/claude/claude-skills`,
then its mechanical launch envelope, then only the exact invocation and paths,
`references/untrusted-content.md`, and the ban on implementation reasoning.

## Runtime checkpoints
| Value | Resolution |
|---|---|
| source reports | 26 ordered original roots in the guide; the 5 chapter-1 roots listed above are this cycle's outcome queue |
| baseline commit | `1be48718b9aa2991d71a3c67f9285bbcce2b164e`; `git cat-file -t` returned `commit` |
| current guide | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md` |
| Goal package identity | none — this guide is standalone; see `## Goal package and activation` |
| start profile | `default`; every downstream invocation carries the empty profile suffix |
| pending implementation attempt | none — round 1's attempt was admitted and its report accepted |
| original roots | the guide's 26 ordered source paths; never substituted by `docs/audits/merged-review-v5.md` |
| resume artifact | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` |
| resumed phase/evidence | `verify`, seeded by that exact implementation report with previous verification-chain head `none` |
| cost | per executable `/start-impl` → fresh-verify attempt; the five chapters are not five rounds |
| invocation interface | open — `/start-impl {guide} {repair IDs} {verify report}` and `/impl-verify {guide} {impl report}` are the active forms |
| protected admission route | `claude-code.workflow.agent`; `protected_runtime_record.py --preflight` returned `status: ready` before launch |
| writer terminal evidence | Codex rollout `/Users/botmateusz/.codex/sessions/2026/09/01/rollout-2026-09-01T12-52-24-01a05c99-4854-74a3-b94b-645118fb1b42.jsonl`, owner `01a05c99-4854-74a3-b94b-645118fb1b42`, terminal state `complete` |

## Ordering constraint this plan is subject to

`references/runtime-execution.md`'s direct protected admission requires every admitted writer row's
`final_head` to equal the verifier's admitted HEAD. HEAD is the integrator's terminal commit
`1be4871` and the tree is clean, so **no commit from any other lineage may land before the round-1
verification report commits.** This plan is therefore authored before the verification and committed
after it, at the first point where a commit cannot invalidate a pending admission — after a
verification report commits and before the next `/start-impl`. That ordering is a consequence of the
admission contract, not a deviation from it; the same rule governs every later round.

## Goal package and activation

No Goal package is created or adopted for this cycle, and that is a fail-closed consequence rather
than a preference. `references/goal-loop.md`'s adopt-in-place route would write a goal doc naming
this guide as `First guide` and this plan as `Parent cycle`. But
`docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` is already
committed and immutable, and it records `Goal doc: none — standalone guide has no Goal package` and
`Parent cycle: none`. `impl-verify`'s invocation contract fails closed unless the guide, the goal
doc or parent plan, and the implementation report agree byte-for-byte on that five-value tuple.
Minting a goal doc now would therefore block the verification of work that is already done.

This plan consequently declares `Goal doc: none` and does not claim to be a Goal `Parent cycle` for
that guide. The loop is driven directly through `references/prototype-delivery-phase-machine.md`.
`Goal loop available: no`.

## Termination
| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the global open set between `O(n)` observations | this plan |
| stall window K | 2 | goal-loop default |
| round bound | 5 implementation → fresh-verify attempts, cycle-wide; round 1 is spent; block only before `/start-impl` attempt 6 | the implementation report's own `Delivery round: 1 of 5` |
| severity floor | low | the guide's `Severity filter: low` |
| subject recurrence | measured per entering ref from the first `O(n)` observation onward | `impl-guide` Step 1 |
| success | every chapter-1 target card cumulatively `verified`, no open target `IV-nn`, all global gates complete, each of the 5 chapter-1 roots measured by `/outcome-review` against the same clean chain head, and a drained effect queue | this plan |

Success is scoped to the eight chapter-1 refs. The 161 legacy refs remain reported and open; they
are not a success condition and adopting one would fire the scope gate.

## Open set at emission
`O(0)` holds 169 refs; `python3 references/finding_guard.py open --root .` prints them all. The
target subset at emission is exactly the eight refs in `## Scope`, each open:

| Ref | State | Severity | Target scope |
|---|---|---|---|
| `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01` | verification open | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11` | not verified | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-12` | not verified | 💡 low | yes |
| `docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-06` | not verified | 💡 low | yes |
| `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-01` | not verified | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-02` | not verified | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-03` | not verified | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md#OP-01` | not verified | ⚠️ med. | yes |

Every other open ref is legacy integrity evidence outside this cycle's planning scope.

## Operator gates
| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged`, or `landed` row a skill proposes | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change | approve or decline the release act |
| scope change | `entered(n)` contains a ref outside the eight-ref chapter-1 lineage | include it or leave it outside; never card it first |
| decision-needed card | the guide marks a card as needing a decision | answer the card's exact question |
| non-converging subject | recurrence reaches the recorded threshold | decide whether to change scope or stop |

`IMPL-77` is the gate most likely to fire. Its round-1 evidence states that the required Git-ancestry
sweep landed and then measured 23 failures across 36 existing tracked guides, and that no in-scope
correction exists without either weakening the required predicate or editing immutable guides. Both
of those are operator decisions, not card work. If the verification confirms that reading, the loop
stops and asks rather than choosing.

## Cost

Round 1 is already spent: `/start-impl` plus eight isolated Codex workers, integrated. Its measured
wall clock is in the implementation report's cost vector (baseline Python runner 415.8 s, integrated
full runner 576.6 s, Node 22 test 131.1 s, Node 22 coverage 42.6 s, npm ci 52 s; tokens and money
`unavailable` from that runtime).

- Round 1 verification: 1 fresh no-history session. Launched.
- Each dirty repair round: `attempt_cost = 2 + implementation_agents(round)`; the agent count is
  resolved at the pre-implementation checkpoint from the exact repair selection, never invented here.
- Outcome: 1 fresh session per ordered original root, run only after cumulative clean.
- `bytes(guide)`: 477,632 B (`wc -c` on `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md`,
  as recorded by round 1). No byte ceiling applies.

## Iteration ledger — one row per open-set observation, accumulated for one terminal artifact
`Iter` is the `O(n)` observation, never the delivery-round counter. The accumulated rows are written
exactly once, at the terminator, to
`docs/impl-guides/review-cycle-delivery-20260901-1532-ledger-YYYYMMDD-HHMM.md`, and never appended to
this plan.

| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1/5 | verify | 169 refs, enumerated by `finding_guard.py open --root .` at `1be4871` | — (emission) | — (emission) | the 8 chapter-1 refs above | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md` | round 1 spent | baseline | none fired | none |
