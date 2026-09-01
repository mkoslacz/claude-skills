# Implementation Report — merged-review-v5 flow-speed delivery

**Delivery round:** 1 of 5 | none outside a Review Cycle
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md`, `none`

## Summary

- **Source guide:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md
- **Source report:** docs/audits/merged-review-v5.md as entry projection, with each card's original source ref retained in Card results
- **Goal doc:** none — standalone guide has no Goal package
- **First guide:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md
- **Parent cycle:** none — standalone guide
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** none
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77
- **Worker terminal receipts:** four isolated-batch receipts are reproduced below. They were normalized against the integrated worker head 05d2987826d661e6767f8372d8c2ee37d23e2051; the final integrator-only CLAUDE.md commit is outside those worker unions.
- **Ownership result:** admitted by batch. Each receipt has a disjoint owned-path set within its batch; the global changed-path set for the worker commits equals the union of the validated sets. IMPL-3/7 and IMPL-77 both touched tests/test_runtime_execution_contract.py, so they were recorded as separate sequential batches rather than falsely claiming simultaneous ownership.
- **Result commit:** 46707dc67a0fe0a1c14b23d9a3f5a961e8c2c2b0
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Codex desktop; multi_agent_v1__spawn_agent with isolated detached worktrees and orchestrator-only cherry-picks. Eight launch calls were used: six initial workers, one dependency-delayed IMPL-3/7 worker, and one high-rung IMPL-77 re-attempt. The API did not expose the inherited model name; model was left at the session default. No shared-directory worker ran.
- **Reasoning tier applied:** IMPL-4 economy with low effort; IMPL-1, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7 and IMPL-77 standard with medium effort; IMPL-2 standard-plan high with high effort; the IMPL-77 re-attempt high with high effort. The inherited Codex default is in the GPT-5 family; the launch API did not expose the exact model name. The execution-plan dependency error required IMPL-2 to run concurrently with independent standard work, then IMPL-3/7 to run after IMPL-2.
- **Agent bases:** IMPL-4 started at 838cff437100b036e590e4857ea48ae6df6dca04. IMPL-1, IMPL-2, IMPL-5, IMPL-6 and the first IMPL-77 worker started at af0e25c5a829b6c27eb5da7d1fce14c4c5a6cbc5. IMPL-3/7 started at 07ba8f440365f090b5a4f6d4c14ff77485aa88dc after IMPL-2 integration. The IMPL-77 re-attempt started at 05d2987826d661e6767f8372d8c2ee37d23e2051. Every worker reported a clean exact-base checkout and a clean terminal worktree.
- **Routing receipt:** begin_implementation_attempt accepted the exact guide and eight-card selection before launch, as delivery round 1 with bound 5. Full-route worker protocol transport was emitted by tools/context_packet.py, with the active protocol digest sha256:55203fabbf307fc5f0678373215d48abb1ca7f7c2083e1925474616e9cfd9230. The target refs were the eight exact source report refs named in the guide. Execution owners were the named isolated workers; integration owner was the Codex orchestrator; independent verdict owner remains a fresh /impl-verify. No managed-probe route was allocated.
- **Cost vector:** tokens unavailable; money unavailable. Measured wall clock: baseline Python runner 415.8 s; integrated Python full runner 576.6 s; focused post-join tests 70.7 s; Node 22 test 131.1 s; Node 22 coverage 42.6 s; npm ci 52 s. Coordination: eight worker launches, sequential cherry-picks, one dependency reordering, one IMPL-77 re-attempt, and explicit cleanup of seven temporary worker worktrees plus six impl-save tags. Prompt/context bytes: source implementation guide 477,632 B; the Codex runtime did not expose the full prompt byte total.
- **Baseline tests:** Python 1,889 discovered and 1,884 executed across 46 modules. Four pre-existing failing modules: tests.test_skill_behaviour due stale context-budget measurements, tests.test_dependency_contract due installed ruff 0.16.2 and coverage 7.15.4 versus pins 0.16.0 and 7.15.2, and the two Node-runtime modules due Node 26 instead of required Node 22.
- **Final tests:** Python 1,912 discovered and 1,907 executed across 47 modules, +23 executed; five modules failed. The four baseline failures remained, and tests.test_runtime_execution_contract added 23 failures from IMPL-77's in-scope guide corpus sweep. All other Python modules passed. Node 22: 371 tests, 366 passed, 0 failed, 5 skipped. Node coverage receipt: status passed, tests 371, evidence digest sha256:45887f17d5c348ee7c85a51acf5c9fac988a6495f57bedd8db6cf0de2b068b2a.
- **Branch coverage (changed files):** IMPL-1 87%; IMPL-2 94%; IMPL-3/7 92%; IMPL-5 91%; global published floors from the combined Python dataset: finding_guard 92% against 91, tools 85% against 83, scratch_workspace 83% against 83, review-cycle-phase-contract 85% against 85, learning_report_guard 98% against 95.
- **Mutation score (changed files):** not measured as a percentage. Worker tests and the full Python run exercised the new assertions; no percentage is claimed.
- **Managed-probe capacity evidence:** not applicable — no managed mutation workspace was allocated. IMPL-1's counter-file drives used disposable roots and the ordinary probe CLI, not the managed-probe allocator.
- **Managed-probe owner closeout:** no managed owner was allocated; there is no lease or managed path to close.
- **Source-integrity evidence:** measured after worker cleanup and before report staging. Worktrees beyond primary checkout: 5 (`git worktree list --porcelain | grep -c '^worktree '`, total 6); impl-save/* tags: 0 (`git tag --list 'impl-save/*' | wc -l`); worktree-wf_* branches: 0 (`git for-each-ref --format='%(refname)' 'refs/heads/worktree-wf_*' | wc -l`). Tracked-list bytes: 90,119 from `git ls-files | wc -c`; untracked-list bytes: 0 from `git ls-files --others --exclude-standard | wc -c`; index-list bytes: 148,119 from `git ls-files --stage | wc -c`; refs: 81 from `git for-each-ref | wc -l`; stashes: 0 from `git stash list | wc -l`. `git status --porcelain` was empty after cleanup. No local/shared Git configuration or Git administration file was changed.
- **Final post-join global audit:** python3 references/scratch_workspace.py audit --repo . --assert-clean --json returned zero violations: {"allocated_byte_method":"st_blocks*512 when the filesystem exposes st_blocks","allocated_bytes":0,"common_directories":[],"duplicate_owners":[],"filesystem_caveat":"allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and hardlinks can make them differ from physical reclaim","logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"private_object_stores":[],"registry_path_divergence":[],"rows":[],"schema_version":1,"unique_common_directory_count":0,"violations":[]}
- **Total cards:** 8 | ✅ 7 | ❌ 1 | ⏸️ 0
- **Cards merged (shared root cause):** IMPL-3 and IMPL-7 were implemented by one worker because both extend the guide execution-plan contract and its start-impl reader.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1` | implemented | f875e4c; disposable-root counter tests prove 3 same-command runs with inherited baseline and 4 different-command runs with measured baselines; tests.test_probe_runner passed with 121 tests |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2` | implemented | 07ba8f4; fail-closed gate-depth reader, full-default runner selection and five published floors; 30 focused tests, Ruff, mypy and payload budget passed |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3` | implemented | c4e48d7; execution-plan target repository and Fast/Wave/Full cells, fail-closed full fallback and explicit package-script opt-in; 134 dependent-workstream tests passed |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4` | implemented | af0e25c; seventh declared test-scope lens and template/test coverage; 65 focused tests passed |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5` | implemented | 7b2e526; DOCUMENTATION staged role mapped to Markdown superset with safe-superset disposition; 267 guard tests and focused lint/type checks passed |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6` | implemented | 39724a4; dispatcher uses concurrent runner and publishes five floors with bidirectional drift tests; 49 focused tests passed |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7` | implemented | c4e48d7; card metadata records Test baseline and start-impl reads it with legacy fallback; 134 dependent-workstream tests passed |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77` | failed | 05d2987 added the required Git-ancestry sweep, but tests.test_runtime_execution_contract ran 135 tests with 23 failures. The high-rung re-attempt confirmed 36 guides are in scope after f2ee32e, 13 pass and 23 fail on existing execution-plan defects. No safe in-scope correction exists without weakening the required predicate or editing immutable guides. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|----------------|----------------|
| IMPL-1-W1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1 | test_cli_counter_file_measures_three_runs_and_inherited_baseline | Added same-command same-target disposable-root counter drive | match — counter recorded 3 and result 2 reported inherited |
| IMPL-1-W2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1 | test_cli_counter_file_measures_four_runs_for_different_commands | Added different-command counter drive | match — counter recorded 4 and both results reported measured |
| IMPL-1-W3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1 | counter-file drive | Checked payload uniqueness and set-difference reporting rule | cited, not covered — no new probe-results row was authored |
| IMPL-1-W4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1 | tests.test_probe_runner existing restore-failed cases | Reused restore-failed and re-measure path | match — existing module passed with count preserved |
| IMPL-1-E1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1 | _reuse_eligible unit coverage | Applied same-command different-target contrast | match — reuse was refused and cost 4 |
| IMPL-1-E2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1 | inherited baseline after refused mutation | Applied existing refused mutation path | match — verified restore handed baseline forward |
| IMPL-1-E3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1 | mutation-failed provenance cases | Applied refusal after baseline | match — baseline_source stayed non-empty |
| IMPL-1-E4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1 | baseline action summary assertions | Applied inherited baseline path | match — inherited actions were zero |
| IMPL-1-E5 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1 | counter-file drive | Compared runner report-only count with command-owned count | cited, not covered — report-only counting is inadmissible by design |
| IMPL-1-T1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1 | tests.test_probe_runner | Ran full card module | match — 121 tests passed |
| IMPL-1-T2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1 | CLI counter tests | Ran integration-shaped disposable roots | match — both count/provenance assertions passed |
| IMPL-2-W1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | tests.test_gate_depth | Added gate-depth contract | match — fast, wave and full are distinct and no depth is called tier or lane |
| IMPL-2-W2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | test_every_live_module_resolves_to_one_depth | Added declared universe and fail-closed membership | match — undeclared discovered modules resolve only to full |
| IMPL-2-W3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | test_runner_passes_an_explicit_depth_to_the_reader | Added concurrent runner depth option | match — full selection preserved and explicit depth reaches reader |
| IMPL-2-W4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | role citation contract tests | Added citations in worker protocol, start-impl and impl-verify | match — defaults remain full |
| IMPL-2-W5 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | implementation report derivation | Recorded quiet-machine and recall-admission disposition here | cited, not covered — no new shallower gate was admitted |
| IMPL-2-E1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | test_unknown_depth_is_refused_and_names_the_value | Applied unknown depth | match — named refusal before execution |
| IMPL-2-E2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | test_stale_declaration_is_refused_by_name | Applied stale module declaration | match — stale entry refused |
| IMPL-2-E3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | test_node_suites_are_whole_repository_members_at_full_only | Applied Node-free shallow declaration | match — Node remains full-only |
| IMPL-2-E4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | test_reader_does_not_create_a_result_store | Applied result-store mutation | match — no state store exists |
| IMPL-2-E5 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | test_runner_refuses_an_unknown_depth_before_running_anything | Applied non-full verification depth | match — verification cannot become shallow |
| IMPL-2-E6 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | payload budget | Applied added depth prose against budget | match — budget exited 0 |
| IMPL-2-T1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | tests.test_gate_depth | Ran focused suite | match — 12 tests passed |
| IMPL-2-T2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2 | concurrent runner integration | Ran selected fast-depth integration | mismatch — 17 of 18 selected modules passed; the one failure was the pre-existing pinned-toolchain mismatch |
| IMPL-3-W1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3 | test_execution_plan_template_records_all_target_test_lanes | Added target command discovery cells | match — template names target repository and all three cells |
| IMPL-3-W2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3 | test_execution_plan_template_records_all_target_test_lanes | Added missing or malformed declaration rule | match — full plus reason is required; empty is a defect |
| IMPL-3-W3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3 | test_fast_lane_requires_opt_in_and_falls_back_without_it | Added recorded fast-command execution policy | match — no opt-in keeps command inert and resolves to full |
| IMPL-3-W4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3 | test_fast_lane_requires_opt_in_and_falls_back_without_it | Preserved no shell parse, interpolation or eval rule | match — policy is prose/data only |
| IMPL-3-E1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3 | committed-guide calibration | Applied the future-guide movement condition | cited, not covered — this report is not a new guide |
| IMPL-3-E2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3 | lane cell parser fixtures | Applied shell metacharacter in recorded command | match — recorded verbatim as inert data |
| IMPL-3-E3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3 | lane cell parser fixtures | Removed all three lane values | match — empty cells are defects and full-with-reason is the fallback |
| IMPL-3-E4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3 | target declaration fixture | Applied full-only repository declaration | match — fast and wave resolve to full, not skip |
| IMPL-3-E5 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3 | target identity policy | Applied lane command under a different target path | match — mismatch is refused |
| IMPL-3-T1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3 | tests.test_runtime_execution_contract | Ran dependent workstream suite | match — 134 tests passed |
| IMPL-3-T2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3 | fast-lane dry-run contract | Ran no-opt-in dry-run assertions | match — recorded command absent from launched argv |
| IMPL-4-W1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4 | test_source_reading_exposes_seventh_lens_and_heading | Added declared test-scope lens in the numbered lens section | match — whole suite and declared scope vocabulary present |
| IMPL-4-W2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4 | test_report_row_preserves_seventh_lens_and_nonexecution_status | Added seventh Lens results row | match — six existing rows and shape retained |
| IMPL-4-W3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4 | lightweight lens set test | Extended lens vocabulary | match — missing row produces named defect |
| IMPL-4-W4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4 | test_session_learnings_invocation_contract | Kept heading byte-identical | match — invocation contract passed |
| IMPL-4-E1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4 | source slice reading | Moved vocabulary outside measured slice | match — reading remains zero |
| IMPL-4-E2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4 | heading pin | Renamed six-lens heading in fixture | match — pin fails |
| IMPL-4-E3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4 | report template | Removed scope row | match — explicit none observed is required |
| IMPL-4-E4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4 | report-shape contract | Added Findings heading to session template | match — session-learnings finding prohibition remains |
| IMPL-4-E5 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4 | role interpretation | Applied integrator whole-suite evidence | match — integrator run is not a breach |
| IMPL-4-T1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4 | tests.test_lightweight_contract and tests.test_session_learnings_invocation_contract | Ran focused lens suites | match — 65 tests passed |
| IMPL-4-T2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4 | source effect reading | Re-read protocol scope and lens vocabulary | match — protocol_scope_rules 3 and lens_test_scope_vocabulary 6 |
| IMPL-5-W1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5 | staged role plan tests | Added DOCUMENTATION role and Markdown mapping | match — role selects Markdown readers |
| IMPL-5-W2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5 | staged fallback tests | Added .md fallback outside lifecycle directories | match — lifecycle and executable routes unchanged |
| IMPL-5-W3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5 | staged disposition tests | Added evidence reason and safe-superset disposition | match — documentation-only plan retains LOSSLESS |
| IMPL-5-W4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5 | rename test | Routed source path through fallback role | match — rename inherits documentation route |
| IMPL-5-W5 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5 | review-lifecycle documentation test | Documented staged role disposition | match — shared contract states safe superset |
| IMPL-5-E1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5 | documentation-only CLAUDE path | Applied CLAUDE-only staged set | match — no Python integration gate |
| IMPL-5-E2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5 | rename fixture | Renamed docs/learnings path | match — Markdown superset retained |
| IMPL-5-E3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5 | deletion/typechange fixtures | Applied non-modification statuses | match — documentation route retained |
| IMPL-5-E4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5 | non-md documentation path | Applied docs/audits/notes.txt | match — unknown role remains executable superset |
| IMPL-5-E5 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5 | markdown superset assertion | Narrowed candidate reader set | match — test rejects fewer-than-Markdown selection |
| IMPL-5-T1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5 | tests.test_finding_guard | Ran role module | match — 267 tests passed |
| IMPL-5-T2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5 | focused role tests | Ran targeted role cases | match — 16 tests passed |
| IMPL-6-W1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6 | test_python_block_starts_with_published_runner_and_all_five_floors | Replaced serial entry with concurrent runner | match — published command and dispatcher agree |
| IMPL-6-W2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6 | same dispatcher test | Added learning_report_guard floor at 95 | match — five of five floors present |
| IMPL-6-W3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6 | test_dispatcher_gate_contract_reddens_floor_and_runner_drift | Added bidirectional dispatcher mutation guard | match — dropped floor and restored serial entry both redden |
| IMPL-6-E1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6 | AST include-set test | Compared absolute dispatcher paths with relative published paths | match — compared semantic include set, not argv text |
| IMPL-6-E2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6 | mutation guard | Added sixth published floor only | match — binding test catches drift |
| IMPL-6-E3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6 | dispatcher root fixture | Removed explicit root | match — toolkit cwd remains runner root |
| IMPL-6-E4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6 | shard cleanup fixture | Interrupted runner path | match — ignored shards are cleared before next run |
| IMPL-6-E5 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6 | combined dataset | Re-measured fifth floor | match — learning_report_guard reached 98% |
| IMPL-6-T1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6 | tests.test_lifecycle_gate_dispatch and tests.test_version_consistency | Ran focused suite | match — 49 tests passed |
| IMPL-6-T2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6 | staged executable dispatch | Ran injected dispatch plan | match — concurrent runner is first Python command and fail-stop remains |
| IMPL-7-W1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7 | test_card_template_records_an_optional_test_baseline | Added Test baseline metadata field | match — nine fields and one baseline field |
| IMPL-7-W2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7 | test_start_impl_reads_baselines_and_falls_back_for_legacy_guides | Reworded start-impl step 4 | match — reader precedes legacy fallback |
| IMPL-7-W3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7 | report template assertion | Preserved Baseline tests write cell | match — writer remains singular |
| IMPL-7-W4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7 | verifier/protocol phrase tests | Left verifier and worker protocol baseline semantics untouched | match — verifier still measures fresh full run |
| IMPL-7-W5 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7 | protocol scope test | Did not edit worker protocol phrases | match — sibling contract remains unchanged |
| IMPL-7-E1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7 | baseline commit fixture | Applied non-guide measurement commit | cited, not covered — parser contract is textual |
| IMPL-7-E2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7 | scoped baseline fixture | Applied scoped command | cited, not covered — baseline field requires whole-tree command by wording |
| IMPL-7-E3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7 | impl-verify wording scan | Added baseline read wording to verifier | match — contract rejects this route; implementation did not add it |
| IMPL-7-E4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7 | legacy guide fixture | Removed baseline field | match — fallback preserves existing suite command |
| IMPL-7-E5 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7 | payload budget | Applied metadata addition | match — impl-guide 32,982 B and budget exited 0 |
| IMPL-7-T1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7 | tests.test_runtime_execution_contract | Ran dependent workstream suite | match — 134 tests passed before IMPL-77 corpus sweep |
| IMPL-7-T2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7 | source effect reading | Re-read baseline and suite-order counters | match — baseline field 1, read sites at least 1, suite order 3, write cells 1 |
| IMPL-77-W1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77 | test_every_post_rule_guide_satisfies_header_contract | Added tracked-guide Git-ancestry sweep | mismatch — 36 guides selected; 23 failed guide_card_plan_assignments |
| IMPL-77-W2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77 | tracked_guides_added_after | Applied f2ee32e ancestry filter | match — 36 post-boundary guides selected and pre-boundary guides excluded |
| IMPL-77-W3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77 | high-rung retry | Rechecked whether scope could be safely corrected | mismatch — 23 existing execution-plan defects; no safe in-scope correction |
| IMPL-77-W4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77 | fixture-driven checker tests | Preserved fixture tests without weakening them | match — focused fixture assertions remained present |
| IMPL-77-E1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77 | ancestry fixture | Applied pre-boundary guide | match — excluded by ancestry |
| IMPL-77-E2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77 | merge ancestry evidence | Applied merge-carried guide | match — adding commit ancestry controls inclusion |
| IMPL-77-E3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77 | duplicate Start profile fixture | Applied duplicate row | match — existing defect remains distinct |
| IMPL-77-E4 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77 | malformed unrelated guide | Applied execution-plan defect | match — sweep surfaces it as required |
| IMPL-77-E5 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77 | author-memory scenario | Applied no author-memory assumption | cited, not covered — the sweep is the control |
| IMPL-77-T1 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77 | source AST reading | Ran checker call-site count | match — 15 checker calls, 1 tracked-guide call |
| IMPL-77-T2 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77 | tests.test_runtime_execution_contract | Ran 135 tests | mismatch — 23 failures from the live corpus |
| IMPL-77-T3 | docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77 | scratch guide mutation | Applied missing Start profile to scratch copy | skipped — retry confirmed the committed corpus blocker before this integration path |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|-------------------|---------|---------|-------------------------|

No managed probe rows were authored. IMPL-1's command-owned disposable-root counters are recorded in Card walk; no probe-results claim is substituted for them.

## Architectural changes

- references/gate-depth.md and tools/gate_depth.py now own fail-closed fast, wave and full membership; tools/concurrent_test_run.py exposes depth while defaulting to full.
- The lifecycle dispatcher now uses the concurrent runner and publishes five Python coverage floors, with semantic binding tests against CLAUDE.md.
- Staged documentation has a named DOCUMENTATION role and Markdown safe-superset routing.
- impl-guide records target repository test commands and card-level Test baseline metadata; start-impl reads them and falls back for legacy guides only.
- session-learnings has a seventh declared test-scope lens.
- Probe evidence now measures baseline reuse through command-owned disposable-root counters.
- Tracked guide enforcement is wired, and its live corpus debt is now explicit rather than hidden.

## Warnings

- IMPL-77 is a real corpus blocker: the required sweep selects 36 post-boundary guides, 13 pass and 23 fail on execution-plan defects. The source report's 34-of-35 calibration is inconsistent with the current checker predicate.
- The pre-existing context-budget and pinned-toolchain mismatches remain visible in the full gate output.
- The execution plan's IMPL-3 dependency on IMPL-2 and IMPL-7 was ordered incorrectly; the run corrected this by delaying IMPL-3/7.

## CLAUDE.md Changes Made

CLAUDE.md was updated in commit 46707dc to document gate-depth ownership, full-default behavior, inert project commands without explicit opt-in, card baselines, and guide plan/header enforcement.

## Deviations from plan

1. The guide placed IMPL-3 in the standard wave before IMPL-2 and IMPL-7 despite declaring those dependencies. Independent standard cards and high IMPL-2 ran together; IMPL-3/7 ran afterward.
2. The live multi-agent API had no workspace-isolation parameter. Physical detached worktrees were created explicitly, workers committed and tagged there, and the orchestrator cherry-picked serially.
3. IMPL-77 failed at standard and was re-attempted once at high. The high attempt confirmed no safe in-scope fix; the required predicate was not weakened and immutable guides were not edited.
4. The Node 26 npm test attempt was stopped after it hung in the known browser path. The same Node gate was then run under the required Node 22 and pinned Chrome for Testing and passed.
5. No version bump was requested or approved, so version.txt and display metadata were untouched.
6. No managed-probe allocator was used; IMPL-1's card-required disposable roots remained outside the managed route.

## Failed / skipped cards

- Failed: docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77. The implementation is present, but its required full corpus test cannot be green without out-of-scope repairs or a weakened predicate.
- Skipped: none.

## Follow-up

- **Verify next:** in a fresh session run /impl-verify docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md
- Run /redo-code-review after a major wave.

## Handoff

- Source: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md`
- Scope: docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77
- State: partial
- Evidence: 46707dc67a0fe0a1c14b23d9a3f5a961e8c2c2b0; python3 tools/concurrent_test_run.py --depth full; Node 22 npm run test and npm run test:coverage; IMPL-77 blocker 23/36 in-scope guides
- Next: /impl-verify docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md

