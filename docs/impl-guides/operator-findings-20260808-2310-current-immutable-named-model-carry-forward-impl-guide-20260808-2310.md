# Implementation Guide — preserve target-IV lineage through an exact current-report carry-forward

**Toolkit version:** 7.2.0
**Source:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`; `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md`
**Previous attempt:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md` → `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md` → `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`
**Generated:** 2026-08-08 23:10:21 +0200
**Severity filter:** low
**Baseline commit:** `48133f6bfbcf7dfbe439701ceeb2083fe3380ffa` — docs: record blocked target-IV verification

## Scope and triage

This guide plans exactly the current target-IV
`docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01`, its carried predecessor
`docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`, and the ordinary admission finding
`docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md#OP-01`.
The OP is required canonical provenance for the exact field exception; it is not an additional root,
effect source, product decision, or legacy-backlog admission. No finding is proposed for rejection.

## What will be done

- Preserve the committed target report byte-for-byte and make its one complete unnamed-model field
  a separately sourced, self-invalidating carry-forward exception.
- Extend target-IV admission only enough to prove a direct current IV head, its explicitly carried
  predecessor IV, and one canonical OP that is transitively parented by the current IV; reject all
  other roots, reports, OPs, cards, mappings, and mixed heads before reset or implementation.
- Prove that a clean future report records its actual runtime resolution before commit, while an
  unavailable resolution blocks that future report rather than creating another exception.

## Decision cards

None. The target-IV and its required canonical OP already determine the allowed provenance; this
guide introduces no product, API, lifecycle-policy, or scope decision.

## Subject-cycle accounting

| Entering ref | Subject | Prior cycles | Current cycle cost | Evidence |
|---|---|---:|---:|---|
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01` | immutable post-rule report named-model carry-forward | 2 | 3 | The historical carry-forward was one bounded attempt; the semantic IV branch exposed this distinct immutable field during round 2. This new guide itself spends no round; its first implementation → fresh verification is round 3/5. |

Two prior cycles have been recorded, but only one emitted a fresh finding about this exact report field;
the three-cycle / two-fresh-recurrence operator gate is not met. Guide execution waves, the admission
OP, outcome, and `O(n)` observations do not add to this cost.

### IMPL-01: Admit only proven carried-IV and canonical-OP provenance, then carry the exact field

**Source:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01`
**Source:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`
**Source:** `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md#OP-01`
**Specification refs:** None — direct lifecycle and content-contract repair; no validated implementation package is involved.
**Severity/Priority:** medium
**Workstream:** A — carried-IV provenance and exact field exception
**Reasoning tier:** high

#### Context

The earlier target-IV guide repaired the foreign-guide/card admission boundary, but its immutable
implementation report truthfully records an unavailable model resolution. The global named-model
guard correctly rejects that new post-rule field. A separate OP is required for the exact exception,
yet the present target-IV evidence permits only one direct verification head and cannot prove the
predecessor IV plus that canonical OP without opening a second root. The repair must add a narrow,
typed transitive-provenance path rather than a general multi-source waiver.

#### What to do

1. Extend the in-memory target-IV replan evidence so the direct source remains exactly the active
   dirty verification head, while an explicitly carried predecessor IV and a canonical OP may be
   admitted only when Markdown-derived evidence proves the predecessor is in that head's exact
   chain and the OP is parented solely by the current IV. Keep card-to-guide identity and complete
   target-IV coverage fail-closed.
2. Reject a second direct report root, an IV from an unproven predecessor, an unrelated/stale OP,
   an OP without the current-IV parent, a forged card mapping, an extra source, and a mixed-head
   target set before branch reset, agents, or a report. Preserve the existing one-head/no-OP route
   and the pre-start fifth/sixth bound.
3. Add the one exact `TIER_FIELD_EXCEPTIONS` entry for the already committed target report. Bind it
   to the new canonical `OP-01`, require byte-normalized full-field equality, and keep the existing
   historical entry independent. Do not edit either immutable report or relax row/field bijection.
