# Cycle ledger — delivery — 0837-round residue

**Toolkit version:** 5.10.1
**Cycle plan:** `docs/impl-guides/review-cycle-delivery-20260804-1057.md`
**Recorded:** 2026-08-04 15:27:38
**Terminator:** operator decision after iteration 2 — neither the success condition nor a plan stop
condition.

This file exists because the plan it records **cannot record itself**. The plan ships a
`## Iteration ledger — one row per iteration, appended as the loop runs` table, and the immutability
guard forbids appending to a committed artifact. The table is unfillable by construction. That is a
defect in `review-cycle`, not an oversight of this run, and it is stated here rather than worked
around silently.

**Honest provenance.** Every figure below was measured with
`python3 references/finding_guard.py open --root .` at the boundary it is attributed to, and every
test count came from a real run. What did **not** happen in situ is the tabulation: `left(n)` and
`entered(n)` were reported in prose at each boundary and assembled into set differences afterwards,
from the recorded sets and the commit history. The sets are measurements; the differences are
arithmetic over them. Nothing here is inferred from a commit message.

## Ledger

| n | boundary commit | `\|O(n)\|` | `left(n)` | `entered(n)` | tests | operator gates |
|---|---|---|---|---|---|---|
| 0 | `da9fb09` | 5 | — | — | 280 green | — |
| 1 | `9e31347` | 10 | 1 | 6 | 285, **2 failing** | version bump **fired**, answered; `review` ceiling live, **did not fire** |
| — | — | — | — | — | — | scope change **fired → BLOCKED**, answered |
| 2 | `53dc2fb` | 10 | 6 | 6 | 292 green | version bump **executed**; `review` ceiling **did not fire** |
| — | `dab9a20` | 10 | 0 | 0 | 297 green | — (operator-directed work outside the loop) |

## `O(0)` — `da9fb09`, 5 open

```
docs/audits/operator-findings-20260804-1033.md#OP-01                                                          unplanned  ⚠️ med.
docs/audits/operator-findings-20260804-1033.md#OP-02                                                          unplanned  ⚠️ med.
docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-01 unplanned  ⚠️ med.
docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-02 unplanned  💡 low
docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-03 unplanned  💡 low
```

## `O(1)` — `9e31347`, 10 open

```
docs/audits/operator-findings-20260804-1033.md#OP-01                                        verification open  ⚠️ med.
docs/audits/operator-findings-20260804-1033.md#OP-02                                        verification open  ⚠️ med.
docs/impl-guides/…-1108-verify-report-20260804-1233.md#IV-01                                        unplanned  ❌ crit.
docs/impl-guides/…-1108-verify-report-20260804-1233.md#IV-02                                        unplanned  ⚠️ med.
docs/impl-guides/…-1108-verify-report-20260804-1233.md#IV-03                                        unplanned  ⚠️ med.
docs/impl-guides/…-1108-verify-report-20260804-1233.md#IV-04                                        unplanned  💡 low
docs/impl-guides/…-1108-verify-report-20260804-1233.md#IV-05                                        unplanned  💡 low
docs/impl-guides/…-1108-verify-report-20260804-1233.md#IV-06                                        unplanned  ⚠️ med.
docs/impl-guides/…-0837-verify-report-20260804-1041.md#IV-02                                        unplanned  💡 low
docs/impl-guides/…-0837-verify-report-20260804-1041.md#IV-03                                        unplanned  💡 low
```

`left(1)` = `{…-1041.md#IV-01}` — closed by `…-1108.md#IMPL-2`, outcome `verified`, and its expected
effect measured `achieved`: all three green controls the finding recorded flipped to `match`.

`entered(1)` = `{…-1233.md#IV-01, #IV-02, #IV-03, #IV-04, #IV-05, #IV-06}` — six.

**The suite was red at this boundary**, at 285 with 2 failures, and that is `…-1233.md#IV-01`: the
round's own implementation report entered the content guard's corpus the moment it was committed,
and the gate block had been measured while the file was still untracked.

## `O(2)` — `53dc2fb`, 10 open

