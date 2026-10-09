# Implementation guide — toolkit defects that block delegated and native Review Cycles

**Toolkit version:** 15.5.0
**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md`
**Generated:** 2026-10-09T11:37:00
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261009-1137.md`
**Acceptance sweep:** none

## Subject history and triage

Every target finding becomes a card; none is proposed as `rejected`, `discharged` or `landed`. Thirty-six of the thirty-eight source subjects were never carded before, so their attempted-cycle count is 0. OP-37 and OP-38 carry `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03`, `#OP-04`, `#OP-09` and `#OP-10`, whose cards IMPL-3 and IMPL-7 of the routing guide were attempted once and verified `partial` at `62603db0`; their attempted-cycle count is 1, below the recurrence threshold, and their paperwork-path count is 0. The cards that repeat them (IMPL-2 and IMPL-8) cite those refs as additional Source refs and take `high`, the rung `impl-guide` assigns to a card repeating a `partial` one. The reported Codex sandbox limit (spacz_web #17) is not a finding (source C-02). No scope addition, version bump or operator decision is proposed.

Tiers: IMPL-2 and IMPL-8 are `high` for that recorded `partial` and for no other reason. IMPL-1 must share IMPL-2's agent because `tests/test_round_evidence.py` imports `tools/tier_honouring.py` while `tests/test_delegated_routing.py` imports `tools/round_evidence.py`; IMPL-5, IMPL-6 and IMPL-7 must share IMPL-8's agent because `tests/test_round_close.py` imports `tools/report_preflight.py` while `tests/test_implementation_authorship.py` imports `tools/round_close.py`. Those cards record their agent's resolved `high` and pay the uplift; Agents 1 and 3 run natively on Claude, outside the parent plan's `economy+standard` executor act `X-01`. Every other card is `standard`, and Agents 2 and 4 to 8 run on Codex `gpt-6-luna` at `max` through the Claude Workflow pipeline under that act.

Narrowing recorded at planning: OP-35's Required outcome refuses any session effort override that differs from a requested Claude effort unless an operator override is recorded. IMPL-11 refuses only an override below a requested effort and records an override at or above every requested effort in the launch input, where IMPL-2's honouring treats it as an explained uplift. A session effort the operator set never lowers a floor, and refusing it would stop this cycle's own later waves, whose orchestrating session runs with `CLAUDE_CODE_EFFORT_LEVEL=max`. The failure F-03 named — an override that no check notices — is closed either way, because the override is recorded and every differing record it does not explain is a mismatch.

Interfaces between waves: IMPL-2 reads the launcher record at `<record stem>.launcher.jsonl`, which IMPL-10's `retain` writes; IMPL-11 records the install command and the effort override that IMPL-14 and IMPL-2 read; IMPL-4's hooks read `PLUMBRULE_DELEGATED_SESSION`, which IMPL-14's wrapper exports; IMPL-5 adds the `integrate --wave` that IMPL-9 passes. Until a producing card is integrated, the orchestrator supplies the consumed input by hand, and the implementation report names each such step.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| OP-01 | `tools/wave_driver.py prepare` → `workflow_codex.prepare_executor` → `tools/round_evidence.py declare`; IMPL-13, Agent 6 | OP-01 reading | Orchestrator integrator |
| OP-02 | `tools/workflow_codex.sh` wrapper → `workflow_codex.py run` rollout binding → `collect`; IMPL-13, Agent 6 | OP-02 reading | Orchestrator integrator |
| OP-03 | generated `launch.workflow.js` launcher stage → `workflow_codex.py wait` and resume; IMPL-13, Agent 6; IMPL-17, Agent 8 | OP-03 reading | Orchestrator integrator |
| OP-04 | `workflow_codex.py` stage pipeline → `close_receipts`; IMPL-14, Agent 6 | OP-04 reading | Orchestrator integrator |
| OP-05 | delegated fix-stage commits → `close_receipts` attribution; IMPL-14, Agent 6; IMPL-17, Agent 8 | OP-05 reading | Orchestrator integrator |
| OP-06 | integrator and fix briefs → integration table → `close_receipts`; IMPL-14, Agent 6 | OP-06 reading | Orchestrator integrator |
| OP-07 | `close_receipts` per workstream → `close.json`; IMPL-15, Agent 6 | OP-07 reading | Orchestrator integrator |
| OP-08 | `render_workflow` stage `agent()` calls and stage briefs; IMPL-14, Agent 6 | OP-08 reading | Orchestrator integrator |
| OP-09 | `tools/wave_driver.py prepare --install-command` → `render_brief` and delegated briefs; IMPL-11, Agent 4; IMPL-14, Agent 6; IMPL-17, Agent 8 | OP-09 reading | Orchestrator integrator |
| OP-10 | `brain-memory/setup` managed block and hooks; `render_brief` and stage briefs; IMPL-4, Agent 2; IMPL-11, Agent 4; IMPL-14, Agent 6 | OP-10 reading | Orchestrator integrator |
| OP-11 | `close_receipts` card-id matching; IMPL-15, Agent 6 | OP-11 reading | Orchestrator integrator |
| OP-12 | `tools/wave_driver.py prepare` native writer worktrees → `validate_writer_call`; IMPL-10, Agent 4; IMPL-17, Agent 8 | OP-12 reading | Orchestrator integrator |
| OP-13 | `tools/wave_driver.py retain` → declared records → `tools/tier_honouring.py`; IMPL-10, Agent 4; IMPL-17, Agent 8 | OP-13 reading | Orchestrator integrator |
| OP-14 | `tools/wave_driver.py close` re-test step; IMPL-9, Agent 4; IMPL-17, Agent 8 | OP-14 reading | Orchestrator integrator |
| OP-15 | `tools/wave_driver.py close` integrate → collect → gate; IMPL-9, Agent 4; IMPL-17, Agent 8 | OP-15 reading | Orchestrator integrator |
| OP-16 | `tools/wave_driver.py close` reclaim step; IMPL-10, Agent 4; IMPL-17, Agent 8 | OP-16 reading | Orchestrator integrator |
| OP-17 | `tools/wave_driver.py close` honouring step → `tools/tier_honouring.py check`; IMPL-9, Agent 4; IMPL-17, Agent 8 | OP-17 reading | Orchestrator integrator |
| OP-18 | `tools/round_close.py integrate` dirty-path admission; IMPL-5, Agent 3; IMPL-18, Agent 8 | OP-18 reading | Orchestrator integrator |
| OP-19 | `tools/wave_driver.py close` → `tools/round_evidence.py collect` flags; IMPL-9, Agent 4 | OP-19 reading | Orchestrator integrator |
| OP-20 | `tools/wave_driver.py close --final` skip handling; IMPL-9, Agent 4 | OP-20 reading | Orchestrator integrator |
| OP-21 | `tools/round_close.py integrate --wave` capture owner → `merge_collections`, passed by `wave_driver.py close` and `codex_wave.py close`; IMPL-5, Agent 3; IMPL-9, Agent 4; IMPL-17, Agent 8 | OP-21 reading | Orchestrator integrator |
| OP-22 | `tools/round_close.py integrate` empty-commit handling; the delegated integrator brief; IMPL-5, Agent 3; IMPL-14, Agent 6 | OP-22 reading | Orchestrator integrator |
| OP-23 | `round_close.py preflight --before-verifier` → `report_preflight.verifier_readiness_errors`; IMPL-7, Agent 3; IMPL-17, Agent 8 | OP-23 reading | Orchestrator integrator |
| OP-24 | `tools/round_evidence.py capture --lost` → `collect` receipts; IMPL-1, Agent 1; IMPL-17, Agent 8 | OP-24 reading | Orchestrator integrator |
| OP-25 | `tools/inner_redispatch.py` reservation relaunch and `amend`; IMPL-16, Agent 7; IMPL-17, Agent 8 | OP-25 reading | Orchestrator integrator |
| OP-26 | `round_close.py preflight --required-readings` → `report-author --role signer`; the Card results template; IMPL-7, Agent 3; IMPL-17, Agent 8 | OP-26 reading | Orchestrator integrator |
| OP-27 | `tools/round_evidence.py repair-preflight --parked` → the phase oracle's `required_implementation_cards`; IMPL-1, Agent 1; IMPL-18, Agent 8 | OP-27 reading | Orchestrator integrator |
| OP-28 | the staged report gate's corpus sweeps in `tests/test_report_content_contract.py`; IMPL-3, Agent 2 | OP-28 reading | Orchestrator integrator |
| OP-29 | the staged failure-register gate in `tests/test_report_content_contract.py`; IMPL-3, Agent 2 | OP-29 reading | Orchestrator integrator |
| OP-30 | `tools/review_evidence.py` source metrics; IMPL-3, Agent 2 | OP-30 reading | Orchestrator integrator |
| OP-31 | `tools/round_close.py ledger-init` target-findings refusal; `references/package-intake.md`; IMPL-6, Agent 3; IMPL-18, Agent 8 | OP-31 reading | Orchestrator integrator |
| OP-32 | `tools/round_close.py progress`; IMPL-6, Agent 3; IMPL-18, Agent 8 | OP-32 reading | Orchestrator integrator |
| OP-33 | `tools/round_close.py stage-row`; IMPL-6, Agent 3; IMPL-18, Agent 8 | OP-33 reading | Orchestrator integrator |
| OP-34 | `tools/claude_models.py refresh` and `record-probes` → `wave_driver.py prepare` evidence; IMPL-11, Agent 4; IMPL-17, Agent 8 | OP-34 reading | Orchestrator integrator |
| OP-35 | `wave_driver.py prepare` override record → `tools/tier_honouring.py`; `tools/terminal_owner.py` child environment; IMPL-2, Agent 1; IMPL-11, Agent 4; IMPL-12, Agent 5 | OP-35 reading | Orchestrator integrator |
| OP-36 | `round_close.py terminal` → `terminal_owner._subject` operator gate; IMPL-12, Agent 5; IMPL-18, Agent 8 | OP-36 reading | Orchestrator integrator |
| OP-37 | `delegated_routing.executor_choice_proof` and the `tier_honouring` executor recheck over launcher records; IMPL-2, Agent 1 | OP-37 reading | Orchestrator integrator |
| OP-38 | `report_preflight` signed-report contract → `implementation_authorship.sign`; IMPL-8, Agent 3; IMPL-17, Agent 8 | OP-38 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03` | the executor act's session binding in `tools/delegated_routing.py`, rechecked by `tools/tier_honouring.py`, carried by OP-37; IMPL-2, Agent 1 | routing OP-03 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-04` | the Codex retry rung carried with routing IMPL-3, carried by OP-37; IMPL-2, Agent 1 | routing OP-04 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-09` | `tools/report_preflight.py` signed-report preflight, carried by OP-38; IMPL-8, Agent 3 | routing OP-09 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-10` | consumer signing contract identity in `tools/implementation_authorship.py`, carried by OP-38; IMPL-8, Agent 3 | routing OP-10 reading | Orchestrator integrator |

## Cards

### IMPL-1: Capture a lost writer as a declared loss and park a decision-needed card

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-24`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-27`
**Severity/Priority:** high
**Workstream:** A — Evidence capture and routing records
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_round_evidence` 214.5 s, `tests.test_review_cycle_phase_contract` 48.0 s.

#### Context

`tools/round_evidence.py capture` requires an agent, a runtime and a native terminal return, so a writer killed by a usage limit or a crash can never be captured, its cards never get a receipt, and before-verifier readiness refuses the whole attempt (OP-24: Litoralul #10, and this repository's lost routing wave-1 agent). `repair-preflight`, also in `tools/round_evidence.py`, requires a repair attempt to equal the whole cumulatively dirty set, and the phase oracle's `required_implementation_cards` (`references/review-cycle-phase-contract.py`) has no form for a card continuous mode parks behind a decision-register entry (R6), so one parked card blocks every repair round (OP-27: the routing cycle's D-03). The source findings' Problem, Evidence and Required outcome are binding; this card states its slice. It runs in Agent 1 at that agent's resolved `high` and pays the uplift.

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-24` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_evidence.RoundEvidenceTests.test_a_killed_codex_writer_is_captured_as_a_declared_loss','tests.test_round_evidence.RoundEvidenceTests.test_a_declared_loss_capture_covers_its_cards_with_a_bounded_shutdown_receipt']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-27` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_review_cycle_phase_contract.ParkedDecisionCardTests.test_a_repair_attempt_may_omit_a_dirty_card_parked_by_a_decision_entry','tests.test_review_cycle_phase_contract.ParkedDecisionCardTests.test_an_unparked_dirty_card_still_cannot_be_omitted']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. Add a declared-loss writer capture to `tools/round_evidence.py capture`: `--lost REASON` beside `--agent` and `--runtime`, with an optional `--record` for a partial transcript. It refuses unless the writer workspace is clean at its expected base (the orchestrator archives partial edits as a patch first) and emits `terminal_state` `blocked` with zero entries and the reason, which `collect` turns into a bounded-shutdown receipt for that agent's cards. Leave `tools/protected_runtime_record.py` and the protected verifier's terminal-event rule unchanged.
2. Add a typed parked-card input to `references/review-cycle-phase-contract.py`: a card ref bound to an exact committed decision-register entry (`<register path>#D-nn` carrying the card ref, its question and a re-test command). `required_implementation_cards` leaves a parked card out of the repair selection while it stays a target and dirty, so it is never dropped and still blocks SUCCESS.
3. `repair-preflight` takes a repeatable `--parked <register path>#D-nn`: it admits an attempt that omits exactly the parked cards and still refuses, naming the card, one that omits any other dirty card.
4. Add the four tests OP-24 and OP-27 name.

