# Implementation guide — scoped outcome measurement

**Toolkit version:** 15.0.0
**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md`
**Generated:** 2026-09-17 11:51:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137-goal.md`
**First guide:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20260917-1137.md`

## Triage notes

All five source findings clear the medium floor and receive one card each. The operator authorized the complete run and exact boundaries; no decision row, release act, external-project edit, or legacy backlog is included. Source committed at `fc20c6e42608452230d33fdcb680b9a8e9aca2ef` after its staged-role gate. The five source readings each returned exit 0 and `behavioral_pass=False`; their named behavioral tests do not yet exist.

Subject recurrence: scoped verified-subset outcome is new in this exact source lineage; prior attempted cycles: 0, prior card/outcome lines: none. The source and package preparation are this single cycle, not two paperwork cycles. Existing open findings remain integrity evidence outside the target set. The baseline complete suite was launched with `python3 tools/concurrent_test_run.py` at `4327c8b7d5aca807c77e678a621b25576e10c760`; the complete run measured 3602 tests across 58 modules in 809.3 seconds with one baseline failure: `tests.test_lightweight_contract.RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling` failed on the pre-existing 234-byte basename `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2118-verify-report-20260831-2339-20260913-1203.md` (ceiling 229 bytes). The implementation report must retain this exact unchanged baseline defect, distinguish new failures, and never claim a clean full gate. Repairing that historical artifact is outside this guide. The duration is sizing evidence only.

## Execution constraints

- One high-tier lifecycle workstream owns the overlapping oracle, tests and instructions. The canonical delegated worker implements code/tests first; the orchestrator then integrates documentation and any related prose-contract tests serially within that same workstream. No two writers edit these paths concurrently.
- Use Python 3.12+ and the existing working dependency environment. Clearing inherited PYTHONPATH on this host removes `markdown_it`; restore the known working environment rather than inventing an empty replacement.
- Every source reader is rerun verbatim. Prove the existence observables with retained new behavioral tests against reverted production scope in the existing managed scratch-worktree mechanism, then restore and pass. A syntax search is not behavioral evidence.
- The live declared `corpus-sweep` scan across `GATE_COMMANDS` found tests.test_finding_guard, tests.test_falsifiable_card_contract, tests.test_goal_loop_contract, tests.test_lightweight_contract, tests.test_report_content_contract, tests.test_report_content_contract_2, tests.test_review_cycle_change_brief_contract, tests.test_runtime_execution_contract and tests.test_gate_reader_scope_contract. The changed instruction carriers are in their live corpus; relevant readers run in the full local gate, and each card retains the named obligation below.
- Orchestrator integration updates `CLAUDE.md` for the changed outcome boundary and uses `tools/context_budget_rerecord.py` for any tool-owned context-budget measurements in `tests/fixtures/skill-behaviour/context-budget.json`. These are integration ownership, not a delegated parallel card. Do not hand-edit measured fixtures. Run `./install.sh` from the final integrated durable checkout after skill changes, never install an ephemeral worktree.
- Preserve outcome-review's measurement/classification semantics, ordinary EFF consequences, structural verification input dependency, four terminators, six operator gates and the two existing finding closures. Never introduce persistent scheduling state or a second lifecycle store.

### IMPL-01: Admit the exact current verified subset

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — scoped outcome lifecycle
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3602 tests / 58 modules / 1 pre-existing failure, `python3 tools/concurrent_test_run.py`, measured at `4327c8b7d5aca807c77e678a621b25576e10c760`; failure and exact subject recorded in Triage notes; modules: tests.test_review_cycle_phase_contract 89.5s, tests.test_goal_loop_contract 350.6s, tests.test_runtime_execution_contract 566s, tests.test_outcome_review_achieved_contract 18.4s

#### Context

Deliver OP-01's independently checkable outcome using the existing phase contract. The behavioral source reading below is the measured baseline; no syntax-presence claim substitutes for the behavior.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_verified_subset_is_exact'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Value at emission: `behavioral_pass=False` — no such test exists.

#### What to do

1. Add typed scoped admission and report evidence to the existing oracle, retaining the source plus current verification report as the two required inputs. Derive eligibility from every card belonging to each selected finding and the current report's explicit `verified` outcomes, not the optimistic historical union.
2. Extend only outcome admission, measurable-set reconciliation and report provenance: mark the report scoped, enumerate exact measured refs and cards, and name its measurement commit. Keep the existing expected-effect reading and classification semantics.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`, `outcome-review/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `tests/test_outcome_review_achieved_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Given a verification report marking some cards `verified` and others `partial`, scoped outcome against that current report runs and produces a scoped report naming exactly the verified subset.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_verified_subset_is_exact` passes and the retained-test production revert probe fails for the intended behavior.
- [ ] Existing `tests.test_review_cycle_phase_contract` and relevant corpus readers (tests.test_finding_guard, tests.test_falsifiable_card_contract, tests.test_goal_loop_contract, tests.test_lightweight_contract, tests.test_report_content_contract, tests.test_report_content_contract_2, tests.test_review_cycle_change_brief_contract, tests.test_runtime_execution_contract and tests.test_gate_reader_scope_contract) pass without weakening the closing or closure-authority assertions.
- [ ] New tests cover the named negative cases; existing tests introduce no failures beyond the exact unchanged baseline defect. Run the permanent full local quality-gate block after integration and retain every actual result, including that failure if it persists; no clean-gate claim is permitted while it remains.

#### Edge cases

- A finding with two own cards is ineligible if even one is not explicitly verified in the current report.
- An empty eligible set creates no invented measurement; a foreign finding or current-report mismatch is refused.

#### Test scenarios

- **Unit:** exercise `test_scoped_verified_subset_is_exact` against real oracle transitions and typed evidence; an admission or selection regression must fail the assertion.
- **Integration:** the report/input/scheduler contract in this card's Scope agrees with the executable oracle; retained tests fail with the relevant production fix reverted, then pass on restored bytes.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-02: Refuse every dirty selected card with its outcome

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — scoped outcome lifecycle
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3602 tests / 58 modules / 1 pre-existing failure, `python3 tools/concurrent_test_run.py`, measured at `4327c8b7d5aca807c77e678a621b25576e10c760`; failure and exact subject recorded in Triage notes; modules: tests.test_review_cycle_phase_contract 89.5s, tests.test_goal_loop_contract 350.6s, tests.test_runtime_execution_contract 566s, tests.test_outcome_review_achieved_contract 18.4s

#### Context

Deliver OP-02's independently checkable outcome using the existing phase contract. The behavioral source reading below is the measured baseline; no syntax-presence claim substitutes for the behavior.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_dirty_cards_are_refused_with_outcome'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Value at emission: `behavioral_pass=False` — no such test exists.

#### What to do

1. Reject any selected finding with an own card outcome `partial`, `failed`, `blocked` or `not checked`, and reject absent, foreign or stale verification evidence. Include the blocking card and outcome in the refusal.
2. Keep the failure atomic: rejected evidence changes no phase, pending implementation admission, root obligation, EFF queue or closure state. Add controls for findings covered by multiple cards.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`, `outcome-review/SKILL.md`, `tests/test_outcome_review_achieved_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The same invocation selecting findings whose cards are `partial` is refused and names the blocking card outcome; `failed`, `blocked`, `not checked` and missing verification remain ineligible.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_dirty_cards_are_refused_with_outcome` passes and the retained-test production revert probe fails for the intended behavior.
- [ ] Existing `tests.test_review_cycle_phase_contract` and relevant corpus readers (tests.test_finding_guard, tests.test_falsifiable_card_contract, tests.test_goal_loop_contract, tests.test_lightweight_contract, tests.test_report_content_contract, tests.test_report_content_contract_2, tests.test_review_cycle_change_brief_contract, tests.test_runtime_execution_contract and tests.test_gate_reader_scope_contract) pass without weakening the closing or closure-authority assertions.
- [ ] New tests cover the named negative cases; existing tests introduce no failures beyond the exact unchanged baseline defect. Run the permanent full local quality-gate block after integration and retain every actual result, including that failure if it persists; no clean-gate claim is permitted while it remains.

