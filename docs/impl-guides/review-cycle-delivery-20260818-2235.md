# Cycle plan — delivery — the kept v11/v12 backlog

**Toolkit version:** 9.0.0
**Generated:** 2026-08-18 22:35:00
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
**Commit:** `c7ffa32` — docs: verify the probe-baseline repair and record its gate run
**Entry artifact:** `docs/audits/code-review-report-v11.md`, `docs/audits/code-review-report-v12.md`, and the two verification reports named below
**First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
**Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
**Severity floor:** medium
**Start profile:** default
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** yes

## Scope

Thirty-seven cards over **39 target refs**.

Thirty-seven refs come from `docs/audits/code-review-report-v11.md` and
`docs/audits/code-review-report-v12.md`, selected by the operator triage recorded in
`docs/audits/operator-decisions-20260818-2130-v11-v12-backlog.md`. That triage closed 45 refs by
decision row on a stated value test — keep what buys capability, maintainability, economy or
performance — and these 37 are what survived it.

Two refs are the `IV-01` findings emitted by the previous cycle's two closing verifications,
`…-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md#IV-01` and
`…-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md#IV-01`. Both name
`holistic` as their source, so neither is a target IV of the cycle that emitted them. They are
admitted **at construction** so the oracle's `target_subset ⊆ O(n)` holds without a later scope gate.

### Outside planning scope, and why

- **Five expected-effect defects** — `v11#CR-72`, `#CR-73`, `#CR-76`, `#CR-77`, `v12#CR-20`. Their
  own `Read how` cells can no longer answer their own question. They are routed to `/outcome-review`
  as effect-class observations, not to a card; a re-anchored reading has to come before a verdict on
  the finding.
- **Three refs held by another guide's `partial` cards** — `v11#CR-17`, `#CR-29`, `#CR-65`, on
  `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md`. They close through
  a second `/impl-verify` on that original guide once IMPL-05 of this one lands, which is the
  documented `partial` → `verified` re-measurement path and not a delivery round of this cycle.
- **The whole rejected/landed backlog** — 45 refs already closed by the 2130 decision report.
- **CI job creation** — `docs/audits/code-review-report-v13.md#CR-05`. The operator has deferred it;
  it needs `gh auth refresh -h github.com -s user` and an Actions billing decision, neither of which
  a card can make.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/code-review-report-v11.md medium --goal` | no | done: the guide and Goal doc above |
| 2 | preflight | `begin_implementation_attempt` | no | admits round 1 and its exact 37 cards before any agent runs |
| 3 | implement | `/start-impl docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md` | yes | eleven parallel workstream agents, one guide execution wave, then orchestrator integration |
| 4 | verify | `/impl-verify {guide} {impl report}` | yes | independent; re-runs all 39 readings itself |
| 5 | repair | `/start-impl {guide} {exact selection} {verify report}` | yes | only if dirty; only the exact selection; one delivery round each |
| 6 | re-measure | `/impl-verify docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md {this round's impl report}` | yes | after IMPL-05 lands; closes `v11#CR-17`, `#CR-28`, `#CR-29`, `#CR-65` |
| 7 | outcome | `/outcome-review {each source root} {closing chain head}` | yes | four roots, in the order recorded in the Goal doc |

## Terminators

| Terminator | Value | Meaning here |
|---|---|---|
| severity floor | `medium` | no ref rooted in the four source reports open at or above medium |
| stall `K` | 2 | two consecutive open-set observations with `left(n)` empty |
| round bound | 5 | `BOUND` fires before a sixth `/start-impl` |
| gates | 4 | listed in the guide's own gate table |

`O(0)` is recorded at the first ledger observation, below, as the exact ref set — never as a count.

## Cost

```text
attempt_cost(1) = 2 + 11 = 13
sessions ≈ 1 guide + 13 + (repairs: 2 rounds × ~5) + 1 outcome ≈ 25
```

Eleven agents in one wave is the whole point of the partition: every file any card writes was mapped
before the waves were drawn, and no two workstreams share one except a single flat JSON whose keys are
disjoint by construction.

## Ledger

| n | Observation | `left(n)` | `entered(n)` | `|O(n)|` | Subjects entering |
|---|---|---|---|---|---|
| 0 | plan committed | — | — | 171 | — |

`O(0)` is the 171-ref set `python3 references/finding_guard.py open --root .` returns at `c7ffa32`. All 39 target refs are members of it, checked rather than assumed. The target subset is the 39 `**Source:**` refs enumerated in the guide's Handoff `Scope`.
