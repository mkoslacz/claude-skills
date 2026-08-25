# Iteration ledger — review-cycle delivery — cutover and speed

**Toolkit version:** 10.0.0
**Generated:** 2026-08-25 14:33:05 +0200
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`
**Commit:** `96c93dc970cd7b4d90589f5f0b3fc4e6afd1bb6f`
**Terminator:** `gate` — an operator gate fired: continuing requires a scope decision only the
operator can take.

## Terminal state

Both root source reports are **fully closed**: no ref of
`docs/audits/operator-findings-20260825-0016-cutover-and-speed.md` or
`docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md` remains open at any
severity, so the severity-floor condition is satisfied. The effect queue is **not** drained: four
`EFF-nn` rows were emitted by the two outcome reviews and addressing them is new scope beyond the
package the operator authorised. That is the gate, and it ends this run rather than a fifth
expansion taken unilaterally.

## Iteration ledger

`Iter` is the `O(n)` observation, never the delivery-round counter.

| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | package | 119 refs | — | — | 25 refs of the cutover source and its recurrences | `…-impl-guide-20260825-0026.md` | guide + gate | baseline | subject-recurrence **fired, waived** by operator decision D3 | none |
| 1 | 1 | implement → verify | 98 refs | **22** refs left, incl. the whole eight-ref `…1643…` lineage open since 2026-08-22 with a 0% verification | 1 (`…-verify-report-20260825-0916.md#IV-01`) | 3 refs remaining, all `IMPL-03` | `…-impl-guide-20260825-0026.md` | 12 agents + verify | 22 closed, 1 emitted | none | none |
| 2 | 1 | re-plan | 101 refs | 0 | 3 (`…-delivery-authoring-waste.md#OP-01..03`) | 7 refs | `…-iv-guide-20260825-1006.md` | guide + gate | scope widened by operator answer | **scope change fired, answered `include`** | none |
| 3 | 2 | implement → verify | 94 refs | **7** refs left — every ref of the IV guide's Handoff Scope | 0 | 0 | `…-iv-guide-20260825-1006.md` | 5 agents + verify | 7 closed, 0 emitted | none | none |
| 4 | 2 | outcome | 98 refs | 0 | 4 `EFF-nn` rows | 0 target OP/IV | — | 2 outcome reviews | both roots measured | **effect scope — operator gate** | `gate` |

## Delivery rounds

2 of 5 spent. `begin_implementation_attempt` was run and printed before every attempt; the machine
carried the cycle-wide bound so attempt 6 would have been `BLOCKED` before agents existed.

## Business acceptance criteria

| BC | Criterion | Result |
|---|---|---|
| BC-1 | no candidate literal survives | ✅ census `9 → 0` |
| BC-2 | shadow apparatus gone | ✅ six files absent; 17,332 lines deleted |
| BC-3 | self-derivation gone, classification pinned | ✅ `1/1 → 0/0`; membership-shape pins present and green |
| BC-4 | context fell, no ceiling rose | ✅ review 139,252 → 110,112 B, delivery 149,190 → 122,274 B; both ceilings **lowered** |
| BC-5 | suite measurably faster | ✅ git processes 2,950 → 672; goal-loop test 71.4 → 14.97 s; gate 2,162 → 264.8 s |
| BC-6 | gate concurrent in the docs | ✅ 4 of 4 copies, three byte-identical, floors measured under the runner first |
| BC-7 | a block reaches the operator, a receipt states its number | ◐ receipt half ✅ `0 of 7` post-boundary violators; ledger half **vacuous** — no post-boundary blocked ledger existed to test, recorded as `EFF-02` |
| BC-8 | the graph moved the right way, independently verified | ✅ 98 open against a 115 baseline; every named ref closed; final fresh verify **100%** |

## Effects measured, and the finding this round is really about

`outcome-review` measured both roots against the closing chain head and emitted four `EFF-nn` rows.
**Three of the four say the same thing: the work landed and the observable was defective.**

| EFF | Finding | Verdict | Substance |
|---|---|---|---|
| `…cutover-and-speed-20260825-1400.md#EFF-01` | `OP-03` | class C | recorded recipe reads `0` — a non-measurement — because a sibling card in the same package displaced the counting shim; adapted recipe reads **672** against a 1,000 target |
| `…cutover-and-speed-20260825-1400.md#EFF-02` | `OP-04` | not read | zero denominator: no post-boundary blocked ledger exists yet |
| `…cutover-and-speed-20260825-1400.md#EFF-03` | `OP-05` | class C | recorded probe is a case-sensitive whole-file sweep; the delivered label is `**Prompt/context bytes**`. Shipped predicate reads `0 of 4` |
| `…delivery-authoring-waste-20260825-1418.md#EFF-01` | `OP-03` | class C | recorded `Read how` reads the **ungated** corpus while the observable names the gated one; run verbatim it reports a regression that did not happen. Delivered effect is **176 → 2** with both floors still asserted |

The second reviewer named it: **"the third instance of this shape in one round."** An observable
written against a tree the round itself then changes is a false reading in either direction — a
false pass when it reads zero, a false regression when it reads the wrong set. That is a measured
failure with three instances, which is this repository's own bar for a new rule.

## Operator gate — the exact question, and what each answer costs

**Question: should a third round be spent on the four `EFF-nn` rows?**

This cannot be answered here. The engagement brief authorised **one** package; the operator later
answered one scope gate with `include`. A third expansion is a scope decision, and taking it
unilaterally is the failure this cycle exists to prevent.

| Option | What it buys | What it costs / forecloses |
|---|---|---|
| **A — spend round 3 on the EFFs** | A rule preventing an observable that its own package invalidates, backed by three measured instances; the two class-C recipes corrected where they are not immutable | ~2-3 h and ~1 M tokens; 3 rounds remain, so 2 would be left; new scope beyond the brief |
| **B — stop here, leave the four EFFs open** | The package is delivered and independently verified; the EFFs are recorded with their measurements and stay visible in the open set | The three class-C observables stay wrong in immutable reports, so a future `outcome-review` re-runs them and reads the same false values unless it reads this ledger first |
| **C — record the class as a finding, defer the fix** | Cheapest; preserves the measurement and the "three instances" evidence for whoever plans next | Costs one promotion; still leaves the recipes wrong in the meantime |

**Recommendation: B, with the EFFs left open deliberately.** Every DoD row the brief set is met and
independently verified; the EFFs are about the *quality of the measurements*, not about the
delivered behaviour, and each already carries the corrected reading beside the defective one. The
strongest argument for A is that the three instances are exactly the evidence a new rule needs —
but that rule belongs to a package that names it, not to the tail of this one.