#### Edge cases

- A card verified historically but currently `not checked` cannot enter a new scoped measurement.
- A refusal names the actual dirty outcome and leaves both implementation and outcome evidence unchanged.

#### Test scenarios

- **Unit:** exercise `test_scoped_dirty_cards_are_refused_with_outcome` against real oracle transitions and typed evidence; an admission or selection regression must fail the assertion.
- **Integration:** the report/input/scheduler contract in this card's Scope agrees with the executable oracle; retained tests fail with the relevant production fix reverted, then pass on restored bytes.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-03: Keep scoped measurement and dirty repair independently admitted

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-03`
**Severity/Priority:** medium
**Workstream:** A — scoped outcome lifecycle
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_review_cycle_change_brief_contract.py`, `tests/test_runtime_execution_contract.py`
**Test baseline:** 3602 tests / 58 modules / 1 pre-existing failure, `python3 tools/concurrent_test_run.py`, measured at `4327c8b7d5aca807c77e678a621b25576e10c760`; failure and exact subject recorded in Triage notes; modules: tests.test_review_cycle_phase_contract 89.5s, tests.test_goal_loop_contract 350.6s, tests.test_runtime_execution_contract 566s, tests.test_outcome_review_achieved_contract 18.4s

#### Context

Deliver OP-03's independently checkable outcome using the existing phase contract. The behavioral source reading below is the measured baseline; no syntax-presence claim substitutes for the behavior.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_outcome_and_repair_coexist'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Value at emission: `behavioral_pass=False` — no such test exists.

