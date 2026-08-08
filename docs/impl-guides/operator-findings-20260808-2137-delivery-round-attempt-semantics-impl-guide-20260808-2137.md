# Implementation Guide — delivery-round attempt semantics

**Toolkit version:** 7.2.0
**Source:** `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md`
**Generated:** 2026-08-08 21:37:34 +0200
**Severity filter:** low
**Baseline commit:** `7e6b07dd016db4c7ae640d9ff5b54c6f3a79f3e1` — docs: record IMPL-05 intake repair

## Scope and triage

This guide plans exactly `OP-01` through `OP-03` from its source report. It does not plan the
original seven-source delivery, IMPL-05 operator-intake work, legacy backlog, SPA CZ Admin, or the
separate comment-control request. No finding is proposed for rejection.

## What will be done

- Make a delivery round one admitted implementation attempt ending at fresh independent verification.
- Prevent an open target IV from being repaired on the same guide before its own replan.
- Align the phase snapshot, costs, guides, executor, and runtime vocabulary around that boundary.

## Decision cards

None. The operator already selected the exact five-attempt bound, the repair-counting rule, and the
target-IV replan route; this guide introduces no new product, scope, or lifecycle decision.

### IMPL-01: Admit and bound delivery attempts before implementation evidence

**Source:** `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md#OP-01`
**Specification refs:** None — this direct-change source has no validated implementation package; do not invent package stable IDs.
**Severity/Priority:** medium
**Workstream:** A — phase-machine attempt admission
**Reasoning tier:** high

#### Context

The baseline treats a ledger observation as both progress evidence and a retry-budget increment. That
lets documentation or `O(n)` movement exhaust the five-round limit without a fresh implementation
attempt, and cannot prove that a sixth `/start-impl` was stopped before agents/report creation.

#### What to do

1. Add a typed, exact pre-start admission to the executable phase contract. It must bind the current
   guide, exact selected cards, current verification feedback, and next delivery-round number before
   agents launch.
2. Advance the round only when that admission succeeds; accept implementation evidence only when it
   exactly matches the pending admission, without incrementing again.
3. Keep ledger observations (`O(n)`, `left(n)`, `entered(n)`) independently numbered and preserve
   their stall behavior without making them delivery rounds.
4. Enforce the five-attempt bound in the pre-start path, before validating hypothetical sixth-report
   evidence or launching agents. Preserve a fifth clean verify and its permitted outcome.
5. Update the phase-machine reference and contract tests so the externally visible definition,
   snapshot, and executable transitions are identical.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A pending admission appears in every required phase snapshot and is cleared only by its matching implementation evidence.
- [ ] Initial implementation through fresh verify is round 1; every dirty repair through fresh verify is the next round.
- [ ] A clean outcome, all guide execution waves, and all ledger observations leave `delivery_round` unchanged.
- [ ] The fifth verification and legitimate clean outcome are legal; the sixth preflight returns a blocked handover before agents or an implementation report.
- [ ] Focused contract tests include a revert/mutation that proves the counter cannot move back to ledger observations.
- [ ] Existing tests and full quality gates remain green.

#### Edge cases

- A malformed prospective sixth command must still block on the bound; it cannot evade the stop by omitting a guide/card/report that should never exist.
- A dirty repair can select only the exact repair cards and must carry the previous verification head.

#### Test scenarios

- **Unit:** initial admission increments once while implementation-report acceptance does not; dirty repair reaches round 2 only after its own fresh verify.
- **Integration:** repeat dirty repair through round 5, then assert the sixth preflight emits immutable blocked-handover evidence without creating a report.
- **Mutation:** replace the attempt-boundary wording or move the increment back to ledger observation and assert the named contract set reddens.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-02, IMPL-03

### IMPL-02: Route every open target IV through its own replan

**Source:** `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md#OP-02`
**Specification refs:** None — this direct-change source has no validated implementation package; do not invent package stable IDs.
**Severity/Priority:** medium
**Workstream:** A — phase-machine attempt admission
**Reasoning tier:** high

#### Context

