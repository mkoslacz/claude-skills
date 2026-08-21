# Cycle plan — capability — validated Cycle A continuation rehydration

**Toolkit version:** 10.0.0
**Generated:** 2026-08-21 02:00:17 +0200
**Parent cycle:** `docs/impl-guides/review-cycle-capability-20260821-0200.md`
**Commit:** `180844021a99165e281ed0fbf852012c1eed16fe` — docs: record Cycle A continuation rehydration findings
**Entry artifact:** `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md`
**Reference artifact:** `docs/impl-guides/review-cycle-delivery-20260818-2235-ledger-20260820-1238.md`
**First guide:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md`
**Goal doc:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200-goal.md`
**Severity floor:** medium
**Start profile:** default
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** yes

## Scope

Two medium OP findings from the entry artifact. This capability cycle owns the phase-contract
mechanism and its dispatch documentation only. It uses the older delivery ledger as immutable
reference evidence; it does not replay, reclassify, or close any of the ledger's old attempts.

The existing `docs/impl-guides/session-learnings-impl-guide-20260819-1620.md` remains a 19-card,
four-wave delivery. The operator has answered its growth gate (`27 → 29`), but only the typed
factory can turn the ledger's six records into a legal preflight state. This support work is
therefore a prerequisite to Cycle A, not an extra Cycle A card.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md medium --goal` | no | done: the guide and Goal doc above |
| 2 | preflight | `begin_implementation_attempt` | no | admits support round 1 and its exact two OP cards before any agent runs |
| 3 | implement | `/start-impl docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md` | yes | one high-tier sequential workstream |
| 4 | verify | `/impl-verify {guide} {impl report}` | yes | independent; validates both cards and all local gates |
| 5 | repair | `/start-impl {guide} {exact selection} {verify report}` | yes | only if verification is dirty; the exact selected cards only |
| 6 | outcome | `/outcome-review docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md {closing chain head}` | yes | independent effect measurement for this support source |
| 7 | resume Cycle A | typed `rehydrate_continuation`, then `/start-impl docs/impl-guides/session-learnings-impl-guide-20260819-1620.md` | yes | fresh `O(0)`, original tuple/bound, derived `6/12`, then attempt 7 |

## Terminators

| Terminator | Value | Meaning here |
|---|---|---|
| severity floor | `medium` | no OP rooted in the support source remains open at or above medium |
| stall `K` | 2 | two consecutive support open-set observations with empty `left(n)` |
| round bound | 5 | support-cycle bound only; it does not replace Cycle A's operator-approved 12 |
| gates | 4 | the guide's named test classes plus both documented local gate blocks |

## Cost

```text
attempt_cost(1) = 1 implementation + 1 independent verifier
sessions ≈ 1 support implementation + 1 verifier + 1 outcome, plus only exact repair rounds
```

## Ledger

| n | Observation | `left(n)` | `entered(n)` | `|O(n)|` | Subjects entering |
|---|---|---|---|---|---|
| 0 | support package committed | — | — | 120 | `OP-01`, `OP-02` |

`O(0)` is the active set reported by `python3 references/finding_guard.py open --root .` at
`180844021a99165e281ed0fbf852012c1eed16fe`. Both target OP refs belong to it. The historical
Cycle A ledger remains separate provenance and is not appended to this support ledger.
