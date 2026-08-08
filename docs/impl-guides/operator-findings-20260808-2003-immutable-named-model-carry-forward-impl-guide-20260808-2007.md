# Implementation Guide — immutable named-model carry-forward

**Toolkit version:** 7.2.0
**Source:** `docs/audits/operator-findings-20260808-2003-immutable-named-model-carry-forward.md`
**Generated:** 2026-08-08 20:07:20 +0200
**Severity filter:** low
**Baseline commit:** `a0ab04305d735b33d80c570a50c768cd2fbd9110` — docs: record blocked review cycle handover

## Scope and triage

This guide plans exactly `OP-01`: the historical named-model content-contract defect carried
forward by explicit operator authorization. The 2026-08-07 verification report is immutable
evidence and must not be edited. No other historical report, lifecycle row, or backlog item enters
scope. No finding is proposed for rejection and no decision card is required.

## What will be done

- Add one exact, field-scoped carry-forward exception for the immutable report and preserve the
  prospective named-model guard for every other report.
- Prove that a stale, shortened, broadened, or unbacked exception fails rather than weakening the
  corpus rule.

## Decision cards

None.

### IMPL-01: Carry forward the immutable whole-field named-model defect

**Source:** `docs/audits/operator-findings-20260808-2003-immutable-named-model-carry-forward.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — report-content carry-forward
**Reasoning tier:** high

#### Context

The historical verification report resolves `high` for both verifier and implementation but names
no model. Editing it would rewrite committed verification evidence. The current test correctly
refuses that field, yet needs one narrow, auditable route for an immutable complete-field defect
while leaving new and unrelated unnamed-model rows red.

#### What to do

1. Add a distinct whole-field exception shape in `NamedModelInReportsTests`, separate from row
   exceptions, keyed by the exact immutable report path and full normalized field payload.
2. Bind every exception to the source `OP-01`; require a canonical Findings row, Expected effect,
   and Handoff Scope before it can waive the historical field.
3. Keep a bijection between current corpus defects and exception maps. Reject a stale exception,
   overlapping row/field exception, changed field bytes, unlisted complete-field defect, or a
   prospective unnamed model field.
4. Do not edit the historical report.

#### Scope

- Files: `tests/test_report_content_contract.py`
- New lifecycle artifacts: `docs/audits/operator-findings-20260808-2003-immutable-named-model-carry-forward.md`, this guide, and their later implementation/verification/outcome reports
- Dependencies: none

#### Definition of Done

- [ ] Only the exact immutable complete field linked to `OP-01` is accepted without a named model.
- [ ] Removing, shortening, moving, or broadening the exception makes the named-model contract fail.
- [ ] A new or unrelated post-rule unnamed-model defect still fails.
- [ ] The immutable report remains byte-for-byte unchanged.
- [ ] Focused report-content tests and the full Python quality gate pass.

#### Edge cases

- A row-level waiver must never also waive a whole field.
- A historical field that gains a named model makes the exception stale and fails.
- The carry-forward OP must itself remain lifecycle-valid rather than becoming a string-only test fixture.

#### Test scenarios

- **Unit:** exact field equality, row/field exception disjointness, and required OP linkage.
- **Integration:** run the post-rule corpus scan with the recorded field, then mutate the exception
  payload and confirm the named-model test reddens.

#### Dependencies

- Blocked by: none
- Blocks: independent verification and outcome measurement of `OP-01`

## Execution plan

Runtime and workspace mode: single-agent sequential; this is one tightly coupled test-contract
workstream. `Guide execution waves` are internal implementation ordering only: they do not increment
or consume the Review Cycle's five full `delivery_round` budget.

### Guide execution wave 1 — `high`

- **Agent 1 — Workstream A: report-content carry-forward** — IMPL-01 — files: `tests/test_report_content_contract.py` — complexity: S — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | 1 | S | high | none |

## Handoff

- Source: `docs/audits/operator-findings-20260808-2003-immutable-named-model-carry-forward.md`
- Scope: `docs/audits/operator-findings-20260808-2003-immutable-named-model-carry-forward.md#OP-01`
- State: planned
- Evidence: `a0ab04305d735b33d80c570a50c768cd2fbd9110`; the source report's baseline named-model failure
- Next: `/start-impl docs/impl-guides/operator-findings-20260808-2003-immutable-named-model-carry-forward-impl-guide-20260808-2007.md`
