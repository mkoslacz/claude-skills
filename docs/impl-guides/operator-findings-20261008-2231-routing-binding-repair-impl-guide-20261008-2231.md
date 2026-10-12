# Implementation guide — binding delegated routing, its addenda and split report authorship

**Toolkit version:** 15.5.0
**Source:** `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md`
**Generated:** 2026-10-08T22:31:35
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261008-2231.md`
**Acceptance sweep:** none

## Subject history and triage

Every target finding becomes a card; none is proposed as `rejected`, `discharged` or `landed`, because the operator chose fresh independent verification and outcome measurement of the committed work over decision rows (source E-07, G-DECISION). The ten subjects were implemented by direct commits on this branch (`fb280a3f`..`c5707eb8`, source E-09) without any guide, card or recorded outcome, so each subject's attempted-cycle count is 0 and its paperwork-path count is 0: no recurrence or paperwork gate fires. No scope addition, version bump or operator decision is proposed.

Remaining gaps: six independent read-only semantic reviews of `c5707eb8` (source E-13) and the orchestrator's re-run of their probes (source E-14) found the gaps each card's `#### Context` names; each card's reading carries one named test per gap, and those tests fail to load at the emission head. Follow-up 3's `C-G2` (canonical identifiers for the Fable 5.1 and promoted Opus 5.5 arms) is adjudicated outside the request's own two-arm list (source A-02) and is not carded.

Tiers: IMPL-1 is `high` for a named architectural reason — it repairs the shared Claude → Codex delegation pipeline every later delegated card of this guide launches through, and that pipeline's measured defects (stage-expiry abort, wrapper hang, byte-exact relay) would otherwise strike the very wave that repairs them. IMPL-2, IMPL-3 and IMPL-4 are `standard` work that must share IMPL-1's agent because their test modules and IMPL-1's import each other's modules (relation 1 in both directions); each records that agent's resolved `high` and pays the uplift, and the agent runs natively on Claude, outside the parent plan's `economy+standard` executor act `X-01`. Every other card is `standard`. Agents 2 and 3 are `standard` and run on Codex `gpt-6-luna` at `max` through the repaired Claude Workflow pipeline with an Opus 5.5 integrator.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| OP-01 | `references/runtime-execution.md` `## Delegated routing authority` and Step 2, cited by `review-cycle/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md` and `tools/wave_driver.py prepare`; IMPL-8, Agent 3 | OP-01 reading | Orchestrator integrator |
| OP-02 | `tools/round_evidence.py declare` → `tier-resolution-v1` → `tools/tier_honouring.py`, with `tools/delegated_routing.py` decision rows and the cardless `tools/launch_preconditions.py rung`; IMPL-2, Agent 1 | OP-02 reading | Orchestrator integrator |
| OP-03 | Dispatch `cycle_invocation` + `executor_choice` → `tools/delegated_routing.py` `executor_choice_proof` in `tools/codex_wave.py`, `tools/workflow_codex.py` and `tools/wave_driver.py`, rechecked by `tools/tier_honouring.py`; IMPL-3, Agent 1; prose IMPL-8, Agent 3 | OP-03 reading | Orchestrator integrator |
| OP-04 | Advisory GPT-6 column → `tools/launch_preconditions.py` `resolve_codex_pair` → Codex `routing_retry` in `tools/round_evidence.py declare`; IMPL-3, Agent 1; calibration prose IMPL-8, Agent 3 | OP-04 reading | Orchestrator integrator |
| OP-05 | `review-cycle/SKILL.md` and `start-impl/SKILL.md` citations of `references/runtime-execution.md` owner sections; IMPL-8, Agent 3 | OP-05 reading | Orchestrator integrator |
| OP-06 | `tools/claude_models.py` capture/resolve/require_pair → `tools/terminal_owner.py` Claude launch and every Workflow launch; IMPL-4, Agent 1; terminal owner IMPL-5, Agent 2; terminal prose IMPL-8, Agent 3 | OP-06 reading | Orchestrator integrator |
| OP-07 | `tools/wave_driver.py prepare` → `tools/workflow_codex.py` launcher/wrapper/integrator stages → `tools/workflow_codex.sh` → `codex exec`; IMPL-1, Agent 1; report fields IMPL-8, Agent 3 | OP-07 reading | Orchestrator integrator |
| OP-08 | Merge commit `11efc1b3` on this branch; IMPL-6, Agent 2 | OP-08 reading | Orchestrator integrator |
| OP-09 | `round_close.py report-route` → `tools/implementation_authorship.py` `resolve_route` → `tools/claude_models.py`; committed reports judged by their adding commit's contract; IMPL-7, Agent 2; restored prose IMPL-8, Agent 3 | OP-09 reading | Orchestrator integrator |
| OP-10 | `round_close.py report-author`/`report` and `tools/report_preflight.py` → `tools/implementation_authorship.py` `errors`/`sign`; staged-role gate `ImplementationAuthorshipBindingTests`; IMPL-7, Agent 2; flow documentation IMPL-8, Agent 3 | OP-10 reading | Orchestrator integrator, then this cycle's own drafter and signer |

## Cards

### IMPL-1: Repair the Workflow-tracked Codex delegation pipeline

**Source:** `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-07`
**Severity/Priority:** medium
**Workstream:** A — Routing code and delegation pipeline
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 4835 tests in 2265.1s across 103 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `336c957b8f717f8d954b6089c52889c703ee7711` (log SHA-256 `c6394f0e0ffb96124617d2f19f2968093d2b0371d744887515bcb1cc4e6e4957`); failing records `tests.test_asystent_round16_flow` (live Asystent source changed mid-run) and `tests.test_lifecycle_gate_dispatch` (repaired by `c5707eb8`). Modules: `tests.test_workflow_codex` 61.6 s, `tests.test_wave_driver` 84.5 s, `tests.test_codex_wave` 141.4 s.

#### Context