#### What to do

1. Represent scoped measurement beside the existing delivery cursor so either admission order can coexist with same-guide dirty repair. Completion in either order preserves the other operation's exact evidence; immutable measurement provenance binds the measured commit.
2. Expose scoped candidates through the existing scheduler and runtime concurrency contract. Isolated read-only measurement may proceed beside repair; preserve tree safety and machine-contention serialization for expensive gates.
3. Treat a scoped EFF as an ordinary effect finding: retain its exact source lineage, record its open-set entry and ordinary queue/replan obligations, and prevent terminal success until ordinarily handled. Do not abandon a pending dirty repair when that finding arrives.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`, `review-cycle/SKILL.md`, `references/review-cycle-scheduling.md`, `references/runtime-execution.md`, `references/prototype-delivery-phase-machine.md`, `references/review-lifecycle.md`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A scoped outcome and repair `/start-impl` for the same guide may both be in flight without either invalidating the other admission; emitted EFF remains ordinary effect work.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_outcome_and_repair_coexist` passes and the retained-test production revert probe fails for the intended behavior.
- [ ] Existing `tests.test_review_cycle_phase_contract` and relevant corpus readers (tests.test_finding_guard, tests.test_falsifiable_card_contract, tests.test_goal_loop_contract, tests.test_lightweight_contract, tests.test_report_content_contract, tests.test_report_content_contract_2, tests.test_review_cycle_change_brief_contract, tests.test_runtime_execution_contract and tests.test_gate_reader_scope_contract) pass without weakening the closing or closure-authority assertions.
- [ ] New tests cover the named negative cases; existing tests introduce no failures beyond the exact unchanged baseline defect. Run the permanent full local quality-gate block after integration and retain every actual result, including that failure if it persists; no clean-gate claim is permitted while it remains.

#### Edge cases

- A scoped EFF arriving during repair remains ordinary target work and cannot reset the pending attempt or consume an extra delivery round.
- Sharing a guide does not create a phase conflict; actual mutable-checkout or heavyweight-gate collisions still follow the existing runtime rule.

#### Test scenarios

- **Unit:** exercise `test_scoped_outcome_and_repair_coexist` against real oracle transitions and typed evidence; an admission or selection regression must fail the assertion.
- **Integration:** the report/input/scheduler contract in this card's Scope agrees with the executable oracle; retained tests fail with the relevant production fix reverted, then pass on restored bytes.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-04: Reuse scoped achievements only across unchanged declared scope

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-04`
**Severity/Priority:** medium
**Workstream:** A — scoped outcome lifecycle
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_goal_loop_contract.py`
**Test baseline:** 3602 tests / 58 modules / 1 pre-existing failure, `python3 tools/concurrent_test_run.py`, measured at `4327c8b7d5aca807c77e678a621b25576e10c760`; failure and exact subject recorded in Triage notes; modules: tests.test_review_cycle_phase_contract 89.5s, tests.test_goal_loop_contract 350.6s, tests.test_runtime_execution_contract 566s, tests.test_outcome_review_achieved_contract 18.4s

