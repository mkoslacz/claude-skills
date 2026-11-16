# Implementation guide — 16.12.15: a committed `landed` row admits its delivery commit to a closing outcome's gap, the signer brief carries close-round's readings, and no test directory lands in the checkout status (pragmatic reviews v88 and v89)

**Toolkit version:** 16.12.14
**Source:** `docs/audits/pragmatic-review-report-v88.md`, `docs/audits/pragmatic-review-report-v89.md`
**Generated:** 2026-11-16 03:00 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v88-impl-guide-20261116-0235-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v88-impl-guide-20261116-0235.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261116-0235.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the 16.12.15 package. It covers two sources, in this root order:
- `docs/audits/pragmatic-review-report-v88.md`: `CR-02` (💡 low);
- `docs/audits/pragmatic-review-report-v89.md`: `CR-01` (❌ crit.) and `CR-02` (⚠️ med.).

`docs/audits/operator-decisions-20261116-0230-16-12-15-scope.md#G-253` admits these three findings into one 16.12.15 package through the full route, at severity floor `low`, with the roots in that order and `CR-01` first, because the 16.12.14 second package's closing outcome waits for it. G-253 also keeps `CR-01`'s committed-corpus check and rules out an inline variant. v88 `CR-01` is not carded: `docs/audits/operator-decisions-20261116-0010-v88-cr01-landed.md#G-252` closed it `landed` on `0e7f76ea32a7901390cfe96e954c3cc9d1278589`, and v88's closing outcome re-reads that row.

The package stamp `0235` is the coordinator's run identity, shared with the parent cycle plan, which the coordinator writes after this guide. It is not a clock reading. This planner wrote this guide on 2026-11-16 from 02:01 CET.

The severity filter is `low`, the floor G-253 sets. All three findings clear it, and each gets one card:
- IMPL-1 plans v89 `CR-01`;
- IMPL-2 plans v88 `CR-02`;
- IMPL-3 plans v89 `CR-02`.

`python3 references/finding_guard.py open --root .` at the planning base lists 59 refs of 1,768 findings. The three planned refs are among them, each as `unplanned`. None of the other 56 is a recurrence of these subjects. Each ref's own finding row and expected-effects row was matched, case-insensitively, against the subjects' keywords (`measure/recurrence.py`). For `CR-01` the keywords were `append_gap`, `_outcome_collections_with_gaps`, `lifecycle gap`, `non-lifecycle`, `launch-outcome`, `landed`, `delivery commit`, `inline-repair`, `trailer` and `closing outcome`. For v89 `CR-02` they were `report_kit`, `report-kit`, `required-readings`, `required_readings`, `signer brief`, `signer` and `verbatim`. For v88 `CR-02` they were `temporarydirectory`, `dir=root`, `tests/tmp`, `checkout status`, `workflow-fixture`, `provision_kind`, `work root`, `teardown` and `git status`. Eight rows matched, each on a generic word:
- `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01` matched `closing outcome`. It is the terminal owner's `_subject` refusing a derived stall.
- Six outcome-review EFFs matched `landed` or `verbatim` as plain words, each saying an effect landed or a reading was carried verbatim: `…learning-ingest-20260901-0002.md#EFF-01`, `…phase-machine-standalone-continuation-20260831-1832.md#EFF-01`, `…report-commit-grammar-20260831-1906.md#EFF-01`, `…round-21-package-20260908-1655.md#EFF-03`, `…round-25-package-20260910-0746.md#EFF-01` and `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-02`.
- `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-28` matched `verbatim`. It names two dangling navigation pointers.

Before they became cards, the three subjects' lineage was walked through every finding row in `docs/audits/` and `docs/impl-guides/` that names one of their symbols (`measure/lineage.py`). The convergence gate does not fire on any of them, because no attempted cycle failed to land:
- **`CR-01`, the outcome gap.** `docs/audits/pragmatic-review-report-v37.md#CR-02` narrowed `append_gap`'s refusal to admit trailered inline-repair commits. `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md#IMPL-7` was `verified` by `…-v38-impl-guide-20261101-0950-verify-report-20261101-2325.md` and again by `…-verify-report-20261102-0810.md`. Converged, on another admitted shape. `docs/audits/pragmatic-review-report-v67.md#CR-01` (the `decision_closed` target-subset path) became `docs/impl-guides/pragmatic-review-report-v67-impl-guide-20261105-1430.md#IMPL-1`, `verified` by `…-v67-impl-guide-20261105-1430-verify-report-20261105-1805.md`. Converged, and its reason for refusing release commits stands. No cycle has carded a `landed` delivery commit in the gap. Attempted count 0.
- **v89 `CR-02`, the signer brief.** `docs/audits/pragmatic-review-report-v25.md#CR-02` (the brief keeps the drafter record) became `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830.md#IMPL-8`, `verified` by `…-v23-impl-guide-20261028-0830-verify-report-20261028-1951.md`. `docs/audits/pragmatic-review-report-v50.md#CR-01` (the brief pins `mechanical-report-v1`) became `docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130.md#IMPL-1`, `verified` by `…-v50-impl-guide-20261104-0130-verify-report-20261104-0830.md`. Both converged on other sentences of the same brief. The rows naming `required-readings.json` (`…-delegation-readiness-and-cost.md#OP-38`, `…-self-closing-delivery-and-consumer-routes.md#OP-05`, `pragmatic-review-report-v20.md#CR-01`, `pragmatic-review-report-v5.md#CR-05`, `pragmatic-review-report-v7.md#CR-02`, `#CR-04` and three verification IVs) are about how close-round produces and parses the readings, never about the brief carrying them. Attempted count 0.
- **v88 `CR-02`, the test directories.** `docs/audits/pragmatic-review-report-v55.md#CR-02` moved the delivery-flow module's own fixtures to the work root. `docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215.md#IMPL-6` was `verified` by `…-v53-impl-guide-20261104-1215-verify-report-20261105-0005.md`. `docs/audits/pragmatic-review-report-v88.md#CR-01` moved `DelegatedRunFixture`'s records root, closed `landed` by G-252. Both converged, on other sites. Attempted count 0.

The paperwork gate does not fire either. The last cycle on each subject changed a tool or a test: `0e7f76ea` changed `tests/test_workflow_codex.py`, the v67 round changed `tools/wave_driver.py`, and the v50 round changed `tools/report_kit.py`.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. No card waits for an operator decision.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany". Each card's Definition of Done therefore ends in a production effect:
- IMPL-1: the v89 review brief's `launch-outcome` command for the 16.12.14 second package, pinned at `5b76a876b25137b9550e10afdd5cc7b2ed5145ef`, runs all ten steps. It refuses at the planning base.
- IMPL-2: the delivery-flow teardown's own comparison no longer sees the whole-test site's directory.
- IMPL-3: this round's own `report-kit` signer brief carries this round's close-round readings verbatim.