Follow the existing integration-owner branch of `capture` and the dirty-set derivation in `required_implementation_cards`.

#### Scope
- Files: `tools/round_evidence.py`, `references/review-cycle-phase-contract.py`, `tests/test_round_evidence.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-24's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-27's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A `--lost` capture of a writer workspace that is dirty or holds commits beyond its base is refused by name, and a declared-loss receipt never satisfies protected verifier admission.
- [ ] A parked card stays in the target and dirty sets, and no phase reaches SUCCESS while it is parked.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A decision entry that is uncommitted, names another card or carries no re-test command parks nothing, and `repair-preflight` refuses naming the omitted card.
- `collect` refuses a declared-loss capture for an agent that also has a normal capture.

#### Test scenarios
- **Integration:** `capture --lost` over a killed Codex writer's clean workspace yields a receipt `collect` accepts for that agent's cards, while the same call over a dirty workspace is refused by name.
- **Unit:** `required_implementation_cards` with one parked and one unparked dirty card returns only the unparked card, and the parked card is still dirty.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-17, IMPL-18

---

### IMPL-2: Bind a top-level Codex thread through its launcher record and detect an overridden Claude effort

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-37`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-35`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-04`
**Severity/Priority:** high
**Workstream:** A — Evidence capture and routing records
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_delegated_routing` 2.2 s, `tests.test_tier_honouring` 4.5 s.

#### Context

A top-level Codex executor record names no session, so `tools/delegated_routing.py` `launch_session` returns none and `executor_choice_proof` accepts an executor act on the caller's `cycle_invocation` string alone (OP-37). OP-37 carries `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03` and `#OP-04`, whose card IMPL-3 of the routing guide was verified `partial` on its DoD 3 at `62603db0`; this card repeats that subject, hence `high`. Separately, a session environment `CLAUDE_CODE_EFFORT_LEVEL` or `CLAUDE_EFFORT` replaces every requested Claude effort, and `tools/tier_honouring.py` does not notice a record whose recorded effort differs from its declared one (OP-35, failure-register row F-03). The source findings' Problem, Evidence and Required outcome are binding; this card states its slice.

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-37` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_delegated_routing.DelegatedRoutingTests.test_a_top_level_codex_record_binds_through_its_launcher_workflow_record','tests.test_delegated_routing.DelegatedRoutingTests.test_a_top_level_codex_record_without_a_launcher_record_is_refused','tests.test_tier_honouring.DelegatedPreflightTests.test_the_executor_recheck_reads_the_launcher_record_session']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-35` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_tier_honouring.DelegatedStageEffortTests.test_a_stage_transcript_at_another_effort_is_a_mismatch','tests.test_wave_driver.PrepareEmitsEveryLaunchArtifactTests.test_prepare_refuses_a_session_effort_override_that_differs_from_a_claude_launch','tests.test_terminal_owner.TerminalOwnerTests.test_the_claude_child_environment_drops_session_effort_overrides']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_codex_wave.CodexWaveTests.test_cycle_executor_act_admits_second_start_impl_in_same_invocation','tests.test_codex_wave.CodexWaveTests.test_cycle_executor_act_refuses_new_invocation_without_new_act','tests.test_delegated_routing.DelegatedRoutingTests.test_executor_act_cannot_export_judgment_or_expand_its_scope','tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_the_executor_choice_lasts_one_cycle_invocation_and_never_start_profile','tests.test_delegated_routing.DelegatedRoutingTests.test_a_reused_invocation_id_needs_a_new_act','tests.test_delegated_routing.DelegatedRoutingTests.test_an_executor_act_outside_a_decision_register_is_refused']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 6, 'failures': 0, 'errors': 6, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 6, 'failures': 0, 'errors': 2, 'skipped': 0}` (the two gap tests do not exist yet)

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-04` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_launch_preconditions.CodexPairResolverTests.test_sol_61_minimum_refuses_older_sol_on_both_transports','tests.test_round_evidence.RoundEvidenceTests.test_a_failed_luna_card_retries_once_on_sol_61','tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_the_codex_calibration_names_no_accepted_effort_list']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 3, 'failures': 0, 'errors': 2, 'skipped': 0}` (the two gap tests do not exist yet)

#### What to do

1. In `tools/delegated_routing.py`, when a Codex executor record names no session, read the dispatching session from the launcher stage's own Workflow record: a Claude Code native transcript kept beside the executor record as `<record stem>.launcher.jsonl` in the same records directory. Compare its single `sessionId` exactly with the act's cycle invocation. A cross-runtime dispatch whose session cannot be read (no launcher record, or zero or several session ids) is refused with a named code and never bound by the invocation string. Every existing refusal stays.
2. In `tools/tier_honouring.py`, the executor recheck reads that launcher record's session the same way. A native Claude writer record, or a delegated stage record the launch input declares, whose recorded model or effort differs from its declared pair is a named mismatch, unless the launch input records a `session_effort_override` equal to the recorded effort and at or above the declared one (IMPL-11 makes `prepare` record it).
3. Add the three tests OP-37 names and the `tests.test_tier_honouring` test OP-35 names.

Follow `launch_session` for Claude records and the existing `EXECUTOR_INVOCATION_MISMATCH` refusal.

#### Scope
- Files: `tools/delegated_routing.py`, `tools/tier_honouring.py`, `tests/test_delegated_routing.py`, `tests/test_tier_honouring.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-37's reading prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-35's reading prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; this card owns its `tests.test_tier_honouring` test; IMPL-11 and IMPL-12 own the other two.
- [ ] The readings of `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03` and `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-04` print every named test passing at the round's result commit.
- [ ] A top-level Codex record dispatched from another session is refused even when its invocation string matches the act.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A Claude-native writer record still binds by its own `sessionId`, with or without a launcher record.
- A recorded effort below the declared one is a mismatch even when a session override is recorded.

#### Test scenarios
- **Integration:** a top-level Codex record plus a launcher record from session S is admitted under S's act and refused under another session's act carrying the same invocation string.
- **Unit:** a stage record at `max` declared `low` is a mismatch without a recorded override and an explained uplift with `session_effort_override: max`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-10, IMPL-11, IMPL-17

---

### IMPL-3: Read target repositories, binary documents and PHP sources

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-28`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-29`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-30`
**Severity/Priority:** high
**Workstream:** B — Target readers and session memory
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_report_content_contract` 612.1 s, `tests.test_report_content_contract_2` 563.9 s, `tests.test_review_evidence` 49.9 s.

#### Context

The role-free `docs/` corpus sweeps in `tests/test_report_content_contract.py` (`indexed_report_texts`, `indexed_report_inventory`) UTF-8-decode every blob, so one binary document under `docs/` of a target repository fails every staged report gate (OP-28, Litoralul #1). `staged_failure_register_errors` (`tests/test_report_content_contract.py:8571`) defaults to the toolkit root, so a failure register staged in a foreign target is looked up in the toolkit's own index and fails with a bare `KeyError` (OP-29, Litoralul #2, spacz_web #15). `tools/review_evidence.py` does not treat `.php` as source, so comment decisions for changed PHP are refused (OP-30, Litoralul #12).

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-28` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_report_content_contract_2.BoundDispatchReportTests.test_a_binary_document_under_docs_does_not_break_the_corpus_sweep','tests.test_report_content_contract_2.ImplementationAuthorshipBindingTests.test_a_binary_document_under_docs_does_not_break_the_authorship_sweep']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-29` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_report_content_contract.FailureRegisterImpossibilityEvidenceTests.test_the_gate_entry_point_reads_the_bound_target_root','tests.test_report_content_contract.FailureRegisterImpossibilityEvidenceTests.test_a_register_absent_from_the_target_index_is_refused_by_name']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-30` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_review_evidence.SourceMetricTests.test_php_docblocks_are_comments_and_attributes_are_code','tests.test_review_evidence.PhpSourceTests.test_a_changed_php_file_is_changed_source_and_admits_its_comment_decision']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. Limit the role-free `docs/` inventories to lifecycle Markdown before any blob is read, by passing the lifecycle role in the role-free callers or selecting `.md` subjects in `indexed_report_inventory`; keep the fail-closed UTF-8 decode for Markdown subjects.
2. Make the staged failure-register gate test resolve the validated `LIFECYCLE_GATE_TARGET_ROOT` and pass it as `root`; an absent index entry is a named refusal `<path> has no stage-0 entry in <root>`, never a bare `KeyError`. Keep the change inside `tests/test_report_content_contract.py`: `tests/contract_support.py`, `tests/gate_scope.py` and `tests/test_runtime_execution_contract.py` stay unchanged because other agents' tests import them.
3. Add `.php` to `tools/review_evidence.py` `SOURCE_SUFFIXES` under the labelled C-family line-prefix approximation: `//`, `/* … */` and `#` lines are comments, and `#[` attribute lines are code.
4. Add the six tests OP-28, OP-29 and OP-30 name.