An in-scope IV is new verification evidence about a target card, not a normal repair card. Allowing a
same-guide repair after it is emitted silently replaces the branch's verification context and can
hide the fact that the implementation plan itself needs correction.

#### What to do

1. Keep every emitted target IV in the fresh target subset and require its exact subject/cycle/cost
   accounting before any replan.
2. Add a dedicated phase-machine transition that accepts an IV guide only when it is rooted solely in
   the dirty verification-chain head and plans the target IV refs.
3. Reject same-guide repair admission, implementation evidence, and verification while target IVs are
   open. Reset the IV branch's guide/cards/local chain only through its dedicated guide transition.
4. Keep round accounting intact: IV-guide admission itself spends no round; the branch's first
   admitted `/start-impl` spends the next one and is still blocked after five completed attempts.
5. Test normal-repair bypass, stale/pending-admission bypass, IV-chain reset, and the fifth/sixth
   boundary independently.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: IMPL-01

#### Definition of Done

- [ ] An open target `IV-nn` makes normal same-guide repair illegal until an exact IV guide is admitted.
- [ ] The IV guide can only name the current dirty verification report and all of its target IV refs are present in the fresh target subset.
- [ ] A pending ordinary repair cannot be smuggled past IV replan or attach a report after the replan boundary.
- [ ] The IV guide resets only the local branch chain and leaves the current delivery-round count unchanged until its first admitted start.
- [ ] The first IV-branch attempt can be round 5 and its outcome can complete; a sixth preflight is blocked before agents/report.
- [ ] New transition tests and the full quality gates pass without loosening selective-repair or global-gate rules.

#### Edge cases

- A target IV naming an out-of-scope card remains a scope violation; it must not become a route to adopt legacy work.
- A target IV must be visible in `O(n)` before guide admission; no hidden sidecar or queue is allowed.

#### Test scenarios

- **Unit:** an open IV causes `begin_implementation_attempt` and `accept_implementation` to reject same-guide repair.
- **Integration:** replan from the dirty verification head, begin a new IV-branch attempt, verify it, and observe preserved global/target ledgers.
- **Mutation:** remove the IV guard or its exact-head requirement and assert the bypass tests fail.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: IMPL-03

### IMPL-03: Make operator and runtime terminology describe the same boundary

**Source:** `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md#OP-03`
**Specification refs:** None — this direct-change source has no validated implementation package; do not invent package stable IDs.
**Severity/Priority:** medium
**Workstream:** B — delivery-contract documentation and scheduling vocabulary
**Reasoning tier:** high

#### Context

The bounded behavior is not safe if its operator instructions call guide scheduling a round, while the
phase machine calls an implementation-to-verify branch a round. The transcript, cost estimate, and
runtime choice must make the same distinction so a harness cannot report one wave as an exhausted
delivery retry.

#### What to do

1. In Review Cycle, goal-loop, planner, and executor instructions, state exactly that an admitted
   topic/subject/branch implementation attempt through fresh independent verification is one
   `delivery_round`; each dirty repair consumes the next one, while outcome consumes none.
2. Rename all internal scheduling references to guide execution waves. Retain wave-level agent and
   tier behavior, but explicitly state that waves do not consume the delivery-round budget.
3. Align every required phase printout, cost formula, condition string, and guide template with the
   pre-start admission/pending-attempt pointer and target-IV replan route.
4. Update runtime wording so effort/tier resolution is performed per guide execution wave without
   redefining the Review Cycle's budget.
5. Limit `impl-guide/SKILL.md` changes to Step 4 and its execution-plan template; preserve the
   separately authorized IMPL-05 operator-intake dispatch unchanged.
6. Add static contract and mutation coverage for the exact terminology, no-observation-counting
   rule, target-IV instructions, plan layout, and payload-budget fixture.

#### Scope

- Files: `review-cycle/SKILL.md`, `references/goal-loop.md`, `start-impl/SKILL.md`, `impl-guide/SKILL.md` (Step 4 and execution-plan template only), `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json`
- New files: none
- Dependencies: IMPL-01, IMPL-02