Planning base and evidence:
- The planning base is `ff44f4e154340f3dbab65f3f7771a2cb1edbd4e7`, the commit of G-253. v89's `Review moment` names `0c1d04eb`, and v88's names `5b76a876`. `git diff --stat 5b76a876 ff44f4e1` over the six Scope files is empty, and between `0c1d04eb` and the planning base nothing under `tools/`, `tests/` or `references/` changed.
- Every planning reading ran at the planning base, in shared clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c28-next-20261114/v89plan/`:
  - `clone` is the staged-gate clone, left in place.
  - `probe` is a second clone of the same base holding the planned bytes, and `root-5b76` and `target-5b76` are two clones at `5b76a876`. They are scratch for the readings, and each reading's result is recorded here and under `measure/`.
  - The planned bytes are saved as `measure/planned.diff`, SHA-256 `b6ab46ce9cb18ad8ee732742a16fc7281e28b1e17543e583f75a0c6fd2bf9b11`, six files, `+298/−22`, and `git apply --check` exits 0 for it at the planning base. They are planning evidence, not a deliverable.
  - The planning scripts are under `measure/`, and each states in its docstring what it measures: `recurrence.py` (SHA-256 `ec73f9d7028f14296496f3a514c9b48419ef48a1db441195f3f4e20367deb4c2`), `lineage.py` (`6d1c201d2909a26e7e07576bbdc49ccd8d25e9313aab17577cd269d8163041bb`), `sites.py` (`19577bfd7dc359e14ee32df5224cb04013ef76af00fca025eacf365b17cee587`), `extract_readhow.py` (`6fa26e7646f5b303ba3d777560bf54c63990b8667704968d83f7ca5549a98bbb`), `candidates.py` (`94088af293a30be32fa4d8e100f55dd2c5f8bebcfcfd1390ff915f293bc89c20`), `whoreads.py` (`68151207d659bf961b3d6ad617cb92af3922380d2cdb4f8ad7c344b7d693fe6c`), `sweeps.py` (`b9b92ac8987fe432519bcafb72f26ddf928e0e31833abd3cad206c7b9126d057`) and `mutate.py` (`35ba1512d49646a8c0681a5ba91d09ab3789f638a848ff3f68f84f857cd6f634`).
  - `measure/readhow-v88-CR-02.sh`, `readhow-v89-CR-01.sh` and `readhow-v89-CR-02.sh` hold the three source cells' commands, extracted from the reports' tables by `extract_readhow.py`, not retyped. `measure/lead-cr01-production.sh` (`34583648ca91d58bb94847039affd593bef8b14b73fc441abaeebaee84e245f5`), `lead-v88-teardown.sh` (`f86919cfc23d4bf0faaeae217b87f5d3c4832c0b5f0efcacccf5c55d72dd3e2a`) and `brief-readings-v85.sh` (`4d6a3d0275892aec6a78f593989bd156c96c7dc5a2707befcfcbfafc09336604`) hold this guide's three new readings, each run verbatim.
  - The toolkit read `16.12.14` from `version.txt`, and that is the version recorded above.
- The prototype is evidence for planning, not a deliverable. It is `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c28-next-20261114/v89/fix.patch`, SHA-256 `30c84bae74591c81a4cff29ff6a33fe931c8939b9b3648041612deb976439682`, `+139/−1` in four files, and `git apply --check` exits 0 for it at the planning base. Beside it are `test.log` (SHA-256 `1e6ea9ea17f3b22af8df87449c385006e8a9cc784119b1500bf7df394a0d1f99`) and the reviewer's brief `brief.md` (`3b007873412633e7ff458acdb1c2220a33e59d8321993b58a442a87c51bc05dd`). v88 `CR-02` has no prototype. IMPL-1 keeps the prototype's change and adds one filter, one test and a Handoff to its test's decision report (`## Triage notes`). IMPL-3 keeps it and strengthens its test.
- The whole-tree baseline is the 16.12.14 release gate, `Ran 6021 tests in 3041.6s across 124 modules (0 failed)`, run by `python3 tools/concurrent_test_run.py` at `5e86b09f94ed4e482c16d1823e7871c1b22b78e6`. `~/.local/state/plumbrule/gate-timings.jsonl` holds 124 module rows at that commit, 6,021 tests in all, none exiting non-zero.
  - `python3 tools/round_evidence.py gate-reuse --root . --measured 5e86b09f94ed4e482c16d1823e7871c1b22b78e6 --head ff44f4e154340f3dbab65f3f7771a2cb1edbd4e7` exits 1 with `"reusable": false` and six changed gate inputs: `CHANGELOG.md`, `CLAUDE.md`, `docs/audits/operator-decisions-20261116-0230-16-12-15-scope.md`, `docs/audits/outcome-review-pragmatic-review-report-v85-20261116-0119.md`, `docs/audits/pragmatic-review-report-v89.md` and `version.txt`. So no run is reused. The baseline sizes the run, and the round's own integrated whole-tree run, at its result commit, is its measurement.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261116-0230-16-12-15-scope.md#G-253`: the three findings form one 16.12.15 package through the full route: guide, wave, close-round, verification and closing outcomes. The floor is `low`, the roots run v88 then v89, and `CR-01` goes first. There is no inline variant of `CR-01`, and its committed-corpus check stays.
- `docs/audits/operator-decisions-20261116-0010-v88-cr01-landed.md#G-252`: v88 `CR-01` landed inline at `0e7f76ea`, and v88 `CR-02` was queued for this version.
- `docs/audits/operator-decisions-20261115-2236-v86-iv01-landed.md#G-251`: the committed `landed` row that names `e43e3044d2b16d842cf2085235b5f3510f93eb37`. IMPL-1's production reading admits that commit.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository, whose toolkit history predates that inventory. No card creates a module.

The sources' operator questions: v88 and v89 each record `None`.

Choices the sources left to the planner, taken here and not operator decisions:
- **IMPL-1 reads `landed` tokens from active reports only, as the source's own rule requires and its prototype does not.** v89 states the admitted shape as a row "that survives the guard's `analyze`". `analyze` checks decision rows only for active artifacts, those with all five Handoff fields (`references/finding_guard.py`, `active = [artifact for artifact in artifacts if artifact.active]`). There it strips conflicting, unresolved and out-of-bound rows. The canonical reader `round_close._decisions_by_identity` therefore skips any artifact that is `not artifact.active`. The prototype reads `artifact.landed` from every artifact, so a row in a Markdown file without a complete Handoff admits its commit unchecked. Measured with the prototype applied:
  - a committed decision report without a `## Handoff`, naming a trailered fix beyond the inline bound, admitted the gap (`WaveDriverError not raised`), and so did the same report naming an untrailered fix;
  - the prototype's own positive test passes only because its decision report has no Handoff: with the active filter alone it errors `WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: pkg/mod.py`;
  - with the filter added (`+24/−1` in `tools/wave_driver.py`) and a complete Handoff in the test's decision report, every case below behaves as v89 states;
  - IMPL-1's production reading still runs all ten steps, because G-251's report carries a complete Handoff.
- **One refusal test with four cases.** The prototype adds one positive test. G-253 keeps the committed-corpus check, and v89 states that only a row surviving `analyze` admits a commit and that the trailer route runs on the commits that remain. So IMPL-1 adds `test_launch_outcome_refuses_a_gap_commit_no_admitted_landed_row_names`. Each case is a beyond-bound fix that a `landed` row names: `stripped` (trailered, so the guard strips the row), `handoffless` (the row's report has no Handoff), `mixed` (the named fix plus an untrailered `src/unowned.py` commit no row names) and `uncommitted` (the row's report is untracked). With the planned tests, `measure/mutate.py` removed one mechanism at a time (`measure/mutations.log`). Each removal reddened exactly one case:
  - the planning base's `tools/wave_driver.py`: the positive test errors, and the refusal test fails at `[uncommitted]`;
  - no active filter, which is the prototype: `[handoffless]`;
  - no `ref in artifact.decisions` filter: `[stripped]`;
  - no committed-corpus check: `[uncommitted]`;
  - the trailer loop skipped once any commit is named: `[mixed]`.
- **IMPL-3's test pins the section's place and its digest.** Its rows gain a third reading whose result holds a placeholder-shaped token, `{STEP} (exit 1)`. The test also asserts that `signer-brief.sha256` holds the SHA-256 of the brief that carries the section. With the section moved before the unfilled-placeholder check, the test errors `report-kit: generated brief has an unfilled placeholder`. With the planning base's `tools/report_kit.py` it fails, `Lists differ`, the brief yielding `[]`.
- **IMPL-2 adds a reading of the real reader.** v88 `CR-02`'s cell counts the literal, which is a declared proxy. IMPL-2's second lead runs the delivery-flow teardown's own `git status --porcelain` and `_new_status_lines` over `SelfClosingWaveTests.setUp`'s directory, the one site that lasts a whole test, as G-252's row does for `DelegatedRunFixture`. It prints `1` at the planning base and `0` with the planned bytes. The 18 `with`-block sites stay pinned by the count and by their tests.
- **IMPL-1's production reading is a final-close lead.** It clones the toolkit twice at `5b76a876` under the toolkit's own work root. It runs `wave_driver.py launch-outcome` over the v86 package's four collections in the records root, with `--out` inside its temporary directory, and removes that directory. Over its three planning runs, the records root's whole listing of 52,451 files, with sizes and modification times, stayed identical (`measure/records-before.txt`, `measure/records-after.txt`, `measure/records-now.txt`). It took 146 s at the planning base and 192 s and 239 s with planned bytes. `close-round`'s readings step refreshes the Claude model cache before running readings when it is inside its launch margin, which `launch-outcome` needs.
- **IMPL-3's production effect is read on this round's own kit.** The reading compares the `text` fences of the round's signer brief with the final run's `close-round/required-readings.json`. It cannot run at planning, because neither file exists yet. Over the 16.12.14 v85 round's kit it prints `5 False`: five readings, and a brief with no fences.
- **Tiers.** All three cards are `standard`:
  - IMPL-1 is not `high`. No card on its subject recorded `failed` or `partial`, and narrowing one refusal by one admitted shape is no contract rewrite across modules. It is not `economy` either, because it changes the admission of a closing outcome's lifecycle gap and must match the canonical decision reader.
  - IMPL-2 qualifies for `economy` on size: 19 sites in three test files. It shares Agent 1 with IMPL-1, though, and an agent carries one tier. Under X-10 `economy` and `standard` launch the same Codex Luna writer, so `standard` costs nothing and avoids a resolved mixed bundle.
  - IMPL-3 is `standard`. It is the default for a brief a signer and its check consume.
  - ❌, ⚠️ and 💡 severity select no tier.
