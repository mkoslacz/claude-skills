# Operator findings — delivery-round attempt semantics

**Toolkit version:** 7.2.0
**Generated:** 2026-08-08 21:37:34 +0200
**Source:** Operator correction, 2026-08-08: the five-round limit must bound repeated delivery attempts, not internal guide steps; every repair must consume a new attempt through fresh independent verification; target IV work needs its own guide; and the operator/runtime terminology must agree.
**Target:** `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `review-cycle/SKILL.md`, `references/goal-loop.md`, `start-impl/SKILL.md`, `impl-guide/SKILL.md`, and `references/runtime-execution.md`
**Route:** `direct-change`
**Baseline commit:** `7e6b07dd016db4c7ae640d9ff5b54c6f3a79f3e1` — docs: record IMPL-05 intake repair

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Define one `delivery_round` as an admitted `/start-impl` implementation attempt through its fresh independent verify; count every dirty repair as the next round; do not count guide execution waves, phases, outcomes, or `O(n)` observations; allow a fifth clean outcome and block a sixth start before agents or an implementation report. | E-01, E-02, E-04, E-05 | OP-01 |
| B-02 | When a target `IV-nn` is open, require its own guide before another attempt; do not let a same-guide repair, implementation report, or verification bypass it. | E-01, E-02, E-04, E-05 | OP-02 |
| B-03 | Use one attempt-based meaning, cost, and ledger vocabulary across Review Cycle, the goal handoff, `start-impl`, `impl-guide`, and the runtime adapter. | E-01, E-03, E-04, E-05 | OP-03 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | conversation, 2026-08-08 | The operator supplied three bounded, independently checkable outcomes: attempt-based round accounting, non-bypassable target-IV replan, and consistent terms/cost/ledger wording. | observed | B-01, B-02, B-03 |
| E-02 | history | `git show 7e6b07dd016db4c7ae640d9ff5b54c6f3a79f3e1:references/review-cycle-phase-contract.py` | Baseline `record_iteration` assigns `delivery_round=snapshot.iteration` and applies the fifth-iteration bound there; no pre-start admission or target-IV replan entry exists. | observed | B-01, B-02 |
| E-03 | history | `git show 7e6b07dd016db4c7ae640d9ff5b54c6f3a79f3e1:review-cycle/SKILL.md`; `git show 7e6b07dd016db4c7ae640d9ff5b54c6f3a79f3e1:references/runtime-execution.md` | Baseline documentation calls the bound delivery iterations while the runtime uses `round` for scheduling and effort resolution, conflating a delivery attempt with an internal execution unit. | observed | B-03 |
| E-04 | local | current uncommitted diff for the target files | The candidate introduces `ImplementationAttemptAdmission`, `begin_implementation_attempt`, `accept_target_iv_guide`, explicit guide-execution-wave wording, and matching documentation. It is implementation evidence, not a substitute for later independent verification. | observed | B-01, B-02, B-03 |
| E-05 | local | `python3 -m unittest tests.test_review_cycle_phase_contract.CumulativeClosureTests.test_pre_start_admission_consumes_one_round_and_acceptance_consumes_none tests.test_review_cycle_phase_contract.CumulativeClosureTests.test_repair_and_fresh_verify_consume_the_next_delivery_round tests.test_review_cycle_phase_contract.CumulativeClosureTests.test_repeated_dirty_repairs_consume_rounds_and_sixth_preflight_blocks tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_open_target_iv_requires_its_guide_before_repair_preflight tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_replan_resets_chain_then_its_first_attempt_starts_next_round tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_guide_after_five_attempts_blocks_its_first_implementation tests.test_review_cycle_phase_contract.ContractShapeTests.test_delivery_round_contract_is_one_attempt_not_a_wave_or_ledger_tick tests.test_review_cycle_phase_contract.ContractShapeTests.test_target_iv_replan_gate_is_wired_through_operator_docs tests.test_review_cycle_phase_contract.ContractShapeTests.test_delivery_round_identity_mutations_redden_subject_branch_contract tests.test_runtime_execution_contract.ExecutionPlanTierTests.test_guide_execution_waves_do_not_consume_delivery_rounds tests.test_runtime_execution_contract.ExecutionPlanTierTests.test_runtime_uses_guide_execution_waves_not_rounds_for_scheduling tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_every_iteration_prints_exact_open_set_deltas_and_target_refs` | Independent focused preflight of the final unstaged candidate: 12 tests passed. This evidence checks the candidate only; the later lifecycle verify remains independent. | observed | B-01, B-02, B-03 |

## Conflicts

None.

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01, E-02, E-03 | Cleared: the exact phase-machine and operator/runtime instruction targets are named. | cleared |
| G-ACCEPTANCE | E-01, E-05 | Cleared: each requested outcome has a reproducible contract-test observation. | cleared |
| G-REFERENCE | E-01 | Not triggered: this is the explicitly selected `direct-change` route; no promised external or supplied reference is missing. | not-triggered |
| G-CONFLICT | E-01, E-02, E-03 | Not triggered: baseline behavior and the requested correction agree on scope. | not-triggered |
| G-EVIDENCE | E-02, E-03, E-05 | Cleared: every finding is grounded in Git/local observation, not model prior. | cleared |
| G-WEB | E-02, E-03, E-05 | `Web: skip` — all material claims concern repository-local behavior and documentation; the operator did not request web research. | cleared |
| G-INJECTION | E-02, E-03, E-04 | Not triggered: the inspected local target material contains no unauthored instruction addressed to the agent. | not-triggered |
| G-DECISION | E-01 | Cleared: the operator chose attempt-based semantics, a five-attempt bound, and no expansion into legacy backlog or comment controls. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | delivery-round accounting | At baseline, `DeliveryPhaseMachine.record_iteration()` advances `delivery_round` and applies the five-iteration bound. An open-set observation, not a pre-start admitted `/start-impl` through fresh independent verification, consumes the budget. Introduce an exact pre-start admission that starts one delivery round, preserve it through its matching implementation evidence, count every dirty repair as the next attempt, and block the sixth start before agents or an implementation report while allowing the fifth clean outcome. |
| OP-02 | medium | target-IV routing | At baseline, a dirty verification can leave a target `IV-nn` open without a distinct IV-guide admission route. A normal same-guide repair can therefore proceed before the target-IV finding has been recorded/replanned as its own work. Require a fresh ledger observation and an exact guide rooted only in that dirty verification report before the next implementation attempt; the IV guide resets its local chain but does not spend a round until its `/start-impl` is admitted. |
| OP-03 | medium | operator/runtime contract consistency | Baseline Review Cycle, goal-loop, `start-impl`, `impl-guide`, and runtime wording overload `round` for different things: bound/ledger iteration, guide scheduling, and agent effort. This permits a guide wave or an `O(n)` observation to look like a delivery retry. Reserve `delivery_round` for one admitted topic/subject/branch attempt through fresh verify, call scheduling units guide execution waves, and expose the same cost/ledger rules everywhere. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md#OP-01` | The phase machine starts a round only at pre-start admission, counts a dirty repair through fresh verify as the next round, permits a fifth clean outcome, and returns `BOUND` before a sixth agent or implementation-report path. | `python3 -m unittest tests.test_review_cycle_phase_contract.CumulativeClosureTests.test_pre_start_admission_consumes_one_round_and_acceptance_consumes_none tests.test_review_cycle_phase_contract.CumulativeClosureTests.test_repair_and_fresh_verify_consume_the_next_delivery_round tests.test_review_cycle_phase_contract.CumulativeClosureTests.test_repeated_dirty_repairs_consume_rounds_and_sixth_preflight_blocks` | Baseline `7e6b07dd016db4c7ae640d9ff5b54c6f3a79f3e1`: `record_iteration` assigns the round and stops on its fifth iteration; no pre-start admission exists. |
| `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md#OP-02` | A target IV cannot be bypassed by a same-guide repair; it first enters `O(n)`, is replanned from the dirty verification report, and its first admitted implementation attempt consumes the next round. | `python3 -m unittest tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_open_target_iv_requires_its_guide_before_repair_preflight tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_replan_resets_chain_then_its_first_attempt_starts_next_round tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_guide_after_five_attempts_blocks_its_first_implementation` | Baseline `7e6b07dd016db4c7ae640d9ff5b54c6f3a79f3e1`: no `accept_target_iv_guide` entry exists and normal repair selection has no open-target-IV rejection. |
| `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md#OP-03` | The phase reference, Review Cycle, goal loop, planner, executor, and runtime agree that only an implementation-to-fresh-verify attempt is a `delivery_round`; guide execution waves schedule work but do not consume the limit. | `python3 -m unittest tests.test_review_cycle_phase_contract.ContractShapeTests.test_delivery_round_contract_is_one_attempt_not_a_wave_or_ledger_tick tests.test_review_cycle_phase_contract.ContractShapeTests.test_target_iv_replan_gate_is_wired_through_operator_docs tests.test_review_cycle_phase_contract.ContractShapeTests.test_delivery_round_identity_mutations_redden_subject_branch_contract tests.test_runtime_execution_contract.ExecutionPlanTierTests.test_guide_execution_waves_do_not_consume_delivery_rounds tests.test_runtime_execution_contract.ExecutionPlanTierTests.test_runtime_uses_guide_execution_waves_not_rounds_for_scheduling tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_every_iteration_prints_exact_open_set_deltas_and_target_refs` | Baseline `7e6b07dd016db4c7ae640d9ff5b54c6f3a79f3e1`: the cycle bound is phrased as delivery iterations and the runtime uses `round` for execution scheduling/effort. |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | Add pre-start attempt admission and move round/bound ownership from ledger observation to the admitted implementation attempt. | OP-01 expected-effect command; mutation/revert coverage for repair counting and sixth-attempt blocking. | E-02, E-04, E-05; no assumptions. | New lifecycle storage, weakening the five-round bound, or changing original source scope. |
| OP-02 | Add an exact target-IV guide admission that prohibits same-guide repair until replan and resets only the branch-local chain. | OP-02 expected-effect command; explicit bypass and fifth/sixth boundary tests. | E-02, E-04, E-05; no assumptions. | Treating merge projections as effect sources or adopting unrelated IV findings. |
| OP-03 | Replace scheduling uses of `round` with guide execution wave and align phase snapshots, costs, and condition text with attempt-based round accounting. | OP-03 expected-effect command plus the full delivery quality gates during later verification. | E-03, E-04, E-05; no assumptions. | IMPL-05 intake dispatch, legacy backlog, SPA CZ Admin, and comment-control work. |

## Handoff

- Source: operator correction 2026-08-08; baseline `7e6b07dd016db4c7ae640d9ff5b54c6f3a79f3e1`
- Scope: `OP-01`, `OP-02`, `OP-03`
- State: reviewed
- Evidence: E-02/E-03 baseline readings; E-05 independent 12-test candidate preflight
- Next: `/impl-guide docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md low`