4. Add tests and failure-oriented mutations for both the provenance boundary and the field exception:
   valid direct+carried+canonical path passes; each foreign, stale, missing-parent, extra-source,
   short/broad/stale/unbacked exception fails. A newly authored implementation/verification report
   must record its actual resolved runtime metadata before it is committed; unavailable resolution
   blocks that report rather than adding a prospective waiver.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_report_content_contract.py`
- New lifecycle artifact: `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md`
- Dependencies: none

#### Definition of Done

- [ ] Direct target-IV root remains exactly the active dirty verification report; carried IV and OP are admitted only as typed, immutable, transitive Markdown-derived provenance with no registry, serializer, discovery, or second lifecycle store.
- [ ] A replan can close both exact open IV refs only with complete same-guide card mapping; every forged/mixed/foreign/stale predecessor or OP form fails before reset or implementation admission.
- [ ] The target report remains byte-for-byte unchanged; only its exact complete field is waived by a new `{field, reason, finding}` entry bound to this OP-01, and every unrelated unnamed-model field remains red.
- [ ] Unit, integration, and mutation tests prove valid provenance, all refusals, the exact-field bijection, and no fallback around an unavailable future runtime resolution.
- [ ] Full regression, quality gates, holistic audit, lifecycle guard, Node 22 audit/test/coverage/format/lint, and all pre-start/round-bound tests are green without weakening a test, gate, lifecycle rule, or scope boundary.

#### Edge cases

- The carried `...2200.md#IV-01` cannot be silently dropped merely because its code path is now
  correct; the clean report must close it through the same exact guide evidence.
- An OP from the historical 20:03 carry-forward, another audit, or a different parent IV cannot
  authorize this exception.
- A guide with the canonical OP but a second direct verification report remains invalid.
- A future report with unresolved runtime metadata is rejected before commit; this one immutable
  artifact is not retroactively rewritten.

#### Test scenarios

- **Unit:** direct-current plus proven carried-IV plus parented canonical-OP admission; exact
  field-entry equality and independent historical/current entries.
- **Adversarial integration:** attempt foreign/stale/mixed IV and OP provenance, missing parent,
  wrong card guide, incomplete coverage, and an unlisted unnamed-model report; all must fail with
  unchanged phase pointers or red content contract.
- **Mutation:** remove each direct-root, carried-chain, OP-parent, card-map, IV-coverage, and
  exact-field guard; its corresponding test must redden.

#### Dependencies

- Blocked by: none
- Blocks: fresh independent verification and outcome measurement for the delivery-round semantics source

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Typed carried-IV and canonical-OP provenance | IMPL-01 | `references/review-cycle-phase-contract.py` | target-IV admission only |
| Exact current immutable-field carry-forward | IMPL-01 | `tests/test_report_content_contract.py` | one named report only |

Both patterns are in-memory or exact corpus checks; neither creates persisted lifecycle state.

## Execution plan

Runtime and workspace mode: resolve at execution time per `references/runtime-execution.md`. One
high-tier sequential workstream owns the coupled provenance oracle and content-contract tests. The
admission OP and this guide consume no round. Its first `/start-impl` followed by a fresh independent
verify is delivery round 3/5; no wave, phase, outcome, or global observation changes it.

### Guide execution wave 1 — `high` (sequential)

- **Agent 1 — Workstream A: carried-IV provenance and exact field exception** — IMPL-01 — files:
  `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`,
  `tests/test_report_content_contract.py` — complexity: M — reasoning: high

### Guide execution wave 2 — Integration

Run the named provenance/mutation and report-content tests, then the full regression suite, all
quality gates, and the holistic audit. Fresh verification must consume the newer exact implementation
report, print every pointer and global `O(n)`/`left(n)`/`entered(n)`, and preserve earlier verified
closure only where declared scope did not change.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`; `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01`, `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`, `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md#OP-01`
- State: planned
- Evidence: baseline `48133f6bfbcf7dfbe439701ceeb2083fe3380ffa`; current named-model focused suite has the two exact target-field failures
- Next: `/start-impl docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md`