- **One wave, two agents.** IMPL-1 and IMPL-2 both edit `tests/test_wave_driver_2.py`, so they are one component and share Agent 1, IMPL-1 first as G-253 orders. IMPL-3 owns disjoint files, so Agent 2 runs beside it.
- **The four wave relations, derived.** Relations 1, 2 and 4 do not hold: no card records a byte count over a sibling's files, none extends an artifact a sibling creates this round, and none removes anything. For relation 3, no value recorded elsewhere moves:
  - the context-budget one-liner, in its list form, prints `[]` for each of the six Scope files;
  - with the planned bytes, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`;
  - `python3 tools/skill_payload_budget.py` prints exactly the planning base's output (SHA-256 `e7d463603f8f7084d861f3059dfe4be95aa44feb4b773c3888dfb0db964cec8a` in both);
  - no file under `tests/fixtures/` names any of the six Scope files.
- **No claim conflicts.** IMPL-2's reading counts `dir=ROOT / "tests"` across every tracked test module, `tests/test_report_kit.py` included. IMPL-3's test builds its directories under its own `self.root`, and IMPL-1's under the fixture's, so neither adds the literal and the pair can share the wave.
- **Scope floor, derived.** The three Area cells are the numbers 6, 2 and 8, which name no path. The Location cells name `tools/wave_driver.py` with `tests/test_wave_driver_2.py`, `tools/report_kit.py` with `tests/test_report_kit.py`, and the three test modules of the 19 sites. `git grep` over `tests/*.py` finds `report_kit` named only in `tests/test_report_kit.py` and in `tests/test_round_close.py`'s `test_report_author_unwraps_report_kit_route_resolution`, which reads no `report_kit` byte. The whole-tree readers below read the Scope files' bytes, and none asserts the bytes the cards change, so none joins a Scope. Each is named in the Definition of Done that reads it.
- **Whole-tree readers, measured.** The 16.12.10 close failed on whole-tree reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`). So the classes that read the six Scope files were measured with the planned bytes, using `measure/whoreads.py` (v85's planner's script with this package's Scope). Each candidate test ran under an audit hook that records every `open` of a Scope file after the test's modules are imported. Class fixtures were attributed to themselves. A read made by a child process is not observed, and an import does not count as a read. `measure/candidates.py` finds 87 candidates: 70 whose body, or a helper it calls, enumerates `tools/`, `references/` or `tests/` modules, and 17 naming `wave_driver.py`. The census ran 23 of them, those whose subject is the tracked tool or test tree. Beside them it ran v85's measured readers with their classes and the eight sweeps of the next item, 47 tests in all, and all passed (`measure/whoreads-1.out`, 39 tests in 195.5 s; `measure/whoreads-2.out`, 8 tests in 50.3 s). The other 64 candidates enumerate lifecycle artifacts, Goal docs, instruction Markdown or fixture repositories, or drive `wave_driver.py` as behaviour tests the whole-tree gate runs. The 18 that read a Scope file passed again over the final test bytes (`measure/whoreads-3.out`, 215.8 s).
  - All six Scope files are read by `tests.test_round_evidence.ReceiptRoleCensusTests` (its `setUpClass`; 6 tests), `tests.test_concurrent_test_run.TimingLogTests.test_nothing_in_the_repository_reads_the_timing_log_back` and `tests.test_lifecycle_gate_dispatch.ReportReaderCensusTests.test_a_staged_report_a_whole_tree_report_reader_rejects_is_refused`.
  - The two tools are read by `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated`, `tests.test_finding_prefix_census.FindingPrefixCensusTests` and `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`.
  - The four test modules are read by `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`, `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`, `tests.test_lifecycle_gate_dispatch.CycleStateHookTests.test_the_targeted_selection_reaches_the_reader_each_measured_fix_broke`, `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`, `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`, `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`.
  - Read no Scope file: `tests.test_round_close.MechanicalReportDraftTests` (12 tests), `tests.test_concurrent_test_run.DiscoveryTests.test_it_collects_exactly_what_unittest_discover_would`, `tests.test_continuous_mode_contract.StepOwnershipTests.test_every_shipped_tool_is_claimed_by_a_step`, `tests.test_launch_preconditions.CardlessRungTests.test_protected_and_card_classes_refuse_naming_their_owners`, `tests.test_report_content_contract.CardResultReadingTests.test_the_round_23_dict_comprehension_requires_all_five_output_keys`, two `tests.test_runtime_execution_contract.RuntimeExecutionContractTests` tests, two `tests.test_lightweight_contract` inventory and path-ceiling tests, and the corpus sweeps of the next item.
- **Corpus sweep, derived.** The census covered the `corpus-sweep` declarations in the eleven reader modules that `GATE_COMMANDS` runs (`measure/sweeps.py`). Nine sweeps have bodies naming a tool, test or `.py` file. Only `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record` reads a Scope file, the four test modules, under the audit hook. The other eight opened none: five `tests.test_goal_loop_contract` sweeps, `tests.test_lightweight_contract.LightweightContractTests.test_no_skill_commits_through_a_plain_git_commit`, `tests.test_report_content_contract.ArtifactNamedSymbolResolutionTests.test_a_committed_artifacts_named_symbol_still_resolves_in_its_own_module` and `tests.test_runtime_execution_contract.ManagedProbeWorkspaceContractTests.test_active_instructions_expose_no_lower_level_probe_route`. No Scope file is a module that a gate command runs as a whole `markdown-*` reader, so no card carries a `**Gate reader:**` row.
- **A writer sandbox and the work root.** A delegated writer's checkout is a linked worktree (`wave_driver.py` cuts it with `git worktree add`). There `evidence_retention.provision_kind(ROOT, "scratch")` resolves to the primary checkout's work root, outside the worktree. The planned tests pass in that shape: in a linked worktree of the `probe` clone, IMPL-2's 51 tests read `Ran 51 tests`, `OK`, and its teardown lead `0`. A writer sandbox that refuses writes outside the worktree turns those tests into `[Errno 1] Operation not permitted` records. That is a pending check through `tools/writer_checks.py`, and the final close runs them.
- **`tests.test_launch_outcome_routes` runs in its own invocation.** Selected beside `tests.test_wave_driver_2` tests in one `python3 -m unittest` process, its fixture errors `TypeError: 'NoneType' object is not callable`. `tests.test_wave_driver` re-exports `LaunchOutcomeTests` with `getattr(_shard, "LaunchOutcomeTests", None)` at import, and the shard loaded first is mid-import. Run alone, `test_integration_capture_starts_after_the_derived_lifecycle_gap` reads `OK` at the planning base and with the planned bytes.
- **No consumer reading at planning.** This planner's brief forbids touching `/Users/botmateusz/workspaces/szallas-apps-master`. No card reads a consumer repository.

Source assumptions carried into the cards:
- IMPL-1: `analyze` resolves each active report's `landed` token with `git rev-parse --verify <token>^{commit}` and strips a row whose token does not resolve, so a surviving token of 7 to 40 hex characters prefixes exactly its commit. An inactive report's token is never resolved, which is one more reason IMPL-1 reads active reports only.
- IMPL-2: `provision_kind` writes the line `/.plumbrule/tmp.noindex/` into `info/exclude` of the common Git directory before it creates the directory, so the scratch root never appears unexcluded in `git status --porcelain`.
- IMPL-3: `report-author --role signer` checks the signed facts against the same `required-readings.json` (`REPORT_SIGNER_READINGS`, `report_preflight.required_readings_errors`). IMPL-3 feeds the signer those rows and leaves the check in place.

## Open at planning

- The coordinator writes the parent cycle plan `docs/impl-guides/review-cycle-delivery-20261116-0235.md` and this package's live ledger after this guide (`round_close.py ledger-init`). Neither exists at the planning base.
- If a commit changes a Scope file before the wave is prepared, the writer starts from the then-current HEAD and re-runs the card's readings before editing.
- The coordinator commits this package, and prepares its wave, only with no other wave, close-round or protected owner in flight. No commit lands between the wave's cut and its close.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`. This planning run's environment carries that same session id (`CLAUDE_CODE_SESSION_ID`). A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from the operator, or runs the agents natively at their tier.
- If an integrator stage commits nothing, `close-round` refuses at that agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
- The 16.12.14 second package's closing outcome is that cycle's own act, not this guide's. It can launch once IMPL-1's bytes are committed, pinned at `5b76a876` as IMPL-1's production reading is. Committed before this round's verification, its report is a changed gate input that stops the verifier reusing this round's whole-tree run. It also cannot land between this wave's cut and close, or between this round's protected verifier's start and its report commit. After this round's verification report is committed, it disturbs no evidence of this round.
- IMPL-1's production reading reads `records.noindex/c28-v86-w1/` and `records.noindex/c28-v86-w1b-native/` and the v86 ledger at `5b76a876`. Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c28-next-20261114` until this package's closing outcomes and the 16.12.14 second package's closing outcome are committed. Its `v89/` and `v89plan/` directories are this guide's planning evidence.
- A manual rerun of IMPL-1's production reading first runs `python3 tools/claude_models.py refresh` when the model cache is inside its 600 s launch margin. `close-round`'s readings step does this itself.
- At the baseline the slowest modules of the whole-tree gate ran `tests.test_report_content_contract_2` 949.6 s, `tests.test_report_content_contract` 861.4 s, `tests.test_report_content_contract_3` 839.7 s, `tests.test_terminal_owner` 663.3 s and `tests.test_delivery_flow_e2e_2` 659.6 s, against the 1,800 s module bound. A timeout under load is no card's failure. The gate owner reruns the whole-tree gate on a quiet host and records the timeout beside the rerun.
- `CLAUDE.md`'s current-state lines, `version.txt` (16.12.15) and `CHANGELOG.md` change at the one 16.12.15 release step, after every card is verified and `CLAUDE.md`'s readers run.
- This round's own `close-round --final` has no earlier collection, so it runs no `operator-acts` step. It runs the nine readings of the three cards in its clean clone.
- There are two closing outcomes, one per root, in root order: v88, then v89.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 56 refs `finding_guard.py open` lists at the planning base;
- v88 `CR-01`, closed `landed` by G-252, whose row v88's closing outcome re-reads;
- v89's subject 3, the `⚠️ high` IV Severity cell of the round-16 verification report, which v89 found unreachable and gave no finding;
- every `## Priced and kept` row of v88 and v89: the delivery-flow teardown comparison, `workflow_codex.durable`, the status-comparison test, the refusal of other untrailered commits, `_verification_iv_severities` and the signer-side readings check;
- every dropped additive recommendation of v88 and v89: a teardown allow-list, a shared scratch helper, a test asserting the records root is excluded, a `references/inline-repair.md` P1 sentence, a legacy severity mapping and a pre-filled facts skeleton.

So the round changes no file but its six Scope files. In particular it changes none of these: `tools/round_close.py`, `references/finding_guard.py`, `tools/evidence_retention.py`, `tools/workflow_codex.py`, `tools/report_preflight.py`, `references/inline-repair.md`, `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_workflow_codex.py`, `tests/test_launch_outcome_routes.py`, any `SKILL.md`, `CLAUDE.md`, anything under `tests/fixtures/`, `version.txt` and `CHANGELOG.md`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v89.md#CR-01` | `wave_driver.py launch-outcome` → `launch_outcome` → `_outcome_collections_with_gaps` → `append_gap`, which orders a closing outcome's collections and refuses a gap holding a non-lifecycle commit. Owned by IMPL-1, Agent 1 | v89 `CR-01` reading, IMPL-1's refusal test and its production reading over the 16.12.14 second package at `5b76a876` | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v88.md#CR-02` | The 19 `TemporaryDirectory` sites in `tests/test_workflow_codex_reports.py`, `tests/test_delegated_pipeline_integrity.py` and `tests/test_wave_driver_2.py`. Their reader is `DeliveryFlowFixture.tearDownClass`'s `git status --porcelain` and `_new_status_lines` in the whole-tree gate. Owned by IMPL-2, Agent 1 | v88 `CR-02` reading and IMPL-2's teardown reading | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v89.md#CR-02` | `round_close.py report-kit` → `report_kit.generate`, which writes the signer brief that `report-author --role signer` then checks against `close-round/required-readings.json`. Owned by IMPL-3, Agent 2 | v89 `CR-02` reading and this round's own signer brief | Orchestrator integration owner |

Every leg of each finding is code, from the route's entry to the observable. Three legs are not code. The v86 closing outcome's verdict belongs to that cycle's outcome owner, and IMPL-1's production reading stops at its launch-ready ten steps. The concurrent race of v88 `CR-02` depends on timing between two gate modules, and IMPL-2's teardown reading reads the same comparison serially. A signer's copying is a model's act, which `required_readings_errors` keeps checking. Each card's Edge cases name its leg.

## Cards

### IMPL-1: A gap commit that a committed, admitted `landed` row names leaves the closing outcome's lifecycle-gap refusal, so the 16.12.14 second package's closing outcome launches

**Source:** `docs/audits/pragmatic-review-report-v89.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — the outcome gap and the delivery-pipeline test sites, one owner of `tests/test_wave_driver_2.py`
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6021 tests in 3041.6s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5e86b09f94ed4e482c16d1823e7871c1b22b78e6`, the 16.12.14 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_wave_driver_2` 464.0 s (104 tests), `tests.test_launch_outcome_routes` 66.1 s (17 tests), `tests.test_round_evidence` 402.9 s (228 tests), `tests.test_concurrent_test_run` 5.6 s (54 tests), `tests.test_lifecycle_gate_dispatch` 401.7 s (120 tests), `tests.test_finding_guard` 367.4 s (180 tests), `tests.test_finding_prefix_census` 8.4 s (1 test), `tests.test_protected_runtime_record` 30.6 s (79 tests), `tests.test_falsifiable_card_contract` 45.4 s (216 tests), `tests.test_gate_reader_scope_contract` 11.1 s (25 tests), `tests.test_lightweight_contract` 64.0 s (132 tests), `tests.test_probe_runner` 53.4 s (169 tests), `tests.test_version_consistency` 1.3 s (32 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`references/inline-repair.md` P1 has the operator commit a confirmed `landed` fix through `--commit-index --targeted-gate`, "without the bound and without the trailer". A closing outcome's `launch-outcome` orders the round's collections and derives a gap collection for each lifecycle range between them. `append_gap` admits a non-lifecycle commit in such a gap only through an `Inline-repair:` trailer whose repair meets the inline bound. So a P1 fix inside a running cycle leaves that cycle with no closing outcome. Measured: `e43e3044` (`tools/report_preflight.py`, `tests/test_report_preflight.py`, +46 lines) was committed the P1 way, and G-251 closed the v86 verification's `IV-01` `landed` with it. The v89 review brief's `launch-outcome` command for that package, pinned at `5b76a876`, refuses `WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: tests/test_report_preflight.py, tools/report_preflight.py` (`#### Reading at guide time`, the `tools/wave_driver.py` lead).

The change narrows the refusal by one admitted shape. A commit named as the `Delivery commit` of a `landed` row that the canonical decision reader admits leaves the refusal. That reader is `round_close._decisions_by_identity`, which reads active reports only. The same committed-corpus check the `decision_closed` path runs comes first. Integration commits, release commits and every other unnamed commit still refuse, for the reasons v37 and v67 recorded. The closing outcome re-reads every `landed` row's `Read how` and `Value at decision` (`outcome-review/SKILL.md`), so the admitted commit stays measured. Carrying the trailer instead is refused: the guard would hold the row to the inline bound and strip it, and `e43e3044` would reopen `IV-01`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v89.md#CR-01` — Read how: `python3 -m unittest tests.test_wave_driver_2.LaunchOutcomeTests.test_launch_outcome_derives_a_gap_over_a_landed_delivery_commit` from the repository root. The observable is unittest's own result line, an exact structural reading

Value at emission: At `0c1d04eb`: `FAILED (errors=1)`, `AttributeError: type object 'LaunchOutcomeTests' has no attribute …`, because the test is absent. With only `fix.patch`'s test hunks applied: `FAILED (errors=1)`, `WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: pkg/mod.py`. With all of `fix.patch`: `OK` (`test.log` sections 1 to 3)

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. These three leads carry the rest of the card, and the final close runs each:

`tests/test_wave_driver_2.py` — From the repository root run `python3 -m unittest tests.test_wave_driver_2.LaunchOutcomeTests.test_launch_outcome_refuses_a_gap_commit_no_admitted_landed_row_names tests.test_wave_driver_2.LaunchOutcomeTests.test_launch_outcome_derives_a_gap_over_inline_repair_commits tests.test_wave_driver_2.LaunchOutcomeTests.test_launch_outcome_derives_lifecycle_gaps_and_distinct_final_owners`. This is an exact structural reading: the exit status of the new refusal test and of the two existing gap tests.

`tests/test_launch_outcome_routes.py` — From the repository root run `python3 -m unittest tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_integration_capture_starts_after_the_derived_lifecycle_gap`. This is an exact structural reading: the exit status of the existing test that drives `launch-outcome` end to end over a derived gap. It runs in its own invocation (`## Triage notes`).

`tools/wave_driver.py` — From the repository root run `python3 -c "import json,secrets,shutil,subprocess as s,sys,tempfile;from pathlib import Path;sys.path.insert(0,'.');from tools import evidence_retention as e;R='/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c28-next-20261114/records.noindex';H='5b76a876b25137b9550e10afdd5cc7b2ed5145ef';G='docs/impl-guides/pragmatic-review-report-v86-impl-guide-20261115-1059';T=Path(tempfile.mkdtemp(prefix='v89-cr01-',dir=e.provision_kind(Path('.'),'scratch')));c=lambda n:[s.run(['git','clone','--shared','--quiet','--no-checkout','.',str(T/n)],check=True),s.run(['git','-C',str(T/n),'checkout','--quiet','--detach',H],check=True)];c('root');c('target');r=s.run([sys.executable,'tools/wave_driver.py','launch-outcome','--root',str(T/'root'),'--source','docs/audits/pragmatic-review-report-v86.md','--verification',G+'-verify-report-20261115-2140.md','--guide',G+'.md','--head',H,'--ledger',str(T/'root/docs/cycle-state/review-cycle-delivery-20261115-1059-ledger-20261115-1409.md'),'--records-root',R,'--collection',R+'/c28-v86-w1/collect.json','--collection',R+'/c28-v86-w1b-native/operator-acts.json','--collection',R+'/c28-v86-w1b-native/collect.json','--collection',R+'/c28-v86-w1b-native/launch-verify/collect-final.json','--model','opus','--effort','high','--run-nonce',secrets.token_hex(16),'--target',str(T/'target'),'--out',str(T/'out')],capture_output=True,text=True);d=json.loads(r.stdout) if r.stdout.strip() else {};print(r.returncode,d.get('status'),d.get('failed_step'),[x['step']+':'+x['status'] for x in d.get('steps',[])],sorted(p.name for p in (T/'out').glob('collection-outcome-gap-*.json')),r.stderr.strip().splitlines()[-1:]);shutil.rmtree(T)"`. This is an exact structural reading: the production effect. It clones this toolkit twice at `5b76a876` under the work root, as the `--root` and `--target` the v89 review brief's command names. It then runs this toolkit's `launch-outcome` for the 16.12.14 second package over its four collections and prints `launch-outcome`'s exit status, its JSON `status`, `failed_step` and step list, the gap collections it wrote and the last line of its stderr. It then removes its temporary directory. It reads the records root and writes nothing there. It launches no agent.

Re-run at the planning base `ff44f4e1`:
- the cell's command, run verbatim from the `clone` through `/bin/sh -c` as `close-round` runs it: exit 1, `FAILED (errors=1)`, `AttributeError: type object 'LaunchOutcomeTests' has no attribute 'test_launch_outcome_derives_a_gap_over_a_landed_delivery_commit'`;
- lead 1 exits 1, `Ran 3 tests`, `FAILED (errors=1)`: its new test is absent (`AttributeError: type object 'LaunchOutcomeTests' has no attribute 'test_launch_outcome_refuses_a_gap_commit_no_admitted_landed_row_names'`), and its two existing tests pass;
- lead 2 reads `OK`;
- lead 3 prints `2 None None [] [] ['wave driver: WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: tests/test_report_preflight.py, tools/report_preflight.py']`, exit 0, in 146 s.

With the planned bytes:
- the cell's command reads `Ran 1 test`, `OK`;
- lead 1 reads `Ran 3 tests`, `OK`;
- lead 2 reads `OK`;
- lead 3 prints `0 ok None ['observation:ok', 'capture:ok', 'collect:ok', 'merge:ok', 'launch-preconditions:ok', 'admitted-state:ok', 'preflight:ok', 'launch-context:ok', 'payload:ok', 'dispatch-calls:ok'] ['collection-outcome-gap-5.json'] []`, exit 0, in 239 s. The prototype's bytes printed the same line in 192 s.
- The two planned tests over the planning base's `tools/wave_driver.py`: the positive test errors `WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: pkg/mod.py`, and the refusal test fails at `[uncommitted]`. Over the prototype's `tools/wave_driver.py` the refusal test fails at `[handoffless]`, `WaveDriverError not raised`.
- The whole-tree readers of `## Triage notes` pass, and `python3 -m ruff format --check`, `python3 -m ruff check` over the six Scope files and `python3 -m mypy` (`Success: no issues found in 50 source files`) pass.

#### What to do

1. In `tools/wave_driver.py` `_outcome_collections_with_gaps` → `append_gap`, after the guard's `analyze` and `admitted = bool(non_lifecycle_commits)`:
   - Take the `Delivery commit` tokens of the `landed` rows the canonical decision reader admits. Those are the rows of active artifacts, with all five Handoff fields, whose ref survives in `artifact.decisions` after `analyze`. It is the rule `round_close._decisions_by_identity` applies.
   - Collect every commit in `non_lifecycle_commits` that one of those tokens prefixes.
   - When any is collected, first run `round_close._require_committed_lifecycle_corpus(root, boundary="launch-outcome: a landed gap commit")` and raise its refusal as `WaveDriverError(f"WAVE_DRIVER_OUTCOME: {error}")`. Then drop those commits from `non_lifecycle_commits`.
   - Run the trailer loop only over the commits that remain: `if admitted and non_lifecycle_commits:`.
   - Keep the refusal's text, the trailer route and every other branch as they are.
2. In `tests/test_wave_driver_2.py` `LaunchOutcomeTests`, add `test_launch_outcome_derives_a_gap_over_a_landed_delivery_commit` as v89's prototype has it, with one change: its decision report ends with a complete `## Handoff` whose Scope names the decided ref. It builds a 4-line untrailered fix of `pkg/mod.py`, beyond the inline bound, between two collections, and a committed `landed` row naming it. `_outcome_collections_with_gaps` then returns the first collection, `collection-outcome-gap-1.json` and the second collection, in that order.
3. Add `test_launch_outcome_refuses_a_gap_commit_no_admitted_landed_row_names`, sharing one fixture helper with step 2's test. Each case gets its own finding ID and file labels, and `uncommitted` runs last. Four cases, each under `subTest`, each a beyond-bound fix that a `landed` row names, and each refusing:
   - `stripped`: the fix carries `Inline-repair:` for the row's finding, so the guard strips the row. The refusal is `lifecycle gap contains non-lifecycle paths: pkg/mod.py`.
   - `handoffless`: the row's committed decision report has no `## Handoff`. Same refusal.
   - `mixed`: an admitted committed row names the fix, and an untrailered `src/unowned.py` commit no row names follows it in the same gap. The refusal is `lifecycle gap contains non-lifecycle paths: pkg/mod.py, src/unowned.py`.
   - `uncommitted`: the row's decision report has a complete Handoff and is written but not committed. The refusal is `launch-outcome: a landed gap commit is read only from a lifecycle corpus identical to HEAD; uncommitted: <that report's path>`.
4. Leave these as they are: `references/finding_guard.py`, `tools/round_close.py`, `references/inline-repair.md` (v89 dropped the P1 sentence), the `decision_closed` path of `_validate_outcome_observation`, and the refusal of a release commit and of every other commit no admitted row names. Add no helper module, no CLI flag and no allow-list. Edit no committed lifecycle artifact.

Follow the pattern in `_validate_outcome_observation`'s `decision_closed` branch, which runs the same committed-corpus check before a decision-closed ref leaves the target subset. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c28-next-20261114/v89/fix.patch` (SHA-256 `30c84bae74591c81a4cff29ff6a33fe931c8939b9b3648041612deb976439682`) carries step 1 without the active filter and step 2 without the Handoff. It is evidence. The active filter, the Handoff and step 3 are this guide's, and a writer that cannot read the prototype follows the steps.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_wave_driver_2`, `tests.test_wave_driver`, `tests.test_round_evidence`, `tests.test_finding_guard`, `tests.test_lifecycle_gate_dispatch`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract` or `tests.test_probe_runner` whole. Run the named classes and tests, and run the `tests.test_launch_outcome_routes` selection in its own invocation.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_2.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `append_gap` drops from its refusal exactly the commits a `Delivery commit` token prefixes, counting only `landed` rows of active reports that survive in `artifact.decisions`. The committed-corpus check runs before any commit is dropped. The trailer loop runs over the commits that remain, and the refusal text is unchanged.
- [ ] v89 `CR-01`'s reading reads `Ran 1 test`, `OK` at the round's result commit. At the planning base it errors, `AttributeError: … has no attribute 'test_launch_outcome_derives_a_gap_over_a_landed_delivery_commit'`. With only this card's test bytes over the planning base's `tools/wave_driver.py`, it errors `WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: pkg/mod.py`.
- [ ] `tests.test_wave_driver_2.LaunchOutcomeTests.test_launch_outcome_refuses_a_gap_commit_no_admitted_landed_row_names` exists by that name with the four cases `stripped`, `handoffless`, `mixed` and `uncommitted`, and passes. Each case asserts its stated refusal text with `assertRaisesRegex` over `re.escape`. Over the planning base's `tools/wave_driver.py` it fails at `[uncommitted]`, and over the prototype's at `[handoffless]`.
- [ ] Unchanged tests pass by name: lead 1's two existing gap tests, the inline-repair test with its in-bound admission and its four refusal cases among them, and lead 2's `tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_integration_capture_starts_after_the_derived_lifecycle_gap`, run in its own invocation.
- [ ] The whole-tree readers measured to read `tools/wave_driver.py` or `tests/test_wave_driver_2.py` pass: `tests.test_round_evidence.ReceiptRoleCensusTests` (6 tests), `tests.test_concurrent_test_run.TimingLogTests.test_nothing_in_the_repository_reads_the_timing_log_back`, `tests.test_lifecycle_gate_dispatch.ReportReaderCensusTests.test_a_staged_report_a_whole_tree_report_reader_rejects_is_refused`, `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated`, `tests.test_finding_prefix_census.FindingPrefixCensusTests`, `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`, `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`, `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`, `tests.test_lifecycle_gate_dispatch.CycleStateHookTests.test_the_targeted_selection_reaches_the_reader_each_measured_fix_broke`, `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`, `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`.
- [ ] The corpus sweep whose live subject holds `tests/test_wave_driver_2.py` passes at the round's result commit: `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] The card changes no file outside its two Scope files. `references/finding_guard.py`, `tools/round_close.py` and `references/inline-repair.md` are byte-identical to the planning base, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: from a clean clone of the round's result commit as the toolkit root, lead 3 prints exactly `0 ok None ['observation:ok', 'capture:ok', 'collect:ok', 'merge:ok', 'launch-preconditions:ok', 'admitted-state:ok', 'preflight:ok', 'launch-context:ok', 'payload:ok', 'dispatch-calls:ok'] ['collection-outcome-gap-5.json'] []` with exit 0. The planning base prints `2 None None [] [] ['wave driver: WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: tests/test_report_preflight.py, tools/report_preflight.py']`. The implementation report records the printed line, its exit status and the toolkit commit.

#### Edge cases
- A gap whose only non-lifecycle commits are named by admitted rows writes its gap collection without reading a trailer: the positive test returns three collections.
- A commit that both carries a trailer and is named by an admitted row leaves the refusal by its row. The guard admitted that row only after holding its trailered commit to the inline bound, so nothing the trailer loop would check is skipped.
- A trailered fix beyond the bound, whose row the guard strips, still refuses: `[stripped]`.
- A `landed` row in a report without a complete Handoff admits nothing, because `analyze` never checked it: `[handoffless]`.
- A named commit does not carry an unnamed one with it. A gap mixing the two refuses and names both paths: `[mixed]`.
- An uncommitted decision report refuses before any commit leaves the refusal: `[uncommitted]`.
- An integration or release commit, which no row names, still refuses. That is the inline-repair test's `untrailered` case, and the reason v37 and v67 recorded.
- Not testable here, and why: the 16.12.14 second package's closing outcome verdict. Lead 3 stops at the launch-ready ten steps, and the measurement is that cycle's outcome owner's.

#### Test scenarios
- **Unit:** an untrailered 4-line fix named by a committed `landed` row in an active report yields `[first, gap-1, second]`. The planning base raises `lifecycle gap contains non-lifecycle paths: pkg/mod.py`.
- **Unit:** each of the four refusal cases raises its stated text. Removing the active filter, the surviving-decision filter, the committed-corpus check or the trailer loop over the remaining commits makes exactly one case fail: `handoffless`, `stripped`, `uncommitted` and `mixed` respectively.
- **Integration:** lead 3, the v89 review brief's `launch-outcome` command over the 16.12.14 second package at `5b76a876`, prints `status ok` with all ten steps `ok` and writes `collection-outcome-gap-5.json`. The planning base exits 2 with the lifecycle-gap refusal.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: The 19 `TemporaryDirectory(dir=ROOT / "tests")` sites take their directories from the excluded work root, so none appears in the checkout status the delivery-flow teardown compares

**Source:** `docs/audits/pragmatic-review-report-v88.md#CR-02`
**Severity/Priority:** 💡 low
**Workstream:** A — the outcome gap and the delivery-pipeline test sites, one owner of `tests/test_wave_driver_2.py`
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6021 tests in 3041.6s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5e86b09f94ed4e482c16d1823e7871c1b22b78e6`, the 16.12.14 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_workflow_codex_reports` 14.3 s (18 tests), `tests.test_delegated_pipeline_integrity` 7.9 s (32 tests), `tests.test_wave_driver_2` 464.0 s (104 tests), `tests.test_delivery_flow_e2e` 340.7 s (15 tests), `tests.test_delivery_flow_e2e_2` 659.6 s (4 tests), `tests.test_round_evidence` 402.9 s (228 tests), `tests.test_concurrent_test_run` 5.6 s (54 tests), `tests.test_lifecycle_gate_dispatch` 401.7 s (120 tests), `tests.test_falsifiable_card_contract` 45.4 s (216 tests), `tests.test_gate_reader_scope_contract` 11.1 s (25 tests), `tests.test_lightweight_contract` 64.0 s (132 tests), `tests.test_probe_runner` 53.4 s (169 tests), `tests.test_version_consistency` 1.3 s (32 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`DeliveryFlowFixture.tearDownClass` in the delivery-flow end-to-end modules runs `git status --porcelain` on the toolkit checkout and fails on any line that appeared since `setUpClass`. Twice on 2026-11-15 that comparison failed the gate on a sibling module's transient directory under `tests/`. v88 `CR-01` moved that site, `DelegatedRunFixture`'s records root, to the work root (`0e7f76ea`, G-252). The same race sits in 19 more sites, which create `tests/tmp*/` inside the checkout while their test runs:
- 13 in `tests/test_workflow_codex_reports.py`;
- 5 in `tests/test_delegated_pipeline_integrity.py`;
- 1 in `tests/test_wave_driver_2.py`, `SelfClosingWaveTests.setUp`, whose directory lasts a whole test.

None has failed a gate yet. They only need a directory outside the system temp root, because `workflow_codex.durable` refuses `/tmp`, `/private/tmp`, `/var/tmp` and `tempfile.gettempdir()`. The toolkit's excluded work root meets that, and the e2e fixtures and `DelegatedRunFixture` already use it. `measure/sites.py` maps the 19 sites to their tests: 12 `DelegatedCardAdmissionTests` tests, one of them holding two sites; one `ExecutorOutcomeTests` test; three `IntegrationTableAndCloseTests` tests; one `StageBriefTests` test; and `SelfClosingWaveTests.setUp`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v88.md#CR-02` — From the toolkit root: `python3 -c 'import subprocess as s;print(len(s.run(["git","grep","-h","-F","dir=ROOT / \"tests\"","--","tests"],capture_output=True,text=True).stdout.splitlines()))'`; proxy: tracked lines under `tests/` holding the literal argument text `dir=ROOT / "tests"`, which is how all 19 sites at this commit spell it; negative control: the same command with `tests/test_workflow_codex.py` in place of the final `tests` (the near miss `dir=fixtures.ROOT / "tests"`, CR-01's own site) → `0` (executed, `test.log`)

Value at emission: `19` at `5b76a876`

The two lines above are the source cell and its value, verbatim, behind the ref. `close-round --final` runs its command in its clean clone. Its one printed value is the count this card moves to 0. These two leads carry the rest of the card, and the final close runs each:

`tests/test_wave_driver_2.py` — From the repository root run `python3 -c "from pathlib import Path; from tests import test_delivery_flow_e2e as e, test_wave_driver_2 as m; b=e.git(e.ROOT,'status','--porcelain'); t=m.SelfClosingWaveTests(); t.setUp(); (Path(t.durable_root)/'marker').write_text('x'); a=e.git(e.ROOT,'status','--porcelain'); t.doCleanups(); print(len(e._new_status_lines(b,a)))"`. This is an exact structural reading: the number of status lines that `SelfClosingWaveTests.setUp`'s directory adds once it holds one file. It is read through the delivery-flow teardown's own status argv and its own comparison `_new_status_lines`, in the shape of G-252's reading for `DelegatedRunFixture`. Run it with nothing else changing the checkout.

`tests/test_workflow_codex_reports.py` — From the repository root run `python3 -m unittest tests.test_delegated_pipeline_integrity tests.test_workflow_codex_reports tests.test_wave_driver_2.SelfClosingWaveTests`. This is an exact structural reading: the exit status of the two small modules whole, 32 and 18 tests holding 18 of the sites, and of the one `SelfClosingWaveTests` test, which holds the nineteenth.

Re-run at the planning base `ff44f4e1`:
- the cell's command, run verbatim from the `clone` through `/bin/sh -c`, prints `19`, exit 0. Its negative control prints `0`. At the planning base the near miss it names is already gone, because `0e7f76ea` moved CR-01's site, so the control reads no literal at all;
- lead 1 prints `1`, exit 0, in 2 s;
- lead 2 holds only existing tests, which passed in the baseline gate.

With the planned bytes:
- the cell's command prints `0`, and the control `0`;
- lead 1 prints `0`;
- lead 2 reads `Ran 51 tests`, `OK`, in 16.7 s, and leaves no untracked path and nothing in the work root's `scratch/`;
- in a linked worktree of the `probe` clone, lead 2 reads `Ran 51 tests`, `OK` and lead 1 prints `0`. The first run there took 556.6 s, cold, and the next two runs of the same modules took 3.8 s and 14.1 s.

#### What to do

1. In `tests/test_workflow_codex_reports.py`, `tests/test_delegated_pipeline_integrity.py` and `tests/test_wave_driver_2.py`, replace each of the 19 arguments `dir=ROOT / "tests"` with `dir=evidence_retention.provision_kind(ROOT, "scratch")`. Each module keeps its own `ROOT`: `tests/test_wave_driver_2.py`'s comes from `tests.test_wave_driver`. Let `ruff format` re-wrap each call.
2. Add `evidence_retention` to each module's `from tools import …` line, in alphabetical order.
3. Leave these as they are: every other `TemporaryDirectory` call, `tools/evidence_retention.py`, `tools/workflow_codex.py` with `durable`, the delivery-flow teardown and `_new_status_lines`, `test_status_comparison_ignores_lines_removed_by_another_process`, and `tests/test_workflow_codex.py`. Add no helper and no allow-list.

Follow the pattern in `0e7f76ea`, v88 `CR-01`'s own `DelegatedRunFixture.setUp` in `tests/test_workflow_codex.py`, and in the delivery-flow module's `fixture_parent()`. v88 `CR-02` has no prototype, and the steps are the change.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. In a delegated writer's linked worktree, the moved directories land in the primary checkout's work root, which the writer's sandbox may refuse with `[Errno 1] Operation not permitted`. The final close runs those tests in its clean clone. Never run `tests.test_wave_driver_2`, `tests.test_delivery_flow_e2e` or `tests.test_delivery_flow_e2e_2` whole.

#### Scope
- Files: `tests/test_workflow_codex_reports.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_wave_driver_2.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] v88 `CR-02`'s reading prints `0` at the round's result commit, where the planning base prints `19`, and its negative control prints `0`.
- [ ] Lead 1 prints `0` at the round's result commit, where the planning base prints `1`.
- [ ] Lead 2's 51 tests pass, `Ran 51 tests`, `OK`, and after them neither `tests/` nor the work root's `scratch/` holds a path they created.
- [ ] Each of the three modules imports `evidence_retention` from `tools`. IMPL-2 changes nothing else in them beyond the 19 arguments and `ruff format`'s re-wrapping; the round's other lines in `tests/test_wave_driver_2.py` are IMPL-1's.
- [ ] The whole-tree readers measured to read the three test modules pass: `tests.test_round_evidence.ReceiptRoleCensusTests` (6 tests), `tests.test_concurrent_test_run.TimingLogTests.test_nothing_in_the_repository_reads_the_timing_log_back`, `tests.test_lifecycle_gate_dispatch.ReportReaderCensusTests.test_a_staged_report_a_whole_tree_report_reader_rejects_is_refused`, `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`, `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`, `tests.test_lifecycle_gate_dispatch.CycleStateHookTests.test_the_targeted_selection_reaches_the_reader_each_measured_fix_broke`, `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`, `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`.
- [ ] The corpus sweep whose live subject holds the three test modules passes at the round's result commit: `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] The delivery-flow modules whose teardown is the subject pass in the integrated whole-tree run: `tests.test_delivery_flow_e2e` and `tests.test_delivery_flow_e2e_2`, with `tests.test_workflow_codex` beside them.
- [ ] The card changes no file outside its three Scope files. `tests/test_workflow_codex.py`, `tools/evidence_retention.py` and `tools/workflow_codex.py` are byte-identical to the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: from a clean clone of the round's result commit as the toolkit root, the cell's command prints `0` and lead 1 prints `0`, each with exit 0, where the planning base prints `19` and `1`. The implementation report records both lines, their exit statuses and the toolkit commit.