#### Definition of Done

- [ ] Every delivery-facing instruction uses one attempt-to-fresh-verify definition of `delivery_round` and explicitly excludes guide execution waves, steps, phases, outcomes, and `O(n)` observations.
- [ ] The condition string names pre-start admission, pending attempt, exact repair/verification evidence, the target-IV replan branch, and the fifth/sixth boundary.
- [ ] All scheduling/tier/effort uses call the internal unit a guide execution wave, not a delivery round.
- [ ] The guide execution-plan template says all waves remain inside the initial attempt and that a dirty repair starts a next round.
- [ ] Static/mutation tests and the payload-budget fixture prove the vocabulary did not regress or exceed the permitted payload.
- [ ] IMPL-05 intake behavior is unchanged by this card and its focused contract remains green.

#### Edge cases

- A clean outcome after round 5 remains legal; wording must not make the outcome appear to start a sixth attempt.
- An IV/EFF guide does not itself consume a round; its first admitted `/start-impl` does.
- Legacy/open-set integrity evidence remains visible but is not silently adopted as target work.

#### Test scenarios

- **Contract:** phase-reference, Review Cycle, goal-loop, planner, executor, and runtime each expose the same attempt boundary and IV route.
- **Mutation:** change the subject/branch definition to a wave/step counter, omit `O(n)`, or let dirty repair remain in the prior attempt; each named mutation must redden.
- **Regression:** run the runtime execution and Review Cycle change-brief contracts, the IMPL-05 intake contract, payload budget, and full quality gates.

#### Dependencies

- Blocked by: IMPL-01, IMPL-02
- Blocks: independent verification and outcome measurement of OP-01 through OP-03

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Pre-start implementation-attempt admission | IMPL-01 | `references/review-cycle-phase-contract.py` | IMPL-01, IMPL-02, IMPL-03 |
| Target-IV replan boundary | IMPL-02 | `references/review-cycle-phase-contract.py` | IMPL-02, IMPL-03 |

These patterns remain in-memory derivations over Markdown/Git evidence. They do not create a
registry, sidecar, event log, or new closure mechanism.

## Execution plan

Runtime and workspace mode: resolve at execution time per `references/runtime-execution.md`.
Guide execution waves are internal scheduling units. They remain inside this guide's first admitted
`/start-impl` attempt and do not themselves consume a Review Cycle `delivery_round`; that attempt's
fresh independent verification completes round 1. A later dirty repair plus fresh verify begins the
next round. The cards have ordered dependencies and overlapping phase-contract reasoning, so execute
them sequentially in one shared workstream instead of parallelizing them.

### Guide execution wave 1 — `high` (sequential)

- **Agent 1 — Workstream A: phase-machine attempt admission** — IMPL-01, IMPL-02 — files: `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py` — complexity: L — reasoning: high

### Guide execution wave 2 — `high` (sequential; after wave 1)

- **Agent 2 — Workstream B: delivery-contract documentation and scheduling vocabulary** — IMPL-03 — files: `review-cycle/SKILL.md`, `references/goal-loop.md`, `start-impl/SKILL.md`, `impl-guide/SKILL.md`, `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json` — complexity: L — reasoning: high

### Guide execution wave 3 — Integration

Run the focused mutation/contract suite, then the complete regression suite, quality gates, and
holistic consistency audit. The fresh verification report must name the newer exact implementation
report and preserve all required phase pointers, global `O(n)`/`left(n)`/`entered(n)`, target subset,
and entering-ref subject/cycle/cost accounting.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | IMPL-01, IMPL-02 | L | high | IMPL-02 after IMPL-01 |
| 2 | 1 sequential | IMPL-03 | L | high | wave 1 |
| 3 | 1 sequential | integration | M | high | wave 2 |

## Handoff

- Source: `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md`
- Scope: `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md#{OP-01,OP-02,OP-03}`
- State: planned
- Evidence: baseline `7e6b07dd016db4c7ae640d9ff5b54c6f3a79f3e1`; current candidate preflight E-05 from source report
- Next: `/start-impl docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md`
