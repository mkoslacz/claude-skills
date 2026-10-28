# Implementation guide — 16.9.0 part 3: wave relation 1 and the delegated close's second admission layer (pragmatic reviews v31 and v32)

**Toolkit version:** 16.8.3
**Source:** `docs/audits/pragmatic-review-report-v31.md`, `docs/audits/pragmatic-review-report-v32.md`
**Generated:** 2026-10-28 21:20 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261028-2120.md`
**Acceptance sweep:** none

## Subject history and triage

This guide is the third part of 16.9.0. Its two ordered roots are pragmatic reviews v31 (`CR-01`, `CR-02`) and v32 (`CR-01`..`CR-06`): eight findings, each one card. One combined guide cites both roots, as the part-2 guide `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830.md` did for eight; `references/goal-loop.md` carries them as the ordered `**Source reports:**` and the phase machine as `root_sources`. The severity filter is `low`, so every finding clears it. No root finding is closed by a decision row, none is a persisting recurrence of another open ref, and this guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row.

The scope enters by `docs/audits/operator-decisions-20261028-2110-part-three-admission.md#Q-05`: v31 and v32 are admitted now as part 3, one guide, subtractions only, through the ordinary route (guide, standard cards under X-06, independent verification). `#G-124` of the same register defers the part-2 guide's closing outcome to after this part; its consequences for that owed outcome are named under `## Open at planning`.

Card numbering follows the roots in order: IMPL-1 and IMPL-2 plan v31 `CR-01` and `CR-02`; IMPL-3..IMPL-8 plan v32 `CR-01`..`CR-06`.

Every card is a subtraction. A card deletes code, tests or rule text and adds only the one test its finding's `Read how` names or the behavioural test that keeps its Definition of Done revert-checkable. For every test method a card deletes, its implementation-report row names the surviving test that covers what it pinned or states that the method's only subject was the deleted code. No test is weakened. Mateusz's standing directions are "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany": every card's Definition of Done ends in the production effect its finding's `Read how` measures at the round's result commit.

Evidence abbreviations, as the roots' `## Review moment` define them: `R31` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v31/out/` (its `RESULT.md` one level up) and `R32` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v32/out/`. Each holds the item's prices, probes, replays and rejected alternatives; the cards point at them rather than restating them.

Planning base. This guide was planned in a `git clone --shared` scratch copy at `038f2bd4a6f5dfd6d34105c61ac24e5052188d87`, the Q-05/G-124 admission commit. v32 was written at `69bf2a25`; part 2 landed after it. The part-2 changes that move v32's subjects are these. Part 2's `IMPL-3` delivered the `--remeasured-failure` route, which v32 `CR-02` deletes with the refusal it bypasses. Part 2's `IMPL-14` changed the corpus-row brief sentence that v32 `CR-01` rewrites. Part 2's `IMPL-16` added the pre-integration capture that v32 `CR-06` deletes. Fix `8b79dc21` added to `round_close.integrate` the `integrated` guard that skips the pre-integration capture once a writer is applied at HEAD, and `IMPL-8` removes that guard with the branch. `8b79dc21` also made `resume` replay an `implement`-phase observation before its round's verification; that half is outside this guide and stays. Every reading below was re-run at `038f2bd4` and prints its value at emission. Cards name functions and symbols, never line numbers.

Attempted cycles, derived per subject from the lineage (an attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close):

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| v31 `CR-01` the import derivation of relation 1 | round 25 `IV-02` built it (`9f063b1d`) | converged; the deletion is fresh | 0 |
| v31 `CR-02` relation 1 in Step 4 | `docs/audits/operator-findings-20260903-2109-wave-axis-logic.md#OP-01` wrote it | converged; the deletion is fresh | 0 |
| v32 `CR-01` the corpus row's card binding | v6 `CR-04` (`efbb743b`) built the row; part 2's `IMPL-14` moved the judged card past a measure-only last card and is verified | converged; deleting the binding is fresh | 0 |
| v32 `CR-02` the Fixed-by refusal and `--remeasured-failure` | `dab1a2cc` (16.3.0, OP-08) built the refusal; part 2's `IMPL-3` built the route and is verified | converged; the deletion is fresh | 0 |
| v32 `CR-03` the per-card shape refusals | `bd653ac6`, `e0685de7` (1122 OP-04/05/06), `008f4e06` built them | converged; the deletion is fresh | 0 |
| v32 `CR-04` per-card partial admission | 16.5.0 `OP-03` and v6 `CR-01` built and kept it | converged; the deletion is fresh | 0 |
| v32 `CR-05` `partial` stops `--final` | `c46288e3` (OP-02) | converged; the deletion is fresh | 0 |
| v32 `CR-06` the pre-integration capture | part 2's `IMPL-16` built it (`partial`, then `discharged` by `docs/audits/operator-decisions-20261028-2045-part-two-closure.md#G-122` after fix `8b79dc21`) | `partial` recorded, then closed; the deletion is fresh | 0 |

No subject reaches three attempted cycles or two attempted cycles each ending in a fresh finding, so the non-converging gate does not fire. Part 2's `IMPL-16` recorded `partial` and its finding then closed by decision, so its subject converged; v32 `CR-06` replaces that mechanism rather than retrying it. Every earlier cycle listed changed tool or test files, so no subject has a paperwork cycle.

Tiers. Every card is `standard`. No card repeats a card that recorded `failed` or `partial` on its own subject, and no card names an architectural change: each deletes a check, a route or a rule whose survivors the finding names. IMPL-3..IMPL-6 together shrink the delegated admission to its per-workstream rules, and v32 measured that end state on the cycle's own records: a replay admits all 15 of part 2's Agent-1 cards, and a negative control still refuses a failing sweep row (`R32/10-replay-close-agent.txt`, `R32/11-negative-control.txt`). That is a subtraction to a measured target, not a contract rewrite. Standard cards run on Codex `gpt-6-luna` at `max` through the Claude Workflow delegated pipeline under the executor act `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06`. No card is `high`, so nothing runs natively and no wave mixes native and delegated agents.

Wave derivation. Agents are packed by shared files, then by the relations Step 4 names:
- File ownership. IMPL-3, IMPL-4, IMPL-5 and IMPL-6 all change `tools/workflow_codex.py` `_close_agent`. IMPL-4, IMPL-6, IMPL-7 and IMPL-8 all change `tools/wave_driver.py`, and the same four change `tests/test_wave_driver.py`. So the six v32 cards are one connected component and share Agent 1. IMPL-1 and IMPL-2 both change `tests/test_runtime_execution_contract.py`, so they share Agent 2. The two components own disjoint files.
- Relation 1 as Step 4 states it at the planning base: no card's `#### Test scenarios` name a path the other agent owns. Relation 1 as `cross_owner_import_relation_defects` derives it, over the module-scope imports `_ast_import_modules` finds in every owned test module at the planning base: `tests/test_runtime_execution_contract.py` (Agent 2) imports `references.finding_guard`, `references.scratch_workspace`, `tests.gate_scope`, `tests.contract_support` and `tools.lifecycle_gate_dispatch`, `probe_runner`, `protected_runtime_record`, `round_evidence`, `worker_terminal_record` and `tier_honouring`, none of them Agent 1's. Agent 1's test modules import `tools.workflow_codex`, `tools.wave_driver`, `tools.round_close` and `tests.test_wave_driver`, which Agent 1 owns, plus modules neither agent owns. No edge crosses the two agents, so they share one wave.
- Relation 2: no card states a byte count, payload size or headroom over a sibling's path.
- Relation 3: no card extends an artifact a sibling creates this round.
- Relation 4 was derived by running `CLAUDE.md`'s context-budget one-liner over every scoped tracked path at the planning base. `impl-guide/SKILL.md` (IMPL-2) prints `[(45562, 'delivery')]`. Every other scoped path prints `[]`, `references/implementation-report-authorship.md` and `CLAUDE.md` among them, so the v32 Location cell's "mandatory-path file" note does not hold at this base. IMPL-2 shrinks `impl-guide/SKILL.md`, which moves the recorded `delivery` figures. That move is the integration writer's two-pass re-record (Step 4's context-budget exception), so no card owns `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.
- Relation 5: IMPL-6's subject (the prefix cut and the per-card filtering) exists only once IMPL-3, IMPL-4 and IMPL-5 have removed every per-card refusal it contains, which v32 `CR-04` states ("Applies once `CR-01`–`CR-03` land"). All four cards are in Agent 1, so the relation is served by their order and by the declared `Blocked by` edges; it adds no wave.
- No pair of Definition-of-Done claims is mutually unsatisfiable. IMPL-3 judges the sweep row per workstream, IMPL-5 deletes the remaining per-card loop around it and keeps that judgement, and IMPL-6 then has no per-card refusal to cut a prefix at.

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`; each card's own reading and tests are its measurement. Every card's test baseline is the part-2 round's final whole-tree run, `close-round --final` of run `p2-attempt1-wave1d` at `c45f3d089157d8010d25970312e36663506f1ca4`.

## Triage notes

Decisions this guide relies on, already committed and cited, never restated as decisions here:
- `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06`: economy and standard implementation in this session's invocation runs on Codex `gpt-6-luna` at `max` through the Claude Workflow delegated pipeline; `high` stays native; protected roles stay under the delegated capability floor.
- `docs/audits/operator-decisions-20261028-2110-part-three-admission.md#Q-05`: v31 and v32 as part 3 of 16.9.0, subtractions only, no v32 fix cards; wave-machinery features are frozen after 16.9.0 unless a consumer reports a real failure.
- `docs/audits/operator-decisions-20261028-2110-part-three-admission.md#G-124`: the part-2 guide's closing outcome is deferred; its eight root outcomes stay owed and are not claimed achieved.