#### Edge cases
- A `with` block's directory is created and removed under `.plumbrule/tmp.noindex/scratch/`. After lead 2 that directory holds nothing the tests created, as measured with the planned bytes.
- In a linked worktree, `provision_kind(ROOT, "scratch")` resolves to the primary checkout's work root, outside `ROOT`. No test reads its directory relative to `ROOT`, and the 51 tests pass in that shape.
- The work root's `info/exclude` line is written before the directory exists, so no status line can appear unexcluded, whichever module provisions the root first.
- Not testable here, and why: the race itself. It needs a whole-tree run in which one of these blocks holds a file at the moment a delivery-flow teardown reads the status. Lead 1 reads the same comparison serially over the whole-test site, and the count pins the 18 `with` sites.
- Not testable here, and why: a delegated writer's sandbox refusing the primary checkout's work root. It depends on the sandbox the launch grants, and `tools/writer_checks.py` reads it as pending rather than as a failure.

#### Test scenarios
- **Unit:** lead 1 over `SelfClosingWaveTests.setUp` prints `0` with the change and `1` at the planning base.
- **Unit:** v88 `CR-02`'s count prints `0` with the change and `19` at the planning base.
- **Integration:** `tests.test_delegated_pipeline_integrity`, `tests.test_workflow_codex_reports` and `tests.test_wave_driver_2.SelfClosingWaveTests` read `Ran 51 tests`, `OK` from a clone and from a linked worktree.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: The signer brief carries close-round's required readings verbatim, so a signer copies them instead of paraphrasing