Follow the role-scoped callers of `indexed_report_inventory` and the existing C-family entries of `SOURCE_SUFFIXES`.

#### Scope
- Files: `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tools/review_evidence.py`, `tests/test_review_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-28's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-29's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-30's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A non-UTF-8 Markdown subject under `docs/` is still refused as undecodable.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A binary file named `*.md` under `docs/` is still refused as undecodable.
- A target repository without a failure register produces no failure-register defect.

#### Test scenarios
- **Integration:** a foreign target repository with a PDF under `docs/` and a staged failure register passes both report readers, and an unindexed register path is refused with the named stage-0 message.
- **Unit:** a PHP file with a docblock and a `#[Route]` attribute counts the docblock as comments and the attribute as code.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: Keep delegated writer and stage sessions out of the operator's session memory

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-10`
**Severity/Priority:** low
**Workstream:** B — Target readers and session memory
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_brain_memory_setup_contract` 39.2 s.

#### Context

The managed memory block and the session-start hooks that `brain-memory/setup/setup.sh` installs tell every session to read the operator's vault and write an `AI/Sessions` note, so delegated Codex writers tried to write session notes into a vault their sandbox cannot write (OP-10, spacz_web #21). The writer and stage briefs carry their own fence (IMPL-11, IMPL-14); this card makes the memory rule itself exclude delegated sessions.

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-10` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_brain_memory_setup_contract.SelectiveSessionNoteContractTests.test_a_delegated_writer_or_stage_session_writes_no_session_note','tests.test_wave_driver.PrepareRendersOneBriefPerAgentTests.test_every_writer_brief_fences_off_operator_session_memory','tests.test_workflow_codex.WorkflowCodexTests.test_every_stage_brief_fences_off_operator_session_memory']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

#### What to do

1. In `setup.sh`'s managed block and in `templates/claude-session-start.sh` and `templates/codex-session-start.sh`, state that a session started from a Plumbrule writer or stage brief reads no vault and writes no session note, because its orchestrator owns memory; both hooks print nothing when `PLUMBRULE_DELEGATED_SESSION=1` is set (IMPL-14 makes the delegated Codex wrapper export it).
2. Add the `tests.test_brain_memory_setup_contract` test OP-10 names.

Follow the existing managed-block markers and the selective session-note contract tests.

#### Scope
- Files: `brain-memory/setup/setup.sh`, `brain-memory/setup/templates/claude-session-start.sh`, `brain-memory/setup/templates/codex-session-start.sh`, `tests/test_brain_memory_setup_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-10's reading prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; this card owns its `tests.test_brain_memory_setup_contract` test; IMPL-11 and IMPL-14 own the other two.
- [ ] An undelegated session's hook output is byte-identical to the output before this change.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- The managed block stays inside its markers, so re-running setup replaces it in place.
- Hosts receive the new block only when setup is re-run after activation; not testable inside this cycle, because activation is outside it.

#### Test scenarios
- **Integration:** running the Claude session-start hook with `PLUMBRULE_DELEGATED_SESSION=1` prints nothing, and without it prints the same context as before.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-14

---

### IMPL-5: Integrate around appended registers, record-only commits and per-wave capture owners

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-18`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-21`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-22`
**Severity/Priority:** medium
**Workstream:** C — Round close, preflight and report authorship
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_round_close` 365.5 s.

#### Context

`tools/round_close.py integrate` refuses any dirty path besides the reserved cost rows, so a continuous-mode register row appended during a wave must be parked and re-applied (OP-18: spacz_web #14 and this repository's routing round). Every wave's integration capture defaults to the owner `orchestrator:integration`, so `merge_collections` refuses the second wave's capture as admitted twice (OP-21). `integrate` cannot pick a writer's empty record-only commit, and `_already_applied` (`git cherry`) then reports writers descending from it as unapplied (OP-22). It runs in Agent 3 at that agent's resolved `high` and pays the uplift.

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-18` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.RoundCloseIntegrateTests.test_an_appended_failure_register_row_survives_the_writer_picks','tests.test_round_close.RoundCloseIntegrateTests.test_an_appended_decision_register_row_is_restaged_after_the_picks']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-21` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.RoundCloseIntegrateTests.test_each_waves_integration_capture_defaults_to_a_wave_qualified_owner','tests.test_round_close.RoundCloseIntegrateTests.test_default_integration_captures_of_two_waves_merge_into_one_admission']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-22` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.RoundCloseIntegrateTests.test_an_empty_record_only_writer_commit_is_reported_without_a_pick','tests.test_round_close.RoundCloseIntegrateTests.test_a_writer_descending_from_an_unpicked_empty_commit_counts_as_applied']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. `integrate` admits append-only row additions to the cycle's own `docs/cycle-state/` registers (prefix unchanged, rows only appended, file named by the cycle plan's stem) with the proof the reserved cost rows already get from `inner_redispatch.suspend_pending_records`: no writer commit touches them, their bytes are unchanged across the picks, and they are restaged afterwards. Every other dirty path still refuses.
2. `integrate` gains `--wave N`; without an explicit owner its integration capture's owner is `orchestrator:integration-w{N}`. Update the default-owner assertion at `tests/test_round_close.py:194`.
3. `integrate` reports a writer commit whose tree equals its parent's as `empty (record-only)` without picking it, and `_already_applied` ignores empty commits in a writer's ancestry.
4. Add the six tests OP-18, OP-21 and OP-22 name.

Follow the reserved cost-row handling around `suspend_pending_records` in `integrate`.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-18's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-21's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-22's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A rewritten (not appended) register row, and any other dirty path, still refuse by name.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A register outside the cycle plan's stem is refused even when it is only appended.
- An explicit `--integration-owner` wins over the `--wave` default.

#### Test scenarios
- **Integration:** `integrate` over two writers with an appended failure-register row and an empty record-only commit picks the non-empty commits, restages the row, reports the empty commit, and its capture merges with a second wave's capture into one admission.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-9, IMPL-17, IMPL-18

---

### IMPL-6: Make ledger-init, progress and stage rows follow what the package records

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-31`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-32`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-33`
**Severity/Priority:** medium
**Workstream:** C — Round close, preflight and report authorship
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_round_close` 365.5 s.

#### Context

`ledger-init` refuses `target findings differ from final card Source refs` without naming a ref (OP-31, spacz_web #19). `progress` counts rounds against a hard-coded bound of 5 instead of the Goal's `Round bound` (OP-32, spacz_web #20). `stage-row` matches rows by guide only, so a stage can never move from owed to done (OP-33, this repository's routing round). It runs in Agent 3 at that agent's resolved `high` and pays the uplift.

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-31` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.LedgerInitTests.test_an_uncarded_source_finding_in_target_findings_is_refused_by_name','tests.test_goal_loop_contract.PackageIntakeTargetFindingsTests.test_package_intake_states_the_target_findings_rule_for_uncarded_findings']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-32` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.RoundCloseProgressTests.test_a_goal_package_without_reports_counts_against_its_own_round_bound','tests.test_round_close.RoundCloseProgressTests.test_a_report_without_a_delivery_round_field_counts_against_the_goal_bound']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-33` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.RoundCloseStageRowTests.test_a_later_status_moves_the_same_guides_row_from_owed_to_done','tests.test_round_close.RoundCloseStageRowTests.test_a_done_stage_never_moves_back_to_owed']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. The `ledger-init` target-findings refusal lists the refs only in the facts and the refs only in the cards, as the `O(0)` refusal does.
2. Inside a Goal package, `progress` reads the bound from the Goal's `**Round bound:**` with the reader `resume` uses and labels the row as counted against it; the phase-machine default stays for a guide outside a Goal package.
3. `stage-row` becomes a per-guide status transition on the append-only stage table: an identical row stays idempotent, a forward move (owed, then in flight, then done) appends a row that readers take as that guide's latest, and a backward move is refused by name.
4. Add the `tests.test_round_close` test OP-31 names and the four tests OP-32 and OP-33 name; OP-31's prose test belongs to IMPL-18.

Follow the `O(0)` refusal in `ledger-init` and the Round bound reader `resume` uses.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-31's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; this card owns its `tests.test_round_close` test; IMPL-18 owns the other.
- [ ] OP-32's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-33's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A stage table whose latest row for a guide is `done` refuses a later `owed` row, naming the guide.
- A guide outside any Goal package still counts against the phase-machine default of 5.

#### Test scenarios
- **Integration:** `progress` over a Goal package with `Round bound: 10` and no delivery report prints `repair round 0 of 10`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-18

---

