# Cycle plan — delivery — Scope B: the review surface and the toolkit rules this session found

**Toolkit version:** 6.0.1
**Generated:** 2026-08-06 15:42:06
**Commit:** `c8debd2575f11d3e7d2bf6f4835617747559ae82` — docs: reject IV-09, IV-10, IV-11; the goal-prompt bound is guarded nowhere [operator decision, OP-01]
**Branch:** main
**Entry artifact:** `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md`
**Goal loop available:** yes — the condition string is
`docs/impl-guides/review-cycle-delivery-20260806-1542-goal-condition.txt`

> **Do not paste this file into `/goal`.** This plan is the operator-facing artifact — 8,299
> characters, twice the 4,000-character ceiling `/goal` enforces. The paste-ready condition string is
> the separate `.txt` named above, measured at **3,625 characters / 3,778 bytes**. Measured, not
> predicted: pasting this plan was tried and `/goal` refused it with
> `Goal condition is limited to 4000 characters (got 8306)`. Two artifacts, one ceiling, and only one
> of them is bounded by it — which is the substance of
> `docs/audits/operator-findings-20260806-1540.md#OP-01`.

This plan invokes nothing. It is text for the harness to run, and the operator can stop between any
two steps. The only command this skill ran while writing it is `finding_guard.py open`, a read-only
derivation.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | implement | `/start-impl docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md` | no | 5 rounds, 12 agents. Iteration 1 **skips `/impl-guide`** — the entry artifact is already a guide |
| 2 | verify | `/impl-verify docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md` | yes | its own instruction requires a fresh session |
| 3 | measure | `/outcome-review {source report} {the report that closed its findings}` | yes | its own instruction requires a fresh session. Skip in an iteration that closed nothing |
| 4 | plan | `/impl-guide {the newest verification report}` | no | severity filter: none — every finding down to 💡 low becomes a card, matching the entry guide |
| 5 | loop | steps 1–4 | — | until a terminator fires |

**The re-measurement branch applies here and has already been exercised once in this cycle's
lineage.** When every open ref is carried by a `partial` card of the entry guide and each can still
converge, that iteration is step 2 alone against the **original** guide, and step 4 is skipped. A
finding no card plans, and a card that `failed` on a blocker, still need step 4.

## Termination

| Element | Value | Where it comes from |
|---|---|---|
| progress measure | the exact ref **set** leaving the open set between iterations, `left(n) = O(n-1) \ O(n)` | this plan |
| stall window `K` | **2** consecutive iterations with `left(n)` empty | goal-loop default |
| round bound | **5** delivery iterations, cycle-wide | goal-loop default |
| severity floor | **medium** — no open `⚠️ med.` or `❌ crit.` ref in scope | operator argument (default) |
| subject recurrence | counted per entering ref by `impl-guide` Step 1; the loop carries the count into its ledger and stops on that gate | `impl-guide/SKILL.md` Step 1 |
| success | no open ref of this cycle's scope at or above the floor | this plan |

`entered(n)` is recorded and **never netted against** `left(n)`. `|O(n)|` is printed for the operator
and is never a terminator — this cycle's own lineage closed 6 findings and emitted 16 in one
iteration, which a count-based loop would read as regress.

## Open set at emission — O(0), 18 refs in this cycle's scope

Severity is read from each ref's own row in its own source report; `open` reports identity and state
only.

