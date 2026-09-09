# Implementation Verification Report — read the current register row

**Delivery round:** 28 of 50
**Source:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md`, `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md`, `none`

## Verification moment
- **Date:** 2026-09-10 00:10:48 +0200
- **Branch:** codex/review-cycle-r28
- **Commit:** `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`
- **Impl guide:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md`
- **Implementation report:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `none`
- **Attempted cards:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`
- **Source reports:** `docs/audits/operator-findings-20260908-2230-round-25-package.md`
- **Reviewer:** Codex (impl-verify skill), fresh independent verifier
- **Toolkit version:** 14.0.0
- **Reasoning tier applied:** verification final/default resolved to `gpt-5.6-sol` at `ultra`; final implementation high/default resolved to `gpt-5.6-sol` at `ultra`
- **Protected admission:** complete; `resolved_model=gpt-5.6-sol`; `resolved_effort=ultra`; `expected_base=49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; `no_history_run_id=01a087fc-3513-7672-8ab9-2a94c8d1252d`; `execution_owner=verifier:round28-native`; `verdict_owner=verdict:round28-native`
- **Round evidence collection:** exit 0 at admitted HEAD `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; exact command is reproduced under `## Round evidence collection command`.
- **Routing receipt:** source/open set `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-12`; direct Codex no-history verifier route; expected base and started HEAD `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; workspace `/Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909`; execution owner `verifier:round28-native`; verdict owner `verdict:round28-native`; no fallback or escalation.
- **Cost vector:** runtime token count unavailable; spend unavailable; elapsed native-verifier wall clock at report allocation 3,600 s; valid local full-gate command time 301.893 s; managed-probe batch 6.959 s; prompt/context bytes: 6,625 B; launch-argument record 561 B; one verifier and no child agents. No runtime-cost receipt is claimed.
- **Managed-probe capacity evidence:** limits `max_live_owners=1`, `max_managed_bytes=1073741824`, `min_free_bytes=2147483648`; conservative checkout estimate 41,058,304 allocated B and 37,497,827 logical B by Git blob sizes rounded to 4,096 B plus checkout metadata; free bytes 6,881,431,552 before and 6,840,582,144 after allocation; managed allocated bytes 0 before and 40,529,920 after; live owners 0 before and 1 after; admitted and completed successfully.
- **Managed-probe owner closeout:** `verifier:round28-native-main`; clean=true, lease_absent=true, registration_absent=true, path_absent=true; two restorations verified.
- **Source-integrity evidence:** before/after byte-identical at the same HEAD/tree/index tree; status, staged diff, worktree diff and untracked bytes all zero; 1,454 tracked paths / 37,492,821 logical B; index 214,230 B sha256 `ad333fd607ca32b05a92b049a8c731b3cd7a5b0a408c344ae8991bba1e9cea95`; local config 13 entries sha256 `8eaeb80bf8932cd695567f6da4b40b2b03e348b560911d49dd5b41e00c7593d7`; worktree config 0 entries; global config 8 entries sha256 `05afc326d61685e8c0f9bab960428db36968ad59596f6a11df393089811d3f02`; refs 162 sha256 `f918252afb926061a99c17675fb4ff2739d058635c7aa8680d90044982b6063e`; 71 worktrees and worktree-list sha256 `0349290b2b48c337413031c25e6526f10f5bec28d2e88ac5c99b103a836a87ba`; Git common directory unchanged.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909 --assert-clean --json` exited 0 with managed path count 0, registered count 0, allocated/logical bytes 0, no duplicate owners, private object stores, registry divergence or violations.

## Protected independent admission