### IMPL-7: Check per-card readings at draft time and exempt never-dispatched cards from readiness

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-23`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-26`
**Severity/Priority:** high
**Workstream:** C — Round close, preflight and report authorship
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_report_preflight` 91.7 s.

#### Context

`tools/report_preflight.py` `verifier_readiness_errors` requires a receipt for every Card results row, so an attempt with a `skipped` card that no writer ran can never become ready (OP-23, Litoralul #9). Readiness also requires each attempted card's readings literally in its Evidence cell, but nothing checks that while the report is still a draft, so a signed report first fails readiness just before the verifier (OP-26: this repository's routing round needed the same-attempt revision `-0815`). It runs in Agent 3 at that agent's resolved `high` and pays the uplift.

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-23` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_report_preflight.VerifierReadinessTests.test_a_skipped_card_with_no_writer_does_not_block_readiness']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 1, 'failures': 0, 'errors': 1, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-26` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_report_preflight.DraftRequiredReadingsTests.test_an_editable_draft_missing_a_required_reading_is_refused_before_commit','tests.test_runtime_execution_contract.ReportReadingsInstructionTests.test_the_report_template_and_authorship_route_require_per_card_readings']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. `verifier_readiness_errors` requires receipts only for Card results rows whose outcome means a writer ran: a `skipped` row needs none, and an `implemented` or `failed` row without a receipt still refuses. Check in `tools/report_preflight.py` that the merged collection's admitted origin reaches the attempt base, so a `skipped` label cannot hide integrated bytes; `tools/round_evidence.py` belongs to wave 1.
2. Split the readings half of readiness into a draft-time check that needs no admitted head or collection: `round_close.py preflight --required-readings <json>`, taking the readings JSON readiness takes; `report-author --role signer` requires it to pass.
3. Add the OP-23 test and the `tests.test_report_preflight` test OP-26 names; OP-26's prose test belongs to IMPL-17.

Follow the existing readings half of `verifier_readiness_errors`.

#### Scope
- Files: `tools/report_preflight.py`, `tools/round_close.py`, `tests/test_report_preflight.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-23's reading prints `{'run': 1, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-26's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; this card owns its `tests.test_report_preflight` test; IMPL-17 owns the other.
- [ ] Readiness of an attempt without a skipped card is unchanged.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A `skipped` card whose bytes appear in the integrated diff still refuses readiness.
- A draft carrying every required reading passes `preflight --required-readings` with exit 0.

#### Test scenarios
- **Integration:** an attempt with one implemented and one skipped card becomes ready with only the implemented card's receipt.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-17

---

### IMPL-8: Judge a signed report by the contract it was signed under

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-38`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-09`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-10`
**Severity/Priority:** medium
**Workstream:** C — Round close, preflight and report authorship
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_implementation_authorship` 27.0 s.

#### Context

`tools/report_preflight.py:953` judges a signed implementation report against the live contract without `root` or the repository-relative `artifact_path`, so a signed predecessor's correct-head successor is refused, and a consumer repository records no contract identity for its signed reports (OP-38). OP-38 carries `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-09` and `#OP-10`, whose card IMPL-7 of the routing guide was verified `partial` on its DoD 3 and 4 at `62603db0`; this card repeats that subject, hence `high`.

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-38` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_implementation_authorship.ImplementationAuthorshipTests.test_preflight_admits_a_head_correction_successor_of_a_signed_report','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_preflight_keeps_a_committed_signed_report_after_a_contract_edit','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_a_consumer_signed_report_is_judged_by_its_recorded_contract_identity']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-09` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_implementation_authorship.ImplementationAuthorshipTests.test_drafter_alias_is_refused','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_drafter_unrecorded_effort_is_refused','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_report_route_cli_records_canonical_pair_and_operator_reason','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_report_effort_is_calibrated_without_changing_the_card_alternative','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_a_committed_signed_report_survives_a_later_calibration_change']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 5, 'failures': 0, 'errors': 5, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 5, 'failures': 0, 'errors': 1, 'skipped': 0}` (the calibration-drift test does not exist yet)

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-10` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_implementation_authorship.ImplementationAuthorshipTests.test_draft_only_report_is_refused_for_publication','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_signer_below_standard_promoted_is_refused','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_sonnet_medium_draft_and_opus_xhigh_signer_are_admitted','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_drafter_cannot_set_an_outcome_the_signer_did_not_record','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_report_author_requires_both_mechanical_gates_before_signing','tests.test_round_close.RoundCloseReportCommandTests.test_unsigned_implementation_facts_cannot_bypass_authorship_with_a_role_label','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_a_head_correction_successor_keeps_its_predecessors_authorship','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_report_author_computes_the_signed_digest','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_an_unindexable_signer_rung_is_a_named_refusal','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_a_signer_above_the_floor_is_admitted']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 10, 'failures': 0, 'errors': 10, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 10, 'failures': 0, 'errors': 4, 'skipped': 0}` (the four gap tests do not exist yet)

#### What to do

1. Pass `root` and the repository-relative `artifact_path` at `report_preflight.py:953`.
2. `implementation_authorship.sign()` records the signing contract identity: the toolkit commit plus the SHA-256 of the `references/runtime-execution.md` it judged against. When the target's history holds no contract, `_report_contract` resolves and verifies that identity and refuses by name when it cannot; the authorship shape check admits the new field.
3. Add the three tests OP-38 names.

Follow the committed-contract branch of `_report_contract`.

#### Scope
- Files: `tools/implementation_authorship.py`, `tools/report_preflight.py`, `tests/test_implementation_authorship.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-38's reading prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] The readings of `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-09` and `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-10` print every named test passing at the round's result commit.
- [ ] A signed report committed before this change is admitted as before.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A recorded contract identity whose digest does not match the named commit's bytes is refused by name.
- A signed report without the new field is judged exactly as today.

#### Test scenarios
- **Integration:** preflight admits a correct-head successor of a signed report and refuses one whose recorded contract digest was altered.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-17

---

### IMPL-9: Close a wave in one pass at its integrated head

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-14`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-15`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-17`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-19`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-20`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-21`
**Severity/Priority:** high
**Workstream:** D — Wave driver close, prepare and model evidence
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_wave_driver` 84.4 s.

#### Context

`tools/wave_driver.py close` runs `re-test` before `integrate`, on the primary checkout still at the wave base (OP-14, spacz_web #11); its `collect`, `gate` and `honouring` inputs exist only after `integrate`, so one close cannot complete (OP-15, spacz_web #12); its honouring step cannot find the tier resolution `prepare` wrote (OP-17, spacz_web #13, Litoralul #8); it forwards no card subset, verification or integration amendment to `collect` (OP-19, Litoralul #11); and `--final` runs the context re-record and `install.sh` although `--skip` declares them omitted (OP-20, failure-register row F-02). Its integration captures need a per-wave owner too (OP-21): IMPL-5 adds `integrate --wave`.

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-14` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseRetestSubjectTests.test_re_test_measures_the_integrated_head_not_the_wave_base','tests.test_wave_driver.CloseRetestSubjectTests.test_re_test_refuses_a_checkout_still_at_the_wave_base']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-15` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseSinglePassTests.test_one_close_takes_the_integration_capture_and_collects_at_the_integrated_head','tests.test_wave_driver.CloseSinglePassTests.test_the_gate_reads_the_manifest_and_terminal_records_close_collected']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-17` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseHonouringTests.test_close_honouring_reads_the_resolution_prepare_wrote','tests.test_wave_driver.CloseHonouringTests.test_close_honouring_defaults_to_the_run_records_directory']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-19` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseRunsTheOrderedStepsTests.test_a_close_forwards_a_declared_card_subset_to_collect','tests.test_wave_driver.CloseRunsTheOrderedStepsTests.test_a_repair_wave_close_collects_the_subset_its_prepare_declared']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-20` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseRunsTheOrderedStepsTests.test_a_final_close_honours_a_declared_install_skip','tests.test_wave_driver.CloseRunsTheOrderedStepsTests.test_a_final_close_honours_a_declared_context_skip']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-21` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.RoundCloseIntegrateTests.test_each_waves_integration_capture_defaults_to_a_wave_qualified_owner','tests.test_round_close.RoundCloseIntegrateTests.test_default_integration_captures_of_two_waves_merge_into_one_admission']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. Run `integrate` before `re-test`; `re-test` measures the integrated head and refuses while the checkout is still the wave base.
2. Take the integration capture through `integrate --wave N --capture-output <run>/capture-integration.json`, admit the post-integrate HEAD, write `collect`'s stdout to the run directory, derive the manifest, terminal records and NUL inventory from it, then run the gate — all in one pass.
3. Persist `cards`, `verification`, `measurement_repairs` and `attempt_context` in `launch-input.json` at `prepare` and forward them to `collect` and honouring; add repeatable `close` flags `--cards`, `--closed-by`, `--integration-path` and `--integration-repair`, passed to `collect` verbatim.
4. Honouring takes `--resolution` from the launch input's tier resolution, `--records` from `<run>/records`, and `--cards` for a repair subset.
5. An explicit `--skip` wins over a supplied input for every step, `context` and `install` under `--final` included, and is reported as skipped with its reason; the final commit no longer depends on either step. Update the pin at `tests/test_wave_driver.py:1556`.
6. `tools/codex_wave.py close` passes its wave number to `integrate` the same way.
7. Add the ten tests OP-14, OP-15, OP-17, OP-19 and OP-20 name.

Follow the ordered step table of `close` and its existing `--skip` reasons.

#### Scope
- Files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_wave_driver.py`, `tests/test_codex_wave.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-14's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-15's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-17's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-19's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-20's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-21's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; IMPL-5 owns its tests; this card passes `--wave`.
- [ ] A close whose `integrate` refuses runs no later step.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A `close --final --skip install=<reason>` never starts `install.sh` and reports install skipped with that reason.
- A repair-wave close collects only the declared card subset.

#### Test scenarios
- **Integration:** one `close` of a fixture wave integrates, re-tests the integrated head, collects with a wave-qualified capture owner, runs the gate and honouring, and writes every artifact to the run directory.

#### Dependencies
- Blocked by: IMPL-5
- Blocks: IMPL-17

---

### IMPL-10: Provision, retain and reclaim the wave's own writer state

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-12`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-13`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-16`
**Severity/Priority:** medium
**Workstream:** D — Wave driver close, prepare and model evidence
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_wave_driver` 84.4 s.

#### Context