**Source:** `docs/audits/pragmatic-review-report-v89.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — the signer brief carries close-round's readings
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6021 tests in 3041.6s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5e86b09f94ed4e482c16d1823e7871c1b22b78e6`, the 16.12.14 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_report_kit` 3.3 s (11 tests), `tests.test_round_evidence` 402.9 s (228 tests), `tests.test_concurrent_test_run` 5.6 s (54 tests), `tests.test_lifecycle_gate_dispatch` 401.7 s (120 tests), `tests.test_finding_guard` 367.4 s (180 tests), `tests.test_finding_prefix_census` 8.4 s (1 test), `tests.test_protected_runtime_record` 30.6 s (79 tests), `tests.test_falsifiable_card_contract` 45.4 s (216 tests), `tests.test_gate_reader_scope_contract` 11.1 s (25 tests), `tests.test_lightweight_contract` 64.0 s (132 tests), `tests.test_probe_runner` 53.4 s (169 tests), `tests.test_version_consistency` 1.3 s (32 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`report-author --role signer` checks a signed implementation report against `close-round/required-readings.json`, which each final close writes into its run directory. The check is `REPORT_SIGNER_READINGS` and `report_preflight.required_readings_errors`, and each card's Evidence cell or `### IMPL-n` section must hold the command and its literal result. `report_kit.generate` already receives those run directories, but its signer brief names them and never hands the rows over. For 16.12.14 v85, `required_readings_errors` over the signer's own `facts-signed.orig.json` returned 3 errors. The signer had written `(exit 0)` where close-round recorded `(no stdout; exit 0)`, and had left out a multi-line JSON result. The coordinator copied the three recordings back by hand after signing (v89 `test.log` section 5).