Choices the sources left to the planner, taken here and not operator decisions:
- IMPL-1: the deleted helpers are the seven names `git grep -w` finds only in this chain at the planning base (`PythonPlanOwner`, `AGENT_NUMBER`, `_owned_python_files`, `_python_module_name`, `_ast_import_modules`, `_python_texts_at_revision`, `guide_python_texts_at_revision`; v31 named five and omitted `_python_texts_at_revision` and `AGENT_NUMBER`, whose only callers are in the chain). The new test the finding's `Read how` names is behavioural: a same-wave cross-owner import plan passes the plan readers this module keeps.
- IMPL-2: the execution-plan template's wave-3 example keeps its wave and its `- Relation forced by:` line, which `test_the_emitted_plan_names_the_relation_that_forced_each_ordering` requires on every ordered wave; only its relation changes, to the `dependency` its agent line already declares (`requires: Workstream A`). The renamed reader test also asserts that Step 4 no longer contains relation 1's wording, so restoring relation 1 reddens it.
- IMPL-3: the sweep is judged once per workstream. At least one Kind `test` row running `CORPUS_CHECK` must be measured at the workstream's final commit (`integrated[-1]`), and every such row at that commit must exit 0; anything else refuses the whole workstream. `test_a_measure_only_last_card_takes_the_corpus_row_at_the_last_committed_card` keeps its name and is rewritten to that rule rather than deleted: it is v29 `CR-02`'s `Read how`, which the deferred part-2 closing outcome still owes (`#G-124`).
- IMPL-4: the reference sentence on Fixed-by crediting is cut to its shared-commit half, which IMPL-5 then deletes with the shared-commit refusal, so the reference never states a rule the code no longer has.
- IMPL-5: the one surviving no-delivery check is the executor-final-block rule (`_all_measure_only`), without the failed-card exemption, so an executor that declares a card `FAILED` and delivers nothing is refused `DELEGATED_NO_DELIVERY` as any other empty delivery.
- IMPL-6: `_close_agent(agent)` stays callable with one argument and keeps returning `(receipt, refusals)`, with `refusals` always empty on return; every refusal now raises and `close_receipts` records it for the whole workstream. v23 `CR-03`'s reading script and IMPL-6's own replay call it that way.
- IMPL-7: a `partial` close result does not stop the close-round step loop, and the integrated head is read for it as for `ok`; the close-round status, exit status and handover stay `partial`.
- IMPL-8: `close` always passes `--capture-base <newest wave base>` to `round_close.py integrate`. `v30` `CR-02`'s test keeps its name and is adapted to the single base-anchored capture, because it is that finding's owed `Read how` (`#G-124`).

Source assumptions carried into cards:
- A-01: everything under `R31` and `R32` stays byte-identical until the closing outcome. v31 carries `SHA256SUMS`; v32 carries `SHA256SUMS` one level above `R32`.
- A-02: IMPL-4's and IMPL-6's production readings read retained run records of the part-1 and part-2 cycles. These are `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt1-wave1/codex-D.launch.json`, `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p2-attempt1-wave1/launch-input.json`, and the worktrees they name (`…/attempt1-wave1/worktrees/D` and `…/p2-attempt1-wave1/worktrees/A`, both present at planning). `tools/evidence_retention.py` keeps a run its cycle still needs, and the part-2 closing outcome is owed.

## Open at planning

- The deferred part-2 closing outcome (`#G-124`) re-reads part-2 roots whose code this guide deletes. Three readings are affected. v23 `CR-03`'s committed reading replays `_close_agent` on `attempt1-wave1/codex-D` with no re-measurement. It printed the Fixed-by refusal at planning, the "kept guard" of `docs/audits/operator-decisions-20261027-1945-v24-v28-queue.md#G-117`, and it prints `refusals: []` once IMPL-4 deletes that refusal (probed at planning with the measured CR-01 + CR-02 patch). The part-2 outcome owner reads that change against `#G-117`. v29 `CR-02`'s and v30 `CR-02`'s readings are test methods this guide keeps by name and adapts (IMPL-3, IMPL-8), so they still exit 0. Neither Q-05 nor G-124 says how the part-2 outcome reads a guard a later part deleted; that is the operator's to state when the outcome runs, and this guide changes nothing in the part-2 reports.
- `CLAUDE.md`'s current-state lines that this batch makes stale are updated at the release step, after `CLAUDE.md`'s readers run. One example is the 16.6.0 line "admits only the prefix before a refused card", which IMPL-6 deletes. Only the wave-relation bullet changes in this round (IMPL-2), because v31 `CR-02` names it.

New shared mechanisms (Step 5): none. Every card removes a mechanism; no new pattern is introduced, so the guide carries no `## New Patterns This Guide Introduces` section.

Outside this guide's scope, and named so their absence is not read as completion: every other ref `finding_guard.py open` lists at the package commit. At `038f2bd4` that is 56 refs, none in this lineage. The roots' `## Priced and kept` rows and their dropped additive recommendations are not findings and get no card. The twelve-card cap v31 mentions is an operator-memory note, not a lifecycle finding.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v31.md#CR-01` | `lifecycle_gate_dispatch.py` `markdown-runtime-reader` → `tests.test_runtime_execution_contract` → `test_every_post_rule_guide_stays_inside_its_content_reader_ceilings` (the corpus-gate reading of every staged and committed guide) and the guide plan readers; IMPL-1, Agent 2 | v31 `CR-01` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v31.md#CR-02` | `impl-guide/SKILL.md` `### Step 4` and `## EXECUTION PLAN` → the planner composing waves → `step_four_relation_reading`; `CLAUDE.md`'s wave-relation bullet; IMPL-2, Agent 2 | v31 `CR-02` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v32.md#CR-01` | `wave_driver.py close`/`close-round` → `_admit_delegated_run` → `workflow_codex.close_receipts` → `_close_agent`'s corpus-sweep judgement; the integrator brief from `workflow_codex.stages`; IMPL-3, Agent 1 | v32 `CR-01` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v32.md#CR-02` | `wave_driver.py close`/`close-round` (`--remeasured-failure` removed) → `_admit_delegated_run` → `close_receipts` → `_close_agent` → `write_close_record` → `close.json`; `references/implementation-report-authorship.md`; IMPL-4, Agent 1 | v32 `CR-02` reading; v23 `CR-03`'s replay | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v32.md#CR-03` | `close_receipts` → `_close_agent` → `_table_rows` and the attribution loop; the integrator brief; `references/implementation-report-authorship.md`; IMPL-5, Agent 1 | v32 `CR-03` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v32.md#CR-04` | `close_receipts` → `_close_agent` (prefix fixpoint, admitted-card filtering) → `wave_driver.close`'s collect step (`.admitted.json` captures) → `round_evidence.py collect`; IMPL-6, Agent 1 | v32 `CR-04` reading; the p2-attempt1-wave1 Agent-1 replay | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v32.md#CR-05` | `wave_driver.py close-round --final` → `close_round`'s close step → the step loop (`clone`, `full-gate`/`target-gate`, `quality-gate`, `readings`) → `close_round_admission` handover; IMPL-7, Agent 1 | v32 `CR-05` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v32.md#CR-06` | `wave_driver.py close`/`close-round` → the `integrate` step → `round_close.integrate` → `round_evidence.py capture` → the collect step → `round_evidence.py collect`; IMPL-8, Agent 1 | v32 `CR-06` reading; v30 `CR-02`'s test | Orchestrator integrator |

## Cards

### IMPL-1: Delete the import derivation of wave relation 1

