# Implementation Guide — re-emit the CR-06 memoization effect with a behavioral reader

**Toolkit version:** 10.0.0
**Source:** `docs/audits/outcome-review-code-review-report-v14-20260822-0944.md`
**Previous attempt:** `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md`
**Generated:** 2026-08-22 09:54:03 +0200
**Severity filter:** low
**Start profile:** promoted
**Goal doc:** `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147-goal.md`
**First guide:** `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260821-2147.md`

## Protected planning admission

- **Task class / route / authority:** planning / `high` / final. This is a lifecycle and
  effect-branch replan, so it is stronger than the `standard/promoted` planning floor.
- **Required reasoning tier / start profile:** `high` / `promoted`; the stronger closing
  verification rung is preserved.
- **Actual protected planner:** `gpt-5.6-terra` at `high` effort; single-agent sequential
  planning in the clean canonical checkout.
- **Expected and started base:** `fa5c399064576d602994aa573e8add8fd2a53697`; no recovery.
- **Fallback:** full original-artifact reads and `full-no-cache-v2` / `full-staged-v2`; neither
  candidate route is an admission or a cutover.

## Scope, lineage, and containment

This is the single-card EFF replan for
`docs/audits/outcome-review-code-review-report-v14-20260822-0944.md#EFF-01`. Its target-card
union is exactly
`docs/impl-guides/outcome-review-code-review-report-v14-20260822-0944-impl-guide-20260822-0954.md#IMPL-01`;
its sole card-source union is exactly
`docs/audits/outcome-review-code-review-report-v14-20260822-0944.md#EFF-01`.

The subject has one prior delivery cycle. `IMPL-03` in the first guide added the candidate-only,
process-local reader and behavioral cache tests; its independent verification marked the card
`verified`, then this outcome review emitted `EFF-01` because immutable `CR-06` measures one
decorator spelling rather than memoization behavior. One prior cycle is below every Step 1.7
non-convergence threshold, so no recurrence gate blocks this guide.

The card must not edit immutable `CR-06`, write an operator decision, or reopen
`session-waste#OP-03`. It emits one successor source artifact at the exact reserved path
`docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md`, with its own new
`OP-01` identity and an admissible behavior-based expected-effect row. That successor is not a
second source for this guide and does not enter this guide's target-card union. At the next phase
snapshot it is an explicitly entered, still-open ref: it remains visible and requires the ordinary
operator scope decision before any later guide can plan it. Do not mark it rejected, landed, or
verified by implication. This contains the re-emission in the current EFF branch without silently
erasing either the new finding or the existing EFF scope.

The successor's reading must exercise the mutable test locus
`tests.test_finding_guard.MarkdownReaderCandidateDefaultTests.test_full_no_cache_is_the_actual_default_and_candidate_is_explicit`:
the unflagged reader parses equal input twice, while only an explicitly selected candidate parses it
once. It must retain `full-no-cache-v2` and `full-staged-v2` as defaults. No D2 receipt, cache
service, role/default cutover, routing store, vendor matrix, or source decision is in scope.

Every generated worker prompt for this guide includes this verbatim recovery instruction:

```text
a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge --ff-only <base> and PROCEEDS; only a divergent or dirty tree stops.
```

### IMPL-01: Re-emit the memoization subject through its mutable behavioral locus

**Source:** `docs/audits/outcome-review-code-review-report-v14-20260822-0944.md#EFF-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — effect-branch expected-effect repair
**Wave:** 1
**Reasoning tier:** high

#### Context

`CR-06` remains immutable and its published decorator-spelling reader is inadmissible for the
runtime-memoization subject. The current candidate reader already has a mutable behavioral test
that distinguishes the unflagged default from the explicitly selected memoized route. Re-emit the
subject in a new source artifact that names that test rather than retrofitting the closed finding or
changing any default.

#### Reading at guide time

`re-run this skill's admissibility check`

Value at emission: `inadmissible`

#### What to do

1. Create only `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md` as a
   successor source record. Give it exactly one `OP-01` Findings row that records the original
   observer defect and scopes the successor to the existing candidate behavior; do not call it an
   operator decision or a default-performance claim.
