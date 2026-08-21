# Implementation Guide — safely resume Cycle A after divergent completed attempts

**Toolkit version:** 10.0.0
**Source:** `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md`
**Generated:** 2026-08-21 02:00:17 +0200
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md`
**Parent cycle:** `docs/impl-guides/review-cycle-capability-20260821-0200.md`

## Scope

This is a support delivery, not a replacement for Cycle A. It owns only the validated continuation
path that the existing Cycle A ledger requires before attempt 7. Its target findings are the two
new OP rows; the original 19 session-learnings findings remain outside this guide and remain
unchanged until this delivery independently verifies.

## Triage notes

Both source findings are independently actionable and neither is a proposed decision or direct
`landed` action. **Step 1.7 cycle count: zero.** The historical parent cycle recorded a blocked
ledger and a planned continuation, but no earlier finding has implemented or verified a typed
rehydration mechanism; the ledger explicitly refused to fabricate one. This guide therefore starts
the first delivery cycle for this subject rather than counting the six predecessor delivery attempts
as rehydration work.

The original Cycle A operator gate is already resolved by the current operator instruction: the
toolkit may grow from 27 to 29 skills. That resolution clears scope only; it does not license a
manual `delivery_round = 6`, a guessed verification head, or a replay of divergent reports as one
serial chain.

## Card index

| Card | Source | Workstream | Wave | Tier |
|---|---|---|---|---|
| IMPL-01 | `#OP-01` | A — typed continuation evidence | 1 | high |
| IMPL-02 | `#OP-02` | A — dispatch and documentation | 1 | high |

---

### IMPL-01: Typed, cost-only continuation rehydration

**Source:** `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — typed continuation evidence
**Wave:** 1
**Reasoning tier:** high
**Requires:** lifecycle-contract reconciliation, falsifiable test design

#### Context

`DeliveryPhaseMachine` correctly refuses a normal chain whose initial pointer already claims a
nonzero round. Cycle A nevertheless has six committed verification records against an
operator-authorized bound of 12. They do not form one serial chain — round 3 is not an ancestor of
round 4 — so seeding a pointer or copying the last report as a chain head would fabricate evidence.
The continuation must carry only validated provenance/cost into a new, clean `IMPLEMENT` branch for
the existing session-learnings guide.

#### What to do

1. In `references/review-cycle-phase-contract.py`, add immutable, exact-value evidence types for
   the stable cycle identity and for each frozen predecessor attempt: round number, guide,
   implementation report, verification report, canonical verification-report commit, and the
   copied package identity. Add one continuation-evidence value binding that ordered attempt list
   to the original parent tuple, resume guide, resume roots, and active bound.
2. Add a dedicated `DeliveryPhaseMachine.rehydrate_continuation(...)` factory. Keep the ordinary
   constructor's fresh-chain `delivery_round = 0` rule. The factory receives only a clean bootstrap
   pointer state and validated typed evidence; it derives the spent round count from the evidence
   length rather than accepting a counter.
3. Require exact continuous rounds `1..n`, canonical paths and commits, pair-wise matching
   implementation/verification order and guide, one package identity, unique report/artifact roles,
   a non-exhausted active bound, the current resume guide and roots, and a fresh `O(0)` containing
   every target finding. A non-serial predecessor graph is admissible only as adoption provenance:
   a predecessor verification may name no head or an earlier predecessor, never itself, a future
   record, or a foreign one.
4. Make the resumed machine `IMPLEMENT` at derived `6/12` for the Cycle A fixture, with no pending
   admission, latest implementation report, verification-chain head, local outcomes, target IVs,
   effect queue, or inherited global checks. Retain predecessor artifact paths so no historical
   guide/report can be reused as fresh evidence.
5. Add `CycleAContinuationTests` in the existing phase-contract test module. Derive a realistic
   six-record fixture from the ledger's exact paths, show it admits the full 19-card
   session-learnings selection as attempt 7 with feedback `none`, and cover all rejection branches.
   Follow existing pure-oracle fixtures; Git and Markdown discovery stay with callers rather than
   being introduced into the oracle.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The only legal nonzero initial state is produced by typed continuation evidence; direct
  constructor input at round 6 remains refused.
- [ ] Exact six-record Cycle A evidence produces `delivery_round: 6/12`, empty inherited chain
  state, and an admitted attempt 7 for all 19 cards.
- [ ] Gaps, duplicates, reordered records, a bad SHA, a tuple/bound/resume mismatch, a foreign or
  future predecessor head, reused artifact paths, and a post-construction pointer mutation each
  redden a named continuation test.
- [ ] A serial chain remains serial when supplied through the ordinary constructor; rehydration does
  not weaken verification-head or outcome prerequisites for the new attempt.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.CycleAContinuationTests` is green
  and its source-report observable changes from the current missing-class error.
- [ ] Existing phase-contract tests pass and the changed code retains the documented coverage floor.

#### Edge cases

- A nonancestor predecessor record is valid only as cost/provenance evidence; turning it into the
  resumed machine's chain head would falsely force attempt 7 to cite a verification that did not
  precede it.
- A caller cannot enlarge the remaining budget by altering `pointers.round_bound` after rehydration;
  the construction-time bound remains the one all transitions use.
- A six-record list at a bound of six is rejected before it can manufacture an attempt 7, while the
  same records at bound 12 remain legal.
- Not testable, and why: whether the operator should have approved 12 rather than another bound.
  That is an existing operator decision, not a behavior the code can establish.

#### Test scenarios

- **Unit:** the exact Cycle A fixture creates an `IMPLEMENT` machine at 6/12 with no verification
  head, and `begin_implementation_attempt` admits exactly the 19 current cards as round 7; removing
  one evidence row or changing its identity makes the named test fail.