**Source:** `docs/audits/pragmatic-review-report-v31.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** B — Wave relation 1
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5818 tests in 2638.9s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c45f3d089157d8010d25970312e36663506f1ca4` (the part-2 round's final close, `close-round --final` of run `p2-attempt1-wave1d`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p2-attempt1-wave1d/close-round/full-gate.log`, SHA-256 `27d34a5ecc0d774eda795a8df44920205c57f424d3fbc30bf066f66674e35183`); after it `8b79dc21` changed `tools/round_close.py` and added one test each to `tests/test_round_close.py` and `tests/test_delivery_flow_e2e.py`, `d0695b19` changed `references/report-draft-preflight.md` and `tools/protected_runtime_record.py`, and every other later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`cross_owner_import_relation_defects` (`tests/test_runtime_execution_contract.py`) derives relation 1 from module-scope test imports and refuses a plan in which a test module imports a file another agent owns in the same or a later wave. Its corpus-gate reading runs over every guide, with a baseline ceiling for 27 delivered guides. Each writer runs in its own worktree at the wave base, and collect refuses any path outside the writer's ownership. So the relation only decides where an incompatibility is detected: at a later-wave writer, or at the final close's full gate. It is the only reason the v22 guide had a second wave and the v23 guide's Agent 1 carried 15 cards instead of 12 (v31 Summary and `R31/15-wallclock-model.md`). Same-file ownership, collect's ownership refusal, relations 2 to 5, the integrator's corpus-sweep row, the final full gate and the protected verifier stay.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_runtime_execution_contract.WaveAxisRelationTests.test_import_edges_neither_pack_an_agent_nor_order_a_wave`. The observable is the exit status.

`docs/audits/pragmatic-review-report-v31.md#CR-01` — From the toolkit repository root: `python3 -m unittest tests.test_runtime_execution_contract.WaveAxisRelationTests.test_import_edges_neither_pack_an_agent_nor_order_a_wave`. The observable is the exit status.

Value at emission: Exit 1, `FAILED (errors=1)`: the test is absent at `a275a8b0` (`R31/10-absent-cr01.txt`); the existing sibling `test_step_four_names_five_derivable_wave_relations` exits 0 in the same clone (`R31/12-control-existing.txt`)

Re-run at the planning base `038f2bd4`: exit 1, `FAILED (errors=1)` (the test does not exist); the sibling `test_step_four_names_five_derivable_wave_relations` exits 0.

#### What to do

1. In `tests/test_runtime_execution_contract.py`, delete `cross_owner_import_relation_defects` and the helpers only it reaches: `PythonPlanOwner`, `AGENT_NUMBER`, `_owned_python_files`, `_python_module_name`, `_ast_import_modules`, `_python_texts_at_revision` and `guide_python_texts_at_revision`. Confirm each with `git grep -w <name>` before deleting it. Keep every shared reader they call (`agent_entries_by_wave`, `execution_plan_section`, `AGENT_FILES_FIELD`, `_backtick_paths`, `_is_none_field`) and the `ast` import if another test still uses it.
2. In `test_every_post_rule_guide_stays_inside_its_content_reader_ceilings`, delete the `import_live` block and the `"cross_owner_import"` entry of `live_readings`, and drop `"cross_owner_import"` from the fixture's expected top-level key set.
3. Delete the `cross_owner_import` mapping from `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`. Leave every other mapping byte-identical.
4. Delete `CrossOwnerImportRelationTests`.
5. Add `WaveAxisRelationTests.test_import_edges_neither_pack_an_agent_nor_order_a_wave`. It builds a one-wave, two-agent plan in which Agent 2's owned test module imports, at module scope, a module Agent 1 owns (the shape the deleted class's fixture used), and asserts two things. The plan readers this module keeps (`execution_plan_assignments`, `guide_wave_dependency_reading`) report no defect for it, and the module no longer defines `cross_owner_import_relation_defects`. Declare its `gate_scope(...)` as its siblings do.
6. Committed guides and reports that cite the function in prose keep their bytes; no lifecycle ref changes. Do not keep the reader as advice; that is the finding's rejected alternative.

Follow the pattern in: v31 `CR-01`'s Proposed subtraction cell; `R31/09-import-relation-reader-price.txt` for the symbol inventory.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration.

