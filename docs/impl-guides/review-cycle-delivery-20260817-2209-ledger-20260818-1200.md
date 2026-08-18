# Iteration ledger — review-cycle-delivery-20260817-2209 — BLOCKED at an operator gate

**Toolkit version:** 9.0.0
**Generated:** 2026-08-18 12:00:00
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260817-2209.md`
**Terminator:** `gate` — non-converging subject, unanswered
**State at stop:** `BLOCKED`

## Iteration ledger

`Iter` is an `O(n)` observation, never the delivery-round counter.

| Iter | Delivery round | Phase | exact left(n) | exact entered(n) | Current guide | Progress | Gate |
|---|---|---|---|---|---|---|---|
| 0 | 1 | implement | ∅ | ∅ | `…-2209.md` | `O(0)` = 223 at `3e5e1c3`; 11 target refs admitted | recurrence gate fired on two subjects, answered in advance by the operator |
| 1 | 1 | implement | ∅ | ∅ | `…-2209.md` | waves 1–3, 11 cards merged; version 8.2.0 → 9.0.0 | version-bump gate fired, operator-approved |
| 2 | 1 | verify | ∅ | ∅ | `…-2209.md` | implementation report committed | — |
| 3 | 1 | verify dirty | `code-review-report-v14.md#{CR-01,CR-02,CR-03,CR-04,CR-05,CR-07,CR-08}`, `operator-findings-20260817-1717-node-gate-unbounded-wait.md#{OP-01,OP-03}`, `…-1751.md#IV-01` | `…-0341.md#IV-01`, `operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#{OP-01,OP-02}` | `…-2209.md` | `O` 225 → 216; 10 findings closed by `verified` cards | scope gate fired on the two `-2339` refs; oracle returned `operator must explicitly approve a new scoped run` |
| 4 | 2, 3 | implement | ∅ | ∅ | `…-2209.md` + `…-0846.md` | `IMPL-06` repair record and the residue guard merged | — |
| 5 | 2, 3 | verify | `operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-02` | `…-1036.md#IV-01`, `…-1036.md#IV-02` | `…-2209.md` + `…-0846.md` | `O` 216 → 217; `OP-02` closed; residue guard `partial` | **non-converging-subject gate fired and is unanswered** |

## Why the loop stopped here

Five delivery rounds are allowed and three are spent, so the bound did not fire. `left(n)` was
non-empty at both observations 3 and 5, so the stall condition did not fire. The floor is not met —
three target refs remain at or above `medium`.

The loop stopped because the **non-converging-subject gate** fired on a subject whose answer the
operator has not given, and the contract forbids carding past a fired gate.

## The subject that is not converging

*A mandated cell of an implementation report asserts something measurable, and no code derives it
from the artifact it describes.*

| Cycle | Cell | What it changed | What came back |
|---|---|---|---|
| `code-review-report-v11.md#CR-26` | a skill's restatement of the guard vocabulary | `guard_outcome_vocabularies()`, AST-reading the guard's own set | class persisted |
| `code-review-report-v13.md#CR-06` | stale byte figures in the binding file | deleted the figures | a stale **test name** IV |
| the `IV-01` replan (`7e50e46`) | a documented test name | `test_every_documented_test_name_resolves_to_a_defined_test` | `code-review-report-v14.md#CR-04` **and** `…-1751.md#IV-01` |
| this cycle, `IMPL-07` + `IMPL-08` | estimator dispositions; `Previous verification-chain head` | two derived, floored guards | `…-0341.md#IV-01` — `Source-integrity evidence` false |
| this cycle, `…-0846.md#IMPL-01` | `Source-integrity evidence` | a third derived, floored guard | `…-1036.md#IV-02` — `Result commit` false, **and** the new guard is `partial` |

Five cycles. Three consecutive rounds in which a fresh verifier found a mandated lineage cell untrue,
each time one cell over. Every guard built was correct, load-bearing, and independently verified —
and the class returned regardless, because each guard covers one cell.

The newest evidence is the sharpest: the residue guard is `partial` because
`_RESIDUE_COMMAND_SPAN = re.compile(r"`[^`]*`")` accepts any backtick span as a command, while the
template the same commit ships mandates the category names in backticks. **The guard is defeated by
its own template.** Independently reproduced: a cell carrying the template's three field names with
three zeroes and no command returns `source_integrity_narrates(...) == False`.

## The operator question

Continue closing cells one at a time, or plan the class — one guard deriving **every** mandated
report cell that asserts a measurable fact?

The class route has no measured design yet; the guide recorded that as an open question rather than
inventing one mid-cycle, which is how the previous four attempts each shipped a narrower guard than
intended. It is also the only route that is not a repetition of a move that has now failed to close
the class four times.

## Unresolved target refs

| Ref | State | Closure path |
|---|---|---|
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IV-01` | `partial` | a same-guide repair of `…-0846.md#IMPL-01`; the verifier already measured the fix — require a command verb in the span, e.g. `` `(?:git\|npm\|python3\|node)\b[^`]*` `` — and confirmed it closes the hole, keeps both post-rule reports passing, and leaves the 11/11 floors unmoved |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md#IV-01` | not attempted | the per-hop table attributes the browser tests' bound to a parent runner; `node --test` runs each file in its own child and the timer lives there. The report is immutable, so this closes by a decision row or by prevention, not by re-running the card |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md#IV-02` | not attempted | `Result commit` names the sibling guide's commit; `IMPL-06`'s work is at `28b08e8` and this repair made no commit. Same immutability, same two closure paths |

## Outside this run's lineage

`docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#{OP-01,OP-02}` —
operator-approved scope, structurally unrepresentable here because `target_subset ⊆ O(n)` cannot hold
for refs that did not exist when this cycle's lineage was fixed. They need their own bounded run.

`docs/audits/code-review-report-v14.md#CR-06` — deliberately never carded; still open, still
unplanned, exactly as recorded at emission.

## What this cycle delivered

Eleven cards across three waves, all `verified`; ten source findings closed by independent
verification plus `OP-02` by the repair. Version 9.0.0. Python 921 → 985 tests, Node 305 → 310,
both documented gate blocks green throughout, ten revert probes all `match`.

Findings closed: `code-review-report-v14.md#{CR-01,CR-02,CR-03,CR-04,CR-05,CR-07,CR-08}`,
`operator-findings-20260817-1717-node-gate-unbounded-wait.md#{OP-01,OP-02,OP-03}`,
`…-1751.md#IV-01`.

## Handoff
- Source: `docs/impl-guides/review-cycle-delivery-20260817-2209.md`
- Scope: none — this ledger owns no finding or card identity
- State: `blocked`
- Evidence: `bf37f35`; `finding_guard.py open` = 217 / 597; three unresolved target refs listed above; three of five delivery rounds spent
- Next: operator answers the class-versus-cell question above, then `/impl-guide docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md medium`