`tools/workflow_codex.py` renders the canonical launcher → wrapper → integrator pipeline, but (source E-13, E-14): the generated Workflow re-checks model-evidence expiry before every stage, so an executor that outlives the remaining window loses its integrator, reviewer and fix stages; `tools/codex_wave.py` still opens writer waves from a Claude host that omits `--orchestrator-runtime`; `tools/workflow_codex.sh` execs bare `python3`, `run` catches only three exception types and writes `.done` non-atomically, so the launcher can wait forever; the Claude-only-parameter test takes its oracle from `CLAUDE_ONLY_PARAMETERS`; collection requires the relayed launcher return to equal `.out` byte for byte; and close's delegated-execution record reaches only stdout, with `wrapper_exit` holding `CODEX-EXIT`. Every later delegated card of this guide launches through this pipeline, which is the card's named architectural reason for `high`: a shared mechanism the other cards depend on, which cannot itself run through the defects it repairs.

#### Reading at guide time

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-07` — From the root of a checkout outside temporary storage (the tests keep their durable run directory under the checkout's `tests/`): `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.WorkflowCodexTests.test_prepared_delegated_workstream_renders_canonical_launcher_and_integrator','tests.test_workflow_codex.WorkflowCodexTests.test_launcher_brief_names_durable_artifacts_and_bounded_wait','tests.test_workflow_codex.WorkflowCodexTests.test_delegated_brief_has_no_claude_only_tool_parameters','tests.test_workflow_codex.WorkflowCodexTests.test_launcher_return_missing_exit_is_refused_before_empty_tree_close','tests.test_workflow_codex.WorkflowCodexTests.test_workflow_refuses_early_return_and_keeps_all_stages_tracked','tests.test_workflow_codex.WorkflowCodexTests.test_a_long_executor_run_keeps_its_later_stages','tests.test_workflow_codex.WorkflowCodexTests.test_codex_wave_refuses_an_undeclared_host_inside_claude_code','tests.test_workflow_codex.WorkflowCodexTests.test_the_wrapper_publishes_done_after_any_failure','tests.test_workflow_codex.WorkflowCodexTests.test_a_brief_carries_none_of_the_measured_claude_only_literals','tests.test_workflow_codex.WorkflowCodexTests.test_a_launcher_return_binds_by_output_digest','tests.test_workflow_codex.WorkflowCodexTests.test_close_persists_its_delegated_execution_record']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 11, 'failures': 0, 'errors': 11, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 11, 'failures': 0, 'errors': 6, 'skipped': 0}` (the six gap tests do not exist yet)

#### What to do

1. Check model-evidence expiry once per pipeline, before its first stage, as the native launch script does; add `test_a_long_executor_run_keeps_its_later_stages` (a Node run of the generated Workflow whose launcher stage advances the clock past `expires` still runs the integrator, reviewer and fix stages).
2. In `tools/codex_wave.py`, refuse a writer wave with `CLAUDE_WORKFLOW_REQUIRED` when no host is declared but the process runs under Claude Code (`CLAUDECODE` set); keep existing tests green under a Claude Code-launched gate; add `test_codex_wave_refuses_an_undeclared_host_inside_claude_code`.
3. Make the wrapper always publish `.out` then `.done`, both by atomic replace: start it with the recorded absolute interpreter, wrap spec reading, imports and the whole run in a catch-all, record the wrapper PID in `.started`, and have `wait` emit a terminal `CODEX-EXIT=NOT-COMPLETED` receipt when the process is gone without `.done`; add `test_the_wrapper_publishes_done_after_any_failure` (a minimal-`PATH` start and an unexpected exception type).
4. Assert the measured literals `dangerouslyDisableSandbox`, `run_in_background` and `bypassPermissions` independently of `CLAUDE_ONLY_PARAMETERS` in `test_a_brief_carries_none_of_the_measured_claude_only_literals`.
5. Bind the launcher return to `.out` by digest: `wait` prints a `CODEX-OUT-SHA256` line; the Workflow check and collection require it plus `CODEX-EXIT` and read the authoritative receipt from `.out`; add `test_a_launcher_return_binds_by_output_digest` (a return differing only in its final newline is admitted; a missing digest or exit line is refused).
6. Persist close's delegated-execution record in the run directory (`close.json`), record `WRAPPER-EXIT` separately from `CODEX-EXIT`, and point the integrator brief at that durable record; add `test_close_persists_its_delegated_execution_record`.
7. Rewrite the stale docstrings in `tools/wave_driver.py` that describe an alias handed to the launch tool or an effortless economy arm.