Native Claude writer worktrees are left to the harness's `isolation: 'worktree'`, which cut one from a stale `main` (OP-12, spacz_web #9); no tool retains a native writer's transcript at its declared record path, so the orchestrator copies `agent-<id>.jsonl` by hand (OP-13, spacz_web #10); and `reclaim` cannot see the wave's own worktrees and reports nothing about them (OP-16, spacz_web #12, Litoralul #15).

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-12` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.NativeWriterWorktreeProvisioningTests.test_prepare_provisions_each_native_writer_worktree_at_the_exact_base','tests.test_wave_driver.NativeWriterWorktreeProvisioningTests.test_the_native_launch_hands_each_writer_its_provisioned_worktree_without_harness_isolation']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-13` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.NativeRecordRetentionTests.test_retain_copies_each_workflow_transcript_to_its_declared_record_by_brief_digest','tests.test_wave_driver.NativeRecordRetentionTests.test_retain_refuses_an_absent_or_ambiguous_transcript_and_writes_nothing']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-16` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.ReclaimWorktreesTests.test_close_reclaims_the_delegated_worktrees_under_its_run_directory','tests.test_wave_driver.ReclaimWorktreesTests.test_a_wave_worktree_outside_the_declared_root_is_named_with_its_reason']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. `prepare` provisions each native Claude writer worktree itself (`git worktree add --detach <run>/worktrees/<workstream> <base>`, as the delegated pipeline does), records the path in `calls.json` and the launch input, and the generated launch names it as the writer's working directory without harness isolation; `validate_writer_call` admits exactly that shape.
2. Add `wave_driver.py retain <run> --workflow-dir <dir>`: it binds each Workflow transcript to its declared agent by the exact generated prompt (brief path and SHA-256) in its first user record, requiring exactly one completed match per agent, and copies it with its `.meta.json` exclusively to the declared record names. For a delegated workstream it also copies the launcher stage's transcript to `<record stem>.launcher.jsonl`, the path IMPL-2's reader takes. An absent or ambiguous match is refused and nothing is written.
3. `reclaim` derives the wave's own worktrees from the run (delegated spec worktree paths, provisioned native paths, a record's `.meta.json` `worktreePath`), keeps each writer commit reachable with an `impl-save` tag before removing its worktree, names every kept worktree with its reason, and never touches a foreign one.
4. Add the six tests OP-12, OP-13 and OP-16 name; `docs/pipeline-notes.md` belongs to IMPL-17.

Follow the delegated pipeline's worktree provisioning in `tools/workflow_codex.py`.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-12's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-13's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-16's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A retained record's bytes equal the Workflow transcript's bytes.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `retain` refuses when two transcripts carry the same brief digest, and writes nothing.
- `reclaim` never removes a worktree whose HEAD is unreachable from any tag or branch.

#### Test scenarios
- **Integration:** `prepare`, then a simulated Workflow run directory, then `retain` leaves the declared record and the launcher record with the transcripts' bytes; `reclaim` then removes the provisioned worktree after tagging its commit.

#### Dependencies
- Blocked by: IMPL-2
- Blocks: IMPL-17

---

### IMPL-11: Give writer launches their install command, memory fence, fresh model evidence and an honest effort

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-09`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-10`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-34`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-35`
**Severity/Priority:** high
**Workstream:** D — Wave driver close, prepare and model evidence
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_wave_driver` 84.4 s, `tests.test_claude_models` 2.7 s.

#### Context

Writer briefs have no install-command slot although `references/runtime-execution.md` requires one, and gitignored dependencies are absent in a fresh worktree (OP-09: spacz_web #3 and #18, Litoralul #15); a writer brief does not keep a delegated session out of the operator's memory (OP-10); no toolkit route refreshes the Claude model catalogue or records probes, so `prepare` refuses once the cache is about an hour old (OP-34: spacz_web #16, Litoralul #17); and a session effort override silently replaces every requested Claude effort (OP-35, F-03). OP-35's Required outcome refuses any differing override unless an operator override is recorded; this card narrows that to the floor-violating direction, see the guide's triage.

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-09` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.PrepareRendersOneBriefPerAgentTests.test_a_declared_install_command_reaches_every_writer_brief','tests.test_workflow_codex.WorkflowCodexTests.test_a_delegated_brief_carries_the_install_command_and_its_blocker_rule']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-10` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_brain_memory_setup_contract.SelectiveSessionNoteContractTests.test_a_delegated_writer_or_stage_session_writes_no_session_note','tests.test_wave_driver.PrepareRendersOneBriefPerAgentTests.test_every_writer_brief_fences_off_operator_session_memory','tests.test_workflow_codex.WorkflowCodexTests.test_every_stage_brief_fences_off_operator_session_memory']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-34` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_claude_models.ClaudeModelEvidenceRefreshTests.test_refresh_starts_one_headless_claude_and_captures_the_fresh_cache','tests.test_claude_models.ClaudeModelEvidenceRefreshTests.test_recorded_probe_lines_are_derived_from_native_transcripts','tests.test_claude_models.ClaudeModelEvidenceRefreshTests.test_stale_cache_refusal_names_the_refresh_command']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-35` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_tier_honouring.DelegatedStageEffortTests.test_a_stage_transcript_at_another_effort_is_a_mismatch','tests.test_wave_driver.PrepareEmitsEveryLaunchArtifactTests.test_prepare_refuses_a_session_effort_override_that_differs_from_a_claude_launch','tests.test_terminal_owner.TerminalOwnerTests.test_the_claude_child_environment_drops_session_effort_overrides']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

#### What to do

1. `prepare --install-command <command>|none` stores the declared command in the launch input and renders it verbatim into a `## Workspace setup` section of every writer brief, with the rule that an install failure is a reported blocker; when omitted, the section says that none was declared. `prepare` refuses by name when free disk space is below the declared worktree count times the measured repository size.
2. Every writer brief `render_brief` produces carries one fence line: the session reads no operator vault and writes no session note, because its orchestrator owns memory.
3. Add `claude_models.py refresh`, which starts one bounded headless `claude -p` on a canonical model with `CLAUDE_CODE_EFFORT_LEVEL` and `CLAUDE_EFFORT` removed and then re-captures the catalogue, and `claude_models.py record-probes`, which builds probe lines from the model, effort and timestamp in native transcripts, never from typed values. The stale-cache refusal names both commands.
4. `prepare` records a set `CLAUDE_CODE_EFFORT_LEVEL` or `CLAUDE_EFFORT` as `session_effort_override` in the launch input. It refuses with a named code when that value is below any requested Claude effort of the launch and admits it as an explained uplift otherwise; IMPL-2's honouring reads it. Every `claude` child `tools/wave_driver.py` starts drops both variables.
5. Add the `tests.test_wave_driver` tests OP-09, OP-10 and OP-35 name and the three tests OP-34 names; the OP-35 test asserts the below-request refusal and the recorded at-or-above admission.

Follow `claude_models.capture` and `render_brief`'s existing sections.

#### Scope
- Files: `tools/wave_driver.py`, `tools/claude_models.py`, `tests/test_wave_driver.py`, `tests/test_claude_models.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-34's reading prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-09's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; this card owns its `tests.test_wave_driver` test; IMPL-14 owns the other.
- [ ] OP-10's reading prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; this card owns its `tests.test_wave_driver` test; IMPL-4 and IMPL-14 own the other two.
- [ ] OP-35's reading prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; this card owns its `tests.test_wave_driver` test; IMPL-2 and IMPL-12 own the other two.
- [ ] No test starts a real `claude` binary.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An override equal to a requested effort is recorded and admitted without refusal.
- `refresh` with no `claude` binary on `PATH` refuses by name and leaves the cache untouched.

#### Test scenarios
- **Unit:** `prepare` with `CLAUDE_CODE_EFFORT_LEVEL=low` and a requested `xhigh` stage refuses naming both values, and with `max` it records `session_effort_override: max`.

#### Dependencies
- Blocked by: IMPL-2
- Blocks: IMPL-14, IMPL-17

---

### IMPL-12: Attest a committed transfer decision and drop effort overrides from the terminal owner's Claude child

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-36`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-35`
**Severity/Priority:** high
**Workstream:** E — Terminal owner
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_terminal_owner` 821.1 s.

#### Context

The protected terminal owner (`tools/terminal_owner.py` `_subject`) derives only a replayed stop, `BOUND` and a consumed-measurement authorization, so an operator decision that moves a cycle's dirty work to another cycle has no evidence route and no terminal attestation can be minted (OP-36: the routing cycle ended this way, decision-register rows D-02 and D-03). Its Claude child also inherits a session effort override (OP-35).

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-36` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_terminal_owner.TerminalOwnerOperatorDecisionTests.test_a_committed_transfer_decision_attests_blocked_material_decision','tests.test_terminal_owner.TerminalOwnerOperatorDecisionTests.test_a_transfer_decision_must_name_exactly_the_replayed_dirty_cards','tests.test_terminal_owner.TerminalOwnerOperatorDecisionTests.test_an_uncommitted_transfer_decision_is_refused_by_name']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-35` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_tier_honouring.DelegatedStageEffortTests.test_a_stage_transcript_at_another_effort_is_a_mismatch','tests.test_wave_driver.PrepareEmitsEveryLaunchArtifactTests.test_prepare_refuses_a_session_effort_override_that_differs_from_a_claude_launch','tests.test_terminal_owner.TerminalOwnerTests.test_the_claude_child_environment_drops_session_effort_overrides']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

#### What to do

1. Add a second finite gate kind, `committed-operator-decision-v1`. Its evidence is an answered decision-register row of this Goal package, committed before `expected_base`, naming exactly the replayed dirty cards and open target refs it moves and where they go. `_subject` then stops with `StopReason.MATERIAL_DECISION` — `BLOCKED`, never `SUCCESS` — and binds the row's bytes into the protected payload so the fresh owner adjudicates them. Context-only text stays refused; `references/review-cycle-phase-contract.py` is unchanged.
2. Every `claude` child `tools/terminal_owner.py` starts drops `CLAUDE_CODE_EFFORT_LEVEL` and `CLAUDE_EFFORT`.
3. Add the three tests OP-36 names and the `tests.test_terminal_owner` test OP-35 names.

Follow the `consumed-measurement-authorization-v1` gate in `_operator_gate`.

