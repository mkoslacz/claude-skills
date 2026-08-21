# Goal — rehydrate Cycle A without turning divergent history into a false serial chain

**Toolkit version:** 10.0.0
**Generated:** 2026-08-21 02:00:17 +0200
**Goal doc:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md`
**Parent cycle:** `docs/impl-guides/review-cycle-capability-20260821-0200.md`
**Severity floor:** medium
**Start profile:** default
**Review Cycle pipeline:** capability
**Resume artifact:** `docs/impl-guides/review-cycle-delivery-20260818-2235-ledger-20260820-1238.md`
**Source reports:** `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md`

## Goal

Cycle A resumes only from evidence the executable phase contract can validate. Six old attempts
consume six of the operator-approved twelve rounds as immutable cost and provenance, but their
divergent verification topology is never re-labelled as a serial chain. The original
session-learnings guide can then begin its real next implementation as attempt 7 with a fresh
open-set observation and no invented prior verification head.

## Business acceptance criteria

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | A typed, validated continuation factory alone can derive Cycle A's nonzero state: exact six predecessor records and the original tuple/bound yield `IMPLEMENT` at `6/12`, empty inherited verification/outcome state, and a legal full 19-card attempt 7. | Run `CycleAContinuationTests` using the six ledger records; independently mutate a record, bound, root, tuple, path, SHA, or predecessor relation and observe the named rejection. |
| BC-2 | An ordinary constructor cannot seed a nonzero state, and the resumed branch cannot reuse predecessor evidence or bypass its first new verification/outcome prerequisites. | Run the factory/constructor boundary tests and inspect the snapshot before and after attempt 7 admission. |
| BC-3 | The phase reference, Goal loop, Review Cycle and start-impl instructions describe one route for a divergent blocked ledger: obtain fresh `O(0)`, validate typed provenance, then admit attempt 7; serial replay remains separate. | Run `CycleAContinuationDocumentationTests` and make one required clause absent in each surface. |
| BC-4 | The support delivery itself is independently verified and both documented local gate blocks pass at its verified head. | Fresh `/impl-verify` reruns both cards, then run the documented Python and Node 22 gate blocks before outcome measurement. |

## Loop playbook (what each turn does)

1. This is a support `capability` cycle for two OP findings. Its own implementation/verification
   attempt is separate from the original Cycle A delivery bound; it does not consume Cycle A round 7.
2. Before the support implementation, use the ordinary fresh-chain phase preflight for this guide.
   The implementation report and its verifier copy this Goal doc, First guide, Parent cycle,
   severity floor, and Start profile byte-for-byte.
3. After a clean, independently verified support delivery and its outcome measurement, reconstruct
   the original parent tuple and a fresh `O(0)` from the ledger's active roots, pass the six
   immutable records through typed rehydration, print the `6/12` snapshot, and only then invoke
   `/start-impl docs/impl-guides/session-learnings-impl-guide-20260819-1620.md` for attempt 7.
4. A serial prior chain continues through ordinary replay. A manual `delivery_round = 6`, a copied
   chain head, or another untyped use of the ledger stops rather than making progress appear legal.
5. Any target IV emitted by the support verifier belongs to this support guide and must be resolved
   through its own normal repair path before Cycle A is resumed.

## Condition

Run the support cycle until `OP-01` and `OP-02` from
`docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md` are independently
verified, all four business criteria pass, and its outcome measurement records no open target effect.
Then resume the original parent with the typed factory and its original 19-card guide. Stop earlier
on the support cycle's normal round bound, a failed gate, a target IV/EFF, or an operator gate.