| Ref | State | Severity |
|---|---|---|
| `docs/audits/operator-findings-20260806-1300.md#OP-01` | not attempted | ⚠️ med. |
| `docs/audits/operator-findings-20260806-1300.md#OP-02` | not attempted | ⚠️ med. |
| `docs/audits/operator-findings-20260806-1300.md#OP-03` | not attempted | 💡 low |
| `docs/audits/operator-findings-20260806-1400.md#OP-01` | not attempted | ⚠️ med. |
| `docs/audits/operator-findings-20260806-1400.md#OP-02` | not attempted | ⚠️ med. |
| `docs/audits/operator-findings-20260806-1400.md#OP-03` | not attempted | ⚠️ med. |
| `docs/audits/operator-findings-20260806-1400.md#OP-04` | not attempted | ⚠️ med. |
| `docs/audits/operator-findings-20260806-1400.md#OP-05` | not attempted | ⚠️ med. |
| `docs/audits/operator-findings-20260806-1433.md#OP-01` | not attempted | ⚠️ med. |
| `docs/audits/operator-findings-20260806-1540.md#OP-01` | **unplanned — no card** | ⚠️ med. |
| `…-1025-verify-report-20260806-1416.md#IV-01` | not attempted | ⚠️ med. |
| `…-1025-verify-report-20260806-1416.md#IV-02` | not attempted | ⚠️ med. |
| `…-1025-verify-report-20260806-1416.md#IV-03` | not attempted | 💡 low |
| `…-1025-verify-report-20260806-1416.md#IV-04` | not attempted | 💡 low |
| `…-1025-verify-report-20260806-1416.md#IV-05` | not attempted | 💡 low |
| `…-1025-verify-report-20260806-1416.md#IV-06` | not attempted | 💡 low |
| `…-1025-verify-report-20260806-1416.md#IV-07` | not attempted | 💡 low |
| `…-1025-verify-report-20260806-1416.md#IV-08` | not attempted | 💡 low |

**11 at or above the `medium` floor; 7 below it.** Success is the 11 leaving, not all 18.

`docs/audits/operator-findings-20260806-1540.md#OP-01` is in scope by the operator's request in the
turn that raised it, and **no card plans it** — the entry guide was committed before it existed. It
enters at the first step 4, not by widening step 1's mandate.

Repo-wide the open set is **207** refs. This cycle owns 18 of them; the remaining 189 are backlog
outside this entry artifact and are **not** this loop's mandate. Adopting any of them is gate 3.

## Operator gates

| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed rejection | a skill proposes a `## Finding decisions` row | confirm or decline, per ref — only an operator-confirmed row closes a finding |
| version bump | `version.txt` / `CHANGELOG.md` at a round's end | bump and to what, or skip |
| scope change | any ref adopted that this plan's O(0) does not list — including one a later report emits into a different scope | adopt or leave, per ref |
| **IMPL-1's byte decision** | the entry guide's own operator gate before its Round 2: if moving material to an on-demand reference cannot buy meaningful room against `design-prototype/SKILL.md`'s 24 B | raise the ceiling with a recorded argument, or take a different structural route — an operator decision, never an implementer's |
| **IMPL-11 / IMPL-13 probe-free cards** | both are comment-only and specify **no** revert probe by design | confirm that "reddens nothing by construction" is the accepted answer rather than a manufactured probe |
| subject recurrence | `impl-guide` Step 1 counts the cycles an entering ref's subject has consumed and stops on its own threshold | continue on that subject at all, given the accumulated cost |

Watch list carried into the ledger, below the gate threshold at emission: **`design-prototype/SKILL.md`'s
documentation capacity** sits at one prior cycle with a fresh finding — a second reaches the gate.
**The class sweep's width** has one prior cycle and two comments on it; a third fresh finding reaches
the gate.

## Cost

The entry guide's execution plan lists **12 implementation agents** across rounds 1–4, plus a
sequential integration round the orchestrator runs.

```text
sessions per iteration = 4 + 12 = 16
worst case             = 5 × 16 = 80 sessions
```

The 4 is `impl-guide`, the `start-impl` orchestrator, `impl-verify` and `outcome-review`. **80 is the
bound, not the estimate** — iteration 1 skips `/impl-guide` (15), and any iteration closing nothing
skips `/outcome-review`. A lower round bound is the single most effective lever if that number is
too large; say so before the loop starts rather than after iteration 3.

## Iteration ledger — printed into the reply every iteration, never appended to this file

This plan is a committed lifecycle artifact and the immutability guard forbids rewriting it. When the
loop reaches a terminator, write the accumulated rows once to
`docs/impl-guides/review-cycle-delivery-20260806-1542-ledger-YYYYMMDD-HHMM.md` — minute-stamped, never
appended to again.

| Iter | left | entered | open | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|

## Why this plan carries no `## Handoff` block

A cycle plan plans no cards and mints no findings, so it is not a lifecycle artifact and owns no
Handoff scope — the same reason the goal document carries none. The refs this cycle covers are the
`## Open set at emission` table above; the guide and the reports it points at carry their own
Handoffs. This was measured rather than assumed: an earlier draft did carry one, and
`finding_guard.py check` refused it with `Handoff Scope exact refs differ: expected []`.
