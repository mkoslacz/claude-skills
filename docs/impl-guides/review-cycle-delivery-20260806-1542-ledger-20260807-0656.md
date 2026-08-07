# Cycle ledger — delivery, Scope B

**Plan:** `docs/impl-guides/review-cycle-delivery-20260806-1542.md`
**Entry artifact:** `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md`
**Toolkit version at close:** 7.0.0 (opened at 6.0.1)
**Closing commit:** `831306c`
**Written:** 2026-08-07 06:56 — once, to this minute-stamped file. The plan is a committed
lifecycle artifact and the immutability guard forbids appending to it.

## Which terminator ended the loop

**The severity floor.** The plan's success condition was that no open ref of this cycle's scope
sits at `⚠️ med.` or `❌ crit.` — 11 of the 18 were at or above the floor at emission, and the
remaining 7 were `💡 low` and expected to stay open.

Measured at `831306c`: **0 of the 18 are open at any severity.** All eleven at-or-above-floor refs
closed, and so did all seven below it. The floor is not merely met; it is exceeded by the seven the
plan did not require.

None of the other three terminators fired. `left(n)` was non-empty in both iterations, so the stall
window never opened. The bound was 5 delivery iterations and 2 were used. The operator gates paused
the loop repeatedly and every pause resumed.

## Iteration ledger

| Iter | left | entered | open | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|
| 1 | 12 refs | 9 refs | 204 → 201 | `…-1300#OP-01`, `…-1400#OP-01/02/05`, `…-1433#OP-01`, `…-1416#IV-02`…`IV-08` left | probe-free cards; IMPL-1 ceiling; launch call; IMPL-6 scope; IMPL-2's two gaps; version bump | none |
| 2 | 12 refs | 24 refs | 201 → 213 | the remaining 6 of the 18 left, plus `…-1948#IV-01/02/03/04/06/07` | scope adoption ×2; bound confirmed; recurrence gate ×2; opt-in ×3; version 7.0.0 | **severity floor** |

`entered(n)` is recorded and never netted against `left(n)`. `|O(n)|` rose across the cycle — 204 →
213 — while every ref the cycle owned was closed. A count-based terminator would have read this as
regress; it is the opposite, and it is why the plan measured sets.

### Detail

- **left(1) = 12:** `…-1300#OP-01`; `…-1400#OP-01`, `#OP-02`, `#OP-05`; `…-1433#OP-01`;
  `…-1416#IV-02` through `#IV-08`.
- **entered(1) = 9:** seven `IV-nn` from the `…-1948` verification, two `EFF-01` from outcome review.
- **left(2) = 12:** the six remaining in-scope refs — `…-1300#OP-02`, `#OP-03`, `…-1400#OP-03`,
  `#OP-04`, `…-1540#OP-01`, `…-1416#IV-01` — plus six of the `…-1948` findings iteration 2 planned.
- **entered(2) = 24:** four operator-scope findings (`…-2119#OP-04`), ten from the `learn-project`
  report, and ten `IV-nn` from three verification reports.

## Weighted open count, this cycle's scope only

`3 × crit + 2 × med + low`

| Point | Value |
|---|---|
| at emission — 11 med., 7 low | **29** |
| after iteration 1 — 5 med., 1 low | **11** |
| at close — none open | **0** |

## Completion, per verification

| Guide | Verified | Partial | Blocked | DoD | Completion |
|---|---|---|---|---|---|
| `…-1517` (13 cards) | 9 | 4 | 0 | 56/61 | 85% |
| `…-2039` (8 cards), first pass | 3 | 4 | 1 | 37/46 | — |
| `…-2039`, re-measurement | 3 verified + 3 abstained | 2 | 1 | 22/29 re-measured | — |
| `…-2158` (4 cards) | 3 | 1 | 0 | 35/36 | 97% |

Findings emitted by severity across the cycle: **19 ⚠️ med., 8 💡 low, 0 ❌ crit.**

## Test counts

| | Open | Close |
|---|---|---|
| Repository | 506 | **545** |
| Node | 176 | **200** |

Neither number dropped at any round boundary. The one exception was planned and stated: the
refresh-template Round 1 was committed knowingly red at exactly one test, which IMPL-3 re-pointed in
Round 2 rather than deleting.

## Longest filename

