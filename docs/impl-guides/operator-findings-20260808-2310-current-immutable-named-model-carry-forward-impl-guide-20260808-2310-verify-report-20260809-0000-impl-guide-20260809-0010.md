# Implementation Guide — retain the exact IV ancestry, canonical OP, and origin OP through outcome admission

**Toolkit version:** 7.2.0
**Source:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md`
**Previous attempt:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md` → `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-impl-report-20260808-2342.md` → `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md`
**Generated:** 2026-08-09 00:10:13 +0200
**Severity filter:** low
**Baseline commit:** `07f99ee7496f79b35ec017c3740d513dc85ded2d` — docs: record current metadata carry-forward verification

## Scope and triage

This guide plans exactly the current target IV
`docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md#IV-01`, its immediate predecessor
`docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01`, its exact carried ancestor
`docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`, and the canonical OP
`docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md#OP-01`, plus the exact origin OP
`docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md#OP-02`.

The direct root is only the `20260809-0000` verification report. The four preceding refs are
strictly typed transitive provenance and never additional direct roots, effect sources, or legacy
admission. No finding is proposed for rejection.

## What will be done

- Add one fixed, typed re-carry form for the exact five-ref lineage: current IV → immediate
  predecessor IV → grandparent IV, plus the canonical OP parented only by the immediate predecessor
  and the origin OP proven through the original `IMPL-02` that the grandparent IV names.
- Keep the guide's `source_reports` singleton equal to the current dirty verification head, while
  requiring every target card to retain exactly all five reader-visible refs.
- Put all five refs in the same in-memory target state so outcome refuses until each has an
  independently verified closure; prove that path with adversarial tests and mutations.

## Decision cards

None. The direct IV, two fixed predecessors, canonical OP, and proven origin OP fully determine the
only admissible lineage; this is a lifecycle-integrity repair, not a product or scope decision.

## Subject-cycle accounting

| Entering ref | Subject | Prior cycles | Current cycle cost | Evidence |
|---|---|---:|---:|---|
| `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md#IV-01` | canonical OP target-state omission | 0 | 1 | The current IV is newly emitted by the independent `0000` verification. This guide costs no round; its first implementation → fresh verification is delivery round 4/5. |

### IMPL-01: Re-carry the exact five-ref lineage into target state and outcome admission

**Source:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md#IV-01`
**Source:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01`
**Source:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`
**Source:** `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md#OP-01`
**Source:** `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md#OP-02`
**Specification refs:** None — direct lifecycle repair; no validated implementation package is involved.
**Severity/Priority:** medium
**Workstream:** A — exact re-carried IV/OP outcome boundary
**Reasoning tier:** high

#### Context

The preceding repair made the canonical OP admissible as typed provenance and preserved a singleton
direct root, but it did not retain that OP in `target_findings`. A valid path could therefore verify
the one card, leave the OP open, and enter outcome. The current IV's direct predecessor already
carries an earlier IV plus the same canonical OP; that ancestor IV was emitted for original
`IMPL-02`, whose sole source is still-open `OP-02`. A correct repair must retain the full, finite
five-ref chain without turning typed provenance into a generic multi-source facility.

#### What to do

1. Extend the existing in-memory target-IV evidence with one separate, immutable re-carry shape:
   the current verification head and current IV, its exact single predecessor report and IV, that
   predecessor's exact single predecessor report and IV, the canonical OP whose complete parent set
   is exactly the immediate predecessor IV, and the origin OP proven only through original
   `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#IMPL-02`
   with sole source `OP-02`, which the grandparent IV names. Keep the direct source report set
   exactly `{current-head}`.
2. Admit that shape only when every target card belongs to the new guide and names exactly the five
   refs above. Reject before reset for a second direct report, a missing/wrong/extra parent report,
   a foreign or dropped IV, a canonical OP with any other parent, an origin OP without the exact
   original-card and grandparent-IV links, a shortened/expanded card source set, or a generic/longer
   ancestry payload.