The change appends a `## Required readings` section to the signer brief when a run directory holds `close-round/required-readings.json`. It gives each row's card, then its command and its result in separate `text` fences, and one instruction: copy them verbatim into the card's `### IMPL-n` section. The section is appended after the unfilled-placeholder check and before the digest and launch script are written, so a result cannot trip that check and the digest binds the section. The signer-side check stays the gate.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v89.md#CR-02` — Read how: `python3 -m unittest tests.test_report_kit.ReportKitTests.test_the_brief_carries_close_rounds_readings_verbatim` from the repository root. The observable is unittest's own result line, an exact structural reading

Value at emission: At `0c1d04eb`: `FAILED (errors=1)`, because the test is absent. With only the test hunks applied: `FAILED (failures=1)`, the lists differ (the brief yields `[]`). With all of `fix.patch`: `OK` (`test.log` sections 1 to 3)

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead carries the rest of the card, and the final close runs it:

`tools/report_kit.py` — From the repository root run `python3 -m unittest tests.test_report_kit`. This is an exact structural reading: the exit status of the module's twelve tests, the eleven existing ones over a kit whose run directories hold no readings file among them.

Re-run at the planning base `ff44f4e1`:
- the cell's command, run verbatim from the `clone` through `/bin/sh -c`: exit 1, `FAILED (errors=1)`, `AttributeError: type object 'ReportKitTests' has no attribute 'test_the_brief_carries_close_rounds_readings_verbatim'`;
- with this card's test over the planning base's `tools/report_kit.py`: `FAILED (failures=1)`, `Lists differ: ['true', '(no stdout; exit 0)', 'cat x', …] != []`;
- the lead holds the eleven existing tests, which passed in the baseline gate.