#### Scope
- Files: `tools/terminal_owner.py`, `tests/test_terminal_owner.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-36's reading prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-35's reading prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; this card owns its `tests.test_terminal_owner` test; IMPL-2 and IMPL-11 own the other two.
- [ ] The stall, `BOUND` and consumed-measurement routes are unchanged.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A decision row naming one dirty card fewer than the replay, or committed after `expected_base`, is refused by name.
- The new gate never yields `SUCCESS`.

#### Test scenarios
- **Integration:** a fixture Goal package with two dirty cards and a committed transfer row naming both attests `BLOCKED` with `material decision`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-18

---

### IMPL-13: Admit the npm launcher, bind the rollout durably and wait mechanically

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-01`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-02`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-03`
**Severity/Priority:** high
**Workstream:** F — Claude Workflow to Codex pipeline
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_workflow_codex` 117.3 s.

#### Context

On the Claude Workflow → Codex route, `workflow_codex.prepare_executor` records no `installed_cli`, so `declare` refuses an npm `codex.js` launcher (OP-01: D-01, Litoralul #3, spacz_web #1); `run()` binds the rollout once after `exec`, with an app-server spawned in the launcher's removed worktree, so a finished executor turns into `WRAPPER-EXIT=1` (OP-02: Litoralul #5, spacz_web #4); and the launcher stage is a model asked to keep waiting, which ends its turn early and can take the wrapper down with it (OP-03: Litoralul #5 and #17, spacz_web #4).

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-01` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.WorkflowCodexTests.test_an_npm_codex_js_launcher_is_admitted_by_prepare','tests.test_workflow_codex.WorkflowCodexTests.test_a_changed_codex_js_after_prepare_refuses_its_launcher_identity']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-02` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.WorkflowCodexTests.test_the_rollout_binding_survives_the_removal_of_the_launchers_directory','tests.test_workflow_codex.WorkflowCodexTests.test_a_transient_rollout_disconnect_is_retried_before_the_receipt','tests.test_workflow_codex.WorkflowCodexTests.test_rebind_republishes_only_a_binding_failure_and_keeps_the_first_receipt']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-03` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.WorkflowCodexTests.test_an_early_launcher_return_reattaches_the_waiter_instead_of_ending_the_pipeline','tests.test_workflow_codex.WorkflowCodexTests.test_the_wrapper_survives_a_kill_of_its_launchers_process_group']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. `prepare_executor`'s launcher records `installed_cli` with `installed_cli_observation`, as `codex_wave` and `launch_preconditions` do; the refusal names `PLUMBRULE_CODEX_BINARY`.
2. The wrapper (`tools/workflow_codex.sh`) and every child run in their own session (`setsid` or `start_new_session`) with the run directory as working directory, so nothing inherits the launcher's removed worktree or dies with its process group. Leave `tools/codex_runtime.py` unchanged: wave 3's `tests/test_terminal_owner.py` imports it.
3. On `CODEX_RUNTIME_DISCONNECTED` or a timeout, retry the rollout binding a bounded number of times with a fresh app-server. `workflow_codex.py rebind --spec <spec>` re-binds a published `CODEX-EXIT=0` receipt whose only failure is the binding, without re-running `exec`, and keeps the first `.out` and `.done` as attempt evidence.
4. The generated pipeline re-invokes the idempotent launcher on an early return, within a bound, until it reads `CODEX-EXIT` or a terminal `NOT-COMPLETED`; add a resume command that renders a launcher-only or later-stage script from the retained run with fresh model evidence. Update `test_workflow_refuses_early_return_and_keeps_all_stages_tracked`.
5. Add the seven tests OP-01, OP-02 and OP-03 name.

Follow `codex_wave`'s `installed_cli_observation` call and the existing `.started`/`.done` markers.

#### Scope
- Files: `tools/workflow_codex.py`, `tools/workflow_codex.sh`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-02's reading prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-03's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] `rebind` never starts `codex exec`.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `rebind` refuses a receipt whose `CODEX-EXIT` is non-zero.
- A `codex.js` changed after `prepare` refuses its launcher identity.

#### Test scenarios
- **Integration:** a fake executor that exits 0 while its first app-server read disconnects yields `WRAPPER-EXIT=0` after one retry, and an early launcher return re-attaches without a second `exec`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-17

---

### IMPL-14: Make stage briefs state delivery, workspace, attribution and setup

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-04`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-05`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-06`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-08`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-09`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-10`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-22`
**Severity/Priority:** high
**Workstream:** F — Claude Workflow to Codex pipeline
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_workflow_codex` 117.3 s.

#### Context

Later pipeline stages run when the executor delivered nothing, and a fix stage may then implement undelivered cards on Claude (OP-04, Litoralul #13); fix-stage commits must carry the executor's `Executed-by` trailer to pass `close_receipts` (OP-05, Litoralul #14); the integration table's Commit column has no defined meaning (OP-06, spacz_web #7); stages launch with a harness worktree they cannot commit from (OP-08: spacz_web #6, Litoralul #17); delegated briefs carry no install command (OP-09) and no memory fence (OP-10); and the integrator brief does not say that a record-only card takes no commit (OP-22).

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-04` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.WorkflowCodexTests.test_an_executor_that_changed_nothing_starts_no_later_stage','tests.test_workflow_codex.WorkflowCodexTests.test_the_wrapper_receipt_counts_the_executors_changed_paths','tests.test_workflow_codex.WorkflowCodexTests.test_close_refuses_a_card_with_no_executor_attributed_commit']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-05` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.WorkflowCodexTests.test_a_fix_stage_commit_is_attributed_to_its_claude_stage_not_the_executor']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 1, 'failures': 0, 'errors': 1, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-06` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.WorkflowCodexTests.test_close_separates_a_shared_measured_at_head_from_each_cards_own_commit','tests.test_workflow_codex.WorkflowCodexTests.test_the_card_commit_refusal_names_the_cards_sharing_a_commit']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-08` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.WorkflowCodexTests.test_delegated_stages_launch_without_harness_worktree_isolation','tests.test_workflow_codex.WorkflowCodexTests.test_every_stage_brief_states_its_real_workspace_mode']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-09` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.PrepareRendersOneBriefPerAgentTests.test_a_declared_install_command_reaches_every_writer_brief','tests.test_workflow_codex.WorkflowCodexTests.test_a_delegated_brief_carries_the_install_command_and_its_blocker_rule']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-10` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_brain_memory_setup_contract.SelectiveSessionNoteContractTests.test_a_delegated_writer_or_stage_session_writes_no_session_note','tests.test_wave_driver.PrepareRendersOneBriefPerAgentTests.test_every_writer_brief_fences_off_operator_session_memory','tests.test_workflow_codex.WorkflowCodexTests.test_every_stage_brief_fences_off_operator_session_memory']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-22` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.RoundCloseIntegrateTests.test_an_empty_record_only_writer_commit_is_reported_without_a_pick','tests.test_round_close.RoundCloseIntegrateTests.test_a_writer_descending_from_an_unpicked_empty_commit_counts_as_applied']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. The wrapper measures the executor's delivery (changed and untracked paths against the base) and publishes it through `.out` and `completed()`. With nothing changed the pipeline ends after the launcher with a named no-delivery result, the fix brief covers only defects in delivered changes, and `close_receipts` refuses a card with no executor-attributed commit unless it is declared measure-only.
2. Stage-authored commits carry their own attribution line naming the stage's Claude model and effort (for example `Fixed-by: claude-opus-5-5 xhigh (delegated fix stage)`); `close_receipts` admits the executor line or that run's generated stage pair, refuses any other, and records each commit's attribution in `close.json`.
3. The integrator and fix briefs define Commit as the card's own commit and add a `Measured at` column, inside `base..HEAD` and possibly shared, that `close_receipts` reads separately; `DELEGATED_CARD_COMMIT` names both cards and the shared commit; a record-only card's Commit cell is `none — record-only`.
4. Stage `agent()` calls render without harness isolation, and each stage brief states its real workspace: the executor worktree path, no other checkout, never the primary checkout.
5. Delegated briefs carry the launch input's install command (IMPL-11) in a `## Workspace setup` section with its blocker rule, plus the memory fence; the wrapper exports `PLUMBRULE_DELEGATED_SESSION=1` (IMPL-4).
6. Add the tests OP-04, OP-05, OP-06 and OP-08 name, the `tests.test_workflow_codex` tests OP-09 and OP-10 name, and `tests.test_workflow_codex.WorkflowCodexTests.test_the_integrator_brief_states_that_a_record_only_card_takes_no_commit`.

Follow `render_workflow`'s stage table and the integrator brief template in `tools/workflow_codex.py`.

#### Scope
- Files: `tools/workflow_codex.py`, `tools/workflow_codex.sh`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-04's reading prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-05's reading prints `{'run': 1, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-06's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-08's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-09's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; this card owns its `tests.test_workflow_codex` test; IMPL-11 owns the other.
- [ ] OP-10's reading prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; this card owns its `tests.test_workflow_codex` test; IMPL-4 and IMPL-11 own the other two.
- [ ] OP-22's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; IMPL-5 owns its tests; this card states the record-only Commit cell in the integrator brief.
- [ ] `tests.test_workflow_codex.WorkflowCodexTests.test_the_integrator_brief_states_that_a_record_only_card_takes_no_commit` passes at the round's result commit.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A commit carrying both an executor and a stage attribution line is refused.
- A no-delivery run starts no integrator, reviewer or fix stage.

#### Test scenarios
- **Integration:** a run whose executor changes nothing ends after the launcher with the named no-delivery result, and a run with a fix-stage commit closes with that commit's stage attribution in `close.json`.

#### Dependencies
- Blocked by: IMPL-4, IMPL-11
- Blocks: IMPL-17

---

### IMPL-15: Close each delegated workstream on its own and match padded card ids

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-07`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-11`
**Severity/Priority:** high
**Workstream:** F — Claude Workflow to Codex pipeline
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_workflow_codex` 117.3 s.

#### Context