```json
{"admission_started_at":"2026-09-09T21:04:11.161Z","admitted_writer_rows":[{"final_head":"46edbd4a598c9dc04d57913ed43e9635f5381113","joined_at":"2026-09-09T21:03:02.755960+00:00","owner":"01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-1"],"collector_status":"no-op","expected_base":"46edbd4a598c9dc04d57913ed43e9635f5381113","final_head":"46edbd4a598c9dc04d57913ed43e9635f5381113","owner":"01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"49baae9bb7bb7884a9f40956ff5ce66852f4afe9","joined_at":"2026-09-09T21:03:03.794774+00:00","owner":"orchestrator:integration-r28","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/evidence/round-28/open-refs-25.json","docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md","docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md","tests/test_brain_memory_contract.py","tests/test_brain_memory_setup_contract.py","tests/test_codex_thread.py","tests/test_context_budget_rerecord.py","tests/test_continuous_mode_contract.py","tests/test_launch_preconditions.py","tests/test_report_content_contract.py","tests/test_round_close.py","tests/test_runtime_execution_contract.py"],"cards":[],"collector_status":"normal","expected_base":"46edbd4a598c9dc04d57913ed43e9635f5381113","final_head":"49baae9bb7bb7884a9f40956ff5ce66852f4afe9","owner":"orchestrator:integration-r28","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"ultra","accepted_model":"gpt-5.6-sol","admitted_writer_owners":["01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","orchestrator:integration-r28"],"execution_owner":"verifier:round28-native","expected_base":"49baae9bb7bb7884a9f40956ff5ce66852f4afe9","issued_at":"2026-09-09T21:04:11.161Z","no_history_run_id":"01a087fc-3513-7672-8ab9-2a94c8d1252d","verdict_owner":"verdict:round28-native"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"ultra","verifier_resolved_model":"gpt-5.6-sol"}
```

## Round evidence collection command