With the planned bytes:
- the cell's command reads `Ran 1 test`, `OK`;
- the lead reads `Ran 12 tests`, `OK`;
- with the section moved before the unfilled-placeholder check, the test errors `report-kit: generated brief has an unfilled placeholder`, because of its `{STEP} (exit 1)` row.

#### What to do

1. In `tools/report_kit.py` `generate`, after the unfilled-placeholder check and before the briefs are written, read `close-round/required-readings.json` from each run directory that holds one, in `--run-dir` order and each file's row order.
2. When any row exists, append a `## Required readings` section to the signer brief: one instruction to copy each command and result verbatim into its card's `### IMPL-n` section in Card results, then per row the card ref, a `text` fence holding the command and a `text` fence holding the result.
3. A kit with no such file in any run directory writes the brief exactly as before.
4. In `tests/test_report_kit.py` `ReportKitTests`, add `test_the_brief_carries_close_rounds_readings_verbatim` as v89's prototype has it, with two changes. Its rows gain a third reading whose command is `echo '{STEP}'` and whose result is `{STEP} (exit 1)`. It also asserts that `signer-brief.sha256` holds the SHA-256 of the brief text plus a newline. It reads the `text` fences back with `re.findall` and compares them with every row's command and result, in order, by `assertEqual`.
5. Leave these as they are: `report-author`'s readings check, `round_close.py`, `tools/report_preflight.py`, `wave_driver.final_readings` and the readings file's shape. `report-kit` writes no facts and no facts skeleton.

Follow the pattern in `generate`'s own handling of the briefs: text built before the placeholder check, digest taken from the final text. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c28-next-20261114/v89/fix.patch` (SHA-256 `30c84bae74591c81a4cff29ff6a33fe931c8939b9b3648041612deb976439682`) carries steps 1 to 3 and the test without its third row and digest assertion. It is evidence, and a writer that cannot read it follows the steps.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_round_evidence`, `tests.test_finding_guard`, `tests.test_lifecycle_gate_dispatch`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract` or `tests.test_probe_runner` whole.