- **Integration:** a resumed attempt cannot start from a manually nonzero constructor pointer, and
  after its new implementation is accepted the next verification sees no invented previous head.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-02

---

### IMPL-02: One checked dispatch path for a divergent blocked ledger

**Source:** `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — dispatch and documentation
**Wave:** 1
**Reasoning tier:** high
**Requires:** lifecycle-contract reconciliation, documentation-contract testing

#### Context

The ledger itself correctly says that rehydration must be separately validated, but the executable
reference and the dispatching skills currently explain only serial replay or ordinary fresh-chain
construction. That leaves a future operator two bad choices: hand-seed a pointer or repeat six
historical attempts. The new factory must have one discoverable, test-backed route from the
blocked ledger to the existing Cycle A guide.

#### What to do

1. Document in `references/prototype-delivery-phase-machine.md` the only divergent-continuation
   form: callers derive immutable Markdown/Git facts, obtain fresh `O(0)`, call typed rehydration,
   print `6/12` with empty inherited chain fields, then run the usual preflight for attempt 7. State
   that it adopts cost/provenance, never serializes state or invents a prior head.
2. Align `review-cycle/SKILL.md`, `references/goal-loop.md`, and `start-impl/SKILL.md` with that
   branch. Serial guide/report resume continues to replay committed chain evidence; a ledger that
   declares divergent predecessor records must call the factory before any `/start-impl`. Direct
   launch stops rather than treating the ledger's text as a live pointer.
3. Extend the phase-contract tests with `CycleAContinuationDocumentationTests` that reads the
   canonical reference and each dispatcher surface. It must prove the required concepts occur in
   their intended locations, the ordinary constructor remains the prohibited shortcut, and a
   superficial mention elsewhere cannot satisfy the test.
4. Re-measure every affected skill family once the text stabilizes. Update
   `tests/fixtures/skill-behaviour/context-budget.json` only from the live measurement when a
   mandatory-path maximum changes; do not hand-adjust a historical maximum. Run `./install.sh` in
   this same implementation turn because skill text changes.

#### Scope

- Files: `references/prototype-delivery-phase-machine.md`, `references/goal-loop.md`,
  `review-cycle/SKILL.md`, `start-impl/SKILL.md`, `tests/test_review_cycle_phase_contract.py`,
  `tests/fixtures/skill-behaviour/context-budget.json` if live remeasurement requires it
- New files: none
- Dependencies: IMPL-01

#### Definition of Done

- [ ] Every documented dispatcher distinguishes serial replay from typed divergent continuation and
  sends a divergent ledger through the factory before an implementation admission.
- [ ] The canonical phase reference says fresh `O(0)`, derived cost-only round count, empty
  inherited chain state, and the original Cycle A tuple/bound are mandatory.
- [ ] The dispatch contract test fails if a required surface omits the factory route, permits a
  manual pointer, or changes cost-only adoption into serial replay.
- [ ] The four written surfaces agree that Cycle A's existing session-learnings guide starts only
  after rehydration and then as attempt 7 of 12; they do not change its 19-card source scope.
- [ ] Context-cost and payload budgets are re-measured rather than guessed; `./install.sh` is run
  after the skill edits.
- [ ] Existing focused documentation, runtime, and phase-contract tests pass.

#### Edge cases

- A clean ledger with a serial verification head does not use the rehydration route; widening the
  exception would hide an ordinary broken chain.
- A historical scope gate can be resolved by a newer operator decision without becoming a phase
  pointer; only the typed evidence factory converts predecessor evidence into the current machine.
- A new IV emitted by support-cycle verification belongs to this support guide, not to the 19-card
  Cycle A guide, so it cannot silently enlarge the later attempt-seven selection.

#### Test scenarios

- **Unit:** deleting one required continuation clause from each of the phase reference, Goal loop,
  Review Cycle, or start-impl makes only its corresponding dispatcher subtest fail.
- **Integration:** the docs and executable fixture together admit the original 19-card guide only
  after typed rehydration; an ordinary nonzero pointer and a direct start remain rejected.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Typed divergent-continuation adoption | IMPL-01 | `references/review-cycle-phase-contract.py` | IMPL-01, IMPL-02, later Cycle A resumption |

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. The
two cards are deliberately one high-tier, single-agent workstream: they share the phase-contract
test module and one mechanism, and splitting them would create a handoff between an API and the
only legal dispatcher descriptions of that API. This is one `/start-impl` attempt and one fresh
independent verification; it is not Cycle A's attempt 7.

### Guide execution wave 1 — `high` (sequential, one owner)
- **Agent 1 — Workstream A: typed continuation and dispatch** — IMPL-01, IMPL-02 — files:
  `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`,
  `references/prototype-delivery-phase-machine.md`, `references/goal-loop.md`,
  `review-cycle/SKILL.md`, `start-impl/SKILL.md`, and
  `tests/fixtures/skill-behaviour/context-budget.json` only if live remeasurement requires it —
  complexity: L — reasoning: high

The dispatch brief must include this recovery contract verbatim: a CLEAN tree whose HEAD is an
ANCESTOR of the expected base runs `git merge --ff-only <base>` and PROCEEDS; only a divergent or
dirty tree stops.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | 1 | 2 | L | high | default | none |

## Handoff

- Source: `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md`
- Scope: `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md#OP-01`, `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md#OP-02`
- State: planned
- Evidence: `180844021a99165e281ed0fbf852012c1eed16fe`; both source observables fail only because their named continuation test classes do not yet exist; the source ledger proves six commits but no serial predecessor chain
- Next: `/start-impl docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md`