```text
python3 tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909 --guide /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909/docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md --wave 1 --capture /private/tmp/plumbrule-20260909-flow/collection-ready-verification-2/writer-capture.json --capture /private/tmp/plumbrule-20260909-flow/collection-ready-verification-2/integration-capture.json --admitted-head 49baae9bb7bb7884a9f40956ff5ce66852f4afe9 --integration-path tests/test_brain_memory_contract.py --integration-repair 'tests/test_brain_memory_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) ReceiptProfileContractTests.test_both_skills_apply_profiles_only_to_qualifying_tasks' --integration-path tests/test_brain_memory_setup_contract.py --integration-repair 'tests/test_brain_memory_setup_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) SelectiveSessionNoteContractTests.test_both_session_start_hooks_apply_the_same_selective_gate, SelectiveSessionNoteContractTests.test_both_skills_select_a_profile_only_after_qualification, SelectiveSessionNoteContractTests.test_the_injected_pointer_block_applies_the_selective_gate, SelectiveSessionNoteContractTests.test_the_marker_check_is_derived_rather_than_pinned_to_one_version' --integration-path tests/test_codex_thread.py --integration-repair 'tests/test_codex_thread.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) CodexThreadTests.test_same_host_verifier_binds_its_native_rollout_without_a_worker' --integration-path tests/test_context_budget_rerecord.py --integration-repair 'tests/test_context_budget_rerecord.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) ContextBudgetRerecordTests.test_explicit_provenance_advance_uses_two_real_committed_git_passes' --integration-path tests/test_continuous_mode_contract.py --integration-repair 'tests/test_continuous_mode_contract.py=/private/tmp/plumbrule-20260909-flow/observation-gate-failure.txt: tests.test_continuous_mode_contract.ProgressStatusDisplayTests.test_the_live_ledger_reads_its_newest_observation refused the legitimate new observation because it pinned an earlier round'"'"'s whole status sentence; retain the reader equality and derive its expected value from the live highest Iter row' --integration-path tests/test_launch_preconditions.py --integration-repair 'tests/test_launch_preconditions.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) HeadResolutionTests.test_a_dirty_ancestor_tree_does_not_auto_recover, ManagedCodexLauncherTests.test_a_same_host_verifier_records_no_worker_declaration' --integration-path tests/test_report_content_contract.py --integration-repair 'tests/test_report_content_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) CardResultReadingTests.test_the_round_23_dict_comprehension_requires_all_five_output_keys' --integration-path tests/test_runtime_execution_contract.py --integration-repair 'tests/test_runtime_execution_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean, tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) GuideTimeSourceFindingFloorTests.test_round_23_op_04_is_read_at_its_adding_commit, ReadingAtGuideTimeScopeTests.test_round_23_defects_live_in_the_shared_composed_scope_ceiling'
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 6 |
| DoD points met | 6 (100%) |
| Tests required | 7 focused split-register methods |
| Tests existing | 7 (100%) |
| Tests passing | 7 / 7 focused; 3502 / 3502 whole suite |
| Falsifiability samples recorded | 1 of 1 walked cards; 4 of 4 sampled assertion identities discriminated |
| Branch coverage (changed files) | `tools/round_close.py` 93% branch coverage |
| Mutation score (changed files) | 4 / 4 sampled identities discriminated; bounded sample, not a whole-file mutation score |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculation: `(1 * 1.0 + 0 * 0.5) / (1 - 0) * 100 = 100%`.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | verified | `49baae9bb7bb7884a9f40956ff5ce66852f4afe9` first: the two exact guide readings, in guide command order and both exit 0, returned ``{'iters_in_the_first_table': ['0', '1', '2', '3', '4', '5', '6', '13', '14', '15', '16', '17', '18', '19', '21', '22', '23', '24', '25'], 'newest_iter_in_the_file': 25}`` and ``{'replay_iter': '25', 'progress': '**ELI5:** newest'}``; seven focused split-register methods passed, the 3,502-test suite passed, and both managed mutation groups matched their independently declared red sets. |

## Verification chain

- Report under test: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-verify-report-20260909-2303.md`
- Attempted set: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`
- Re-measured set: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-R28-G1` | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InBvc2l0aW9uLCBfID0gcm93c1swXSIsIm9sZCI6InBvc2l0aW9uLCBfID0gbWF4KHJvd3MsIGtleT1sYW1iZGEgaXRlbTogaW50KGl0ZW1bMV1bMF0pKSIsInRhcmdldCI6InRvb2xzL3JvdW5kX2Nsb3NlLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909 --ref 49baae9bb7bb7884a9f40956ff5ce66852f4afe9 --owner verifier:round28-native-main --spec .round28-verifier-main-probes.json --max-live-owners 1 --max-managed-bytes 1073741824 --min-free-bytes 2147483648 --json` | match | `tests.test_round_close.SplitRegisterTests.test_append_is_idempotent_across_blocks_and_keeps_the_newest_block`, `tests.test_round_close.SplitRegisterTests.test_malformed_newest_row_refuses_instead_of_falling_back`, `tests.test_round_close.SplitRegisterTests.test_numeric_latest_wins_across_headers_and_headerless_blocks` |
| `PROBE-R28-G2` | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InBvc2l0aW9uLCBfID0gcm93c1swXSIsIm9sZCI6InBvc2l0aW9uLCBfID0gcm93c1stMV0iLCJ0YXJnZXQiOiJ0b29scy9yb3VuZF9jbG9zZS5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909 --ref 49baae9bb7bb7884a9f40956ff5ce66852f4afe9 --owner verifier:round28-native-main --spec .round28-verifier-main-probes.json --max-live-owners 1 --max-managed-bytes 1073741824 --min-free-bytes 2147483648 --json` | match | `tests.test_round_close.SplitRegisterTests.test_stage_register_uses_final_matching_block_and_global_identity` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | 13 | 4 = ceil(sqrt(13)), ordered sample: `tests.test_round_close.SplitRegisterTests.test_numeric_latest_wins_across_headers_and_headerless_blocks::assertEqual@1362`; `tests.test_round_close.SplitRegisterTests.test_malformed_newest_row_refuses_instead_of_falling_back::assertRaisesRegex@1406`; `tests.test_round_close.SplitRegisterTests.test_append_is_idempotent_across_blocks_and_keeps_the_newest_block::assertEqual@1452`; `tests.test_round_close.SplitRegisterTests.test_stage_register_uses_final_matching_block_and_global_identity::assertEqual@1466` | `G1` pilot: `position, _ = max(rows, key=lambda item: int(item[1][0]))` → `position, _ = rows[0]`; `G2` pilot: `position, _ = rows[-1]` → `position, _ = rows[0]`; both in command group `C1`; predictions fixed before execution. | `G1`: `tests.test_round_close.SplitRegisterTests.test_append_is_idempotent_across_blocks_and_keeps_the_newest_block, tests.test_round_close.SplitRegisterTests.test_malformed_newest_row_refuses_instead_of_falling_back, tests.test_round_close.SplitRegisterTests.test_numeric_latest_wins_across_headers_and_headerless_blocks`; `G2`: `tests.test_round_close.SplitRegisterTests.test_stage_register_uses_final_matching_block_and_global_identity` | byte-identical, 2/2; `G=2`, `C=1`, `F=0`; three planned and observed command actions versus eight singleton actions; one measured baseline and one inherited baseline; no fail-stop or automatic fallback. |

The raw ordered assertion population introduced by `c39821c7e9684ef059e495cf3c77f9761aa79334` and retained at the admitted HEAD is:

1. `tests.test_round_close.SplitRegisterTests.test_numeric_latest_wins_across_headers_and_headerless_blocks::assertEqual@1362`
2. `tests.test_round_close.SplitRegisterTests.test_numeric_latest_wins_across_headers_and_headerless_blocks::assertEqual@1368`
3. `tests.test_round_close.SplitRegisterTests.test_empty_first_table_does_not_hide_a_later_row::assertEqual@1379`
4. `tests.test_round_close.SplitRegisterTests.test_unrelated_numeric_table_cannot_replace_the_latest_observation::assertEqual@1389`
5. `tests.test_round_close.SplitRegisterTests.test_unrelated_numeric_table_cannot_replace_the_latest_observation::assertRaisesRegex@1393`
6. `tests.test_round_close.SplitRegisterTests.test_malformed_newest_row_refuses_instead_of_falling_back::assertRaisesRegex@1406`
7. `tests.test_round_close.SplitRegisterTests.test_repeated_header_cannot_silently_reorder_cells::assertRaisesRegex@1418`
8. `tests.test_round_close.SplitRegisterTests.test_append_is_idempotent_across_blocks_and_keeps_the_newest_block::assertEqual@1443`
9. `tests.test_round_close.SplitRegisterTests.test_append_is_idempotent_across_blocks_and_keeps_the_newest_block::assertEqual@1444`
10. `tests.test_round_close.SplitRegisterTests.test_append_is_idempotent_across_blocks_and_keeps_the_newest_block::assertEqual@1452`
11. `tests.test_round_close.SplitRegisterTests.test_stage_register_uses_final_matching_block_and_global_identity::assertEqual@1466`
12. `tests.test_round_close.SplitRegisterTests.test_stage_register_uses_final_matching_block_and_global_identity::assertEqual@1477`
13. `tests.test_round_close.SplitRegisterTests.test_stage_register_uses_final_matching_block_and_global_identity::assertEqual@1478`

## Card walk

| Point | Card | Test / reading | Current result | Verdict |
|-------|------|----------------|----------------|---------|
| DoD 1 — behavioural current row | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | corrected behavioural guide reading | exit 0; exact value ``{'replay_iter': '25', 'progress': '**ELI5:** newest'}`` | met |
| DoD 2 — repeated/headerless/physical order | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `test_numeric_latest_wins_across_headers_and_headerless_blocks` | both header forms and both physical orders select Iter 25 for replay and display | met |
| DoD 3 — append identity and placement | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `test_append_is_idempotent_across_blocks_and_keeps_the_newest_block` | existing identity returns done without a byte change; new identity enters the newest block | met |
| DoD 4 — unrelated and malformed data | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `test_unrelated_numeric_table_cannot_replace_the_latest_observation`; `test_malformed_newest_row_refuses_instead_of_falling_back`; `test_repeated_header_cannot_silently_reorder_cells` | unrelated table ignored; absent header and malformed/new-schema rows refuse by name | met |
| DoD 5 — regression coverage | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `tests.test_round_close.SplitRegisterTests` | all seven focused methods pass inside the 3,502-test run | met |
| DoD 6 — permanent full gate | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `python3 /private/tmp/plumbrule-20260909-flow/run_release.py ...` | fresh output directory: all 12 exits 0 and all five floors clear | met |
| Edge 1 — empty first table | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `test_empty_first_table_does_not_hide_a_later_row` | later valid row is readable | met |
| Edge 2 — no matching header | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `test_unrelated_numeric_table_cannot_replace_the_latest_observation` | raises `RoundCloseError` containing `no table starting` | met |
| Edge 3 — malformed newest row | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `test_malformed_newest_row_refuses_instead_of_falling_back` | both display and replay refuse instead of selecting Iter 24 | met |
| Edge 4 — repeated append | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `test_append_is_idempotent_across_blocks_and_keeps_the_newest_block`; `test_stage_register_uses_final_matching_block_and_global_identity` | register bytes remain unchanged | met |
| Unit scenario | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | numeric latest test | Iter 25 wins with 24/25 in either order | met |
| Integration scenario | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | exact throwaway-ledger guide reading | display and replay return the later headerless Iter 25 observation | met |
| Regression scenario | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | stage-register test | global identity is found across repeated headers and surrounding prose is untouched | met |

## Per-card verification

### IMPL-1 — Select the current row across split register tables ✅

**Status:** Verified at the admitted HEAD; every DoD, edge case and requested scenario has independent current evidence.