2. Give that report's one matching `## Expected effects` row a behavior observable and this exact
   executable `Read how`: `python3 -m unittest -v tests.test_finding_guard.MarkdownReaderCandidateDefaultTests.test_full_no_cache_is_the_actual_default_and_candidate_is_explicit`.
   Record its actual `OK` result as `Value at emission`. The row must name the same new `OP-01`,
   use no absolute line range or implementation-spelling predicate, and rely on the test as the
   mutable post-emission locus.
3. State in the successor Findings, Expected-effects context, and Handoff that `full-no-cache-v2`
   and `full-staged-v2` remain defaults; the explicit candidate behavior is neither D2 admission
   nor permission to cut over. Do not add a persistent cache, a role/default change, or another
   lifecycle/routing authority.
4. Give the successor report a complete Handoff whose Scope is its exact `OP-01`; set Next to the
   operator scope decision required before any new guide plans that successor. Keep EFF-01 as this
   guide's only source and target; record the successor as a newly entered open ref in the later
   implementation/verification and phase evidence rather than folding it into this card.

#### Scope

- Files: `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md`
- New files: `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md`
- Dependencies: none

#### Definition of Done

- [ ] Immutable `docs/audits/code-review-report-v14.md#CR-06` is unchanged.
- [ ] The successor report has exactly one `OP-01` finding and one matching admissible
  expected-effect row whose Read how is the named behavior test and whose emission value is its
  observed `OK` result.
- [ ] The named test proves default two-parse behavior and explicit-candidate one-parse behavior;
  it passes at emission and would fail if either behavior is changed.
- [ ] The successor explicitly preserves `full-no-cache-v2` and `full-staged-v2` defaults and
  makes no D2/cutover or operator-decision claim.
- [ ] The successor remains separately open and is named for the later operator scope gate; this
  EFF guide's sole Source and target-card union remain EFF-01 / IMPL-01.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` passes with the successor
  and this guide staged.

#### Edge cases

- Removing the explicit candidate selection makes the behavior test fail its one-parse assertion;
  the default must still parse equal input twice.
- Changing the default route to the candidate, or describing either candidate as a D2 cutover,
  fails this card even if the test itself remains green.
- A successor report with a new `OP-01` but no later operator scope decision remains open; it is
  not silently absorbed into EFF-01 or any original root.

#### Test scenarios

- **Unit:** `python3 -m unittest -v tests.test_finding_guard.MarkdownReaderCandidateDefaultTests.test_full_no_cache_is_the_actual_default_and_candidate_is_explicit`
  passes, proving the two behavioral branches.
- **Integration:** stage the successor report and this guide, run the default lifecycle gate and
  `python3 references/finding_guard.py check --root . --base HEAD`; the report remains addressable
  and the EFF card retains only its exact source ref.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
This guide has one high-tier, effect-branch workstream and no parallel file ownership. It does not
start an implementation attempt or consume a delivery round until ordinary EFF-plan admission.

### Guide execution wave 1 — `high` (orchestrator-owned sequential)

- **Orchestrator — Workstream A: effect-branch expected-effect repair** — IMPL-01 — files:
  `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md` — complexity: M —
  reasoning: high — execution: orchestrator-owned sequential

### Guide execution wave 2 — `high` (read-only integration)

- **Orchestrator** — run the exact behavior test, the lossless check, and the default staged
  lifecycle gate after staging only the successor report and this guide.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | orchestrator sequential | IMPL-01 | M | high | default | none |
| 2 | read-only integration | integration | S | high | default | wave 1 |

## Handoff

- Source: `docs/audits/outcome-review-code-review-report-v14-20260822-0944.md`, `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md`
- Scope: `docs/audits/outcome-review-code-review-report-v14-20260822-0944.md#EFF-01`
- State: planned
- Evidence: `fa5c399064576d602994aa573e8add8fd2a53697`; source Expected-effects reading `re-run this skill's admissibility check` / value `inadmissible`; named mutable behavior test passed at planning
- Next: `/start-impl docs/impl-guides/outcome-review-code-review-report-v14-20260822-0944-impl-guide-20260822-0954.md`
