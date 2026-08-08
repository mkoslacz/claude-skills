# Implementation Guide — bind target-IV replan evidence to its dirty head

**Toolkit version:** 7.2.0
**Source:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md`
**Previous attempt:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md` → `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-impl-report-20260808-2149.md` → `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md`
**Generated:** 2026-08-08 22:08:45 +0200
**Severity filter:** low
**Baseline commit:** `520c9238950bdcf50be5ea1892b9ae023ed9d5e4` — docs: record review-cycle prototype outcome

## Scope and triage

This guide plans exactly
`docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`.
It neither reopens the original guide cards nor adopts global blockers, comment-control cards,
legacy backlog, SPA CZ Admin, merge projections, or another effect branch. No finding is proposed
for rejection.

## What will be done

- Bind a target-IV replan guide to the one current dirty verification-chain head with immutable,
  Markdown-derived admission evidence.
- Bind every admitted card to that exact guide and require the target-card sources to cover all
  emitted target IV refs before agents or an implementation report can exist.
- Prove valid replan admission and every foreign-guide, foreign-card, stale-source, extra-source,
  and incomplete-coverage rejection with direct contract tests and mutations.

## Decision cards

None. `IV-01` specifies the integrity boundary and the original direct-change decision already fixes
the five-attempt policy; this guide creates no product, scope, or lifecycle decision.

## Subject-cycle accounting

| Entering ref | Subject | Prior cycles | Current cycle cost | Evidence |
|---|---|---:|---:|---|
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01` | target-IV replan identity binding | 1 | 2 | The initial semantics attempt changed `OP-02` and its fresh verify emitted this IV. Its new IV guide itself spends no round; its first admitted `/start-impl` → fresh verify is delivery round 2/5. |

There is one prior cycle for this subject, below the three-cycle operator gate. The current cost is
the second bounded implementation-to-fresh-verification attempt, not a guide execution wave,
planning step, outcome, or `O(n)` observation.

### IMPL-01: Prove target-IV guide and card lineage before admitting the branch

**Source:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`
**Specification refs:** None — this is a direct contract change with no validated implementation package; do not invent package stable IDs.
**Severity/Priority:** medium
**Workstream:** A — target-IV admission evidence
**Reasoning tier:** high

#### Context

`accept_target_iv_guide` currently knows the dirty verification head and emitted IVs, but receives
only an arbitrary guide path plus raw card refs. It therefore accepts a guide from another branch
with cards owned by yet another guide before implementation admission. The in-memory phase machine
must receive enough immutable Markdown-derived facts to prove the proposed guide is rooted solely in
the current dirty head and that its own cards plan all emitted target IVs.

#### What to do

1. Add a frozen, validated target-IV replan-evidence input at the phase-contract boundary. It must
   carry the exact proposed guide, its complete source-report set, and a complete per-card source
   mapping derived from the guide's `Source:` fields; preserve the module's in-memory-only design.
2. Make `accept_target_iv_guide` require that evidence instead of trusting raw path/card pairing.
   The guide-source set must equal the one current dirty `verification_chain_head` exactly — no
   missing, stale, foreign, or additional source report.
3. Require every target or invocation-interface card admitted with that replan to belong to the
   proposed guide. Require the per-card mapping to cover exactly the admitted cards; target-card
   sources may cite only the current emitted target-IV refs and their union must cover every open
   target IV. Reject the proposal before `_reset_for_replanned_guide`, agent launch, or an
   implementation report when any identity or coverage check fails.
4. Preserve the legitimate path: a guide sourced only from the dirty head whose own card cites each
   target IV is admitted, resets only local branch state, and leaves `delivery_round` unchanged
   until its first `begin_implementation_attempt` admission.
5. Extend the phase-contract tests with the named valid path and independent refusals for a foreign
   target card, a foreign invocation-interface card, a guide source that is stale/foreign or has an
   extra source, and a multi-IV guide omitting one emitted IV. Add failure-oriented mutations that
   remove each association check and demonstrate the corresponding test reddens.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Target-IV admission consumes immutable Markdown-derived guide-source and per-card-source evidence without adding a registry, sidecar, serializer, or filesystem discovery.
- [ ] The proposed guide's complete source set equals the active dirty verification-chain head, and every admitted target/interface card has that exact guide path.
- [ ] Target-card source evidence names only the emitted current target IV refs and covers every one of them; missing, stale, extra, foreign, and cross-guide inputs fail before branch reset or implementation admission.
- [ ] A valid exact IV guide remains admissible, clears only the local verification chain, and begins its next delivery round only at the admitted `/start-impl` attempt.
- [ ] `EvidenceAndTransitionTests.test_target_iv_replan_rejects_cross_guide_or_unproven_source` (or an equivalently precise replacement) independently proves all bypasses red and the valid path green; targeted mutation cases prove each association guard is necessary.
- [ ] Existing target-IV, pending-admission, fifth/sixth-bound, selective-repair, full regression, quality-gate, and holistic-consistency checks remain green without weakening any test, gate, lifecycle rule, or scope boundary.

#### Edge cases

- A dirty verification with two emitted target IVs cannot be replanned by a guide whose one card
  cites only one of them.
- A guide sourced from the dirty head plus any second report is not “rooted solely” in the head and
  must be refused.
- An invocation-interface card cannot smuggle a foreign guide path even when target cards are
  correct.
- Evidence is caller-derived from committed Markdown; the executable oracle validates it in memory
  and never discovers paths, parses artifacts, or persists new state.

#### Test scenarios

- **Unit:** valid one-IV admission preserves round 1 until its IV-branch start; valid multi-IV
  evidence covers both refs and resets the local chain.
- **Adversarial integration:** exercise each foreign-guide/card, stale/extra-source, and
  incomplete-IV-coverage input at `accept_target_iv_guide`; assert the current guide, target cards,
  verification head, and pending attempt remain unchanged after every refusal.
- **Mutation:** remove the guide-source equality, card-guide equality, source-set restriction, or
  all-IV coverage check in turn; the corresponding named rejection test must redden.

#### Dependencies

- Blocked by: none
- Blocks: independent verification and outcome measurement for the original delivery-round semantics source

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Immutable Markdown-derived target-IV replan evidence | IMPL-01 | `references/review-cycle-phase-contract.py` | target-IV admission only |

This pattern is a typed input to the existing ephemeral oracle, not a persisted lifecycle store or a
second dispatcher.

## Execution plan

Runtime and workspace mode: resolve at execution time per `references/runtime-execution.md`. This
single high-tier workstream owns both the phase contract and its tests, so it runs sequentially in
the shared directory. Its guide execution wave stays inside this IV guide's first admitted
implementation attempt; the guide does not itself spend a round. That implementation → fresh
independent verify is delivery round 2/5 for this subject.

### Guide execution wave 1 — `high` (sequential)

- **Agent 1 — Workstream A: target-IV admission evidence** — IMPL-01 — files:
  `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py` —
  complexity: M — reasoning: high

### Guide execution wave 2 — Integration

Run the named adversarial and mutation cases, all phase-contract coverage, then the full regression
suite, quality gates, and holistic consistency audit. The fresh verification must use the newer
exact implementation report, retain the original clean/verified card history through its report
chain, and print every required pointer plus global `O(n)`/`left(n)`/`entered(n)` and this entering
ref's subject/cycle/cost.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | IMPL-01 | M | high | none |
| 2 | 1 sequential | integration | M | high | wave 1 |

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md`; previous attempt `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`
- State: planned
- Evidence: baseline `520c9238950bdcf50be5ea1892b9ae023ed9d5e4`; uncommitted guide
- Next: `/start-impl docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md`