**DoD checklist:**
- [x] Behavioural reading returns Iter 25 and newest progress — exact exit-0 mapping recorded in Card verification at `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`.
- [x] Repeated headers, headerless blocks and earlier greatest iteration agree — numeric-latest test passes across the four permutations.
- [x] Append identity is global and append placement uses the selected block — append and stage tests pass; both probe mutations discriminate these paths.
- [x] Unrelated tables cannot become registers and malformed selected rows refuse — three named refusal/negative-control tests pass.
- [x] Existing and seven new focused tests pass.
- [x] Fresh complete permanent local gate passes — all 12 command exits are 0.

**Tests:**
- Unit: ✅ seven split-register methods pass.
- Integration: ✅ exact static and behavioural guide commands both exit 0 at the admitted HEAD.
- Regression: ✅ 3,502 tests across 57 modules pass; 0 failed.

**Edge cases:**
- ✅ Empty first table followed by a matching headerless row is readable.
- ✅ A document with no matching header refuses.
- ✅ A malformed newest row refuses without older-row fallback.
- ✅ Repeating an append preserves bytes.

**Architecture:** ✅ One shared current-row selector feeds display, replay and append; Iter registers choose the greatest nonnegative Iter while non-Iter registers retain last-in-file order.

**Notes:** Managed probes were executed only in the shipped managed workspace route. Source/index/refs/config/Git-administration snapshots are byte-identical before and after, and the exclusive audit is zero.

---

## Holistic audit

### Consistency across cards — ✅
The one card has one selector contract across all three consumers. The exact source observable, focused tests and mutation red sets agree on the same current-row semantics.

### Regressions — ✅
The valid fresh release attempt recorded 3,502 tests in 286.8 s across 57 modules with 0 failed. All 12 published gate commands exited 0. The five branch-coverage floors were 93%, 86%, 88%, 87% and 98%. `finding_guard.py check` reported 1,205 findings, 1,256 cards, 135 open and 1,013 Git-visible artifacts with 0 changed since base. The first release attempt is retained separately as environmentally invalid: command 1 exited 1 after 289.003 s and its log contains `No space left on device`; it was not used for conformance after the fresh-directory rerun succeeded.

### Missed aspects — ✅
The source report’s OP-12 intent is covered: replay, progress and append now read the same selected register row, including headerless continuation blocks. The guide’s deliberate omissions remain outside this exact invocation.

### Implementation cleanliness — ✅
The implementation stays in `tools/round_close.py` with focused regression coverage in `tests/test_round_close.py`; no debug residue, TODO, new dependency or secondary state store was found.

### Quality metrics — ✅
`tools/round_close.py` reports 93% branch coverage from the full run. Four sampled assertion identities were discriminated by two meaningful pilots; both predictions matched, all four expected tests reddened, and both restores were byte-identical.

### Security & performance of new code — ✅
The reader accepts local Markdown paths already supplied by trusted callers, scans bounded file content once, validates schema before selection, and adds no network, authorization or retry surface. Numeric ordering uses integer conversion over candidate rows; no unbounded external loop was introduced.

### Independent-invocation prefix — ⚠️
Canonical native protected admission is valid, but D-07 is not fully discharged by this launch. The required full verifier prefix is 26,979 B with sha256 `77c08cc77d933b8082de745d00adc523e7297b8699ff97c6a5657af43e034b5a`; `verification-prefix-check.json` records `prompt_file_begins_full_prefix=false` and `spawn_message_begins_full_prefix=false`. This is an orchestration-process limitation outside IMPL-1, not a target implementation defect, and this report does not claim otherwise.

## Findings (sorted by severity)

No target IV finding was emitted.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

## Recommendation

✅ **Implementation complete for `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`** — the card is verified and all global checks are green. No target repair or IV plan is required. D-07 remains separately undischargeable from this launch because neither the verifier prompt file nor the actual spawn message began with the required full prefix; a later orchestration run must supply that prefix before claiming D-07 closure.

## Handoff
- Source: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md`, `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md`, `none`
- Scope: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`
- State: `verified`
- Evidence: `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; exact guide readings both exit 0; managed probes A=13/S=4, G=2/C=1/F=0 with both pilots matching; `python3 tools/concurrent_test_run.py` recorded 3,502 tests across 57 modules, 0 failed; all 12 published local-gate exits are 0.
- Next: `none` for IMPL-1; separately repeat the protected verifier launch with the full D-07 prefix before claiming that process control discharged.