#### Scope
- Files: `tools/report_kit.py`, `tests/test_report_kit.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] v89 `CR-02`'s reading reads `Ran 1 test`, `OK` at the round's result commit. At the planning base it errors, the test being absent. With only this card's test over the planning base's `tools/report_kit.py` it fails, the brief yielding `[]`.
- [ ] The test's three rows come back from the brief's `text` fences equal, by `assertEqual` and in order, to `true`, `(no stdout; exit 0)`, `cat x`, a two-line JSON result, `echo '{STEP}'` and `{STEP} (exit 1)`. `signer-brief.sha256` holds the brief's own SHA-256.
- [ ] The lead's twelve tests pass: `Ran 12 tests`, `OK`.
- [ ] The whole-tree readers measured to read `tools/report_kit.py` or `tests/test_report_kit.py` pass: `tests.test_round_evidence.ReceiptRoleCensusTests` (6 tests), `tests.test_concurrent_test_run.TimingLogTests.test_nothing_in_the_repository_reads_the_timing_log_back`, `tests.test_lifecycle_gate_dispatch.ReportReaderCensusTests.test_a_staged_report_a_whole_tree_report_reader_rejects_is_refused`, `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated`, `tests.test_finding_prefix_census.FindingPrefixCensusTests`, `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`, `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`, `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`, `tests.test_lifecycle_gate_dispatch.CycleStateHookTests.test_the_targeted_selection_reaches_the_reader_each_measured_fix_broke`, `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`, `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`.
- [ ] The corpus sweep whose live subject holds `tests/test_report_kit.py` passes at the round's result commit: `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] The card changes no file outside its two Scope files. `tools/round_close.py`, `tools/report_preflight.py` and `tools/wave_driver.py`'s readings code are untouched by this card.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: after this round's `round_close.py report-kit` runs from this repository at the round's final integration commit with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c28-next-20261114/report-kit-v89`, this reading prints `N True`, where `N` is the number of rows in the final run's `close-round/required-readings.json`: `python3 -c "import json,re;E='/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c28-next-20261114';rows=json.load(open(E+'/records.noindex/c28-v89-w1/close-round/required-readings.json',encoding='utf-8'));brief=open(E+'/report-kit-v89/signer-brief.md',encoding='utf-8').read();print(len(rows),re.findall(r'\x60\x60\x60text\n(.*?)\n\x60\x60\x60',brief,re.DOTALL)==[v for r in rows for v in (r['command'],r['result'])])"`; proxy: the brief's `text` fences, read with the unit test's own regular expression; negative control: the same command over the 16.12.14 v85 round's run `c28-v85-w1` and kit `report-kit-v85` → `5 False` (executed at planning, `measure/brief-readings-v85.sh`). The run directory and kit paths are those this guide's `## Execution plan` names. If the final close ran under another run id, the integration owner substitutes that directory and records the substitution as a deviation. The signer's facts then pass `report-author --role signer` with no recording copied in by hand after signing. The implementation report records the printed line, its exit status, the toolkit commit, and that no recording was hand-copied.

#### Edge cases
- A run directory without `close-round/required-readings.json`, a non-final close's included, contributes no section, and a kit with none writes no `## Required readings` heading.
- Rows from several run directories follow `--run-dir` order, then each file's own row order.
- A multi-line result and the marker `(no stdout; exit 0)` are carried byte for byte inside their fences, as the test's rows show.
- A result holding a placeholder-shaped token, such as `{STEP} (exit 1)`, does not trip the unfilled-placeholder check, because the section is appended after it. Moving the section before the check makes the test error.
- The brief's `.sha256` and launch script bind the brief with its section, because the section exists before the digest is taken.
- Not testable here, and why: a result holding a line of three backticks would close its fence early. The signer-side `required_readings_errors` check still refuses a recording that differs from close-round's, so such a result cannot reach a signed report unrecorded.

#### Test scenarios
- **Unit:** a run directory holding three readings yields a brief whose six `text` fences equal the commands and results in order. The planning base yields none.
- **Unit:** a kit whose run directories hold no readings file keeps the eleven existing tests' verdicts.
- **Integration:** this round's own kit brief carries its final close's readings, and the production reading prints `N True`. The 16.12.14 v85 kit prints `5 False`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and both agents in it are delegated. Agents 1 and 2 run through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. Both are `standard`, and each agent's integrator and fix stages run at that tier. Agent 1 runs IMPL-1 before IMPL-2, as G-253 orders. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — IMPL-1 and IMPL-2 both edit `tests/test_wave_driver_2.py`, so they share Agent 1; IMPL-3 owns disjoint files, so Agent 2 runs beside it in wave 1
- **Agent 1 — Workstream A: the outcome gap and the delivery-pipeline test sites** — IMPL-1, IMPL-2 — files: `tools/wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_workflow_codex_reports.py`, `tests/test_delegated_pipeline_integrity.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: the signer brief carries close-round's readings** — IMPL-3 — files: `tools/report_kit.py`, `tests/test_report_kit.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 3 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus its own tests. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- Agent 1, IMPL-1: the cell's command and leads 1 and 2 of its `#### Reading at guide time`, lead 2 in its own invocation; then its Definition of Done's whole-tree readers by name, with `tests.test_round_evidence.ReceiptRoleCensusTests` and `tests.test_finding_prefix_census.FindingPrefixCensusTests` as classes, and the corpus sweep. Lead 3, the production reading, takes about four minutes and needs the records root and a fresh model cache, so it runs in the final close and not in a worker.
- Agent 1, IMPL-2: the cell's command and leads 1 and 2. The whole-tree readers it shares with IMPL-1 run once for the agent, after both cards.
- Agent 2, IMPL-3: the cell's command and the lead, then its Definition of Done's whole-tree readers and the corpus sweep.
- Not in a worker: `tests.test_delivery_flow_e2e`, `tests.test_delivery_flow_e2e_2` and `tests.test_workflow_codex`, whose modules took 341 s to 660 s at the baseline. The whole-tree gate runs them.
- Then `python3 -m ruff format --check` and `python3 -m ruff check` over the agent's files, and `python3 -m mypy`.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` and `/usr/local/bin` on `PATH`. If a sandbox cannot run one, it is a pending check, and the final close runs it. Disk is tight on this host: every test and reading builds its repositories under a temporary directory it deletes.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c28-next-20261114`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c28-next-20261114/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package and the 16.12.14 second package reach `cycle_complete` and their closing outcomes are committed (`## Open at planning`).
- Wave 1. The delegated run `c28-v89-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3` and closed by `close-round 1 c28-v89-w1 --final`, under the integration owner that `close-round` records. If an integrator stage commits nothing, follow `## Open at planning`.
- Context re-record. None is owed, because relation 3 derived no moved value. Every Scope file prints `[]` in the context-budget one-liner, and with the planned bytes `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`.
  - After the writers are integrated, the integration owner runs that command once.
  - If it prints anything other than `0 files changed`, that is a deviation. The integration owner then re-records before the whole-tree gate, by CLAUDE.md's two-pass route, each pass its own commit. First, `python3 tools/context_budget_rerecord.py apply --advance-provenance` at a clean HEAD writes the interim outputs, which are committed. Then a second `apply --advance-provenance` advances the provenance, which is committed too.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock and on a quiet host (`## Open at planning`). It runs with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c28-next-20261114/asystent-frozen-9118d6c0`, the frozen Asystent clone at `9118d6c`.
- Final readings. `close-round --final` runs the three cards' nine readings in its clean clone. For IMPL-1 these are v89 `CR-01`'s command and its three leads, the production reading among them. For IMPL-2 they are v88 `CR-02`'s command and its two leads. For IMPL-3 they are v89 `CR-02`'s command and its lead.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c28-next-20261114/report-kit-v89` and the run directory `records.noindex/c28-v89-w1`. Then run IMPL-3's production reading before the signer launches, and record its line for the report.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`.
- Release step. Under G-253, the coordinator releases 16.12.15 once, after IMPL-1, IMPL-2 and IMPL-3 are verified. `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change at the release, after `CLAUDE.md`'s readers run.
- Closing outcomes, in root order, at the closing verification-chain head:
  - The owner of `docs/audits/pragmatic-review-report-v88.md` re-runs `CR-02`'s reading and re-reads G-252's `landed` row for `CR-01`. Beside the verdict it records the line IMPL-2's lead 1 prints at the closing head (BC-4).
  - The owner of `docs/audits/pragmatic-review-report-v89.md` re-runs `CR-01`'s and `CR-02`'s readings. Beside the verdicts it records the line IMPL-1's lead 3 printed in the final close and IMPL-3's production line from the implementation report (BC-1, BC-3).

## Handoff
- Source: `docs/audits/pragmatic-review-report-v88.md`, `docs/audits/pragmatic-review-report-v89.md`
- Scope: `docs/audits/pragmatic-review-report-v88.md#CR-02`, `docs/audits/pragmatic-review-report-v89.md#CR-01`, `docs/audits/pragmatic-review-report-v89.md#CR-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `ff44f4e154340f3dbab65f3f7771a2cb1edbd4e7`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v88-impl-guide-20261116-0235.md`
