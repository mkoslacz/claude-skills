# Implementation Guide — retain original-source closure through a direct target-IV replan

**Toolkit version:** 7.2.0
**Source:** `docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md`
**Generated:** 2026-08-09 02:53:00 +0200
**Severity filter:** low
**Baseline commit:** `af058721ea23ff36ffdd1188b412ae14303cc3c0` — docs: record target IV origin closure finding

## Scope and triage

This guide plans exactly `docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md#OP-01`.
It neither implements the pending comment UI IV nor reopens a verified domain card. It introduces no
general ancestry mechanism, second state store, Markdown parsing inside the phase machine, legacy
backlog, SPA CZ Admin, consumer Firebase project, or lifecycle-artifact rewrite.

## What will be done

- Add one finite, immutable direct-origin provenance form to the in-memory target-IV admission
  boundary, retaining the direct dirty verification head as the only guide root.
- Admit an originating OP alongside a direct IV only after exact evidence ties the IV to an existing
  original guide card whose sole source is that OP; reject missing, extra, foreign, stale, or mixed
  relationships before reset or implementation admission.
- Reset the target subset to exactly the current IV plus origin OP, so a later independently
  verified repair card closes both identities in the Markdown-authoritative guard.

## Decision cards

None. The operator already selected strict lifecycle closure and forbade weakening the target-IV
or source-ref rules. This guide makes that existing decision executable.

## Subject-cycle accounting

| Entering ref | Subject | Prior cycles | Current cycle cost | Evidence |
|---|---|---:|---:|---|
| `docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md#OP-01` | direct target-IV origin closure | 0 | 1 | This is a new lifecycle-contract subject. Its guide does not spend a round; its first admitted implementation → fresh verification is round 1/5 for this separate subject. |

### IMPL-01: Bind an exact originating OP into the direct target-IV admission

**Source:** `docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md#OP-01`
**Specification refs:** None — this is a direct lifecycle contract repair with no validated implementation package; do not invent package stable IDs.
**Severity/Priority:** high
**Workstream:** A — direct target-IV origin provenance
**Reasoning tier:** high

#### Context

The direct replan route correctly refuses a second guide root, but it also refuses the only source
link that lets `finding_guard` close the partial OP which caused the IV. The guard is intentionally
direct and must remain so. The repair therefore needs a narrow typed bridge, supplied by the caller
from committed Markdown, not automatic artifact discovery or a general ancestry collection.

#### What to do

1. Add a separate frozen, validated direct-origin provenance type at the phase-contract boundary.
   It carries exactly one current dirty verification head and IV, exactly one pre-existing original
   guide card named by that IV, and exactly one OP that is the sole source of that original card.
   Keep the current dirty report as the only `source_reports` root.
2. Extend `TargetIVReplanEvidence` and `accept_target_iv_guide` with a distinct direct-origin
   branch. It may admit only when the current IV belongs to the exact dirty head, the original card
   is currently admitted/targeted, its exact source set is `{origin OP}`, and every new target card
   in the proposed guide has exact source set `{current IV, origin OP}`. Reject all other source
   shapes before branch reset, pending-attempt creation, agents, or implementation report.
3. On valid admission, set both `target_findings` and `target_open_refs` to the exact two-ref set
   `{current IV, origin OP}`. Preserve the singleton current dirty-head guide source, round count,
   pending-attempt safeguards, direct-only route, carried/recarried routes, and interface gate.
4. Add phase-contract tests for valid direct-origin admission and refusals for wrong/multiple roots,
   stale/wrong IV, foreign/non-target original card, zero/multiple/foreign original card sources,
   omitted/extra card sources, and any target/open reset that drops either ref. Add failure-oriented
   mutation probes for each relation.
5. Add a `finding_guard` fixture proving that a verified repair card which cites the exact IV and
   exact origin OP closes both; partial/not-checked/foreign variants must leave the appropriate ref
   open. Update the phase-machine reference to state this finite route and its no-general-ancestry
   boundary.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A direct-origin target-IV guide has exactly one current dirty report as guide root and no
  free-form extra sources, while each repair card has exactly the current IV and the proven origin
  OP as its source set.
- [ ] The provenance ties the IV to one active original guide card and that card to one sole OP;
  all missing, multiple, stale, foreign, cross-guide, or expanded relations are refused before
  any reset or implementation admission.
- [ ] Valid admission retains both refs in target findings/open refs, does not consume a round,
  and preserves direct-only, carried, recarried, pending, fifth/sixth-bound, and interface behavior.
- [ ] A later independently verified repair card closes both the direct IV and original OP in
  `finding_guard.py open`; no partial, blocked, abstaining, or foreign card can close either.
- [ ] Focused mutation/refusal tests, the full phase-contract and finding-guard suites, full
  regression, quality gates, and holistic audit are green without lowering a gate or editing a
  committed lifecycle artifact.

#### Edge cases

- A current IV cannot smuggle an OP from another guide or an OP with more than one original-card
  source; the bridge is not a generic carry-forward list.
- A direct-only IV guide that has no proven origin stays valid under its existing exact-IV-only
  route.
- An origin OP that has already left the global open set cannot be reintroduced by this route.
- A replanned guide never spends a delivery round until its own `begin_implementation_attempt`
  admission; the fifth attempt remains legal and the sixth remains pre-start blocked.

#### Test scenarios

- **Unit:** construct exact current IV/original-card/origin-OP evidence and assert accepted
  two-ref target state without a round increment.
- **Integration:** derive a committed guide/verify-card mapping fixture, then verify that
  `finding_guard.py open` closes the original OP and IV only after the new repair card is verified.
- **Mutation:** remove each direct-root, IV, original-card, sole-source, exact-card-source,
  target-state, or outcome-refusal check and demonstrate the corresponding test reddens.

#### Dependencies

- Blocked by: none
- Blocks: legal replan and selective repair of the already-emitted comment-controls target IV.

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Finite direct target-IV origin provenance | IMPL-01 | `references/review-cycle-phase-contract.py` | target-IV replan admission only |

The pattern is a typed, discarded in-memory input derived by the caller from committed Markdown.
It is neither a generic ancestry API nor persisted lifecycle state.

## Execution plan

Runtime and workspace mode: resolve at execution time per `references/runtime-execution.md`.
One high-tier workstream owns the phase contract, reference, and both test layers; it runs
sequentially in the shared directory. Its guide execution wave is scheduling only. The admitted
implementation → fresh independent verification is this separate subject's delivery round 1/5.

### Guide execution wave 1 — `high` (sequential)

- **Agent 1 — Workstream A: direct target-IV origin provenance** — IMPL-01 — files: all card
  scope paths above — complexity: L — reasoning: high

### Guide execution wave 2 — integration

Run focused relation/mutation tests, full phase and guard suites, full regression, quality gates,
and holistic audit. A fresh verification must use the newer exact implementation report and print
all pointers, global O(n)/left(n)/entered(n), target subset, and subject/cost accounting.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | IMPL-01 | L | high | none |
| 2 | 1 sequential | integration | L | high | wave 1 |

## Handoff

- Source: `docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md`
- Scope: `docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md#OP-01`
- State: planned
- Evidence: baseline `af058721ea23ff36ffdd1188b412ae14303cc3c0`; uncommitted guide
- Next: `/start-impl docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md`