#### Context

Deliver OP-04's independently checkable outcome using the existing phase contract. The behavioral source reading below is the measured baseline; no syntax-presence claim substitutes for the behavior.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_remeasures_only_changed_scoped_achievements'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Value at emission: `behavioral_pass=False` — no such test exists.

#### What to do

1. Carry exact scoped achieved evidence forward from Markdown and Git in the existing in-memory oracle. Reuse the existing declared-card-scope change predicate against the commit named by that scoped report; do not invent a second path matching rule.
2. At closing, select changed scoped achievements for re-reading and carry untouched achievements by their exact prior report/commit. Every finding remains visibly accounted for; changes elsewhere do not force a new measurement.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`, `review-cycle/SKILL.md`, `outcome-review/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/goal-loop.md`, `tests/test_goal_loop_contract.py`, `tests/test_outcome_review_achieved_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A scoped `achieved` finding whose card scope is touched by repair is re-measured at closing; one whose declared scope is untouched is not re-measured.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_remeasures_only_changed_scoped_achievements` passes and the retained-test production revert probe fails for the intended behavior.
- [ ] Existing `tests.test_review_cycle_phase_contract` and relevant corpus readers (tests.test_finding_guard, tests.test_falsifiable_card_contract, tests.test_goal_loop_contract, tests.test_lightweight_contract, tests.test_report_content_contract, tests.test_report_content_contract_2, tests.test_review_cycle_change_brief_contract, tests.test_runtime_execution_contract and tests.test_gate_reader_scope_contract) pass without weakening the closing or closure-authority assertions.
- [ ] New tests cover the named negative cases; existing tests introduce no failures beyond the exact unchanged baseline defect. Run the permanent full local quality-gate block after integration and retain every actual result, including that failure if it persists; no clean-gate claim is permitted while it remains.

#### Edge cases

- Touching any file inside any declared card scope invalidates reuse, including declared directory scopes; a change outside those scopes does not.
- Missing or contradictory measurement commit/scope evidence cannot silently authorize reuse.

#### Test scenarios

- **Unit:** exercise `test_closing_remeasures_only_changed_scoped_achievements` against real oracle transitions and typed evidence; an admission or selection regression must fail the assertion.
- **Integration:** the report/input/scheduler contract in this card's Scope agrees with the executable oracle; retained tests fail with the relevant production fix reverted, then pass on restored bytes.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-05: Preserve cumulative-clean closing and original-root coverage

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-05`
**Severity/Priority:** medium
**Workstream:** A — scoped outcome lifecycle
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_goal_loop_contract.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_runtime_execution_contract.py`
**Test baseline:** 3602 tests / 58 modules / 1 pre-existing failure, `python3 tools/concurrent_test_run.py`, measured at `4327c8b7d5aca807c77e678a621b25576e10c760`; failure and exact subject recorded in Triage notes; modules: tests.test_review_cycle_phase_contract 89.5s, tests.test_goal_loop_contract 350.6s, tests.test_runtime_execution_contract 566s, tests.test_outcome_review_achieved_contract 18.4s

#### Context

Deliver OP-05's independently checkable outcome using the existing phase contract. The behavioral source reading below is the measured baseline; no syntax-presence claim substitutes for the behavior.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Value at emission: `behavioral_pass=False` — no such test exists.

#### What to do

1. Keep closing entry behind cumulative clean, completed global gates, and the ordinary target/effect obligations. Cover every original root against the closing chain head, reconciling fresh measurements and permitted unchanged scoped achievements.
2. Reconcile the live instructions listed in Scope so clean-only wording applies to closing while scoped entry remains additive. Keep the four terminators, six operator gates, two closure authorities, and outcome measurement classifications unchanged.
3. Extend the named behavioral acceptance tests and adjust only assertions whose old all-or-nothing admission premise changes; retain negative closing tests and all independent closure controls.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`, `review-cycle/SKILL.md`, `outcome-review/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/goal-loop.md`, `references/prototype-implementation-package.md`, `references/continuous-mode.md`, `impl-guide/SKILL.md`, `tests/test_goal_loop_contract.py`, `tests/test_continuous_mode_contract.py`, `tests/test_skill_behaviour.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Closing outcome refuses until cumulative clean and still accounts for every original root.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots` passes and the retained-test production revert probe fails for the intended behavior.
- [ ] Existing `tests.test_review_cycle_phase_contract` and relevant corpus readers (tests.test_finding_guard, tests.test_falsifiable_card_contract, tests.test_goal_loop_contract, tests.test_lightweight_contract, tests.test_report_content_contract, tests.test_report_content_contract_2, tests.test_review_cycle_change_brief_contract, tests.test_runtime_execution_contract and tests.test_gate_reader_scope_contract) pass without weakening the closing or closure-authority assertions.
- [ ] New tests cover the named negative cases; existing tests introduce no failures beyond the exact unchanged baseline defect. Run the permanent full local quality-gate block after integration and retain every actual result, including that failure if it persists; no clean-gate claim is permitted while it remains.