```
docs/impl-guides/…-1246-verify-report-20260804-1438.md#IV-01                                        unplanned  ⚠️ med.
docs/impl-guides/…-1246-verify-report-20260804-1438.md#IV-02                                        unplanned  ⚠️ med.
docs/impl-guides/…-1246-verify-report-20260804-1438.md#IV-03                                        unplanned  ⚠️ med.
docs/impl-guides/…-1246-verify-report-20260804-1438.md#IV-04                                        unplanned  ⚠️ med.
docs/impl-guides/…-1246-verify-report-20260804-1438.md#IV-05                                        unplanned  💡 low
docs/impl-guides/…-1108-verify-report-20260804-1233.md#IV-04                                        unplanned  💡 low
docs/impl-guides/…-1108-verify-report-20260804-1233.md#IV-06                                verification open  ⚠️ med.
docs/impl-guides/…-1108-verify-report-20260804-1416.md#IV-01                                        unplanned  💡 low
docs/impl-guides/…-0837-verify-report-20260804-1041.md#IV-02                                        unplanned  💡 low
docs/impl-guides/…-0837-verify-report-20260804-1041.md#IV-03                                        unplanned  💡 low
```

`left(2)` = `{1033#OP-01, 1033#OP-02, …-1233.md#IV-01, #IV-02, #IV-03, #IV-05}` — six.

`OP-01` and `OP-02` closed by re-verifying the **original** `…-1108` guide, which moved `IMPL-3` and
`IMPL-4` from `partial` to `verified` on re-measurement. No `IV-nn` row was owed: an upgrade is not a
downgrade.

`entered(2)` = `{…-1438.md#IV-01..#IV-05, …-1416.md#IV-01}` — six.

## Termination assessment against the plan

| Condition | Held? |
|---|---|
| success — no `⚠️`/`❌` ref from either entry report still open | **partly.** `1033#OP-01` and `#OP-02` closed. `1041#IV-01` closed. `1041#IV-02`/`#IV-03` remain but are `💡 low`, below the floor, which the plan states is not a failure. |
| success — no iteration left a new open finding at `⚠️`/`❌` | **no.** Iteration 1 left `…-1233.md#IV-01` (crit) plus three med; iteration 2 left four med. |
| stop — 5 iterations | no, 2 ran |
| stop — `left(n)` empty twice running | no, `left(1)`=1 and `left(2)`=6 |
| stop — `start-impl` implemented 0 cards | no, 4/4 then 5/5 |
| stop — operator gate awaiting an answer | fired once between iterations (scope change) and was answered |
| **actual terminator** | **operator decision**, outside the plan's condition set |

## What the ledger shows that no single boundary did

`left(n)` was non-empty in both iterations, so the stall window never approached firing and every
terminator stayed far from its bound. By its own progress measure the loop was converging. It was
not: one subject — a tier row that names a model — re-entered as `OP-01`/`OP-02`, then as
`…-1233.md#IV-01`/`#IV-02`/`#IV-03`, then as `…-1438.md#IV-05`, across three cycles. A second — an
unbounded contract-test module — was carried as prose by three consecutive rounds before
`…-1416.md#IV-01` gave it an ID.

**A finding carries an identity; a subject does not.** That gap is what `dab9a20` closes:
`impl-guide` Step 1 now counts the cycles a subject has consumed before a card is written and stops
for the operator at three, and `review-cycle` gains subject recurrence as a fifth termination element
and a fifth operator gate, both citing that single home.

## Cost

Roughly 17 sub-agent sessions and 3.5 hours of wall clock, against an originating defect whose whole
consequence was that a report wrote "the model this session runs on" instead of naming the model.
Recorded because the recurrence gate this cycle produced is calibrated on it.

## Handoff
- Source: `docs/impl-guides/review-cycle-delivery-20260804-1057.md`
- Scope: presentation only — this ledger records measurements and mints no finding identity
- State: `reviewed`
- Evidence: `open-set measurements at da9fb09, 9e31347, 53dc2fb and dab9a20; test counts 280 / 285 (2 failing) / 292 / 297; finding_guard check ok at every boundary`
- Next: none — the cycle is terminated
