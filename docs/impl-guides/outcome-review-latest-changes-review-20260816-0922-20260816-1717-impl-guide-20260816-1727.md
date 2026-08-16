# Implementation Guide — close full re-audit outcome evidence gaps

**Toolkit version:** 8.1.1
**Source:** `docs/audits/outcome-review-latest-changes-review-20260816-0922-20260816-1717.md`
**Generated:** 2026-08-16 17:27:25 +0200
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314-goal.md`
**First guide:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260816-1314.md`

## Scope and triage

This in-loop guide closes exactly `EFF-01` and `EFF-02` from the named outcome review. It adds
test evidence only; it does not alter the phase-machine behavior, scope, or existing lifecycle
artifacts. The prior implementation cycle established the recurrence and full re-audit contracts;
this cycle makes their promised observable both directly runnable and coverage-backed.

### IMPL-01: Make full re-audit outcome evidence directly runnable and complete

**Source:** `docs/audits/outcome-review-latest-changes-review-20260816-0922-20260816-1717.md#EFF-01`
**Source:** `docs/audits/outcome-review-latest-changes-review-20260816-0922-20260816-1717.md#EFF-02`
**Severity/Priority:** critical
**Workstream:** A — full re-audit evidence contract
**Reasoning tier:** high

#### Context

The earlier card hardened `accept_full_reaudit()` and broad test coverage proves the recurrence
matrix, but the original LCR's exact named regression test was never emitted. The outcome reading
therefore cannot run. Its companion coverage reading also reports unexecuted guard arcs, so the
full re-audit evidence is weaker than the verified implementation claim.

#### What to do

1. Add the exact `OutcomeAndTerminalTests.test_full_reaudit_rejects_omitted_same_subject_prior_open_recurrence` regression named by the source reading. It must construct a same-subject prior/open fresh-CR case, reject an omitted recurrence link atomically, then prove the corrected typed evidence reaches the legal recurrence stop.
2. Add direct, atomic full-re-audit guard coverage for the incomplete-fresh-ledger and scope-gate paths, using the real `accept_full_reaudit()` API and asserting both the frozen snapshot/handover on terminal scope and a legal corrected retry after an evidence rejection.
3. Keep the invalid recurrence-link matrix executable and add a function-scoped coverage assertion or equivalent explicit evidence that every full-re-audit terminator and invalid recurrence-link branch is exercised without weakening the production oracle.

#### Scope

- Files: `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The exact `EFF-01` Read how command resolves the named test and passes.
- [ ] Omitted same-subject prior recurrence evidence is rejected with no mutation; corrected evidence blocks `RECURRENCE` before implementation.
- [ ] A simultaneous outside ref reaches `SCOPE_GATE` with the complete triggering snapshot frozen, while a fresh report ref omitted from the ledger is rejected atomically.
- [ ] Function-scoped branch evidence confirms every full-re-audit terminator and invalid recurrence-link branch is executed and atomic.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract` passes.

#### Edge cases

- A recurrence or scope terminal may commit the current ledger snapshot before blocking; invalid evidence must not consume that observation.
- The corrected retry must reuse the same immutable re-audit report and snapshot only after the rejected evidence is fixed.

#### Test scenarios

- **Unit:** invoke the exact named recurrence regression through `python3 -m unittest -v`.
- **Integration:** run `OutcomeAndTerminalTests` under branch coverage and inspect the `accept_full_reaudit()` AST span.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

Runtime and workspace mode: resolve per `references/runtime-execution.md`. The one workstream owns
the listed test file exclusively and is implemented sequentially by the orchestrator; no launched
agent shares that path.

### Guide execution wave 1 — `high` / `default` (orchestrator-owned sequential)

- **Orchestrator — Workstream A: full re-audit evidence contract** — IMPL-01 — files:
  `tests/test_review_cycle_phase_contract.py` — complexity: M — reasoning: high — execution:
  orchestrator-owned sequential

### Guide execution wave 2 — `high` / `default` (read-only integration)

- **Orchestrator** — run the exact named test, the full phase-contract module, and the
  function-scoped branch measurement before independent verification.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | orchestrator sequential | IMPL-01 | M | high | default | none |
| 2 | read-only integration | integration | S | high | default | Wave 1 |

## Handoff

- Source: `docs/audits/outcome-review-latest-changes-review-20260816-0922-20260816-1717.md`
- Scope: `docs/audits/outcome-review-latest-changes-review-20260816-0922-20260816-1717.md#{EFF-01,EFF-02}`
- State: planned
- Evidence: `c68dd347ec5be898c2522199b6c8f1534525ede3`; `OutcomeAndTerminalTests` branch measurement at planning — 70 executed and 12 missing arcs in `accept_full_reaudit()`
- Next: `/start-impl docs/impl-guides/outcome-review-latest-changes-review-20260816-0922-20260816-1717-impl-guide-20260816-1727.md`