#### Edge cases

- One dirty card prevents closing even when scoped measurement achieved every other finding.
- A second original root and an emitted scoped EFF cannot disappear because the first root was already measured.

#### Test scenarios

- **Unit:** exercise `test_closing_requires_clean_and_covers_all_roots` against real oracle transitions and typed evidence; an admission or selection regression must fail the assertion.
- **Integration:** the report/input/scheduler contract in this card's Scope agrees with the executable oracle; retained tests fail with the relevant production fix reverted, then pass on restored bytes.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Scoped outcome evidence beside the existing delivery cursor | IMPL-01 | `references/review-cycle-phase-contract.py` | IMPL-02, IMPL-03, IMPL-04, IMPL-05 |

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (sequential ownership)

- Relation forced by: file ownership — every card extends the same phase-contract module and behavioral test module; keep the common implementation and its instruction integration serial within one workstream.
- **Agent 1 — Workstream A: scoped outcome lifecycle** — IMPL-01, IMPL-02, IMPL-03, IMPL-04, IMPL-05 — files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`, `outcome-review/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `tests/test_outcome_review_achieved_contract.py`, `review-cycle/SKILL.md`, `references/review-cycle-scheduling.md`, `references/runtime-execution.md`, `references/review-lifecycle.md`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_runtime_execution_contract.py`, `references/goal-loop.md`, `tests/test_goal_loop_contract.py`, `references/prototype-implementation-package.md`, `references/continuous-mode.md`, `impl-guide/SKILL.md`, `tests/test_continuous_mode_contract.py`, `tests/test_skill_behaviour.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py` — complexity: L — reasoning: high

The agent completes the common admission foundation before its dependent guards, concurrency and closing reconciliation. The orchestrator performs the final instruction integration and its named context-budget/CLAUDE updates after the worker's terminal receipt, preserving one writer at a time. No tier mixture or extra wave is needed.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 5 | L | high | default | none | `/tmp/plumbrule-scoped-outcome` | full — no shallow recall admission; `python3 tools/concurrent_test_run.py` | full — no shallow recall admission; `python3 tools/concurrent_test_run.py` | `python3 tools/concurrent_test_run.py` |

The lane declaration comes from `references/gate-depth.md`: no gate point earned a depth below full. The table grants no execution opt-in beyond the current authorized run. The complete published local block in `CLAUDE.md` remains the release gate; record its real outputs once, then run each report's own staged-role gate. Never overlap complete gate blocks.

## Handoff

- Source: `docs/audits/operator-findings-20260917-1137-scoped-outcome.md`
- Scope: `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-01`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-02`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-03`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-04`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-05`
- State: `planned`
- Evidence: source `fc20c6e42608452230d33fdcb680b9a8e9aca2ef`; five exact readers returned `behavioral_pass=False`; package not yet committed.
- Next: `/start-impl docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md`