#### Scope
- Files: `tools/workflow_codex.py`, `tools/workflow_codex.sh`, `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_workflow_codex.py`, `tests/test_codex_wave.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-07's reading prints `{'run': 11, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit, from a checkout outside temporary storage.
- [ ] A generated Workflow whose executor outlives the evidence window still runs its later stages; evidence is checked once per pipeline at launch.
- [ ] A Claude Code process that omits `--orchestrator-runtime` cannot start a `codex_wave.py` writer wave.
- [ ] The wrapper publishes `.out` then `.done` after a minimal-`PATH` start, an unexpected exception and a refused spec, and `wait` ends with a terminal receipt when the wrapper died.
- [ ] A launcher return is bound to `.out` by its digest, not by re-transcribed bytes.
- [ ] Close persists its delegated-execution record in the run directory with `WRAPPER-EXIT` recorded separately.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A return carrying `CODEX-EXIT` but a digest that does not match `.out` is refused.
- A wrapper killed before `.started` leaves a receipt `wait` reports, never an endless wait.
- An executor that finishes inside the evidence window behaves exactly as today.

#### Test scenarios
- **Unit:** the generated script checks `expires` once per pipeline; `wait` emits `CODEX-EXIT=NOT-COMPLETED` for a dead PID.
- **Integration:** the Node run of the generated Workflow with a 45-minute executor clock keeps every stage; the brief test fails when `dangerouslyDisableSandbox` is dropped from `CLAUDE_ONLY_PARAMETERS`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3, IMPL-5, IMPL-6, IMPL-7, IMPL-8

---

### IMPL-2: Refuse self-assigned writer roles and free-text cardless pairs

**Source:** `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — Routing code and delegation pipeline
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 4835 tests in 2265.1s across 103 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `336c957b8f717f8d954b6089c52889c703ee7711` (log SHA-256 `c6394f0e0ffb96124617d2f19f2968093d2b0371d744887515bcb1cc4e6e4957`); failing records `tests.test_asystent_round16_flow` (live Asystent source changed mid-run) and `tests.test_lifecycle_gate_dispatch` (repaired by `c5707eb8`). Modules: `tests.test_delegated_routing` 2.1 s, `tests.test_launch_preconditions` 59.5 s, `tests.test_codex_wave` 141.4 s, `tests.test_tier_honouring` 4.1 s.

#### Context

The incident refusals already hold for card launches (`tools/delegated_routing.py` `validate_request`, `tools/round_evidence.py` `declare`, `tools/tier_honouring.py`). Two routes still let a launch leave its route without a structured act (source E-13, E-14): `declare` forwards a writer call's own `task_class` to `validate_request`, which then routes a card at a protected task class's rung; and `tools/launch_preconditions.py rung --operator-pair` accepts any non-empty `--reason` as authority for a cardless delegate. A `tests/test_codex_wave.py` subtest also lost the only assertion of the calibration refusal ("the contract resolves … not the declared and launched …") that keeps the live-calibration exemption from the collapse refusal sound.

#### Reading at guide time

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-02` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_delegated_routing.DelegatedRoutingTests.test_session_pin_all_opus_inherited_effort_is_refused','tests.test_delegated_routing.DelegatedRoutingTests.test_recorded_override_admits_all_opus_but_never_verification_below_floor','tests.test_delegated_routing.DelegatedRoutingTests.test_missing_either_selector_is_refused_even_with_override','tests.test_tier_honouring.OperatorDirectiveTests.test_a_plain_directive_in_the_launch_call_still_requires_a_decision','tests.test_delegated_routing.DelegatedRoutingTests.test_a_writer_role_label_cannot_reroute_its_card','tests.test_launch_preconditions.CardlessRungTests.test_a_free_text_operator_pair_needs_a_decision_row','tests.test_codex_wave.CodexWaveTierCalibrationTests.test_a_contract_resolving_another_pair_refuses_the_declared_launch']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 7, 'failures': 0, 'errors': 7, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 7, 'failures': 0, 'errors': 3, 'skipped': 0}` (the three gap tests do not exist yet)

#### What to do

1. In `tools/round_evidence.py` `declare`, a writer call is an implementation launch: refuse a call whose `task_class` is present and is not `implementation` with a named `ROUTING_ROLE_INVALID` refusal, before any rung is chosen. Add `test_a_writer_role_label_cannot_reroute_its_card` to `tests/test_delegated_routing.py` (`DelegatedRoutingTests`): an economy card launched at `claude-opus-5-5`/`xhigh` labelled `semantic review`, `independent verification` or `outcome measurement` is refused, and the unlabelled economy launch on the economy rung is still admitted.
2. In `tools/launch_preconditions.py`, the `rung` CLI's `--operator-pair` is admitted only with a structured decision row: add a `--routing-override path#decision-id` that `tools/delegated_routing.py` validates against an approved row whose `Roles` names the exact task class and whose `Cards` cell is `none` for a cardless act; a free-text `--reason` alone is refused with a named reason. Keep the Python `resolve_cardless_rung` table-backed path that `tools/implementation_authorship.py` uses for the calibrated report drafter working unchanged. Replace `CardlessRungTests.test_an_operator_pair_is_recorded_rather_than_refused`'s admission with `test_a_free_text_operator_pair_needs_a_decision_row` (refused without a row, admitted with an approved cardless row), keeping every other cardless test unchanged.
3. In `tests/test_codex_wave.py` (`CodexWaveTierCalibrationTests`) add `test_a_contract_resolving_another_pair_refuses_the_declared_launch`: rows that reach the calibration loop with no operator-pair reason, one candidate contract resolving `economy/default` to Sol while the declared and launched pair is `gpt-6-luna`/`max`, asserting the exact refusal note `the contract resolves economy/default to … not the declared and launched gpt-6-luna/max`.
4. Rewrite the stale docstrings and comments in `tools/launch_preconditions.py` that still describe an alias handed to the launch tool or an effortless economy arm: canonical identifiers are launched, and only enumeration evidence proves a model effortless.

Follow the pattern of `override_proof` and `_decision_row` in `tools/delegated_routing.py`.

#### Scope
- Files: `tools/round_evidence.py`, `tools/delegated_routing.py`, `tools/launch_preconditions.py`, `tests/test_delegated_routing.py`, `tests/test_launch_preconditions.py`, `tests/test_codex_wave.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-02's reading prints `{'run': 7, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A writer call labelled with any non-implementation task class is refused by `declare` before its rung is resolved; the unlabelled economy launch on its own rung is still admitted.
- [ ] `launch_preconditions.py rung --operator-pair` without an approved cardless decision row exits non-zero with a named refusal; with one it records the row's reference; the table-backed report-drafter resolution is unchanged.
- [ ] The restored calibration-refusal subtest fails when the `pair != declared` branch of the calibration loop is disabled.
- [ ] No docstring or comment in `tools/launch_preconditions.py` describes an alias launch or an effortless economy arm.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A writer call carrying `task_class: implementation` explicitly is admitted exactly as an unlabelled one.
- An approved cardless row naming another task class in `Roles` is refused for this task class.
- A row with `Status` other than `approved` admits nothing.

#### Test scenarios
- **Unit:** `declare` over a one-card economy guide returns `ROUTING_ROLE_INVALID` for each protected label and admits the unlabelled launch; `rung --operator-pair` returns a named refusal for free text and admits only with an approved cardless row.
- **Integration:** the calibration subtest reddens when the `pair != declared` branch is replaced by `if False:`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-7, IMPL-8

---

### IMPL-3: Bind the executor act to its activation and restore the Codex retry rung

**Source:** `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-04`
**Severity/Priority:** medium
**Workstream:** A — Routing code and delegation pipeline
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 4835 tests in 2265.1s across 103 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `336c957b8f717f8d954b6089c52889c703ee7711` (log SHA-256 `c6394f0e0ffb96124617d2f19f2968093d2b0371d744887515bcb1cc4e6e4957`); failing records `tests.test_asystent_round16_flow` (live Asystent source changed mid-run) and `tests.test_lifecycle_gate_dispatch` (repaired by `c5707eb8`). Modules: `tests.test_round_evidence` 180.8 s, `tests.test_codex_wave` 141.4 s, `tests.test_workflow_codex` 61.6 s.

#### Context

The executor act (source E-13, E-14) is matched only against the `cycle_invocation` string a dispatch supplies, so a later invocation that reuses an earlier ID is admitted without a new act, and `tools/delegated_routing.py` `_decision_row` reads an act row from any Markdown file under the repository root, `CLAUDE.md` and handovers included. The Codex failure ladder also narrowed: `declare` admits a Codex pair only when it equals the starting resolution or carries an operator row, so the documented one-rung retry (Luna `max` → Sol 6.1) of a failed delegated card is refused, while the base admitted it as a recorded degradation. `validate_request`'s `routing_retry` exists only for the Claude family.

#### Reading at guide time

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_codex_wave.CodexWaveTests.test_cycle_executor_act_admits_second_start_impl_in_same_invocation','tests.test_codex_wave.CodexWaveTests.test_cycle_executor_act_refuses_new_invocation_without_new_act','tests.test_delegated_routing.DelegatedRoutingTests.test_executor_act_cannot_export_judgment_or_expand_its_scope','tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_the_executor_choice_lasts_one_cycle_invocation_and_never_start_profile','tests.test_delegated_routing.DelegatedRoutingTests.test_a_reused_invocation_id_needs_a_new_act','tests.test_delegated_routing.DelegatedRoutingTests.test_an_executor_act_outside_a_decision_register_is_refused']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 6, 'failures': 0, 'errors': 6, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 6, 'failures': 0, 'errors': 2, 'skipped': 0}` (the two gap tests do not exist yet)

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-04` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_launch_preconditions.CodexPairResolverTests.test_sol_61_minimum_refuses_older_sol_on_both_transports','tests.test_round_evidence.RoundEvidenceTests.test_a_failed_luna_card_retries_once_on_sol_61','tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_the_codex_calibration_names_no_accepted_effort_list']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 3, 'failures': 0, 'errors': 3, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 3, 'failures': 0, 'errors': 2, 'skipped': 0}` (the two gap tests do not exist yet)

#### What to do

1. An act's `Cycle invocation` cell names the host runtime and its native session identity as `<runtime>:<session id>` (for this Claude Code session `claude-code:f56db553-cfbf-49d1-8417-0a91be8318a8`). In `executor_choice_proof`, and in the `tools/tier_honouring.py` recheck, derive the dispatching session from native evidence the dispatch cannot choose — the launch record's own session identity (a Claude Workflow record carries `sessionId`; a Codex launch names its parent thread) — and refuse an act whose invocation names another session. Add `test_a_reused_invocation_id_needs_a_new_act` to `DelegatedRoutingTests`: an act recorded for one session is refused for a dispatch whose launch record belongs to another session, even when the caller passes the old ID; the same session's second `/start-impl` stays admitted.
2. Restrict executor-act and routing-override references to lifecycle decision registers, guides and reports: paths under the resolved audit, implementation-guide or cycle-state directories. Refuse `CLAUDE.md`, `AGENTS.md`, `docs/handover/` and any other path by name. Add `test_an_executor_act_outside_a_decision_register_is_refused`.
3. Give the Codex branch of `declare`, `tools/codex_wave.py` and `tools/workflow_codex.py` `prepare_executor` the same `routing_retry` schema `validate_request` gives Claude: require the failed starting-rung record and a reason, then admit exactly the next calibrated GPT-6 rung through `resolve_codex_pair` against the live catalogue — economy and standard/default → standard/promoted Sol 6.1; standard/promoted → high/promoted Astra — and record `routing_retry` in `tier-resolution-v1` for `tier_honouring` to recheck; thread the retry input through `tools/wave_driver.py prepare`. Add `test_a_failed_luna_card_retries_once_on_sol_61` to `tests/test_round_evidence.py` (`RoundEvidenceTests`): the Sol 6.1 retry after a failed Luna record is admitted without an operator row, while a skipped rung or a second retry is refused.

Follow `validate_request`'s `routing_retry` branch and `executor_choice_proof` in `tools/delegated_routing.py`.

#### Scope
- Files: `tools/delegated_routing.py`, `tools/round_evidence.py`, `tools/tier_honouring.py`, `tools/codex_wave.py`, `tools/workflow_codex.py`, `tools/wave_driver.py`, `tests/test_delegated_routing.py`, `tests/test_round_evidence.py`, `tests/test_tier_honouring.py`, `tests/test_codex_wave.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-03's reading prints `{'run': 6, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] `tests.test_round_evidence.RoundEvidenceTests.test_a_failed_luna_card_retries_once_on_sol_61` and `tests.test_launch_preconditions.CodexPairResolverTests.test_sol_61_minimum_refuses_older_sol_on_both_transports` pass at the round's result commit.
- [ ] A dispatch whose launch record belongs to another session than the act's `Cycle invocation` is refused, whatever invocation string it passes; the same session's later dispatch is admitted.
- [ ] An act or override row read from `CLAUDE.md`, `AGENTS.md` or `docs/handover/` is refused by name.
- [ ] A failed Luna card's Sol 6.1 retry is admitted from its failed record without an operator row; a skipped rung, a second retry and a retry without a failed record are refused.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- The act's session identity is compared exactly; a prefix or a case variant of the session id is refused.
- A retry record whose pair is not the card's starting rung is refused, and a retry from the top Codex rung stays failed.

#### Test scenarios
- **Unit:** `executor_choice_proof` refuses a foreign-session record and admits the act's own session; `_decision_row` refuses each excluded location.
- **Integration:** `declare` admits the Luna → Sol 6.1 retry and refuses a Luna → Astra skip; `tier_honouring check` re-reads the recorded retry.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-8

---

### IMPL-4: Keep probe-only rejected candidates out of newest-in-family resolution

**Source:** `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-06`
**Severity/Priority:** medium
**Workstream:** A — Routing code and delegation pipeline
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 4835 tests in 2265.1s across 103 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `336c957b8f717f8d954b6089c52889c703ee7711` (log SHA-256 `c6394f0e0ffb96124617d2f19f2968093d2b0371d744887515bcb1cc4e6e4957`); failing records `tests.test_asystent_round16_flow` (live Asystent source changed mid-run) and `tests.test_lifecycle_gate_dispatch` (repaired by `c5707eb8`). Modules: `tests.test_claude_models` 2.0 s.

#### Context

In probe mode, `tools/claude_models.py` counts a candidate whose only probe was rejected as its family's newest release (source E-13, E-14): `newest()` considers every probed identifier, so an honest recorded rejection of a nonexistent newer identifier refuses the real newest release and blocks the family until that evidence line is deleted.

#### Reading at guide time

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-06` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_claude_models.ClaudeModelResolutionTests.test_alias_haiku_as_resolved_model_is_refused','tests.test_claude_models.ClaudeModelResolutionTests.test_old_haiku_is_refused_when_55_is_enumerated','tests.test_claude_models.ClaudeModelResolutionTests.test_haiku_55_with_explicit_measured_effort_is_admitted','tests.test_claude_models.ClaudeModelResolutionTests.test_sonnet_alias_resolving_to_5_is_refused_when_55_is_enumerated','tests.test_claude_models.ClaudeModelResolutionTests.test_alias_in_tier_resolution_is_refused','tests.test_claude_models.ClaudeModelResolutionTests.test_a_probe_only_rejected_candidate_never_blocks_its_family','tests.test_terminal_owner.TerminalOwnerTests.test_the_claude_terminal_owner_launches_the_newest_enumerated_release']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 7, 'failures': 0, 'errors': 7, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 7, 'failures': 0, 'errors': 2, 'skipped': 0}` (the two gap tests do not exist yet)

#### What to do

1. In `tools/claude_models.py`, keep probe-only rejected identifiers out of `newest()`; a catalogue-listed newer candidate that its probe rejected is named as such in the refusal rather than silently skipped.
2. Add `ClaudeModelResolutionTests.test_a_probe_only_rejected_candidate_never_blocks_its_family` to `tests/test_claude_models.py`: probe evidence with an accepted `claude-haiku-5-5`/`low` and a rejected `claude-haiku-6` resolves `claude-haiku-5-5`.

Follow `capture`/`resolve`/`require_pair` in `tools/claude_models.py`.

#### Scope
- Files: `tools/claude_models.py`, `tests/test_claude_models.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `tests.test_claude_models.ClaudeModelResolutionTests.test_a_probe_only_rejected_candidate_never_blocks_its_family` passes, and `require_pair('claude-haiku-5-5', 'low', …)` admits over that evidence.
- [ ] A catalogue-listed newer identifier rejected by its probe still refuses, naming that identifier.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A rejected probe of a catalogue-listed newer identifier refuses with that identifier named, never silently admitting the older one.

#### Test scenarios
- **Unit:** `newest()` over probe evidence with an accepted `claude-haiku-5-5` and a rejected `claude-haiku-6` returns `claude-haiku-5-5`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-8

---

### IMPL-5: Resolve the terminal owner's Claude launch through the newest-in-family owner

**Source:** `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-06`
**Severity/Priority:** medium
**Workstream:** B — Terminal owner and report authorship
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 4835 tests in 2265.1s across 103 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `336c957b8f717f8d954b6089c52889c703ee7711` (log SHA-256 `c6394f0e0ffb96124617d2f19f2968093d2b0371d744887515bcb1cc4e6e4957`); failing records `tests.test_asystent_round16_flow` (live Asystent source changed mid-run) and `tests.test_lifecycle_gate_dispatch` (repaired by `c5707eb8`). Modules: `tests.test_terminal_owner` 683.2 s.

#### Context

`tools/claude_models.py` resolves the newest canonical release for card launches, but the protected terminal owner (`tools/terminal_owner.py` `_resolved_pair`) still returns the advisory table's arm as-is, launches without `model_evidence` and admits through `produce_record` with only the family floor (source E-13, E-14).

#### Reading at guide time

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-06` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_claude_models.ClaudeModelResolutionTests.test_alias_haiku_as_resolved_model_is_refused','tests.test_claude_models.ClaudeModelResolutionTests.test_old_haiku_is_refused_when_55_is_enumerated','tests.test_claude_models.ClaudeModelResolutionTests.test_haiku_55_with_explicit_measured_effort_is_admitted','tests.test_claude_models.ClaudeModelResolutionTests.test_sonnet_alias_resolving_to_5_is_refused_when_55_is_enumerated','tests.test_claude_models.ClaudeModelResolutionTests.test_alias_in_tier_resolution_is_refused','tests.test_claude_models.ClaudeModelResolutionTests.test_a_probe_only_rejected_candidate_never_blocks_its_family','tests.test_terminal_owner.TerminalOwnerTests.test_the_claude_terminal_owner_launches_the_newest_enumerated_release']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 7, 'failures': 0, 'errors': 7, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 7, 'failures': 0, 'errors': 2, 'skipped': 0}` (the two gap tests do not exist yet)

#### What to do

1. On the Claude branch of `tools/terminal_owner.py` `_resolved_pair`, capture evidence with `claude_models.capture` (a fresh cache, else probes named in the launch context), resolve with `claude_models.resolve`, persist `model_evidence` in the context, envelope and native call, and call `claude_models.require_pair` before launch and at collection with the issue time. A retained owner stays readable at the floor it launched under.
2. Add `TerminalOwnerTests.test_the_claude_terminal_owner_launches_the_newest_enumerated_release` to `tests/test_terminal_owner.py`: with a fixture catalogue enumerating `claude-opus-5-6`, the terminal owner launches it, and missing evidence is a named refusal.

Follow `wave_driver.prepare`'s use of `claude_models.capture`/`resolve`/`require_pair`.

#### Scope
- Files: `tools/terminal_owner.py`, `tests/test_terminal_owner.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-06's reading prints `{'run': 7, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] The terminal owner launches the newest enumerated release of its Claude family with retained evidence, and refuses by name when evidence is missing or stale.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A catalogue enumerating no newer release keeps today's `claude-opus-5-5` terminal pair.
- A retained owner launched before this change is still read at its original floor.

#### Test scenarios
- **Integration:** the public Claude terminal launch over a `claude-opus-5-6` catalogue records that model and its evidence in the native call; without evidence it refuses by name.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-8

---

### IMPL-6: Re-read the live-branch integration of `78baac10`

**Source:** `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-08`
**Severity/Priority:** medium
**Workstream:** B — Terminal owner and report authorship
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 4835 tests in 2265.1s across 103 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `336c957b8f717f8d954b6089c52889c703ee7711` (log SHA-256 `c6394f0e0ffb96124617d2f19f2968093d2b0371d744887515bcb1cc4e6e4957`); failing records `tests.test_asystent_round16_flow` (live Asystent source changed mid-run) and `tests.test_lifecycle_gate_dispatch` (repaired by `c5707eb8`). Modules: `tests.test_skill_behaviour` 50.8 s, `tests.test_version_consistency` 1.4 s.

#### Context

**Record-only.** Merge `11efc1b3` (second parent `78baac10f24218fc9a2145119b074d2fac5704ec`) completed operator decision D4-A; the independent review found its context-budget fixture byte-identical to the re-record tool's own output and both sides' `impl-verify/SKILL.md` edits present (source E-13). Nothing here touches `/Users/botmateusz/workspaces/claude/claude-skills` or any branch other than this one.

#### Reading at guide time

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-08` — From the repository root: `python3 -c "import subprocess as s;print({'78baac10_merged':s.run(['git','merge-base','--is-ancestor','78baac10f24218fc9a2145119b074d2fac5704ec','HEAD']).returncode==0})"`

Value at emission: At `209cb161`: `{'78baac10_merged': False}`; at `c5707eb8`: `{'78baac10_merged': True}`

#### What to do

1. Run the reading above verbatim from the root of your own workspace at the expected base and paste the printed dict with its commit.
2. Record `git log -1 --format=%P 11efc1b3ab9b4d0dabb4b871f78393196a1d019b` as the second, independent observation of the same fact.
3. Change no tracked byte.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-08's reading prints `{'78baac10_merged': True}` at the round's result commit.
- [ ] `git log -1 --format=%P 11efc1b3ab9b4d0dabb4b871f78393196a1d019b` names `78baac10f24218fc9a2145119b074d2fac5704ec` as a parent.
- [ ] No tracked byte changes for this card.

#### Edge cases
- The reading reads the checked-out branch head only; it never fetches, merges, fast-forwards or pushes anything.

#### Test scenarios
- **Integration:** the reading prints `True` from the integrated tree; it printed `False` from the pre-repair base (source E-10).

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

---

### IMPL-7: Make report authorship completable, stable and honest about stronger signers

**Source:** `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-09`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-10`
**Severity/Priority:** medium
**Workstream:** B — Terminal owner and report authorship
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_report_content_contract_2.py`
**Test baseline:** `Ran 4835 tests in 2265.1s across 103 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `336c957b8f717f8d954b6089c52889c703ee7711` (log SHA-256 `c6394f0e0ffb96124617d2f19f2968093d2b0371d744887515bcb1cc4e6e4957`); failing records `tests.test_asystent_round16_flow` (live Asystent source changed mid-run) and `tests.test_lifecycle_gate_dispatch` (repaired by `c5707eb8`). Modules: `tests.test_implementation_authorship` 6.9 s, `tests.test_report_content_contract_2` 506.7 s.

#### Context

The drafter/signer split works for a fresh report (source E-13, E-14), but: the staged-gate reader refuses a `round_close.py correct-head` successor (a legacy predecessor's successor has no drafter; a signed one's signature goes stale); every committed signed report is re-judged against the live `references/runtime-execution.md`, so a later calibration, reason or floor edit turns it red; `--decisions` must carry a `report_sha256` equal to `content_digest(draft)`, which no command prints; a signer recorded at a rung the Claude column cannot index raises an uncaught `IndexError`; and a signer stronger than the floor is refused as below it, against "preserve stronger judged/input".

#### Reading at guide time

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-09` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_implementation_authorship.ImplementationAuthorshipTests.test_drafter_alias_is_refused','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_drafter_unrecorded_effort_is_refused','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_report_route_cli_records_canonical_pair_and_operator_reason','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_report_effort_is_calibrated_without_changing_the_card_alternative','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_a_committed_signed_report_survives_a_later_calibration_change']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 5, 'failures': 0, 'errors': 5, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 5, 'failures': 0, 'errors': 1, 'skipped': 0}` (the calibration-drift test does not exist yet)

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-10` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_implementation_authorship.ImplementationAuthorshipTests.test_draft_only_report_is_refused_for_publication','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_signer_below_standard_promoted_is_refused','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_sonnet_medium_draft_and_opus_xhigh_signer_are_admitted','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_drafter_cannot_set_an_outcome_the_signer_did_not_record','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_report_author_requires_both_mechanical_gates_before_signing','tests.test_round_close.RoundCloseReportCommandTests.test_unsigned_implementation_facts_cannot_bypass_authorship_with_a_role_label','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_a_head_correction_successor_keeps_its_predecessors_authorship','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_report_author_computes_the_signed_digest','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_an_unindexable_signer_rung_is_a_named_refusal','tests.test_implementation_authorship.ImplementationAuthorshipTests.test_a_signer_above_the_floor_is_admitted']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 10, 'failures': 0, 'errors': 10, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 10, 'failures': 0, 'errors': 4, 'skipped': 0}` (the four gap tests do not exist yet)

#### What to do

1. Admit a proven head-correction successor in `tools/implementation_authorship.py`'s check and the staged reader in `tests/test_report_content_contract_2.py`: where `round_close.head_correction(predecessor, successor)` holds and the predecessor is committed, judge the predecessor's authorship — a legacy predecessor stays exempt, a signed one keeps its digest over the predecessor's bytes. Add `test_a_head_correction_successor_keeps_its_predecessors_authorship`.
2. Judge a committed signed report's rung, floor, calibration and reason against `references/runtime-execution.md` at the commit that added the report; staged and draft subjects keep the live contract. Add `test_a_committed_signed_report_survives_a_later_calibration_change`.
3. Let the signer's decisions omit `report_sha256`: `sign()` computes `content_digest` itself and binds it, and a supplied value must match; `round_close.py report-author --role signer` therefore needs no hand-computed digest. Add `test_report_author_computes_the_signed_digest` exercising drafter → signer → `report` through the `round_close.py` CLI.
4. Bounds-check the signer's rung and refuse an unindexable one as `REPORT_AUTHORSHIP_ROUTE`; add `test_an_unindexable_signer_rung_is_a_named_refusal`.
5. Admit a signer whose calibrated placement is at or above the runtime judgment floor, as `validate_request` does with placed/floor, and record that placement; add `test_a_signer_above_the_floor_is_admitted` (an Opus 5.5 `max` signer is admitted).

#### Scope
- Files: `tools/implementation_authorship.py`, `tests/test_implementation_authorship.py`, `tests/test_report_content_contract_2.py`, `tests/report_authorship_fixture.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-09's reading prints `{'run': 5, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] OP-10's reading prints `{'run': 10, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A staged `correct-head` successor of a legacy or a signed report passes the authorship reader; an altered successor still fails it.
- [ ] A committed signed report stays admitted after a calibration, reason or floor edit to the live contract; a staged report signed under the old calibration is refused.
- [ ] `report-author --role signer` binds the digest `sign()` computes; a mismatching supplied digest is refused.
- [ ] `tests.test_report_content_contract_2` passes in the whole-tree run and in the staged gate over this round's own implementation report.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A successor that changes any byte besides the head correction is still refused.
- A signer below the floor stays `REPORT_SIGNER_BELOW_FLOOR`; only placement at or above the floor admits.

#### Test scenarios
- **Unit:** `errors()` over a successor written by `correct_head` returns `[]` for legacy and signed predecessors.
- **Integration:** the CLI drafter → signer → `report` path publishes a report whose signature verifies without a hand-computed digest.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-8

---

### IMPL-8: Restore and complete the routing prose within the context floor

**Source:** `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-01`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-04`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-05`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-06`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-07`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-09`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-10`
**Severity/Priority:** medium
**Workstream:** C — Routing prose and context
**Wave:** 3
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 4835 tests in 2265.1s across 103 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `336c957b8f717f8d954b6089c52889c703ee7711` (log SHA-256 `c6394f0e0ffb96124617d2f19f2968093d2b0371d744887515bcb1cc4e6e4957`); failing records `tests.test_asystent_round16_flow` (live Asystent source changed mid-run) and `tests.test_lifecycle_gate_dispatch` (repaired by `c5707eb8`). Modules: `tests.test_runtime_execution_contract` 172.6 s, `tests.test_skill_behaviour` 50.8 s.

#### Context

Prose gaps (source E-13): the routing branch dropped the Step 2 rule that the orchestrating session's own pair is its observed live value, never a configuration default, with the operator asked when it cannot be observed, and its reader; it dropped the assertion guarding "Never a model picked per card against an effort picked per guide execution wave"; `### Delegated Codex CLI calibration` lists every accepted effort although Step 2 says "do not carry a list in this file"; both skills attribute delegation scope to `## Delegated execution` instead of `## Orchestrating runtime and execution runtime`; one sentence calls Step 2's opt-in "per-dispatch" where Step 2 says per turn; follow-up 6 compressed eight unrelated hunks of `references/runtime-execution.md` to make byte room; the implementation-report signer flow is not completable from the cited owner; and the delegated-workstream report fields are prose-only. The delivery family's measured maximum sits just under its 1.10 headroom floor, so every byte added on `start-impl`'s mandatory path must be paid for.

#### Reading at guide time

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-01` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_delegated_routing_authority_refuses_inheritance','tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_effort_resolution_cites_the_binding_authority','tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_the_report_records_requested_coordinates_and_decision_refs','tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_cardless_missing_selectors_use_the_same_authority','tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_the_orchestrating_session_pair_is_its_observed_live_value']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At pre-repair base `209cb161`: `{'run': 5, 'failures': 0, 'errors': 5, 'skipped': 0}` (no such tests exist); at emission head `c5707eb8`: `{'run': 5, 'failures': 0, 'errors': 1, 'skipped': 0}` (the live-effort reader does not exist yet)

`docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-05` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_dispatch_skills_cite_binding_delegated_execution_sections','tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_dispatch_skills_cite_the_scope_rule_in_its_owner_section']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At `209cb161`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such tests exist); at `c5707eb8`: `{'run': 2, 'failures': 0, 'errors': 1, 'skipped': 0}` (the owner-section reader does not exist yet)

#### What to do

1. Restore the eight hunks follow-up 6 compressed in `references/runtime-execution.md` byte for byte from `11efc1b3` (`git diff 11efc1b3 HEAD -- references/runtime-execution.md`, every hunk outside the new authorship section, the economy table row and the reason line).
2. Restore one sentence in `## Delegated routing authority` or Step 2: the orchestrating session's own pair is its observed live value, never inferred from a configuration file, and the operator is asked when it cannot be observed; add `test_the_orchestrating_session_pair_is_its_observed_live_value` and restore the `Never a model picked per card against an effort picked per guide execution wave` assertion in `test_effort_resolution_cites_the_binding_authority`.
3. Reduce the accepted-effort sentence of `### Delegated Codex CLI calibration` to the requested dated fact (Luna's strongest accepted effort measured `max` on 2026-10-07) and add `test_the_codex_calibration_names_no_accepted_effort_list`.
4. Point the scope label in `review-cycle/SKILL.md` and `start-impl/SKILL.md` at `## Orchestrating runtime and execution runtime`, keeping sandbox and commit ownership on `## Delegated execution`; add `test_dispatch_skills_cite_the_scope_rule_in_its_owner_section`. Replace "per-dispatch" with "per-turn".
5. Move the implementation-report authorship procedure from `## Implementation report authorship` into a new on-demand `references/implementation-report-authorship.md`, cited conditionally from that heading, documenting the embedded `## Implementation report authorship` section, the `authorship` facts key, `report-route`, `report-author` and the digest `sign()` computes, the stronger-signer rule and the four delegated-workstream fields a report records (launcher model, executor model/effort from `.out`, `CODEX-EXIT`/`WRAPPER-EXIT` and usage, integrator table).
6. Document the behaviour IMPL-1 to IMPL-5 deliver, citing rather than restating: cardless acts name `Cards` `none`; an executor act's `Cycle invocation` is `<runtime>:<session id>` bound to launch evidence and read only from decision registers, guides and reports; Codex retries follow the same `routing_retry` schema; and `references/prototype-delivery-phase-machine.md`'s terminal sentence names the newest-in-family resolution instead of the table's first arm.
7. Keep `SKILL.md` payloads inside `tools/skill_payload_budget.py` and the review and delivery families' measured maxima at or under their 1.10 floors; pay for added bytes only by moving this routing branch's own procedure detail into the new on-demand reference. If the floor cannot be met, stop `blocked` naming the byte shortfall rather than changing a ceiling.

#### Scope
- Files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `review-cycle/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `tests/test_runtime_execution_contract.py`, `CLAUDE.md`
- New files: `references/implementation-report-authorship.md`
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `{'run': 5, 'failures': 0, 'errors': 0, 'skipped': 0}`, OP-04's prints `{'run': 3, 'failures': 0, 'errors': 0, 'skipped': 0}` and OP-05's prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] Each of the eight compressed hunks reads as at `11efc1b3`.
- [ ] `python3 tools/skill_payload_budget.py` exits 0, and the delivery and review families' recorded maxima stay at or under 238,181 B and 194,545 B after the integration writer's re-record.
- [ ] `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract` and `tests.test_skill_behaviour` pass in the whole-tree run.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A citation the skills carry still resolves to an existing heading after the move; a moved procedure leaves a conditional pointer under its old heading.
- No sentence of the compressed hunks is restored into a different section than it left.

#### Test scenarios
- **Unit:** each new reader fails when its sentence is removed from `references/runtime-execution.md` or the skills.
- **Integration:** the context-budget readers pass after the integration writer's re-record.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-7
- Blocks: nothing


## Execution plan

**Internal redispatch limit:** 1
Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`; that attempt's fresh verify completes round 1. Each agent owns its listed files, and no agent line carries a tier range. Under the cycle's execution-runtime act (`docs/impl-guides/review-cycle-direct-change-20261008-2231.md#X-01`) economy and standard agents are delegated to Codex through the Claude Workflow pipeline; the integrator re-measures every returned claim outside the delegated sandbox and the orchestrator runs the whole-tree gate.

### Guide execution wave 1 (single agent)
- **Agent 1 — Workstream A: Routing code and delegation pipeline** — IMPL-1, IMPL-2, IMPL-3, IMPL-4 — files: `tools/workflow_codex.py`, `tools/workflow_codex.sh`, `tools/wave_driver.py`, `tools/codex_wave.py`, `tools/round_evidence.py`, `tools/delegated_routing.py`, `tools/launch_preconditions.py`, `tools/tier_honouring.py`, `tools/claude_models.py`, `tests/test_workflow_codex.py`, `tests/test_codex_wave.py`, `tests/test_wave_driver.py`, `tests/test_delegated_routing.py`, `tests/test_launch_preconditions.py`, `tests/test_round_evidence.py`, `tests/test_tier_honouring.py`, `tests/test_claude_models.py` — complexity: XL — reasoning: high (resolved from high+standard; IMPL-2, IMPL-3 and IMPL-4 pay the uplift)
- Mixed bundle: Agent 1 resolves to `high`; IMPL-2, IMPL-3 and IMPL-4 pay the uplift. Splitting them into a later standard agent would cost one more guide-execution-wave boundary and still fail relation 1 in both directions: IMPL-1's `tests/test_workflow_codex.py`, `tests/test_codex_wave.py` and `tests/test_wave_driver.py` import `tools/round_evidence.py`, `tools/launch_preconditions.py` and `tools/tier_honouring.py`, while IMPL-2's and IMPL-3's tests import `tools/codex_wave.py` and `tools/wave_driver.py`.

### Guide execution wave 2 (after wave 1)
- Relation forced by: dependency — IMPL-5, IMPL-6 and IMPL-7 are delegated through the pipeline IMPL-1 repairs, and IMPL-7 reads the cardless resolution IMPL-2 changes
- Relation forced by: a card's test reads a file it does not own — `tests/test_terminal_owner.py` imports `tools/round_evidence.py` and `tests/test_launch_preconditions.py`, which wave 1 rewrites
- **Agent 2 — Workstream B: Terminal owner and report authorship** — IMPL-5, IMPL-6, IMPL-7 — files: `tools/terminal_owner.py`, `tools/implementation_authorship.py`, `tests/test_terminal_owner.py`, `tests/test_implementation_authorship.py`, `tests/test_report_content_contract_2.py`, `tests/report_authorship_fixture.py` — complexity: M — reasoning: standard

### Guide execution wave 3 (after wave 2)
- Relation forced by: dependency — IMPL-8 documents the behaviour IMPL-1 to IMPL-5 and IMPL-7 deliver
- Relation forced by: a card's test reads a file it does not own — `tests/test_runtime_execution_contract.py` imports `tools/round_evidence.py` and `tools/tier_honouring.py`, which wave 1 rewrites
- **Agent 3 — Workstream C: Routing prose and context** — IMPL-8 — files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `review-cycle/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/implementation-report-authorship.md`, `tests/test_runtime_execution_contract.py`, `CLAUDE.md` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 4 | XL | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 3 | M | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | M | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus `python3 -m unittest` of its `#### Scope` test modules; a sandbox refusal (for example `ps` under `workspace-write`) is retained verbatim, never converted to a pass. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit, outside the delegated sandbox, through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`; fresh verification owns its own full gate, because this toolkit commits no full-gate reuse boundary.

## Handoff
- Source: `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md`
- Scope: `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-01`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-02`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-04`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-05`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-06`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-07`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-08`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-09`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-10`
- State: `planned`
- Evidence: `9f256c9552b9ca425527f93645226979842b3f93`; source E-10/E-11 readings
- Next: `/start-impl docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231.md`
