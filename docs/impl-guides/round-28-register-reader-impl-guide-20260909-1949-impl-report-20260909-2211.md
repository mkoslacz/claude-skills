# Implementation Report — read the current register row

**Delivery round:** 28 of 50 (`D-12`)
**Source:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md`, `none`

## Summary
- **Source guide:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md`
- **Source report:** `docs/audits/operator-findings-20260908-2230-round-25-package.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`
- **Worker terminal receipts:** Both code-owned `worker-terminal-receipt-v1` receipts are retained below from the terminal reader at Result commit; writer is complete/no-op, integration owner is complete/normal, both clean. Terminal gate exit 0.
- **Integration writer:** `orchestrator:integration-r28` captured eight test-only integration repairs from `46edbd4a598c9dc04d57913ed43e9635f5381113` to `ea1e412793815c2a739266e7d0d2307c8d593376`. Exact collection command: ``python3 tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills --guide /Users/botmateusz/workspaces/claude/claude-skills/docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md --wave 1 --capture /private/tmp/plumbrule-20260909-flow/collection-ea1e412/writer-capture.json --capture /private/tmp/plumbrule-20260909-flow/collection-ea1e412/integration-capture.json --admitted-head ea1e412793815c2a739266e7d0d2307c8d593376 --integration-path tests/test_brain_memory_contract.py --integration-repair 'tests/test_brain_memory_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) ReceiptProfileContractTests.test_both_skills_apply_profiles_only_to_qualifying_tasks' --integration-path tests/test_brain_memory_setup_contract.py --integration-repair 'tests/test_brain_memory_setup_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) SelectiveSessionNoteContractTests.test_both_session_start_hooks_apply_the_same_selective_gate, SelectiveSessionNoteContractTests.test_both_skills_select_a_profile_only_after_qualification, SelectiveSessionNoteContractTests.test_the_injected_pointer_block_applies_the_selective_gate, SelectiveSessionNoteContractTests.test_the_marker_check_is_derived_rather_than_pinned_to_one_version' --integration-path tests/test_codex_thread.py --integration-repair 'tests/test_codex_thread.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) CodexThreadTests.test_same_host_verifier_binds_its_native_rollout_without_a_worker' --integration-path tests/test_context_budget_rerecord.py --integration-repair 'tests/test_context_budget_rerecord.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) ContextBudgetRerecordTests.test_explicit_provenance_advance_uses_two_real_committed_git_passes' --integration-path tests/test_launch_preconditions.py --integration-repair 'tests/test_launch_preconditions.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) HeadResolutionTests.test_a_dirty_ancestor_tree_does_not_auto_recover, ManagedCodexLauncherTests.test_a_same_host_verifier_records_no_worker_declaration' --integration-path tests/test_report_content_contract.py --integration-repair 'tests/test_report_content_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) CardResultReadingTests.test_the_round_23_dict_comprehension_requires_all_five_output_keys' --integration-path tests/test_runtime_execution_contract.py --integration-repair 'tests/test_runtime_execution_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean, tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) GuideTimeSourceFindingFloorTests.test_round_23_op_04_is_read_at_its_adding_commit, ReadingAtGuideTimeScopeTests.test_round_23_defects_live_in_the_shared_composed_scope_ceiling'``, exit 0. The seven non-boundary paths each carry their real full-release-1 failure as `integration_repair`; tests/test_round_close.py is already guide-owned. Re-capture and re-collect at the new report commit before the verifier launch.
- **Ownership result:** the supplied no-op writer owns `IMPL-1` and changed no paths, so its observed changed-path union is empty. Orchestrator integration from wave base to Result commit contains commits `ea1e412793815c2a739266e7d0d2307c8d593376` and paths `tests/test_brain_memory_contract.py`, `tests/test_brain_memory_setup_contract.py`, `tests/test_codex_thread.py`, `tests/test_context_budget_rerecord.py`, `tests/test_launch_preconditions.py`, `tests/test_report_content_contract.py`, `tests/test_round_close.py`, `tests/test_runtime_execution_contract.py`. Collection now validates both captures and the global union at Result commit, exit 0; the later report commit will be recaptured before protected admission.
- **Wave gate exit status:** wave 1: terminal reader exit 0; tier-honouring exit 0; one agent assigned high/default and actually launched gpt-5.6-sol/ultra, agree=1, mismatch=0, refused=0, unassigned=0, unmatched=0.
- **Installation:** `tracked 30; claude 30; codex 30` — read from Git-tracked top-level SKILL.md paths and resolution of each installed link against its repository source; ./install.sh had already completed after the skill repairs. This one-card wave changes no skill payload.
- **Result commit:** `ea1e412793815c2a739266e7d0d2307c8d593376`
- **Toolkit version:** 14.0.0
- **Runtime and workspace mode:** Codex via the native `app-server` route; one isolated worktree `/private/tmp/plumbrule-20260909-flow/wave-1/worktrees/agent-1`; launcher binary `/Users/botmateusz/.codex/packages/standalone/releases/0.153.4-x86_64-apple-darwin/bin/codex` version `codex-cli 0.153.4`; no fallback recorded
- **Reasoning tier applied:** Workstream A / IMPL-1: `high/default` resolved by the launch file to `gpt-5.6-sol` at `ultra` for the one agent
- **Agent bases:** `Agent 1` launched from expected base `46edbd4a598c9dc04d57913ed43e9635f5381113`; the close file records producing commit and wave head `46edbd4a598c9dc04d57913ed43e9635f5381113`. The orchestrator then integrated commits `ea1e412793815c2a739266e7d0d2307c8d593376` to Result commit `ea1e412793815c2a739266e7d0d2307c8d593376`
- **Routing receipt:** `codex-wave-v1` / `Agent 1` / `IMPL-1`; route `app-server`, model `gpt-5.6-sol`, effort `ultra`, native record `/private/tmp/plumbrule-20260909-flow/wave-1/records/agent-1-native.jsonl`; launch admission `skipped` with recorded detail 'initial implementation at a clean guide base; this new wave has no earlier writer collection'. Protected verifier admission is a later post-collection action.
- **Cost vector:** tokens: unavailable; money: unavailable; native writer launch wall clock: 406.853479s from `/private/tmp/plumbrule-20260909-flow/wave-1/launch-timing.json`. Local full-release wall clock: 427.904s for the 12 sequential command timings in the supplied `results.json`. prompt/context bytes: 28975B from the exact launch `--prompt` path; launch-context bytes: 511B from the launch artifact. Coordination proves one launch; handoffs, waits, and retries are unavailable from the supplied artifacts. No `runtime-cost-receipt-v1` fence is emitted because native/local cost telemetry is incomplete and the future report artifact is not yet committed; the durable projection therefore falls back to the full report. The first failed full-release attempt cost 236.623s and two failing test modules; its exact results remain in /private/tmp/plumbrule-20260909-flow/full-release-1/results.json. One repair commit and the second full release are included; this is not a first-pass-green claim. The six capture/collect/terminal/tier command timings are recorded in /private/tmp/plumbrule-20260909-flow/collection-ea1e412/summary.json.
- **Baseline tests:** 3436, `Ran 3436 tests in 269.2s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `98ac37b`
- **Final tests:** 3502 (+66 against the 3436 baseline), `Ran 3502 tests in 406.7s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ea1e412793815c2a739266e7d0d2307c8d593376`, exit 0
- **Branch coverage (changed files):** published source-scoped coverage results from the same 12-command run: `references/finding_guard.py` 93%; `tools/*` 86%; `references/scratch_workspace.py` 88%; `references/review-cycle-phase-contract.py` 87%; `references/learning_report_guard.py` 98%; all five coverage commands exited 0
- **Mutation score (changed files):** N/A — the writer ran no managed mutation probe; this report makes no full-falsifiability claim and leaves probes to the fresh verifier
- **Managed-probe capacity evidence:** not applicable to the no-op writer — no managed probe was allocated; capacity measurement is deferred to the fresh verifier
- **Managed-probe owner closeout:** not applicable to the no-op writer — no managed-probe owner existed; a fresh verifier must record its own closeout if it allocates one
- **Source-integrity evidence:** builder-time snapshot at Result commit: worktrees beyond primary 69 (`git worktree list --porcelain`); `impl-save/*` tags 0 (`git tag -l 'impl-save/*'`); `worktree-wf_*` branches 86 (`git branch --list 'worktree-wf_*'`); index and untracked path count 0 (`git status --porcelain=v1 --untracked-files=all`). The supplied artifacts carry no paired before/after bytes, config, refs, or Git-administration snapshot, so no broader source-integrity closure is claimed.
- **Final post-join global audit:** all 12 command rows in `/private/tmp/plumbrule-20260909-flow/full-release-2/results.json` carry exit 0, including the complete published local gate; no separate post-join audit JSON was supplied, so no JSON-zero claim is made
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — this guide carries one card

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | implemented | At result commit `ea1e412793815c2a739266e7d0d2307c8d593376`, the guide's exact Source reading result: ``{'iters_in_the_first_table': ['0', '1', '2', '3', '4', '5', '6', '13', '14', '15', '16', '17', '18', '19', '21', '22', '23', '24'], 'newest_iter_in_the_file': 24}``; its exact Corrected behavioural reading result: ``{'replay_iter': '25', 'progress': '**ELI5:** newest'}``. The supplied `codex-wave-close-v1` records owner `01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70`, terminal state `complete`, producing commit `46edbd4a598c9dc04d57913ed43e9635f5381113`, and changed paths `[]`; this was an evidence-only no-op over the direct repair. The final integrated run records `Ran 3502 tests in 406.7s across 57 modules (0 failed)`, exit 0. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `DoD 1` | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `tests.test_round_close.SplitRegisterTests.test_numeric_latest_wins_across_headers_and_headerless_blocks` | first-table replay row → greatest Iter across matching blocks | match — corrected reading returned Iter 25 and newest progress |
| `DoD 2` | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `tests.test_round_close.SplitRegisterTests.test_numeric_latest_wins_across_headers_and_headerless_blocks` | separate display/replay selection → shared current-row selection | match — display and replay selected the same greatest Iter in both orders |
| `DoD 3` | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `tests.test_round_close.SplitRegisterTests.test_append_is_idempotent_across_blocks_and_keeps_the_newest_block` | first-block identity lookup → global matching-block identity lookup | match — repeated append preserved bytes and a new row entered the newest block |
| `DoD 4` | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `tests.test_round_close.SplitRegisterTests.test_unrelated_numeric_table_cannot_replace_the_latest_observation`, `tests.test_round_close.SplitRegisterTests.test_malformed_newest_row_refuses_instead_of_falling_back` | arbitrary numeric row/fallback → explicit register schema and named refusal | match — unrelated tables were ignored and malformed selected rows refused |
| `DoD 5` | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `tests.test_round_close.SplitRegisterTests` | uncovered split-register cases → seven committed regression methods | match — the integrated 3502-test run passed |
| `DoD 6` | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `python3 tools/concurrent_test_run.py` plus the published gate block | unmeasured final integration → one complete 12-command release result set | match — Ran 3502 tests in 406.7s across 57 modules (0 failed); all 12 command exits were 0 |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

The repair uses one shared register-row selection path for display, replay, and append. The result-commit behavioural reading proves replay and display both select Iter 25 across a later headerless block.

### Code-owned terminal receipts at Result commit

```json
{"actual_changed_paths":[],"cards":["IMPL-1"],"collector_status":"no-op","expected_base":"46edbd4a598c9dc04d57913ed43e9635f5381113","final_head":"46edbd4a598c9dc04d57913ed43e9635f5381113","owner":"01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}
```

```json
{"actual_changed_paths":["tests/test_brain_memory_contract.py","tests/test_brain_memory_setup_contract.py","tests/test_codex_thread.py","tests/test_context_budget_rerecord.py","tests/test_launch_preconditions.py","tests/test_report_content_contract.py","tests/test_round_close.py","tests/test_runtime_execution_contract.py"],"cards":[],"collector_status":"normal","expected_base":"46edbd4a598c9dc04d57913ed43e9635f5381113","final_head":"ea1e412793815c2a739266e7d0d2307c8d593376","owner":"orchestrator:integration-r28","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}
```

## Warnings

The worker close is intentionally a no-op over repair bytes that predate the wave. Canonical receipts, ownership and both wave gates passed at Result commit. This report adds lifecycle bytes, so another capture and collection is required before protected verification. Runtime token, money, telemetry is absent, so no artifact-bound cost receipt is claimed. The committed guide's Triage notes also names `OP-13` as a deliberate omission, but the source Findings table contains exactly `OP-01` through `OP-12`; this report corrects that narrative while retaining real source `OP-12` in Card results and Handoff Scope.

## CLAUDE.md Changes Made

None. The guide scope and supplied no-op close name only `tools/round_close.py` and `tests/test_round_close.py`.

## Deviations from plan

`IMPL-1`: the shipped worker made no new edit because the direct repair was present at wave base `46edbd4a598c9dc04d57913ed43e9635f5381113`; the close artifact records an empty changed-path set. The report records that measured no-op rather than attributing the earlier repair bytes to this worker. After the no-op close, the orchestrator integrated commits `ea1e412793815c2a739266e7d0d2307c8d593376`, touching `tests/test_brain_memory_contract.py`, `tests/test_brain_memory_setup_contract.py`, `tests/test_codex_thread.py`, `tests/test_context_budget_rerecord.py`, `tests/test_launch_preconditions.py`, `tests/test_report_content_contract.py`, `tests/test_round_close.py`, `tests/test_runtime_execution_contract.py`, to repair failures from the first full release; those paths are recorded separately from worker ownership. First whole-tree run: `Ran 3502 tests in 234.9s across 57 modules (2 failed)`, exit 1; failing tests: `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean` and `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`. Integration classified actual static prose tests, made behavioral output assertions exact, and declared the two corpus sweeps correctly; no guard, baseline, floor or assertion was removed.

## Failed / skipped cards

None.

## Suggested Memory Updates

None — this mechanical evidence pass established no personal preference or durable memory update.

## Follow-up

After committing this report, repeat the already-measured capture/collect/terminal/tier sequence with current HEAD through `python3 /private/tmp/plumbrule-20260909-flow/run-round28-collection.py --head <new report commit> --output-dir <new exclusive evidence directory>`. That wrapper invokes only the shipped tools and records every exact argv/output/exit, including the seven measured integration-repair reasons. `codex_wave.py close --integration` does not expose those declaration arguments, so the existing `round_evidence.py collect` route carries them directly. Then run the launch preconditions and capability preflight before the fresh independent two-argument `/impl-verify` invocation for this guide and report.

## Handoff

- Source: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md`
- Scope: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`
- State: `implemented`
- Evidence: 3502 (+66 against the 3436 baseline), `Ran 3502 tests in 406.7s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ea1e412793815c2a739266e7d0d2307c8d593376`, exit 0
- Next: after post-report capture/collect, `/impl-verify docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md`