#### Scope
- Files: `tests/test_runtime_execution_contract.py`, `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `WaveAxisRelationTests.test_import_edges_neither_pack_an_agent_nor_order_a_wave` exists and passes; it fails against the guide's base (absent there).
- [ ] `git grep -n -w -e cross_owner_import_relation_defects -e CrossOwnerImportRelationTests -e guide_python_texts_at_revision -e _ast_import_modules -- tests tools references` prints only the new test's own absence assertion, and `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` has no `cross_owner_import` key; every other mapping in it is byte-identical to the base.
- [ ] `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_every_post_rule_guide_stays_inside_its_content_reader_ceilings` and `tests.test_runtime_execution_contract.WaveAxisRelationTests` pass at the round's result commit.
- [ ] The implementation report names every deleted test method of `CrossOwnerImportRelationTests` with its deleted subject.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v31 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- A guide whose same-wave agents import each other's files passes the corpus-gate reading; it did not at the base.
- The `reading_scope` and `source_finding_floor` ceilings of the same gate test still refuse a guide that grows past them; only the import mapping leaves.
- Restoring `cross_owner_import_relation_defects` makes the new test fail on its absence assertion.

#### Test scenarios
- **Unit:** the new test's one-wave plan, in which Agent 2's `tests/test_x.py` runs `from tools import a` and Agent 1 owns `tools/a.py`, gives `execution_plan_assignments(plan)[2] == []` and an empty `guide_wave_dependency_reading` defect list; `hasattr(module, "cross_owner_import_relation_defects")` is `False`.
- **Integration:** `test_every_post_rule_guide_stays_inside_its_content_reader_ceilings` over the committed guide corpus passes with the fixture's remaining mappings.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: Delete wave relation 1 from Step 4 and renumber the relations to four

**Source:** `docs/audits/pragmatic-review-report-v31.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — Wave relation 1
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5818 tests in 2638.9s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c45f3d089157d8010d25970312e36663506f1ca4` (the part-2 round's final close, `close-round --final` of run `p2-attempt1-wave1d`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p2-attempt1-wave1d/close-round/full-gate.log`, SHA-256 `27d34a5ecc0d774eda795a8df44920205c57f424d3fbc30bf066f66674e35183`); after it `8b79dc21` changed `tools/round_close.py` and added one test each to `tests/test_round_close.py` and `tests/test_delivery_flow_e2e.py`, `d0695b19` changed `references/report-draft-preflight.md` and `tools/protected_runtime_record.py`, and every other later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`impl-guide/SKILL.md` `### Step 4` item 1, "A card's test reads a file it does not own", orders the reading card into a later wave. With IMPL-1 gone it duplicates two mechanisms that already own its subject. Step 4's Scope floor unions into a card's Scope every tracked test module that asserts that card's file bytes, so a second card editing that test shares a file and joins the same agent; the behavioural case is IMPL-1's. Its recorded failures (wave-axis-logic `OP-01` class 3) were assertions in pre-existing modules no sibling owned (v31 `CR-02`'s Recorded justification cell). The relation costs 244 B of Step 4 in a file at 47,999 B against its 48,000 B target (`R31/13-relation1-text-price.txt`).

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_runtime_execution_contract.WaveAxisRelationTests.test_step_four_names_four_derivable_wave_relations`. The observable is the exit status.

`docs/audits/pragmatic-review-report-v31.md#CR-02` — From the toolkit repository root: `python3 -m unittest tests.test_runtime_execution_contract.WaveAxisRelationTests.test_step_four_names_four_derivable_wave_relations`. The observable is the exit status.

Value at emission: Exit 1, `FAILED (errors=1)`: the test is absent at `a275a8b0` (`R31/11-absent-cr02.txt`)

Re-run at the planning base `038f2bd4`: exit 1, `FAILED (errors=1)` (the test does not exist; `test_step_four_names_five_derivable_wave_relations` does).

#### What to do

1. In `impl-guide/SKILL.md` `### Step 4`, delete item 1 and renumber items 2 to 5 as 1 to 4. Make the counting words agree: "the five logical relations below" becomes four, "**Five relations file ownership cannot see.**" becomes four, "for the fourth," (the recorded-value relation) becomes "for the third,", and "Beyond those five" becomes four. Keep the `**Fail closed.**` sentence and the extends sentence byte-identical; the Fail-closed sentence still binds the remaining four.
2. In the `## EXECUTION PLAN` template, delete the `a card's test reads a file it does not own` entry from the `Relation forced by` vocabulary sentence. Change wave 3's example line `- Relation forced by: a card's test reads a file it does not own — IMPL-7's scenarios read \`src/api/*\`` to a `dependency` line that names its agent line's `requires: Workstream A` edge. Keep wave 3 and its `- Relation forced by:` line, because `test_the_emitted_plan_names_the_relation_that_forced_each_ordering` requires the field on every ordered wave. "and the five relations do" becomes four.
3. In `tests/test_runtime_execution_contract.py`, drop the `reads_a_file_it_does_not_own` key from `step_four_relation_reading`. Rename `test_step_four_names_five_derivable_wave_relations` to `test_step_four_names_four_derivable_wave_relations`; it asserts each remaining key is above zero, and that Step 4 holds no `does not own` or `not its own` wording (the deleted key's two patterns count 0), so restoring relation 1 reddens it. Renumber `STEP_FOUR_BOUND_MEASUREMENT_SENTENCE` (`4.` to `3.`) and `STEP_FOUR_POST_REMOVAL_SENTENCE` (`5.` to `4.`) to the new Step 4 text, and update the section comment that says five relations.
4. In `CLAUDE.md`, in the bullet "A guide execution wave is bounded by five **wave relations** …", say four, delete the clause "a card's test reads a file it does not own;", and renumber the ordinals that follow ("The third puts both cards …" becomes the second, "The fourth is derived …" becomes the third, and "key `binds_a_recorded_measurement` is the fourth relation, `same_agent_packing_rule` the third" becomes third and second). Change no other `CLAUDE.md` line.
5. Do not turn relation 1 into a same-agent rule; that is the finding's rejected alternative.

Follow the pattern in: v31 `CR-02`'s Proposed subtraction cell.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures this card moves once, at the round's final integration, so until then a `tests.test_skill_behaviour` failure that names only recorded context figures is expected.

#### Scope
- Files: `impl-guide/SKILL.md`, `CLAUDE.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `WaveAxisRelationTests.test_step_four_names_four_derivable_wave_relations` passes, and it fails when Step 4's deleted item 1 is restored; `test_step_four_names_five_derivable_wave_relations` no longer exists.
- [ ] `impl-guide/SKILL.md` Step 4 numbers its relations 1 to 4, and `git grep -n -i -e "does not own" -e "five relations" -e "five logical" -e "beyond those five" -- impl-guide/SKILL.md` prints nothing.
- [ ] Every `WaveAxisRelationTests` test passes at the round's result commit, the template's ordered-wave test among them.
- [ ] `CLAUDE.md`'s wave-relation bullet says four and no longer names relation 1; `tests.test_version_consistency` and `tests.test_lightweight_contract` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; after the integration owner's context re-record, the integrated whole-tree run and quality gates pass at the round's result commit, `tests.test_skill_behaviour` and `python3 tools/skill_payload_budget.py` among them.
- [ ] Production effect: v31 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- `step_four_relation_reading` on the new Step 4 returns the six keys `measures_a_siblings_bytes`, `extends_a_created_artifact`, `same_agent_packing_rule`, `binds_a_recorded_measurement`, `post_removal_subject` and `fail_closed`, each above zero.
- `execution_plan_relation_fields` counts the word "relation" and still reads above zero.
- `impl-guide/SKILL.md` shrinks, so `python3 tools/skill_payload_budget.py` stays under the 48,000 B target.

#### Test scenarios
- **Unit:** the renamed test over the base `impl-guide/SKILL.md` fails on the `does not own` count (1), and over the changed file passes.
- **Integration:** `test_the_bound_measurement_sentence_is_load_bearing` and `test_the_post_removal_relation_sentence_is_load_bearing` pass with the renumbered constants against the changed `impl-guide/SKILL.md`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: Judge the corpus-sweep row once per workstream, at its final commit

**Source:** `docs/audits/pragmatic-review-report-v32.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Delegated close and admission
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5818 tests in 2638.9s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c45f3d089157d8010d25970312e36663506f1ca4` (the part-2 round's final close, `close-round --final` of run `p2-attempt1-wave1d`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p2-attempt1-wave1d/close-round/full-gate.log`, SHA-256 `27d34a5ecc0d774eda795a8df44920205c57f424d3fbc30bf066f66674e35183`); after it `8b79dc21` changed `tools/round_close.py` and added one test each to `tests/test_round_close.py` and `tests/test_delivery_flow_e2e.py`, `d0695b19` changed `references/report-draft-preflight.md` and `tools/protected_runtime_record.py`, and every other later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`workflow_codex._close_agent` binds the integrator's `CORPUS_CHECK` row to one card. `declared_measure_only` and `sweep_card` pick the last card that is not measure-only, and the per-card loop judges that card's newest sweep row (`judged_sweep`). A post-commit check then refuses `{last_card} … row was not measured at that card's commit` when the row's commit is not one naming that card. In part 2's run the row was `exit 0` at the workstream HEAD, so it measured the final bytes, and it was refused because that commit's subject named another card (v32 `CR-01` Price cell). The row stays: v6 `CR-04` measured a post-integration sweep failure. The workstream HEAD is the final bytes by definition, so the binding guards nothing the row does not.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `grep -c "row was not measured at that card's commit" tools/workflow_codex.py`; proxy: the refusal string of the card binding, which exists only in that check; negative control: `grep -c "row was not measured at that card's commit" tools/round_close.py` → `0`

`docs/audits/pragmatic-review-report-v32.md#CR-01` — From the toolkit repository root: `grep -c "row was not measured at that card's commit" tools/workflow_codex.py`; proxy: the refusal string of the card binding, which exists only in that check; negative control, re-executed at verification: `grep -c "row was not measured at that card's commit" tools/round_close.py` → `0`.

Value at emission: `1` (`R32/13-expected-effect-readings.txt`)

Re-run at the planning base `038f2bd4`: `1`; the negative control prints `0`. The reading measures `tools/workflow_codex.py`, which this card changes. Because it is a proxy, the Definition of Done also carries the behavioural tests below.

#### What to do

1. In `tools/workflow_codex.py` `_close_agent`, delete `declared_measure_only`, `sweep_card`, `judged_sweep`, the sweep block inside the per-card loop and the post-commit binding check. When `corpus_sweep_required` holds, judge the sweep once for the workstream. Among all integration-table rows of Kind `test` whose command runs `CORPUS_CHECK` (`_corpus_sweep_run`), at least one must be measured at the workstream's final commit (`integrated[-1]`), and every such row there must exit 0. Otherwise raise one `DELEGATED_REMEASUREMENT_REQUIRED` refusal for the workstream that names `CORPUS_CHECK` and that commit. A fix stage that re-runs the sweep after its own commit appends a row at the new final commit, which is the one judged.
2. In `stages`, replace the integrator-brief sentence that sends the row to "the last card with a commit … unless it is declared measure-only, then the last earlier card that commits" with one sentence: add one `test` row for `CORPUS_CHECK` measured at the workstream's final commit, under any card, and close refuses the workstream if it is absent or its exit is non-zero.
3. In `tests/test_workflow_codex_reports.py`, keep `DelegatedCardAdmissionTests.test_a_measure_only_last_card_takes_the_corpus_row_at_the_last_committed_card` by name (v29 `CR-02`'s `Read how`, owed by the deferred part-2 outcome). Rewrite its fixture so the sweep row is measured at the workstream's final commit: the workstream is admitted with the row and refused, whole, without it. Adapt `test_lightweight_corpus_row_is_required_for_test_path_delivery` to the workstream refusal. Add tests that a sweep row at the final commit with exit 1 refuses the workstream (v32's negative control, `R32/11-negative-control.txt`), and that a row measured only at an earlier commit refuses it.
4. Keep the row itself, the integrator stage, `REMEASUREMENT=FAIL` starting the fix stage, and the refusal for an absent or non-zero row. Deleting the whole `CORPUS_CHECK` check is the stronger subtraction v32 priced and refused.

Follow the pattern in: `R32/10-replay-close-agent.py` (the CR-01 arm, judged at `integrated[-1]`) and `R32/11-negative-control.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex_reports.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A `DelegatedCardAdmissionTests` test shows a sweep row measured at the workstream's final commit under a card other than the last admits the workstream; it fails against the guide's base with the binding refusal.
- [ ] Tests show that a sweep row at the final commit with exit 1, and a sweep row measured only at an earlier commit, each refuse the whole workstream with every card listed.
- [ ] `test_a_measure_only_last_card_takes_the_corpus_row_at_the_last_committed_card` exists under that name and passes at the round's result commit.
- [ ] `tests.test_workflow_codex_reports`, `tests.test_workflow_codex` and `tests.test_delegated_pipeline_integrity` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v32 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, prints `0`, and its negative control on `tools/round_close.py` still prints `0`.

#### Edge cases
- A workstream whose delivery touches no path under `tests/` owes no sweep row, as at the base.
- A measure-only last card no longer moves which row is judged; only the final commit does.
- Two sweep rows at the final commit, one exiting 1, refuse the workstream.

#### Test scenarios
- **Unit:** `_close_agent` over a two-card fixture whose sweep row names `IMPL-8` but sits at the commit naming `IMPL-9` (the final commit) returns a receipt; the same table with that row's exit set to `1` raises `DELEGATED_REMEASUREMENT_REQUIRED`.
- **Integration:** `close_receipts({"agents": [agent]})` over that fixture records one workstream refusal listing both cards when the row is missing.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-5, IMPL-6

### IMPL-4: Delete the executor-FAILED refusal and the `--remeasured-failure` route

**Source:** `docs/audits/pragmatic-review-report-v32.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Delegated close and admission
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5818 tests in 2638.9s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c45f3d089157d8010d25970312e36663506f1ca4` (the part-2 round's final close, `close-round --final` of run `p2-attempt1-wave1d`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p2-attempt1-wave1d/close-round/full-gate.log`, SHA-256 `27d34a5ecc0d774eda795a8df44920205c57f424d3fbc30bf066f66674e35183`); after it `8b79dc21` changed `tools/round_close.py` and added one test each to `tests/test_round_close.py` and `tests/test_delivery_flow_e2e.py`, `d0695b19` changed `references/report-draft-preflight.md` and `tools/protected_runtime_record.py`, and every other later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`_close_agent` refuses a card the executor declared `FAILED` unless a `Fixed-by` commit credits it (`fixed_by_cards`, `DELEGATED_CARD_COMMIT: … failed in the executor and has no Fixed-by commit`). Part 2's `IMPL-3` added `wave_driver.py close --remeasured-failure CARD=ARGV` only to bypass that refusal with an orchestrator re-measurement. v32 `CR-02` records 9 card refusals and no true positive (its Price cell). What stays of OP-08 is the pipeline half: the fix stage still starts on any executor `FAILED` or `blocked` state, and the `FAILED` line stays in the retained `.out`. Guarantees (a) to (c) are unchanged: every integrated byte is attributed to a card, the full gate and readings measure the bytes, and the protected verifier judges them.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `grep -c 'remeasured' tools/wave_driver.py`; proxy: the identifier stem shared by the option, its field and its four helpers (`_remeasurement_failed` does not match); negative control: `grep -c 'remeasured' tools/round_evidence.py` → `0`

`docs/audits/pragmatic-review-report-v32.md#CR-02` — From the toolkit repository root: `grep -c 'remeasured' tools/wave_driver.py`; proxy: the identifier stem shared by the option, its field and its four helpers (`_remeasurement_failed` does not match); negative control, re-executed at verification: `grep -c 'remeasured' tools/round_evidence.py` → `0`.

Value at emission: `17` (`R32/13`)

Re-run at the planning base `038f2bd4`: `17`; the negative control prints `0`.

Supplementary production reading, the replay part 2 used for v23 `CR-03` (script SHA-256 as recorded in that guide's IMPL-3, `efe7eca2b769b8ed938fbb184089aa48182ad9976e4e66dc9a2ad452c5b648cc`): from the toolkit repository root, `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v23/readings/item7_close_agent.py . /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt1-wave1/codex-D.launch.json`. At `038f2bd4` it prints `refusals: [{"cards": ["IMPL-16"], "reason": "DELEGATED_CARD_COMMIT: IMPL-16 failed in the executor and has no Fixed-by commit", "workstream": "unknown"}]`. With v32's measured CR-01 + CR-02 patch applied in memory it printed `refusals: []` at planning.

#### What to do

1. In `tools/workflow_codex.py`, delete `fixed_by_cards`, the executor-failed refusal loop in `_close_agent` with its re-measurement matching, and the `remeasured_failures` parameters of `_close_agent`, `close_receipts` and `write_close_record` together with the `remeasured_failures` key of `close.json`. In the table-based no-delivery block, drop the "failed in the executor" preserved-error clause (IMPL-5 removes the rest of that block).
2. In `tools/wave_driver.py`, delete `_parse_remeasured_failures`, `_remeasured_executor_commit`, `_run_remeasured_failure` and `_collect_remeasured_failures`, the `--remeasured-failure` option in `_add_close_options`, the `CloseInputs.remeasured_failures` field, and the `remeasured_failures` argument of `_admit_delegated_run` and every call site.
3. Keep the fix-stage trigger on an executor `FAILED` card or `blocked` state in `stages` and in the rendered Workflow, the parsing of `failed_cards`, and the `FAILED` line in the `.out`.
4. In `references/implementation-report-authorship.md`, cut the sentence "One fix-stage `Fixed-by` commit may credit every executor-failed card whose integration rows name it, while shared executor `Executed-by` commits and failed cards without a `Fixed-by` row remain refused." down to "Shared executor `Executed-by` commits remain refused." IMPL-5 deletes that remainder with the shared-commit refusal.
5. Tests. Delete these, whose only subject is the deleted code: `IntegrationTableAndCloseTests.test_close_refuses_executor_failed_card_without_fixed_by_commit`, `test_fixed_by_cards_credits_shared_and_single_commits_only_for_failed_cards` and `test_close_credits_one_fixed_by_commit_to_two_failed_cards` in `tests/test_delegated_pipeline_integrity.py`; `DelegatedCardAdmissionTests.test_orchestrator_remeasurement_credits_only_the_failed_card_at_its_commit` in `tests/test_workflow_codex_reports.py`; and `DelegatedAndSiblingCloseTests.test_close_cli_runs_a_remeasured_failure_at_its_card_commit` in `tests/test_wave_driver.py`, with its helper's `remeasured_failures` parameter. Where one of those tests also pins the shared `Fixed-by` commit record shape (`card: null` plus a `cards` list), keep that half instead of deleting it. Move `SelfClosingWaveTests.test_a_failed_card_and_a_dead_launcher_close_by_toolkit_commands_only` and `tests/test_delivery_flow_e2e.py` `test_refused_workstream` from the executor-FAILED trigger to another workstream refusal, such as a missing launcher return (`DELEGATED_RETURN_INCOMPLETE`). Add a test that an executor-`FAILED` card with no `Fixed-by` commit is admitted with its workstream.
6. Do not move the refusal to another place or replace the route with an automatic re-measurement; v32's dropped additive items name both.

Follow the pattern in: `R32/10-replay-close-agent.txt` (arm "CR-02 only (no Fixed-by refusal), no records").

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/workflow_codex.py`, `tools/wave_driver.py`, `references/implementation-report-authorship.md`, `tests/test_workflow_codex_reports.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_wave_driver.py`, `tests/test_delivery_flow_e2e.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows a workstream whose executor declared one card `FAILED`, with no `Fixed-by` commit and no other refusal, is admitted with every card; it fails against the guide's base.
- [ ] `python3 tools/wave_driver.py close --help` and `python3 tools/wave_driver.py close-round --help` name no `--remeasured-failure`, and `git grep -n -e fixed_by_cards -e remeasured_failure -e WAVE_DRIVER_REMEASURED_FAILURE -- tools tests` prints nothing at the round's result commit.
- [ ] `grep -c 'may credit every' references/implementation-report-authorship.md` prints `0` (it prints `1` at the planning base).
- [ ] `DelegatedStageTests.test_the_fix_stage_runs_only_after_a_failed_integrator_remeasurement` passes unchanged: an executor `FAILED` card still starts the fix stage.
- [ ] `tests.test_workflow_codex_reports`, `tests.test_delegated_pipeline_integrity`, `tests.test_workflow_codex`, `tests.test_wave_driver.DelegatedAndSiblingCloseTests`, `tests.test_wave_driver.SelfClosingWaveTests` and `tests.test_delivery_flow_e2e` pass at the round's result commit; the implementation report names each deleted test method with its deleted subject or surviving cover.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v32 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, prints `0`, and its negative control still prints `0`; the supplementary v23 `CR-03` replay above prints exactly `refusals: []`.

#### Edge cases
- An executor that declares a card `FAILED` and delivers nothing is still refused, as `DELEGATED_NO_DELIVERY` (IMPL-5 states the single rule).
- A `close.json` written before this change, with a `remeasured_failures` key, is still readable by `_admit_delegated_run`'s prior-receipt fallback.
- The fix stage's `Fixed-by` commits still pass `DELEGATED_COMMIT_ATTRIBUTION`.

#### Test scenarios
- **Unit:** `_close_agent` over a fixture whose executor return declares `IMPL-9: FAILED`, with only `Executed-by` commits and a passing table, returns a receipt naming `IMPL-9` and an empty refusal list.
- **Integration:** `wave_driver.py close <wave> <run>` over the delegated close fixture with that executor return exits 0, and `close.json` has no `remeasured_failures` key.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-5, IMPL-6

### IMPL-5: Delete the per-card shape refusals over the integrator table

**Source:** `docs/audits/pragmatic-review-report-v32.md#CR-03`
**Severity/Priority:** ❌ crit.
**Workstream:** A — Delegated close and admission
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5818 tests in 2638.9s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c45f3d089157d8010d25970312e36663506f1ca4` (the part-2 round's final close, `close-round --final` of run `p2-attempt1-wave1d`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p2-attempt1-wave1d/close-round/full-gate.log`, SHA-256 `27d34a5ecc0d774eda795a8df44920205c57f424d3fbc30bf066f66674e35183`); after it `8b79dc21` changed `tools/round_close.py` and added one test each to `tests/test_round_close.py` and `tests/test_delivery_flow_e2e.py`, `d0695b19` changed `references/report-draft-preflight.md` and `tools/protected_runtime_record.py`, and every other later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`_close_agent` judges the shape of the delegated integrator's table card by card. It raises `lacks named tests/readings`, `DELEGATED_MEASURED_AT` (two sites), `DELEGATED_CONTROL_ROW`, a malformed measure-only declaration, `share commit` and `has no executor-attributed card commit`, and `_table_rows` raises `DELEGATED_INTEGRATION_ROW` on a row without seven cells. `CLAUDE.md`'s `## Delegated execution` rule already says a delegated runtime's returned values are a claim set, not evidence. The readings of record still run at the integrated head: the final full gate, `final_readings` and the protected verifier. v32 records only false refusals from these checks (its Recorded justification cell). Commit attribution (`DELEGATED_COMMIT_ATTRIBUTION`), `DELEGATED_NO_DELIVERY` and the parsed table kept as display stay.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `grep -c -e DELEGATED_MEASURED_AT -e DELEGATED_CONTROL_ROW -e DELEGATED_INTEGRATION_ROW -e 'lacks named tests/readings' -e 'share commit' -e 'no executor-attributed card commit' tools/workflow_codex.py`; proxy: the six refusal strings, one per line that raises them; negative control: the same command on `tools/wave_driver.py` → `0`

`docs/audits/pragmatic-review-report-v32.md#CR-03` — From the toolkit repository root: `grep -c -e DELEGATED_MEASURED_AT -e DELEGATED_CONTROL_ROW -e DELEGATED_INTEGRATION_ROW -e 'lacks named tests/readings' -e 'share commit' -e 'no executor-attributed card commit' tools/workflow_codex.py`; proxy: the six refusal strings, one per line that raises them; negative control, re-executed at verification: the same command on `tools/wave_driver.py` → `0`.

Value at emission: `7` (`R32/13`)

Re-run at the planning base `038f2bd4`: `7`; the negative control prints `0`.

#### What to do

1. In `_table_rows`, skip a row whose cell count is not seven instead of raising; keep the pipe unescape (`008f4e06`'s recorded cause).
2. In `_close_agent`, delete what remains of the per-card loop: the `lacks named tests/readings` check, the malformed measure-only check, both `DELEGATED_MEASURED_AT` sites and `DELEGATED_CONTROL_ROW`. Also delete the `share commit` refusal in the attribution loop and the `has no executor-attributed card commit` loop. Keep the parsed table only for IMPL-3's workstream sweep judgement and as `remeasurement_table` in the receipt.
3. Keep one no-delivery rule, on the executor's own final block. Refuse `DELEGATED_NO_DELIVERY` when the executor delivered no path and `_all_measure_only` does not mark every card measure-only, with no failed-card exemption. Delete the later table-based no-delivery block and its preserved-errors detail. Keep `DELEGATED_COMMIT_ATTRIBUTION`, `DELEGATED_CARD_ID`, `DELEGATED_RETURN_INCOMPLETE` and the absent-table refusal.
4. In `stages`, delete the integrator-brief sentence "Close refuses a card without an executor-attributed commit unless it is declared measure-only." and the clause ", and close refuses a card that lacks either". Keep the table format and the instructions to write the rows.
5. In `references/implementation-report-authorship.md`, delete the sentence "Shared executor `Executed-by` commits remain refused." that IMPL-4 left.
6. Tests. Delete `IntegrationTableAndCloseTests.test_close_preserves_shared_executed_by_commit_refusal` (`tests/test_delegated_pipeline_integrity.py`); `WorkflowCodexTests.test_the_card_commit_refusal_names_the_cards_sharing_a_commit` and `WorkflowCodexTests.test_close_refuses_a_card_with_no_executor_attributed_commit` (`tests/test_workflow_codex.py`); and `DelegatedCardAdmissionTests.test_executor_commit_naming_two_cards_is_refused_as_shared` (`tests/test_workflow_codex_reports.py`). Reduce four tests to the halves that survive: `test_table_rows_unescape_pipes_and_reject_wrong_cell_counts_by_row` keeps the unescape and skips a wrong-count row; `test_no_test_owed_admits_documentation_card_and_requires_reason_and_reading` keeps the admission; `test_close_requires_per_card_remeasurement_and_attributed_commits` keeps attribution; `test_no_delivery_refusals_keep_mixed_malformed_and_failed_rules` keeps the executor-block no-delivery refusal. Add one test: a table holding a malformed row, a row measured outside `base..HEAD` and an executor commit naming two cards admits the workstream whose attribution and sweep row hold.
7. Do not add a shape check elsewhere and do not move these refusals into `collect`.

Follow the pattern in: v32 `CR-03`'s Proposed subtraction cell; `R32/12-spans.txt` for the spans.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/workflow_codex.py`, `references/implementation-report-authorship.md`, `tests/test_workflow_codex.py`, `tests/test_workflow_codex_reports.py`, `tests/test_delegated_pipeline_integrity.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows a workstream with a malformed table row, a row measured outside `base..HEAD` and one executor commit naming two cards is admitted when its attribution and sweep row hold; it fails against the guide's base.
- [ ] A test shows a commit with no or two attribution lines still refuses `DELEGATED_COMMIT_ATTRIBUTION`, and an executor that delivered nothing without marking every card measure-only still refuses `DELEGATED_NO_DELIVERY`.
- [ ] `grep -ci 'shared executor' references/implementation-report-authorship.md` prints `0` (it prints `1` at the planning base).
- [ ] `tests.test_workflow_codex`, `tests.test_workflow_codex_reports` and `tests.test_delegated_pipeline_integrity` pass at the round's result commit; the implementation report names each deleted test method with its deleted subject or surviving cover.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v32 `CR-03`'s reading, run from the toolkit repository root at the round's result commit, prints `0`, and its negative control on `tools/wave_driver.py` still prints `0`.

#### Edge cases
- An all-measure-only executor return with no delivery is admitted and recorded as at the base (`test_no_delivery_all_measure_only_is_admitted_and_recorded`).
- A negative-control row measured at the base no longer has a refusal to escape; the admission test for it (`test_close_admits_a_negative_control_measured_at_base`) still passes.
- `close.json`'s `remeasurement_table` still holds the integrator's table verbatim for display.

#### Test scenarios
- **Unit:** `_table_rows("| a | b |\n| IMPL-1 | test | cmd | 0 | ok | c | m |")` returns the one seven-cell row instead of raising.
- **Integration:** `close_receipts` over the mixed-shape fixture returns one admitted receipt and no refusal.

#### Dependencies
- Blocked by: IMPL-3, IMPL-4
- Blocks: IMPL-6

### IMPL-6: Delete per-card partial admission: a workstream is admitted whole or refused whole

**Source:** `docs/audits/pragmatic-review-report-v32.md#CR-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Delegated close and admission
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5818 tests in 2638.9s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c45f3d089157d8010d25970312e36663506f1ca4` (the part-2 round's final close, `close-round --final` of run `p2-attempt1-wave1d`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p2-attempt1-wave1d/close-round/full-gate.log`, SHA-256 `27d34a5ecc0d774eda795a8df44920205c57f424d3fbc30bf066f66674e35183`); after it `8b79dc21` changed `tools/round_close.py` and added one test each to `tests/test_round_close.py` and `tests/test_delivery_flow_e2e.py`, `d0695b19` changed `references/report-draft-preflight.md` and `tools/protected_runtime_record.py`, and every other later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

Per-card partial admission exists to contain per-card refusals. The "Admit a Git prefix" fixpoint refuses every later card with `follows refused`, `if card_errors:` filters the table, commits and `delivery_paths`, and `wave_driver.close` derives `.admitted.json` captures at each prefix's last commit (`admitted_heads`). Once IMPL-3, IMPL-4 and IMPL-5 land, no per-card refusal remains. The remaining refusals (attribution, no delivery, incomplete return, a failing sweep at the final commit, a stage-record mismatch) are per workstream, and whole-workstream refusal is already supported (`close_receipts`; 16.8.0's wholly refused workstream). The mechanism's own measured harms are in v32 `CR-04`'s Price cell. One example: part 1's `attempt1-wave2` integrated IMPL-4 and IMPL-8 without their fix, and HEAD went red. The reclaim fallback then restores only complete receipts.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `grep -c 'follows refused' tools/workflow_codex.py`; proxy: the refusal string the prefix fixpoint emits; negative control: `grep -c 'follows refused' tools/round_close.py` → `0`

`docs/audits/pragmatic-review-report-v32.md#CR-04` — From the toolkit repository root: `grep -c 'follows refused' tools/workflow_codex.py`; proxy: the refusal string the prefix fixpoint emits; negative control, re-executed at verification: `grep -c 'follows refused' tools/round_close.py` → `0`.

Value at emission: `1` (`R32/13`)

Re-run at the planning base `038f2bd4`: `1`; the negative control prints `0`.

The card's own production reading, the integrated effect of IMPL-3 to IMPL-6 on part 2's real wave (v32 `CR-01` + `CR-02` replay design, `R32/10-replay-close-agent.txt`), from the toolkit repository root:

`python3 -B -c "import json,sys; sys.path.insert(0,'.'); from tools import workflow_codex as w; agent=next(a for a in json.load(open(sys.argv[1]))['agents'] if a.get('name')=='Agent 1'); r,f=w._close_agent(agent); print('admitted:', len({c for x in (r or {}).get('commits',[]) for c in w._record_cards(x)}), 'refused:', sorted(x['cards'][0] for x in f))" /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p2-attempt1-wave1/launch-input.json`

At `038f2bd4` it printed `admitted: 8 refused: ['IMPL-13', 'IMPL-15', 'IMPL-16', 'IMPL-3', 'IMPL-4', 'IMPL-5', 'IMPL-8']`. With v32's measured CR-01 + CR-02 patch applied in memory it printed `admitted: 15 refused: []` at planning.

#### What to do

1. In `_close_agent`, delete the "Admit a Git prefix" fixpoint and the `if card_errors:` filtering of the table, the commit records and `delivery_paths`, and with them `card_errors`. Every refusal that remains raises, and `close_receipts` records it for the whole workstream with all its cards. Keep `_close_agent(agent)` callable with one argument and returning `(receipt, refusals)`, with `refusals` empty; v23 `CR-03`'s reading and the production reading above call it that way.
2. In `tools/wave_driver.py` `close`, delete the `admitted_heads` derivation and the `.admitted.json` captures, so collect takes each writer's own capture. Keep `_admit_delegated_run`'s prior-receipt fallback after reclaim and `close_round_admission`'s `partial`/`refused` projection, both per workstream.
3. Tests. Delete `DelegatedCardAdmissionTests.test_first_refused_commit_refuses_every_later_card_commit` and `DelegatedCardAdmissionTests.test_close_receipts_admits_ok_card_and_refuses_only_failed_card` (`tests/test_workflow_codex_reports.py`), and `DelegatedAndSiblingCloseTests.test_partial_admission_collects_each_writer_at_its_last_admitted_commit` (`tests/test_wave_driver.py`). Keep the workstream-level tests passing: `test_close_persists_partial_admission_and_integrates_only_accepted_receipts`, `test_wholly_refused_workstream_is_not_selected_for_collect`, `test_close_reuses_an_admitted_receipt_after_its_worktree_is_reclaimed`, `WorkflowCodexTests.test_one_refused_workstream_keeps_its_siblings_receipts` and e2e `test_refused_workstream`. Add a test that a workstream whose sweep row at its final commit exits 1 is refused with every card listed, writes no `.admitted.json`, and leaves a sibling workstream admitted (close status `partial`).
4. Do not teach `--cards` to narrow the admission status; v32 dropped that as an addition.

Follow the pattern in: v32 `CR-04`'s Proposed subtraction cell.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/workflow_codex.py`, `tools/wave_driver.py`, `tests/test_workflow_codex_reports.py`, `tests/test_workflow_codex.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows a workstream with one failing condition is refused whole, every card listed, no `.admitted.json` written, and a sibling workstream admitted with close status `partial`; it fails against the guide's base.
- [ ] `git grep -n -w -e admitted_heads -e card_errors -- tools/workflow_codex.py tools/wave_driver.py` and `git grep -n -F .admitted.json -- tools` print nothing at the round's result commit.
- [ ] `tests.test_workflow_codex_reports`, `tests.test_workflow_codex`, `tests.test_wave_driver.DelegatedAndSiblingCloseTests`, `tests.test_wave_driver.CloseRoundTests` and `tests.test_delivery_flow_e2e` pass at the round's result commit; the implementation report names each deleted test method with its deleted subject or surviving cover.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v32 `CR-04`'s reading, run from the toolkit repository root at the round's result commit, prints `0`, and its negative control still prints `0`; the card's production reading above prints exactly `admitted: 15 refused: []`.

#### Edge cases
- A close rerun after reclaim, whose worktree is gone, restores a prior complete receipt and can no longer drop a card's refusal: no partial receipt exists to restore.
- A wave whose every delegated workstream is refused still stops before integration (`test_all_refused_delegated_workstreams_stop_before_integration`).
- `close.json`'s `partial_result.status` is `partial` only when a whole workstream is refused beside an admitted one.

#### Test scenarios
- **Unit:** `close_receipts` over two workstreams, one with a failing sweep row at its final commit, returns one receipt and one refusal naming every card of the refused workstream.
- **Integration:** `wave_driver.py close` over the two-agent delegated fixture with that refusal integrates only the admitted workstream's commits and its collect step reads the writers' own captures.

#### Dependencies
- Blocked by: IMPL-3, IMPL-4, IMPL-5
- Blocks: nothing

### IMPL-7: A partial admission no longer stops `close-round --final` before its gates

**Source:** `docs/audits/pragmatic-review-report-v32.md#CR-05`
**Severity/Priority:** 💡 low
**Workstream:** A — Delegated close and admission
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5818 tests in 2638.9s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c45f3d089157d8010d25970312e36663506f1ca4` (the part-2 round's final close, `close-round --final` of run `p2-attempt1-wave1d`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p2-attempt1-wave1d/close-round/full-gate.log`, SHA-256 `27d34a5ecc0d774eda795a8df44920205c57f424d3fbc30bf066f66674e35183`); after it `8b79dc21` changed `tools/round_close.py` and added one test each to `tests/test_round_close.py` and `tests/test_delivery_flow_e2e.py`, `d0695b19` changed `references/report-draft-preflight.md` and `tools/protected_runtime_record.py`, and every other later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`close_round`'s close step maps a `partial` close result to a failed step (`"failed" if result["status"] in {"partial", "refused"}`), so `--final` stops before `clone`, `full-gate`, `quality-gate` and `readings` on any partial admission, whatever `--cards` names. Part 2's closes 5 and 6 ended `close:partial admission` this way (v32 `CR-05` Price cell). OP-02 asked for a `partial` status and handover, not a stopped gate.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `grep -cF 'if result["status"] in {"partial", "refused"}' tools/wave_driver.py`; proxy: the literal condition that stops `--final` on a partial admission; negative control: the same command on `tools/round_close.py` → `0`

`docs/audits/pragmatic-review-report-v32.md#CR-05` — From the toolkit repository root: `grep -cF 'if result["status"] in {"partial", "refused"}' tools/wave_driver.py`; proxy: the literal condition that stops `--final` on a partial admission; negative control, re-executed at verification: the same command on `tools/round_close.py` → `0`.

Value at emission: `1` (`R32/13`)

Re-run at the planning base `038f2bd4`: `1`; the negative control prints `0`.

#### What to do

1. In `tools/wave_driver.py` `close_round`, make only a `refused` close result fail the close step. A `partial` result is recorded without stopping the step loop, and the integrated head is read for it as for `ok`, so `--final` goes on to `clone`, `full-gate` (or `target-gate`), `quality-gate` and `readings` at that head.
2. Keep `close_round_admission`'s status and handover projection: the close-round status stays `partial`, with the same exit status, the listed workstream refusals and the replaced-complete marker.
3. In `tests/test_wave_driver.py` `CloseRoundTests`, add a test: `close-round --final` with a `partial` close result runs `clone`, `full-gate`, `quality-gate` and `readings` in order and still reports `partial` with its handover refusals. A `refused` close result still stops at `close`. `test_close_round_handover_reports_partial_delegated_admission` and `test_close_round_handover_reports_all_refused_admission` pass unchanged.

Follow the pattern in: v32 `CR-05`'s Proposed subtraction cell.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A `CloseRoundTests` test shows `close-round --final` with a `partial` close result runs `clone`, `full-gate`, `quality-gate` and `readings` and reports `partial` with its handover refusals; it fails against the guide's base, where the run stops at `close`.
- [ ] A test shows a `refused` close result still stops `close-round --final` at `close`.
- [ ] `tests.test_wave_driver.CloseRoundTests` passes at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v32 `CR-05`'s reading, run from the toolkit repository root at the round's result commit, prints `0`, and its negative control still prints `0`.

#### Edge cases
- A non-final `close-round` with a `partial` result ends after `close` as every non-final close does, with status `partial`.
- A `partial` final close whose full gate fails reports the gate's failure and keeps the admission refusals in its handover.

#### Test scenarios
- **Unit:** with `close` patched to return a `partial` result carrying `integration_head`, `close-round --final` records the step names `close`, `clone`, `full-gate`, `quality-gate`, `readings`.
- **Integration:** the same run's handover lists `- Agent 2 (IMPL-2): fixture refusal` and its result status is `partial`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: One integration capture anchored at the wave base; the pre-integration capture is deleted

**Source:** `docs/audits/pragmatic-review-report-v32.md#CR-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Delegated close and admission
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5818 tests in 2638.9s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c45f3d089157d8010d25970312e36663506f1ca4` (the part-2 round's final close, `close-round --final` of run `p2-attempt1-wave1d`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p2-attempt1-wave1d/close-round/full-gate.log`, SHA-256 `27d34a5ecc0d774eda795a8df44920205c57f424d3fbc30bf066f66674e35183`); after it `8b79dc21` changed `tools/round_close.py` and added one test each to `tests/test_round_close.py` and `tests/test_delivery_flow_e2e.py`, `d0695b19` changed `references/report-draft-preflight.md` and `tools/protected_runtime_record.py`, and every other later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`round_close.integrate` writes a second capture, `capture-pre-integration.json` (owner `orchestrator:pre-integration-w{wave}-{head12}`), over `base..HEAD` before the picks, and `wave_driver.close` hands it to collect. On a rerun after HEAD moved, the integration capture was superseded and the pre-integration capture retaken over the whole wave, and collect refused an ownership overlap between the two orchestrator owners (v32 defect 3). Fix `8b79dc21` then added the `integrated` guard, which skips the capture once a writer is applied at HEAD. v32 probed the replacement on part 2's real run: one integration capture with `--expected-base` at the wave base, beside the writer captures, gives `collect` exit 0 and the wave gate exit 0, while the defect arm reproduces the overlap (`R32/07-probe-base-anchored-capture.json`, `R32/08-collect-*`, `R32/09-gate-*`). The overlap rule already admits one writer plus one integration owner on a path, and the integration owner's paths stay bounded by `integration_boundary`.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `grep -c 'pre-integration' tools/round_close.py`; proxy: the step names and file name of the second capture; negative control: `grep -c 'pre-integration' tools/round_evidence.py` → `0`

`docs/audits/pragmatic-review-report-v32.md#CR-06` — From the toolkit repository root: `grep -c 'pre-integration' tools/round_close.py`; proxy: the step names and file name of the second capture; negative control, re-executed at verification: `grep -c 'pre-integration' tools/round_evidence.py` → `0`.

Value at emission: `10` (`R32/13`)

Re-run at the planning base `038f2bd4`: `10` (after `8b79dc21`); the negative control prints `0`.

#### What to do

1. In `tools/round_close.py` `integrate`, delete the pre-integration branch: `pre_integration_capture`, `pre_integration_output`, the `integrated` guard `8b79dc21` added, the clone, checkout and capture steps, and the `pre_integration_capture` key of the result. Leave no `pre-integration` string in the file, docstrings and comments included. The integration capture keeps its expected base `capture_base or integration_base`.
2. In `tools/wave_driver.py` `close`, make the `integrate` step always pass `--capture-base <newest wave base>`. Delete the rerun's reading of the saved capture's `expected_base`, and delete the collect step's pickup of `capture-pre-integration.json`. Keep the supersede-and-retake rotation (`capture-integration.next.json`, `capture-integration.superseded-…`); with a fixed base it is idempotent. `_collection_expected_base` still reads the oldest common base.
3. Tests in `tests/test_round_close.py`: delete `RoundCloseIntegrateTests.test_integrate_at_the_wave_base_writes_no_pre_integration_capture` and `RoundCloseIntegrateTests.test_a_rerun_after_the_picks_writes_no_pre_integration_capture`, whose subject is the deleted branch. Add one test: `integrate --capture-base B`, run with HEAD one orchestrator commit past `B`, writes exactly one capture with expected base `B` that covers that commit and the picked writers, and a rerun writes no second capture.
4. Tests in `tests/test_wave_driver.py`: remove the stub toolkit's `capture-pre-integration.json` writer and every expected-file list that names it. Keep `CloseRoundTests.test_close_round_captures_orchestrator_commits_made_before_integration` by name (v30 `CR-02`'s `Read how`, owed by the deferred part-2 outcome) and adapt it to the single base-anchored integration capture: a lifecycle-only orchestrator commit after the wave base closes with no hand-made capture, and a code commit there still refuses by ownership unless `--integration-path`/`--integration-repair` name it. Add a test that a close rerun after HEAD moved retakes the integration capture at the same base and collect admits, with no ownership overlap (defect 3).
5. Run `tests.test_delivery_flow_e2e` once after the card's last edit. v32 did not probe a path claimed by three captures (two sequential writers plus integration), and that test covers the sequential flows.

Follow the pattern in: `R32/07-probe-base-anchored-capture.json` and `R32/09-probe-single-base.manifest.json`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/round_close.py`, `tools/wave_driver.py`, `tests/test_round_close.py`, `tests/test_wave_driver.py`, `tests/test_delivery_flow_e2e.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A `tests/test_round_close.py` test shows `integrate --capture-base B` with an orchestrator commit after `B` writes one capture with expected base `B` covering that commit and the writers, and a rerun adds none; it fails against the guide's base, which also writes `capture-pre-integration.json`.
- [ ] A `tests/test_wave_driver.py` test shows a close rerun after HEAD moved collects with exit 0 and no ownership overlap between orchestrator owners.
- [ ] `CloseRoundTests.test_close_round_captures_orchestrator_commits_made_before_integration` exists under that name and passes at the round's result commit.
- [ ] `git grep -n -e pre-integration -e pre_integration -- tools tests` prints nothing at the round's result commit.
- [ ] `tests.test_round_close`, `tests.test_wave_driver.CloseRoundTests`, `tests.test_wave_driver.DelegatedAndSiblingCloseTests`, `tests.test_wave_driver.SelfClosingWaveTests` and `tests.test_delivery_flow_e2e` pass at the round's result commit; the implementation report names each deleted test method with its deleted subject.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v32 `CR-06`'s reading, run from the toolkit repository root at the round's result commit, prints `0`, and its negative control still prints `0`.

#### Edge cases
- `integrate` with HEAD at the wave base writes the same single capture as before.
- `WAVE_DRIVER_RERUN` (a run prepared after this one integrated) still refuses the rerun, so a later run's commits never enter this wave's capture.
- A code path committed by the orchestrator between the base and integration still needs `--integration-path` and `--integration-repair`; the base-anchored capture widens no ownership.

#### Test scenarios
- **Unit:** `integrate(root=root, base=B, writers=[W], message_file=None, capture_base=B, capture_output=out, wave=1)` with one lifecycle commit after `B` returns a result without a `pre_integration_capture` key and writes only `out`, whose `expected_base` is `B`.
- **Integration:** `wave_driver.py close-round 1 <run>` rerun after a lifecycle commit moved HEAD exits 0 and its `collect.json` names one integration owner.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Both agents are `standard` and run through the Claude Workflow delegated pipeline on Codex `gpt-6-luna` at `max`, under the executor act `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06`. No card is `high`, so no wave mixes native and delegated writers. This round closes under the planning base's toolkit, which still applies the per-card admission prefix that IMPL-6 deletes. So within an agent the cards run in the listed order, smallest and surest first: in Agent 1, IMPL-7 (one condition) and IMPL-8 come before the IMPL-3 → IMPL-4 → IMPL-5 → IMPL-6 chain that the `Blocked by` edges order. The base toolkit judges the corpus-sweep row at the last card that is not measure-only, which is IMPL-6 in Agent 1 and IMPL-2 in Agent 2. An executor `FAILED` that only the Codex sandbox causes is admitted at this close through the base toolkit's existing `--remeasured-failure CARD=ARGV` route, which IMPL-4 deletes for later rounds. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — Agent 1 is one agent because `tools/workflow_codex.py` (IMPL-3, IMPL-4, IMPL-5, IMPL-6), `tools/wave_driver.py` and `tests/test_wave_driver.py` (IMPL-4, IMPL-6, IMPL-7, IMPL-8), `tests/test_workflow_codex_reports.py` (IMPL-3, IMPL-4, IMPL-5, IMPL-6) and `references/implementation-report-authorship.md` (IMPL-4, IMPL-5) are each changed by several of its cards; Agent 2 is one agent because `tests/test_runtime_execution_contract.py` is changed by IMPL-1 and IMPL-2
- Relation forced by: dependency — IMPL-5 follows IMPL-3 and IMPL-4, and IMPL-6 follows IMPL-3, IMPL-4 and IMPL-5 inside Agent 1 (IMPL-6's subject exists only after those removals)
- **Agent 1 — Workstream A: Delegated close and admission** — IMPL-7, IMPL-8, IMPL-3, IMPL-4, IMPL-5, IMPL-6 — files: `tools/workflow_codex.py`, `tools/wave_driver.py`, `tools/round_close.py`, `references/implementation-report-authorship.md`, `tests/test_workflow_codex.py`, `tests/test_workflow_codex_reports.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_wave_driver.py`, `tests/test_round_close.py`, `tests/test_delivery_flow_e2e.py` — complexity: L — reasoning: standard
- **Agent 2 — Workstream B: Wave relation 1** — IMPL-1, IMPL-2 — files: `tests/test_runtime_execution_contract.py`, `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`, `impl-guide/SKILL.md`, `CLAUDE.md` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 8 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests. Run a test class or method, or a fast module whole; never the whole suite. Concretely:
- IMPL-7: `python3 -m unittest tests.test_wave_driver.CloseRoundTests`.
- IMPL-8: `python3 -m unittest tests.test_round_close.RoundCloseIntegrateTests tests.test_wave_driver.CloseRoundTests tests.test_wave_driver.DelegatedAndSiblingCloseTests tests.test_wave_driver.SelfClosingWaveTests`; `tests.test_delivery_flow_e2e` once, after the card's last edit.
- IMPL-3: `python3 -m unittest tests.test_workflow_codex_reports tests.test_workflow_codex`.
- IMPL-4: `python3 -m unittest tests.test_workflow_codex_reports tests.test_delegated_pipeline_integrity tests.test_wave_driver.DelegatedAndSiblingCloseTests tests.test_wave_driver.SelfClosingWaveTests`; `tests.test_delivery_flow_e2e` once, after the card's last edit.
- IMPL-5: `python3 -m unittest tests.test_workflow_codex tests.test_workflow_codex_reports tests.test_delegated_pipeline_integrity`.
- IMPL-6: `python3 -m unittest tests.test_workflow_codex_reports tests.test_workflow_codex tests.test_wave_driver.DelegatedAndSiblingCloseTests tests.test_wave_driver.CloseRoundTests`; `tests.test_delivery_flow_e2e` once, after the card's last edit; then the card's production reading.
- IMPL-1: `python3 -m unittest tests.test_runtime_execution_contract.WaveAxisRelationTests tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_every_post_rule_guide_stays_inside_its_content_reader_ceilings`.
- IMPL-2: `python3 -m unittest tests.test_runtime_execution_contract.WaveAxisRelationTests tests.test_version_consistency tests.test_lightweight_contract`.

Runs and integration:
- The run is named `c19p3-w1`. It is prepared with `--executor-choice docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06 --cycle-invocation claude-code:1258f657-43fe-4670-8028-1e2563a71196 --orchestrator-runtime claude-code`. The final integration owner is `orchestrator:integration-final`.
- This guide has one wave, so its only close is `close-round --final`.
- After the wave's writers are integrated and before the official gates run, the integration owner re-records the context figures IMPL-2 moves in `impl-guide/SKILL.md` (`delivery` family). The first pass is `python3 tools/context_budget_rerecord.py apply --advance-provenance --allow-handover` and the second is `python3 tools/context_budget_rerecord.py apply --advance-provenance`, as separate commits, per `CLAUDE.md`'s gotcha. Its outputs (`tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`) are the integration writer's owned set (`start-impl/SKILL.md`). `CLAUDE.md` is also Agent 2's (IMPL-2), and collect admits one writer plus one integration owner on a path; pass `--integration-path`/`--integration-repair` for any output the integration boundary does not already admit. Until then, a `tests.test_skill_behaviour` failure that names only recorded context figures is expected.
- The orchestrator then runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock, with `ASYSTENT_REPRO_ROOT` set to the frozen clone `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/asystent-frozen-9118d6c0`.
- `CLAUDE.md`'s current-state lines that this batch changes are updated at the release step, after `CLAUDE.md`'s readers run; only the wave-relation bullet changes in this round (IMPL-2).

## Handoff
- Source: `docs/audits/pragmatic-review-report-v31.md`, `docs/audits/pragmatic-review-report-v32.md`
- Scope: `docs/audits/pragmatic-review-report-v31.md#CR-01`, `docs/audits/pragmatic-review-report-v31.md#CR-02`, `docs/audits/pragmatic-review-report-v32.md#CR-01`, `docs/audits/pragmatic-review-report-v32.md#CR-02`, `docs/audits/pragmatic-review-report-v32.md#CR-03`, `docs/audits/pragmatic-review-report-v32.md#CR-04`, `docs/audits/pragmatic-review-report-v32.md#CR-05`, `docs/audits/pragmatic-review-report-v32.md#CR-06`
- State: `planned`
- Evidence: `uncommitted`; planned at `038f2bd4a6f5dfd6d34105c61ac24e5052188d87`, the Q-05/G-124 admission commit
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md`
