# Operator findings — Cycle A continuation rehydration

**Generated:** 2026-08-21 01:56:59 +0200
**Source:** operator instruction to continue the original Review Cycle handoff, including its
explicit Cycle A scope decision (27 skills today → 29 after delivery), plus the supplied blocked
continuation ledger
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`
**Route:** `capability` — the supplied ledger defines the immutable predecessor evidence that the
new continuation must validate

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Continue the original handoff's Cycle A delivery rather than abandoning its 19 planned cards. | `E-01`, `E-02`, `E-03` | `OP-01`, `OP-02` |
| B-02 | Treat the explicit operator decision as clearing the stale 20 → 22 scope gate; preserve the approved 27 → 29 delivery scope. | `E-01`, `E-02` | `OP-01`, `OP-02` |
| B-03 | Do not fabricate a `6/12` phase snapshot or pretend six divergent attempts form one serial verification chain. | `E-03`, `E-04`, `E-05` | `OP-01`, `OP-02` |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | conversation, 2026-08-20/21 | The operator's original handoff explicitly answers Cycle A's two operator gates: the toolkit grows from 27 to 29 skills and the carried `#IV-01` decision is `rejected`; the current instruction is to continue that original handoff. | observed | `B-01`–`B-03`; `OP-01`, `OP-02` |
| E-02 | local | `docs/impl-guides/session-learnings-impl-guide-20260819-1620.md`; `docs/audits/operator-decisions-20260820-0046-residue-and-repairs.md` | The resume guide still owns exactly 19 source findings in four strictly sequential waves, and the decision report records the required `rejected` outcome. Its historical 20 → 22 wording is stale against the operator's later 27 → 29 instruction. | observed | `B-01`, `B-02`; `OP-01`, `OP-02` |
| E-03 | local | `docs/impl-guides/review-cycle-delivery-20260818-2235-ledger-20260820-1238.md` | The bound is 12 with six completed attempts, but their evidence is explicitly divergent and the ledger refuses to fabricate a live `PhasePointers` snapshot at round 6; it requires separately validated continuation/rehydration before attempt 7. | observed | `B-01`–`B-03`; `OP-01`, `OP-02` |
| E-04 | local | `references/review-cycle-phase-contract.py`; `tests/test_review_cycle_phase_contract.py` | The ordinary constructor accepts only a fresh `delivery_round = 0` chain, while `begin_implementation_attempt` derives the next round from its stored pointer; no typed continuation-adoption boundary or Cycle A continuation test exists. | observed | `B-03`; `OP-01` |
| E-05 | history | the six verification commits listed in the ledger; `git cat-file -t` and ancestry probes at `19d169be28af8a1cc2940df1c934d511eca491dc` | All six named verification commits resolve as commits, while predecessor round 3 is not an ancestor of round 4 (`git merge-base --is-ancestor` exits 1). The history is usable provenance and cost evidence, not a serial chain head. | observed | `B-03`; `OP-01`, `OP-02` |
| E-06 | runtime | `python3 -m unittest tests.test_review_cycle_phase_contract.CycleAContinuationTests` at `19d169be28af8a1cc2940df1c934d511eca491dc` | The command errors because `CycleAContinuationTests` does not exist, so the current test corpus has no direct regression for a validated six-attempt adoption and attempt-seven admission. | observed | `OP-01` |
| E-07 | runtime | `python3 -m unittest tests.test_review_cycle_phase_contract.CycleAContinuationDocumentationTests` at `19d169be28af8a1cc2940df1c934d511eca491dc` | The command errors because `CycleAContinuationDocumentationTests` does not exist, so the dispatching references do not yet have a jointly checked continuation path. | observed | `OP-02` |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | `E-01` authorizes 27 → 29 skills while `E-02` and `E-03` retain the historical 20 → 22 gate text. | Treating the stale text as live would stop a delivery the operator already approved; treating it as a phase snapshot would falsely admit attempt 7. | The current operator instruction clears only the scope decision. The typed rehydration remains mandatory before any attempt, and the immutable ledger remains historical evidence. | resolved |
| C-02 | `E-03` requires six attempts to be accounted for while `E-05` shows they cannot be replayed as one verification chain. | A manually seeded pointer or invented predecessor head would make later verification feedback false. | Adopt immutable attempts solely as validated cost/provenance, leave chain-head/outcome state empty, and start the resume guide in `IMPLEMENT` only through a typed factory. | resolved |

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| `G-TARGET` | `E-01`–`E-04` | The phase contract, its dispatch references, and the Cycle A guide are exact local targets. | cleared |
| `G-ACCEPTANCE` | `E-03`–`E-07` | Both outcomes have executable focused-test observations: safe attempt-seven admission and mandatory dispatcher wording. | cleared |
| `G-REFERENCE` | `E-02`–`E-05` | The supplied ledger, parent tuple, six commits, current guide, contract, and tests are readable. | cleared |
| `G-INJECTION` | `E-02`, `E-03` | Historical reports were read as data; no material unauthored instruction was treated as authority. | not-triggered |
| `G-CONFLICT` | `C-01`, `C-02` | Operator scope authority and the no-fabrication rule resolve both conflicts without expanding the 19-card delivery scope. | cleared |
| `G-EVIDENCE` | `E-01`–`E-07` | The findings rest on observed local, runtime, history, and operator evidence. | cleared |
| `G-WEB` | `E-01`–`E-07` | Web: skip. The requested behavior and all acceptance facts are repository-local and no unstable external claim controls the outcome. | not-triggered |
| `G-DECISION` | `E-01`, `C-01`, `C-02` | The operator has already selected continuation; the only lawful mechanism is a separately validated adoption rather than a manual counter. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ medium | Review Cycle phase contract — divergent predecessor adoption | **Cycle A has six immutable completed delivery attempts against a bound of 12, but the executable phase machine only admits a new chain from round zero.** The ledger correctly refuses a fabricated `6/12` pointer and the six verification records are not serial, so `/start-impl` cannot legally reach the existing session-learnings guide's attempt 7. Add a typed continuation-rehydration boundary that validates exact predecessor guide/implementation/verification paths, canonical verification commits, continuous attempt numbers, the original Goal tuple, the selected bound, fresh current `O(0)`, and the resume guide. It must derive the spent round count from the six records, retain no fabricated prior chain head, outcomes, IVs, or pending attempt, and keep the ordinary nonzero constructor refusal intact. |
| OP-02 | ⚠️ medium | Review Cycle dispatch — mandatory rehydration route | **The phase machine, Goal loop, Review Cycle, and implementation dispatcher do not share a checked route for a divergent blocked ledger.** A later operator could either bypass rehydration with a manual pointer or unnecessarily re-run six historical attempts. Document and test one path: a separately verified typed adoption uses the original Parent cycle/Goal doc/First guide tuple and bound, then admits the exact 19-card session-learnings guide as attempt 7; direct launch remains refused until that adoption succeeds. This is a support path only: it neither changes Cycle A's source findings nor imports unrelated launch/concurrency work. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md#OP-01` | `CycleAContinuationTests.test_six_immutable_attempts_rehydrate_and_admit_attempt_seven` proves exact typed six-record adoption yields `delivery_round: 6/12` with no inherited chain head and admits the 19-card attempt 7; its forgery and manual-seed cases fail. | `python3 -m unittest tests.test_review_cycle_phase_contract.CycleAContinuationTests` | `ERROR` — `CycleAContinuationTests` does not exist at `19d169be28af8a1cc2940df1c934d511eca491dc`. |
| `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md#OP-02` | `CycleAContinuationDocumentationTests.test_all_dispatchers_require_typed_rehydration_for_a_divergent_ledger` proves phase reference, Goal loop, Review Cycle, and start-impl prescribe the same no-manual-pointer continuation route. | `python3 -m unittest tests.test_review_cycle_phase_contract.CycleAContinuationDocumentationTests` | `ERROR` — `CycleAContinuationDocumentationTests` does not exist at `19d169be28af8a1cc2940df1c934d511eca491dc`. |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md#OP-01` | Add immutable predecessor-attempt and continuation-evidence values plus a factory that derives a safe Cycle A continuation state. | Add the focused six-attempt, falsified-evidence, nonserial-history, constructor-refusal, and attempt-seven admission tests; run their reversible mutations. | `E-03`–`E-06`; no assumption. | Replaying or editing historical reports; serializing machine state; changing current Cycle A cards. |
| `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md#OP-02` | Align phase-machine, Goal-loop, Review-Cycle, and start-impl dispatch text with the one typed rehydration entry. | Add the documentation/dispatch contract test and revert probes; then use the verified route before Cycle A. | `E-01`–`E-05`, `E-07`; no assumption. | New source findings for old Cycle A work; worker-model routing; generic launch/concurrency repairs. |

## Handoff

- Source: operator instruction to continue Cycle A; `docs/impl-guides/review-cycle-delivery-20260818-2235-ledger-20260820-1238.md`
- Scope: `OP-01`, `OP-02`
- State: reviewed
- Evidence: `19d169be28af8a1cc2940df1c934d511eca491dc`; six ledger verification commits resolve; the round-3 → round-4 ancestry probe exits 1; both focused test classes are absent
- Next: `/impl-guide docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md medium --goal`