`close_receipts` reads every workstream of a run and aborts on the first bad one, so one failed worker forces a whole-wave re-dispatch (OP-07, spacz_web #8), and it treats `IMPL-01` in an integration row and `IMPL-1` in the plan as different cards (OP-11, Litoralul #7).

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-07` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.WorkflowCodexTests.test_close_receipts_name_the_refused_workstream','tests.test_workflow_codex.WorkflowCodexTests.test_one_refused_workstream_keeps_its_siblings_receipts']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-11` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.WorkflowCodexTests.test_close_reads_a_zero_padded_integration_row_as_its_plan_card','tests.test_workflow_codex.WorkflowCodexTests.test_close_ignores_a_card_range_row_when_matching_padded_ids']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. `close_receipts` evaluates each workstream on its own and returns the admitted receipts plus named refusals (workstream, cards, reason), persisted in `close.json`; a partial close is reported instead of aborting, and a successor run prepared with `--cards` for the refused workstreams closes only those. Leave `tools/wave_driver.py` unchanged (wave 3 owns it): keep the existing return contract for its callers and add the partial result beside it.
2. Card ids compare by a whole-cell normalisation (`IMPL-0*N`); a range or list cell is never read as a card, and the integrator brief names the spec's exact ids.
3. Add the four tests OP-07 and OP-11 name.

Follow the existing per-agent loop of `close_receipts`.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-07's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-11's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A run whose every workstream is admitted closes exactly as before.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `IMPL-01..07` in a Card cell matches no card.
- A refused workstream's cards are listed by id in its refusal.

#### Test scenarios
- **Integration:** a two-workstream run with one refused workstream closes the other with its receipts and names the refused workstream, its cards and the reason in `close.json`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-17

---

### IMPL-16: Relaunch an unlaunched reservation without spending a repair cycle

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-25`
**Severity/Priority:** medium
**Workstream:** G — Redispatch budget
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_inner_redispatch` 64.5 s.

#### Context

`declare` charges the dispatch budget at `prepare`, and the only recovery path reads Codex records only, so an infrastructure failure before launch spends the single internal redispatch, and an unlaunched planned reservation forces a repair cycle (OP-25: Litoralul #16; this repository's routing round 1 used its repair cycle that way).

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-25` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_inner_redispatch.InnerRedispatchTests.test_an_unlaunched_planned_reservation_relaunches_without_spending_a_repair_cycle','tests.test_inner_redispatch.InnerRedispatchTests.test_operator_amendment_accepts_a_claude_code_native_user_message']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. In `tools/inner_redispatch.py`, a planned reservation whose run has no native record is relaunched under its own dispatch id at no cost, recording why it was abandoned; an aborted launch stays spent as documented. Leave `tools/round_evidence.py` unchanged (wave 1 owns it) and keep `suspend_pending_records` and every other function other modules call unchanged in behaviour.
2. `amend` accepts a Claude Code native user message as the operator's authority, as it accepts a Codex one.
3. Update `tests/test_inner_redispatch.py:582` and add the two tests OP-25 names.

Follow the Codex branch of `amend`.

#### Scope
- Files: `tools/inner_redispatch.py`, `tests/test_inner_redispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-25's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A reservation whose run holds a native record still counts as spent.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A relaunch of an unlaunched reservation records its abandonment reason verbatim.
- A Claude Code user message from another session is refused as authority.

#### Test scenarios
- **Integration:** an unlaunched planned reservation is relaunched with the remaining budget unchanged, and a launched one is refused a free relaunch.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-17

---

### IMPL-17: Document the repaired delegation, wave and report mechanics

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-03`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-05`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-09`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-12`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-13`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-14`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-15`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-16`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-17`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-21`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-23`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-24`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-25`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-26`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-34`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-38`
**Severity/Priority:** high
**Workstream:** H — Delivery documentation
**Wave:** 5
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_runtime_execution_contract` 206.8 s.

#### Context

The code cards change commands and records that the references describe: the delegated pipeline's waits, `rebind` and resume (OP-03), stage attribution (OP-05), the install command (OP-09), native writer provisioning and `retain` (OP-12, OP-13), `reclaim` (OP-16), the single-pass close and its honouring inputs (OP-14, OP-15, OP-17), the wave-qualified integration owner (OP-21, `references/runtime-execution.md:249-251`), skipped cards and draft-time readings (OP-23, OP-26), the declared-loss capture (OP-24), the unlaunched reservation (OP-25), the model-catalogue refresh (OP-34) and the signing contract identity (OP-38).

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-03` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.WorkflowCodexTests.test_an_early_launcher_return_reattaches_the_waiter_instead_of_ending_the_pipeline','tests.test_workflow_codex.WorkflowCodexTests.test_the_wrapper_survives_a_kill_of_its_launchers_process_group']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-05` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.WorkflowCodexTests.test_a_fix_stage_commit_is_attributed_to_its_claude_stage_not_the_executor']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 1, 'failures': 0, 'errors': 1, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-09` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.PrepareRendersOneBriefPerAgentTests.test_a_declared_install_command_reaches_every_writer_brief','tests.test_workflow_codex.WorkflowCodexTests.test_a_delegated_brief_carries_the_install_command_and_its_blocker_rule']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-12` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.NativeWriterWorktreeProvisioningTests.test_prepare_provisions_each_native_writer_worktree_at_the_exact_base','tests.test_wave_driver.NativeWriterWorktreeProvisioningTests.test_the_native_launch_hands_each_writer_its_provisioned_worktree_without_harness_isolation']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-13` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.NativeRecordRetentionTests.test_retain_copies_each_workflow_transcript_to_its_declared_record_by_brief_digest','tests.test_wave_driver.NativeRecordRetentionTests.test_retain_refuses_an_absent_or_ambiguous_transcript_and_writes_nothing']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-14` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseRetestSubjectTests.test_re_test_measures_the_integrated_head_not_the_wave_base','tests.test_wave_driver.CloseRetestSubjectTests.test_re_test_refuses_a_checkout_still_at_the_wave_base']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-15` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseSinglePassTests.test_one_close_takes_the_integration_capture_and_collects_at_the_integrated_head','tests.test_wave_driver.CloseSinglePassTests.test_the_gate_reads_the_manifest_and_terminal_records_close_collected']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-16` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.ReclaimWorktreesTests.test_close_reclaims_the_delegated_worktrees_under_its_run_directory','tests.test_wave_driver.ReclaimWorktreesTests.test_a_wave_worktree_outside_the_declared_root_is_named_with_its_reason']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-17` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseHonouringTests.test_close_honouring_reads_the_resolution_prepare_wrote','tests.test_wave_driver.CloseHonouringTests.test_close_honouring_defaults_to_the_run_records_directory']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-21` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.RoundCloseIntegrateTests.test_each_waves_integration_capture_defaults_to_a_wave_qualified_owner','tests.test_round_close.RoundCloseIntegrateTests.test_default_integration_captures_of_two_waves_merge_into_one_admission']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-23` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_report_preflight.VerifierReadinessTests.test_a_skipped_card_with_no_writer_does_not_block_readiness']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 1, 'failures': 0, 'errors': 1, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-24` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_evidence.RoundEvidenceTests.test_a_killed_codex_writer_is_captured_as_a_declared_loss','tests.test_round_evidence.RoundEvidenceTests.test_a_declared_loss_capture_covers_its_cards_with_a_bounded_shutdown_receipt']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-25` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_inner_redispatch.InnerRedispatchTests.test_an_unlaunched_planned_reservation_relaunches_without_spending_a_repair_cycle','tests.test_inner_redispatch.InnerRedispatchTests.test_operator_amendment_accepts_a_claude_code_native_user_message']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-26` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_report_preflight.DraftRequiredReadingsTests.test_an_editable_draft_missing_a_required_reading_is_refused_before_commit','tests.test_runtime_execution_contract.ReportReadingsInstructionTests.test_the_report_template_and_authorship_route_require_per_card_readings']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-34` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_claude_models.ClaudeModelEvidenceRefreshTests.test_refresh_starts_one_headless_claude_and_captures_the_fresh_cache','tests.test_claude_models.ClaudeModelEvidenceRefreshTests.test_recorded_probe_lines_are_derived_from_native_transcripts','tests.test_claude_models.ClaudeModelEvidenceRefreshTests.test_stale_cache_refusal_names_the_refresh_command']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-38` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_implementation_authorship.ImplementationAuthorshipTests.test_preflight_admits_a_head_correction_successor_of_a_signed_report','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_preflight_keeps_a_committed_signed_report_after_a_contract_edit','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_a_consumer_signed_report_is_judged_by_its_recorded_contract_identity']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

#### What to do

1. Update `references/runtime-execution.md`, `references/implementation-report-authorship.md`, `references/report-draft-preflight.md`, `references/execution-cost-controls.md` and `docs/pipeline-notes.md` to state each delivered behaviour once, naming its command or field.
2. In `start-impl/SKILL.md` (135 B under the 48,000 B target at emission) and `impl-guide/SKILL.md` (256 B under it), change only pointers or wording, so neither file passes its target; the Card results template states that each attempted card's `Read how` command and its literal result at the result commit go in its Evidence cell.
3. Add the `tests.test_runtime_execution_contract` test OP-26 names, declared a prose subject, and keep every existing reader in `tests/test_runtime_execution_contract.py` passing.

Follow the existing `### Claude Workflow delegated pipeline` and `## Isolated workspace` sections.