## Worker terminal receipts

### Wave 1 economy

    [{"actual_changed_paths":["session-learnings/SKILL.md","tests/test_lightweight_contract.py","tests/test_session_learnings_invocation_contract.py"],"cards":["docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-4"],"collector_status":"normal","final_head":"05d2987826d661e6767f8372d8c2ee37d23e2051","owner":"worker:E-IMPL-4","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}]

### Wave 2 independent cards

    [{"actual_changed_paths":["tests/test_probe_runner.py"],"cards":["docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1"],"collector_status":"normal","final_head":"05d2987826d661e6767f8372d8c2ee37d23e2051","owner":"worker:A-IMPL-1","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["references/finding_guard.py","references/review-lifecycle.md","tests/test_finding_guard.py"],"cards":["docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-5"],"collector_status":"normal","final_head":"05d2987826d661e6767f8372d8c2ee37d23e2051","owner":"worker:B-IMPL-5","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["tests/test_lifecycle_gate_dispatch.py","tests/test_version_consistency.py","tools/lifecycle_gate_dispatch.py"],"cards":["docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-6"],"collector_status":"normal","final_head":"05d2987826d661e6767f8372d8c2ee37d23e2051","owner":"worker:C-IMPL-6","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["impl-verify/SKILL.md","references/gate-depth.md","references/worker-execution-protocol.md","start-impl/SKILL.md","tests/test_gate_depth.py","tools/concurrent_test_run.py","tools/gate_depth.py"],"cards":["docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-2"],"collector_status":"normal","final_head":"05d2987826d661e6767f8372d8c2ee37d23e2051","owner":"worker:D-IMPL-2","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}]

### Wave 3 dependent cards

    [{"actual_changed_paths":["impl-guide/SKILL.md","start-impl/SKILL.md","tests/test_runtime_execution_contract.py"],"cards":["docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-3","docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-7"],"collector_status":"normal","final_head":"05d2987826d661e6767f8372d8c2ee37d23e2051","owner":"worker:D-IMPL-3-7","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}]

### Wave 2 guide enforcement

    [{"actual_changed_paths":["tests/test_runtime_execution_contract.py"],"cards":["docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-77"],"collector_status":"normal","final_head":"05d2987826d661e6767f8372d8c2ee37d23e2051","owner":"worker:E-IMPL-77","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}]