- **Longest this cycle wrote: 169 B** — `outcome-review-operator-findings-20260806-0750-impl-guide-…-verify-report-20260806-1416-20260806-2008.md`.
- **Longest tracked in the repository: 237 B**, pre-existing, from the `code-review-report-v12`
  lineage. `CLAUDE.md` records that hop 8 lands at 236 B and is writable only by composing the file
  elsewhere, and that hop 9 cannot be written by any means. **The tree already holds a 237 B name.**
  This cycle did not extend that chain, and the two operator scopes it took on both started from
  short `operator-findings-YYYYMMDD-HHMM.md` names, which reset the count — the deliberate mitigation
  `CLAUDE.md` prescribes.

## Gates that fired

| # | Gate | Iteration | Operator decision |
|---|---|---|---|
| 1 | IMPL-11 / IMPL-13 probe-free | 1 | "reddens nothing by construction" accepted; no manufactured probe |
| 2 | IMPL-1's byte decision | 1 | raising the ceiling pre-authorised — **not used**, the structural move bought 24 B → 2,193 B |
| 3 | Launch call opt-in | 1 | `Workflow`, effort per agent |
| 4 | IMPL-6's scope | 1 | complete the removal; the panel gets buttons, not a drawer |
| 5 | IMPL-2's two unguarded mechanisms | 1 | add the assertions rather than record the gap |
| 6 | Version bump | 1 | 6.0.1 → **6.1.0**, tagged |
| 7 | Scope adoption | 1→2 | all 9 refs the cycle's own work emitted |
| 8 | Round bound | 1→2 | left at 5 |
| 9 | Launch call opt-in | 2 | `Workflow` |
| 10 | Subject recurrence — the unrecorded confirmation | 2 | continue **and add a structural guard**; three instructions had already failed |
| 11 | Subject recurrence — Surface 2's extraction | 2 | **withdraw IMPL-6**; finding stays open |
| 12 | Scope change — the refresh template | 2 | adopted, 5 findings |
| 13 | Launch call opt-in | 2 | `Workflow` |
| 14 | Version bump | 2 | 6.1.0 → **7.0.0**, tagged; breaking on a repository setting no file can carry |
| 15 | Scope change — `learn-project` | 2 | adopted, 10 findings |

Fifteen pauses. The loop asked at every one and decided none of them.

## What the cycle delivered beyond its own scope

Two operator scopes were adopted mid-cycle and both were delivered in full, not merely planned:

- **The refresh template's publishing architecture** (`…-2119#OP-01`…`OP-05`) — one push now publishes
  once. `git commit`/`git push` gone from a template that ships byte-for-byte into every generated
  prototype, `contents: write` reduced to the three permissions a publishing job needs, an explicit
  package include list, and the template's **first** contract test. Shipped as 7.0.0.
- **`learn-project`'s discovery contract** (`…-2248#OP-01`…`OP-10`) — planned into 7 cards
  (`…-2248-impl-guide-20260806-2330.md`), not yet implemented. This is open work with a guide, which
  is a different state from open work without one.

## Open work at close

**213 refs**, of which **0 belong to this cycle's scope**. The largest identifiable groups:

- 10 `learn-project` findings — planned, guide committed, unimplemented.
- 4 refresh-template verification findings, including one that matters:
  **the package guard cannot fail on a wildcard include entry**, measured — the suite stays green
  while the published package gains `tools/`, `tools/node_modules`, `research/` and the `comments/`
  dumps, which carry names and email addresses.
- 9 verification findings from iteration 2 and its re-measurement, all about the record rather than
  the work: prose probe payloads, a hand-run probe the shipped runner could have validated, a
  contract contradiction between `start-impl` and a guide's DoD, a routing-brief registration guarded
  by nothing, and a confirmation-evidence guard structurally unable to see evidence in the probe
  table this repository mandates.
- 1 `EFF-01` the operator withdrew at the recurrence gate, still open by design.

## What this cycle is evidence for

The plan's own claim was that a count is not a progress measure. It closed 18 refs it owned while
the repository-wide open count rose by 9, and every one of those 9 is work the cycle's own
verification found rather than work it failed to do.

The sharpest single result is not any card. It is that **independent verification twice measured a
guard the round had just added and found it could not fail** — `loadDetail`'s assertion survived
having its whole method body replaced, and the routing-brief registration survives having a brief
deleted. Both were written by careful agents, and both read as thorough. Only the probe settled it.