3. Reset the existing phase oracle with all five refs in its target findings and target-open subset.
   The old snapshot may omit the origin OP only if it remains in global `O(n)`; reclassify it into
   this exact target subset only after the fixed origin proof succeeds. `enter_outcome()` must refuse
   while any one remains open, including either OP alone. Preserve direct-only and one-predecessor
   carried routes unchanged.
4. Add direct valid-path, refusal, and source-mutation tests. Keep the exact immutable report field
   exception independent and prove the same named-model content contract remains green.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The sole direct root remains the exact `20260809-0000` verification report; all other refs
  are immutable, typed transitive provenance, not a general multi-source list.
- [ ] A valid re-carry card has exactly the current IV, immediate predecessor IV, grandparent IV,
  canonical OP, and origin OP; each malformed, foreign, missing, extra, or longer form fails before reset,
  implementation admission, or report emission.
- [ ] `target_findings` and the target-open subset retain all five refs, and tests prove outcome
  rejects when only the canonical OP or only the origin OP remains open.
- [ ] Existing direct-only and single-predecessor carried admissions, interface binding, pending
  attempt protection, and the pre-start fifth/sixth round bound remain green.
- [ ] Full Python and Node 22 gates, quality gates, lifecycle guard, holistic audit, and exact
  named-model content contract pass without weakening a test, gate, lifecycle rule, or scope.

#### Edge cases

- The immediate predecessor's own parent must be exactly the named grandparent report; a forged
  snapshot with a correct current head but a swapped grandparent is not admissible.
- The canonical OP is parented by the immediate predecessor IV, not by the new current IV; accepting
  either a different parent or no parent would turn provenance into an assertion.
- An extra historic IV, extra OP, or arbitrary third ancestor is refused rather than silently
  expanding the branch; a later legitimate lineage needs its own explicit guide and operator-visible
  cost.
- The origin OP cannot be cited merely because it is open: it is legal only with exact proof that
  original `IMPL-02` cites it alone and the grandparent IV names that original card.

#### Test scenarios

- **Unit:** exact five-ref admission resets target state to all five refs and retains singleton
  direct source reports.
- **Adversarial integration:** after a verified re-carried card, leave only either OP open and assert
  `enter_outcome()` refuses; then close all five and assert the legal transition.
- **Mutation:** remove every current/immediate/grandparent/OP/origin parent, singleton-source,
  exact-card, target-state, or outcome-refusal guard and demonstrate the matching test reddens.

#### Dependencies

- Blocked by: none
- Blocks: fresh independent verification and the original delivery-round semantics outcome review

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Fixed two-hop IV re-carry with origin provenance | IMPL-01 | `references/review-cycle-phase-contract.py` | exact five-ref target-IV admission only |

The pattern is finite, in-memory, and typed; it does not create a registry, serializer, discovery
path, or general arbitrary-ancestry mechanism.

## Execution plan

Runtime and workspace mode: resolve at execution time per `references/runtime-execution.md`. One
high-tier sequential workstream owns the coupled phase oracle and its contract tests. Guide planning
costs no delivery round; this guide's first `/start-impl` plus fresh verification is round 4/5.

### Guide execution wave 1 — `high` (sequential)

- **Agent 1 — Workstream A: exact re-carried IV/OP outcome boundary** — IMPL-01 — files:
  `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py` — complexity: M — reasoning: high

### Guide execution wave 2 — Integration

Run the new exact lineage and outcome mutations, the full Python suite and quality gates, then the
Node 22 audit/test/coverage/format/lint block. A fresh verification must use a newer exact
implementation report, print all pointers and global `O(n)`/`left(n)`/`entered(n)`, and prove no
target IV, canonical OP, or origin OP remains open.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md#IV-01`, `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01`, `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`, `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md#OP-01`, `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md#OP-02`
- State: planned
- Evidence: `07f99ee7496f79b35ec017c3740d513dc85ded2d`; independent `0000` verification reproduces outcome admission while OP-01 remains open
- Next: `/start-impl docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000-impl-guide-20260809-0010.md`