#### Scope
- Files: `references/runtime-execution.md`, `references/implementation-report-authorship.md`, `references/report-draft-preflight.md`, `references/execution-cost-controls.md`, `start-impl/SKILL.md`, `impl-guide/SKILL.md`, `docs/pipeline-notes.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-26's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; this card owns its `tests.test_runtime_execution_contract` test; IMPL-7 owns the other.
- [ ] Each behaviour named in the Context is stated in the listed references by its command or field name.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and no `SKILL.md` exceeds 48,000 B.
- [ ] The final close's `context` step re-records the context-budget figures, and `tests.test_skill_behaviour` passes at the round's result commit.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- No `SKILL.md` grows past 48,000 B.
- `references/runtime-execution.md` stays inside its family's context ceiling (22,643 B of headroom at emission).

#### Test scenarios
- **Integration:** the new reader fails when the Card results template stops naming the per-card readings.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-5, IMPL-7, IMPL-8, IMPL-9, IMPL-10, IMPL-11, IMPL-13, IMPL-14, IMPL-15, IMPL-16
- Blocks: nothing

---

### IMPL-18: Document the repaired lifecycle records and terminal route

**Source:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-18`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-27`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-31`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-32`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-33`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-36`
**Severity/Priority:** high
**Workstream:** H — Delivery documentation
**Wave:** 5
**Reasoning tier:** standard
**Gate reader:** `tests/test_goal_loop_contract.py`
**Test baseline:** `Ran 4869 tests in 2559.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c5122cba66a0096108deefbe9e3df4ee1cbab76` (log SHA-256 `f4c44bf31e64c4d0909920c65d9b59cba619e6e37f52dd273568f95d7e27c389`). Modules: `tests.test_goal_loop_contract` 107.2 s.

#### Context

The lifecycle cards change what continuous mode, package intake, progress and the terminal owner do: `integrate` admits appended register rows (OP-18), a parked decision-needed card has a typed route (OP-27, R6), `ledger-init` states its target-findings rule (OP-31), `progress` reads the Goal's bound (OP-32), `stage-row` moves a stage forward (OP-33), and the terminal owner attests a committed transfer decision (OP-36).

#### Reading at guide time

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-18` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.RoundCloseIntegrateTests.test_an_appended_failure_register_row_survives_the_writer_picks','tests.test_round_close.RoundCloseIntegrateTests.test_an_appended_decision_register_row_is_restaged_after_the_picks']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-27` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_review_cycle_phase_contract.ParkedDecisionCardTests.test_a_repair_attempt_may_omit_a_dirty_card_parked_by_a_decision_entry','tests.test_review_cycle_phase_contract.ParkedDecisionCardTests.test_an_unparked_dirty_card_still_cannot_be_omitted']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-31` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.LedgerInitTests.test_an_uncarded_source_finding_in_target_findings_is_refused_by_name','tests.test_goal_loop_contract.PackageIntakeTargetFindingsTests.test_package_intake_states_the_target_findings_rule_for_uncarded_findings']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-32` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.RoundCloseProgressTests.test_a_goal_package_without_reports_counts_against_its_own_round_bound','tests.test_round_close.RoundCloseProgressTests.test_a_report_without_a_delivery_round_field_counts_against_the_goal_bound']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-33` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close.RoundCloseStageRowTests.test_a_later_status_moves_the_same_guides_row_from_owed_to_done','tests.test_round_close.RoundCloseStageRowTests.test_a_done_stage_never_moves_back_to_owed']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-36` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_terminal_owner.TerminalOwnerOperatorDecisionTests.test_a_committed_transfer_decision_attests_blocked_material_decision','tests.test_terminal_owner.TerminalOwnerOperatorDecisionTests.test_a_transfer_decision_must_name_exactly_the_replayed_dirty_cards','tests.test_terminal_owner.TerminalOwnerOperatorDecisionTests.test_an_uncommitted_transfer_decision_is_refused_by_name']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `9e6ee88c`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such test exists yet)

#### What to do

1. Update `references/continuous-mode.md` (OP-18; OP-27 in R6; OP-33), `references/package-intake.md` (the `facts.json` keys: `target_findings` is the union of the final cards' Source refs, `target_open_refs` is a subset of it, and an uncarded finding stays only in `global_open_set` until its decision row — OP-31), `progress-status/SKILL.md` (OP-32, without passing its target) and `references/prototype-delivery-phase-machine.md` (`committed-operator-decision-v1`, OP-36).
2. Add the `tests.test_goal_loop_contract` test OP-31 names, declared a prose subject.

Follow the existing `## Live ledger` section of `references/package-intake.md`.

#### Scope
- Files: `references/continuous-mode.md`, `references/package-intake.md`, `progress-status/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `tests/test_goal_loop_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-31's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit; this card owns its `tests.test_goal_loop_contract` test; IMPL-6 owns the other.
- [ ] Each behaviour named in the Context is stated in the listed references by its command or field name.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and no `SKILL.md` exceeds 48,000 B.
- [ ] The final close's `context` step re-records the context-budget figures, and `tests.test_skill_behaviour` passes at the round's result commit.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `references/package-intake.md` names `global_open_set` as the only home of an uncarded finding.
- `references/continuous-mode.md` keeps every register append-only.

#### Test scenarios
- **Integration:** the new reader fails when `references/package-intake.md` stops stating the target-findings rule.

#### Dependencies
- Blocked by: IMPL-1, IMPL-5, IMPL-6, IMPL-12
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1
Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`; that attempt's fresh verify completes round 1. Each agent owns its listed files, and no agent line carries a tier range. Under the cycle's execution-runtime act (`docs/impl-guides/review-cycle-direct-change-20261009-1137.md#X-01`) standard agents are delegated to Codex through the Claude Workflow pipeline; the integrator re-measures every returned claim outside the delegated sandbox and the orchestrator runs the whole-tree gate. The two `high` agents run natively on Claude.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Evidence capture and routing records** — IMPL-1, IMPL-2 — files: `tools/round_evidence.py`, `references/review-cycle-phase-contract.py`, `tests/test_round_evidence.py`, `tests/test_review_cycle_phase_contract.py`, `tools/delegated_routing.py`, `tools/tier_honouring.py`, `tests/test_delegated_routing.py`, `tests/test_tier_honouring.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream B: Target readers and session memory** — IMPL-3, IMPL-4 — files: `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tools/review_evidence.py`, `tests/test_review_evidence.py`, `brain-memory/setup/setup.sh`, `brain-memory/setup/templates/claude-session-start.sh`, `brain-memory/setup/templates/codex-session-start.sh`, `tests/test_brain_memory_setup_contract.py` — complexity: M — reasoning: standard
- Mixed bundle: Agent 1 resolves to `high`; IMPL-1 pays the uplift. Splitting it into a later standard agent would cost one more guide-execution-wave boundary and still fail relation 1 in both directions: `tests/test_round_evidence.py` imports `tools/tier_honouring.py` (IMPL-2), while `tests/test_delegated_routing.py` imports `tools/round_evidence.py` (IMPL-1).

### Guide execution wave 2 (after wave 1)
- Relation forced by: a card's test reads a file it does not own — `tests/test_report_preflight.py` imports `tools/round_evidence.py`, which wave 1 rewrites
- **Agent 3 — Workstream C: Round close, preflight and report authorship** — IMPL-5, IMPL-6, IMPL-7, IMPL-8 — files: `tools/round_close.py`, `tests/test_round_close.py`, `tools/report_preflight.py`, `tests/test_report_preflight.py`, `tools/implementation_authorship.py`, `tests/test_implementation_authorship.py` — complexity: XL — reasoning: high
- Mixed bundle: Agent 3 resolves to `high`; IMPL-5, IMPL-6 and IMPL-7 pay the uplift. Splitting them would cost one more guide-execution-wave boundary and still fail relation 1 in both directions: `tests/test_round_close.py` imports `tools/report_preflight.py` (IMPL-7, IMPL-8), while `tests/test_implementation_authorship.py` (IMPL-8) imports `tools/round_close.py` (IMPL-5 to IMPL-7).

### Guide execution wave 3 (parallel; after wave 2)
- Relation forced by: a card's test reads a file it does not own — `tests/test_wave_driver.py` imports `tools/round_close.py` (wave 2) and `tools/tier_honouring.py` (wave 1), and `tests/test_terminal_owner.py` imports `tools/report_preflight.py` and `tools/round_close.py` (wave 2)
- Relation forced by: dependency — IMPL-9 passes the `integrate --wave` IMPL-5 adds, and IMPL-10 and IMPL-11 produce the launcher record and the effort override IMPL-2 reads
- **Agent 4 — Workstream D: Wave driver close, prepare and model evidence** — IMPL-9, IMPL-10, IMPL-11 — files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_wave_driver.py`, `tests/test_codex_wave.py`, `tools/claude_models.py`, `tests/test_claude_models.py` — complexity: XL — reasoning: standard
- **Agent 5 — Workstream E: Terminal owner** — IMPL-12 — files: `tools/terminal_owner.py`, `tests/test_terminal_owner.py` — complexity: M — reasoning: standard

### Guide execution wave 4 (parallel; after wave 3)
- Relation forced by: a card's test reads a file it does not own — `tests/test_workflow_codex.py` imports `tools/wave_driver.py`, `tools/claude_models.py` and `tools/codex_wave.py`, and `tests/test_inner_redispatch.py` imports `tools/wave_driver.py` and `tools/codex_wave.py`, which wave 3 rewrites
- Relation forced by: dependency — IMPL-14 renders the install command IMPL-11 records and exports the variable IMPL-4's hooks read
- **Agent 6 — Workstream F: Claude Workflow to Codex pipeline** — IMPL-13, IMPL-14, IMPL-15 — files: `tools/workflow_codex.py`, `tools/workflow_codex.sh`, `tests/test_workflow_codex.py` — complexity: XL — reasoning: standard
- **Agent 7 — Workstream G: Redispatch budget** — IMPL-16 — files: `tools/inner_redispatch.py`, `tests/test_inner_redispatch.py` — complexity: S — reasoning: standard

### Guide execution wave 5 (after wave 4)
- Relation forced by: dependency — IMPL-17 and IMPL-18 document the behaviour IMPL-1 to IMPL-16 deliver
- **Agent 8 — Workstream H: Delivery documentation** — IMPL-17, IMPL-18 — files: `references/runtime-execution.md`, `references/implementation-report-authorship.md`, `references/report-draft-preflight.md`, `references/execution-cost-controls.md`, `start-impl/SKILL.md`, `impl-guide/SKILL.md`, `docs/pipeline-notes.md`, `tests/test_runtime_execution_contract.py`, `references/continuous-mode.md`, `references/package-intake.md`, `progress-status/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `tests/test_goal_loop_contract.py` — complexity: L — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 4 | L | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 4 | XL | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 2 | 4 | XL | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 4 | 2 | 4 | XL | standard | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 5 | 1 | 2 | L | standard | default | wave 4 | `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus `python3 -m unittest` of its `#### Scope` test modules; a sandbox refusal (for example `ps` under `workspace-write`) is retained verbatim, never converted to a pass. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit, outside the delegated sandbox, through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`; fresh verification owns its own full gate, because this toolkit commits no full-gate reuse boundary.

## Handoff
- Source: `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md`
- Scope: `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-24`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-27`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-37`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-35`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-04`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-28`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-29`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-30`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-10`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-18`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-21`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-22`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-31`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-32`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-33`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-23`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-26`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-38`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-09`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-10`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-14`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-15`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-17`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-19`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-20`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-12`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-13`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-16`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-09`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-34`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-36`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-01`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-02`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-03`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-04`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-05`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-06`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-08`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-07`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-11`, `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-25`
- State: `planned`
- Evidence: `ecbd11401dd0550cc72a91db1a3a9b5eba65fb74`; source E-06/E-07 readings
- Next: `/start-impl docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md`
