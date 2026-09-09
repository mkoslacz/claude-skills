# Implementation Verification Report — read the current register row

**Delivery round:** 28 of 50
**Source:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md`, `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md`, `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-verify-report-20260909-2303.md`

## Verification moment
- **Date:** 2026-09-10 01:09:10 +0200
- **Branch:** codex/review-cycle-r28
- **Commit:** `8c89bb72553a75066b3dbe1a1cd06d09256748a7` — docs: reconcile 86 operator decisions and record verifier launch gap
- **Impl guide:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md`
- **Implementation report:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-verify-report-20260909-2303.md`
- **Attempted cards:** `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`
- **Source reports:** `docs/audits/operator-findings-20260908-2230-round-25-package.md`
- **Reviewer:** Codex (impl-verify skill), fresh independent verifier
- **Toolkit version:** 14.0.0
- **Reasoning tier applied:** verification final/default resolved to `gpt-5.6-sol` at `ultra`; final implementation high/default resolved to `gpt-5.6-sol` at `ultra`
- **Protected admission:** complete; `resolved_model=gpt-5.6-sol`; `resolved_effort=ultra`; `expected_base=8c89bb72553a75066b3dbe1a1cd06d09256748a7`; `no_history_run_id=01a0884d-1cd5-7f70-881b-1d80ce758e97`; `execution_owner=verifier:round28-final-native`; `verdict_owner=verdict:round28-final-native`
- **Round evidence collection:** exit 0 at admitted HEAD `8c89bb72553a75066b3dbe1a1cd06d09256748a7`; exact command is reproduced under `## Round evidence collection command`.
- **Routing receipt:** supplied target `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-12` and current scope `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`; direct Codex no-history verifier route at final/default; expected base and started HEAD `8c89bb72553a75066b3dbe1a1cd06d09256748a7`; workspace `/Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909`; execution owner `verifier:round28-final-native`; verdict owner `verdict:round28-final-native`; this is the explicitly requested canonical-prefix retry, with no fallback or escalation.
- **Cost vector:** native tokens unavailable; money unavailable. prompt/context bytes: 30,876 B for the exact UTF-8 verifier launch message; its 26,979 B canonical full-prefix context is separately measured. Wall clock 2197.879 s from admitted-state start to report allocation; the permanent local release commands account for 350.623 s and the managed probe owner for 7.237 s. Coordination: 1 launch, 0 handoffs, 1 blocking wait, 1 retry, and no child agents, derived from the code-owned receipt event identities below.
- **Managed-probe capacity evidence:** limits `max_live_owners=1`, `max_managed_bytes=1073741824`, `min_free_bytes=536870912`; the 512 MiB reserve was selected after the temporary post-suite reading of 1,139,116 KiB free and is a resource replan, not a quality-floor change. Conservative checkout estimate 41,263,104 allocated B / 37,697,955 logical B from Git blob sizes rounded to the 4,096-B allocation unit plus checkout metadata; free bytes 3,273,838,592 before and 3,257,352,192 after allocation; managed allocated bytes 0 before and 40,734,720 after; live owners 0 before and 1 after; admitted and completed successfully.
- **Managed-probe owner closeout:** `verifier:round28-final-native-main`; clean=true, lease_absent=true, registration_absent=true, path_absent=true; two restorations verified.
- **Source-integrity evidence:** before/after JSON is byte-identical at HEAD `8c89bb72553a75066b3dbe1a1cd06d09256748a7`, tree/index tree `181cbe29d47b1f33b3edc2cc3fc0ec39b3f4e2ea`; status, staged diff, worktree diff and untracked bytes all zero; 1,457 tracked paths / 37,692,925 logical B; index 214,654 B sha256 `272d3fec942c9362ce7ddeba2703988740ede64f49c8a4a4b4b1059f5038c30b`; local config 13 entries sha256 `8eaeb80bf8932cd695567f6da4b40b2b03e348b560911d49dd5b41e00c7593d7`; worktree config 0 entries; global config 8 entries sha256 `05afc326d61685e8c0f9bab960428db36968ad59596f6a11df393089811d3f02`; refs 162 sha256 `b469ed928231851b6608fc205bb88c38cc2306b4b91c6a1c848f91a986c88ed3`; 71 worktrees and worktree-list sha256 `1d97e3558710b951363b118c2884e6c2ba7e96a8ed0f1f80b8eb105ad4ffce5e`; Git common directory and administration-name digests unchanged.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909 --assert-clean --json` exited 0 with managed path count 0, registered count 0, allocated/logical bytes 0, no duplicate owners, private object stores, registry divergence or violations.

## Protected independent admission

```json
{"admission_started_at":"2026-09-09T22:32:32.610Z","admitted_writer_rows":[{"final_head":"46edbd4a598c9dc04d57913ed43e9635f5381113","joined_at":"2026-09-09T22:27:17.871004+00:00","owner":"01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-1"],"collector_status":"no-op","expected_base":"46edbd4a598c9dc04d57913ed43e9635f5381113","final_head":"46edbd4a598c9dc04d57913ed43e9635f5381113","owner":"01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"8c89bb72553a75066b3dbe1a1cd06d09256748a7","joined_at":"2026-09-09T22:27:18.326992+00:00","owner":"orchestrator:integration-r28","terminal_receipt":{"actual_changed_paths":["docs/audits/operator-decisions-20260910-0025.md","docs/cycle-state/evidence/round-28/open-refs-25.json","docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md","docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md","docs/impl-guides/historical-direct-repair-reconciliation-verify-report-20260909-2303.md","docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md","docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-verify-report-20260909-2303.md","tests/test_brain_memory_contract.py","tests/test_brain_memory_setup_contract.py","tests/test_codex_thread.py","tests/test_context_budget_rerecord.py","tests/test_continuous_mode_contract.py","tests/test_launch_preconditions.py","tests/test_report_content_contract.py","tests/test_round_close.py","tests/test_runtime_execution_contract.py"],"cards":[],"collector_status":"normal","expected_base":"46edbd4a598c9dc04d57913ed43e9635f5381113","final_head":"8c89bb72553a75066b3dbe1a1cd06d09256748a7","owner":"orchestrator:integration-r28","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"ultra","accepted_model":"gpt-5.6-sol","admitted_writer_owners":["01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","orchestrator:integration-r28"],"execution_owner":"verifier:round28-final-native","expected_base":"8c89bb72553a75066b3dbe1a1cd06d09256748a7","issued_at":"2026-09-09T22:32:32.610Z","no_history_run_id":"01a0884d-1cd5-7f70-881b-1d80ce758e97","verdict_owner":"verdict:round28-final-native"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"ultra","verifier_resolved_model":"gpt-5.6-sol"}
```

## Round evidence collection command

```text
python3 tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909 --guide /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909/docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md --wave 1 --capture /private/tmp/plumbrule-20260909-flow/collection-ready-verification-final/writer-capture.json --capture /private/tmp/plumbrule-20260909-flow/collection-ready-verification-final/integration-capture.json --admitted-head 8c89bb72553a75066b3dbe1a1cd06d09256748a7 --integration-path tests/test_brain_memory_contract.py --integration-repair 'tests/test_brain_memory_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) ReceiptProfileContractTests.test_both_skills_apply_profiles_only_to_qualifying_tasks' --integration-path tests/test_brain_memory_setup_contract.py --integration-repair 'tests/test_brain_memory_setup_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) SelectiveSessionNoteContractTests.test_both_session_start_hooks_apply_the_same_selective_gate, SelectiveSessionNoteContractTests.test_both_skills_select_a_profile_only_after_qualification, SelectiveSessionNoteContractTests.test_the_injected_pointer_block_applies_the_selective_gate, SelectiveSessionNoteContractTests.test_the_marker_check_is_derived_rather_than_pinned_to_one_version' --integration-path tests/test_codex_thread.py --integration-repair 'tests/test_codex_thread.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) CodexThreadTests.test_same_host_verifier_binds_its_native_rollout_without_a_worker' --integration-path tests/test_context_budget_rerecord.py --integration-repair 'tests/test_context_budget_rerecord.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) ContextBudgetRerecordTests.test_explicit_provenance_advance_uses_two_real_committed_git_passes' --integration-path tests/test_continuous_mode_contract.py --integration-repair 'tests/test_continuous_mode_contract.py=/private/tmp/plumbrule-20260909-flow/observation-gate-failure.txt: tests.test_continuous_mode_contract.ProgressStatusDisplayTests.test_the_live_ledger_reads_its_newest_observation refused the legitimate new observation because it pinned an earlier round'"'"'s whole status sentence; retain the reader equality and derive its expected value from the live highest Iter row' --integration-path tests/test_launch_preconditions.py --integration-repair 'tests/test_launch_preconditions.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) HeadResolutionTests.test_a_dirty_ancestor_tree_does_not_auto_recover, ManagedCodexLauncherTests.test_a_same_host_verifier_records_no_worker_declaration' --integration-path tests/test_report_content_contract.py --integration-repair 'tests/test_report_content_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) CardResultReadingTests.test_the_round_23_dict_comprehension_requires_all_five_output_keys' --integration-path tests/test_runtime_execution_contract.py --integration-repair 'tests/test_runtime_execution_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean, tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) GuideTimeSourceFindingFloorTests.test_round_23_op_04_is_read_at_its_adding_commit, ReadingAtGuideTimeScopeTests.test_round_23_defects_live_in_the_shared_composed_scope_ceiling'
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
| Tests passing | 7 / 7 focused inside the full run; 3502 / 3502 whole suite |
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
| `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | verified | `8c89bb72553a75066b3dbe1a1cd06d09256748a7` first: the guide's source and corrected behavioural readings each exited 0 and returned ``{'iters_in_the_first_table': ['0', '1', '2', '3', '4', '5', '6', '13', '14', '15', '16', '17', '18', '19', '21', '22', '23', '24', '25'], 'newest_iter_in_the_file': 25}`` and ``{'replay_iter': '25', 'progress': '**ELI5:** newest'}``; the named negative-control command also exited 0 and printed `RoundCloseError` with `negative-control: no table starting &#124; Iter &#124; in the register`; the 3,502-test full suite contains all seven focused methods and passed; both managed mutation groups matched their independently declared red sets. |

## Verification chain

- Report under test: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md`
- Previous verification-chain head: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-verify-report-20260909-2303.md`
- New head: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-verify-report-20260910-0028.md`
- Attempted set: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`
- Re-measured set: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-R28-FINAL-G1` | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InBvc2l0aW9uLCBfID0gcm93c1swXSIsIm9sZCI6InBvc2l0aW9uLCBfID0gbWF4KHJvd3MsIGtleT1sYW1iZGEgaXRlbTogaW50KGl0ZW1bMV1bMF0pKSIsInRhcmdldCI6InRvb2xzL3JvdW5kX2Nsb3NlLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909 --ref 8c89bb72553a75066b3dbe1a1cd06d09256748a7 --owner verifier:round28-final-native-main --spec .round28-verifier-final-probes.json --max-live-owners 1 --max-managed-bytes 1073741824 --min-free-bytes 536870912 --json` | match | `tests.test_round_close.SplitRegisterTests.test_append_is_idempotent_across_blocks_and_keeps_the_newest_block`; `tests.test_round_close.SplitRegisterTests.test_malformed_newest_row_refuses_instead_of_falling_back`; `tests.test_round_close.SplitRegisterTests.test_numeric_latest_wins_across_headers_and_headerless_blocks` |
| `PROBE-R28-FINAL-G2` | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InBvc2l0aW9uLCBfID0gcm93c1swXSIsIm9sZCI6InBvc2l0aW9uLCBfID0gcm93c1stMV0iLCJ0YXJnZXQiOiJ0b29scy9yb3VuZF9jbG9zZS5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909 --ref 8c89bb72553a75066b3dbe1a1cd06d09256748a7 --owner verifier:round28-final-native-main --spec .round28-verifier-final-probes.json --max-live-owners 1 --max-managed-bytes 1073741824 --min-free-bytes 536870912 --json` | match | `tests.test_round_close.SplitRegisterTests.test_stage_register_uses_final_matching_block_and_global_identity` |

Every observed test identity above is quoted individually and preserves the runner's exact observed set; no tested-but-green identity was added.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | 13 | 4 = ceil(sqrt(13)), ordered sample: `tests.test_round_close.SplitRegisterTests.test_numeric_latest_wins_across_headers_and_headerless_blocks::assertEqual@1362`; `tests.test_round_close.SplitRegisterTests.test_malformed_newest_row_refuses_instead_of_falling_back::assertRaisesRegex@1406`; `tests.test_round_close.SplitRegisterTests.test_append_is_idempotent_across_blocks_and_keeps_the_newest_block::assertEqual@1452`; `tests.test_round_close.SplitRegisterTests.test_stage_register_uses_final_matching_block_and_global_identity::assertEqual@1466` | `G1` pilot: `position, _ = max(rows, key=lambda item: int(item[1][0]))` → `position, _ = rows[0]`; `G2` pilot: `position, _ = rows[-1]` → `position, _ = rows[0]`; both in command group `C1`; predictions fixed before execution. | `G1`: `tests.test_round_close.SplitRegisterTests.test_append_is_idempotent_across_blocks_and_keeps_the_newest_block`; `tests.test_round_close.SplitRegisterTests.test_malformed_newest_row_refuses_instead_of_falling_back`; `tests.test_round_close.SplitRegisterTests.test_numeric_latest_wins_across_headers_and_headerless_blocks`; `G2`: `tests.test_round_close.SplitRegisterTests.test_stage_register_uses_final_matching_block_and_global_identity` | byte-identical, 2/2; `G=2`, `C=1`, `F=0`; three planned and observed command actions versus eight singleton actions; one measured baseline and one inherited baseline; reset count 1 with zero failures; no fail-stop or automatic fallback. |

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
| DoD 2 — repeated/headerless/physical order | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `test_numeric_latest_wins_across_headers_and_headerless_blocks` | both header forms and both physical orders select Iter 25 for replay and display; sampled mutation reddened this exact test | met |
| DoD 3 — append identity and placement | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `test_append_is_idempotent_across_blocks_and_keeps_the_newest_block` | existing identity returns done without a byte change; new identity enters the selected block; sampled mutation reddened this exact test | met |
| DoD 4 — unrelated and malformed data | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | named negative-control command; `test_unrelated_numeric_table_cannot_replace_the_latest_observation`; `test_malformed_newest_row_refuses_instead_of_falling_back`; `test_repeated_header_cannot_silently_reorder_cells` | negative control exits 0 with ``{'error_type': 'RoundCloseError', 'message': 'negative-control: no table starting &#124; Iter &#124; in the register'}``; unrelated headed table ignored; malformed and changed-schema rows refuse by name | met |
| DoD 5 — regression coverage | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `tests.test_round_close.SplitRegisterTests` inside `python3 tools/concurrent_test_run.py` | all seven focused methods are present and the containing full module passed in the 3,502-test run | met |
| DoD 6 — permanent full gate | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `python3 /private/tmp/plumbrule-20260909-flow/run_release.py /private/tmp/plumbrule-20260909-flow/verification-final/full-release-01` | fresh exclusive output: all 12 command exits 0 and all five coverage floors clear | met |
| Edge 1 — empty first table | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `test_empty_first_table_does_not_hide_a_later_row` | later valid row is readable | met |
| Edge 2 — no matching header | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | guide's `references/review-lifecycle.md` negative control | raises named `RoundCloseError`: `negative-control: no table starting &#124; Iter &#124; in the register` | met |
| Edge 3 — malformed newest row | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `test_malformed_newest_row_refuses_instead_of_falling_back` | both display and replay refuse instead of selecting Iter 24; sampled mutation reddened this exact test | met |
| Edge 4 — repeated append | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | `test_append_is_idempotent_across_blocks_and_keeps_the_newest_block`; `test_stage_register_uses_final_matching_block_and_global_identity` | register bytes remain unchanged | met |
| Unit scenario | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | numeric-latest test | Iter 25 wins with 24/25 in either order | met |
| Integration scenario | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | exact throwaway-ledger guide reading | display and replay return the later headerless Iter 25 observation | met |
| Regression scenario | `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1` | stage-register test | global identity is found across repeated headers and surrounding prose is untouched; sampled mutation reddened this exact test | met |

## Per-card verification

### IMPL-1 — Select the current row across split register tables ✅

**Status:** Verified at the admitted HEAD; every DoD, edge case and requested scenario has independent current evidence.

**DoD checklist:**
- [x] Behavioural reading returns Iter 25 and newest progress — exact exit-0 mapping recorded above at `8c89bb72553a75066b3dbe1a1cd06d09256748a7`.
- [x] Repeated headers, headerless blocks and an earlier greatest iteration agree — the four permutations pass, and the numeric-selection mutation reddens the relevant test.
- [x] Append identity is global and append placement uses the selected block — append and stage tests pass, and both selector mutations discriminate these paths.
- [x] Unrelated tables cannot become registers and malformed selected rows refuse — the exact negative-control command and three named focused tests pass.
- [x] Existing tests and all seven focused split-register methods pass in the fresh full run.
- [x] The complete permanent local gate passes from one exclusive recorder run — all 12 command exits are 0.

**Tests:**
- Unit: ✅ seven focused split-register methods are present and pass inside the full suite.
- Integration: ✅ exact static, behavioural and negative-control guide commands each exit 0 at the admitted HEAD.
- Regression: ✅ 3502 tests across 57 modules pass; 0 failed.

**Edge cases:**
- ✅ Empty first table followed by a matching headerless row is readable.
- ✅ A document with no matching header refuses by `RoundCloseError`.
- ✅ A malformed newest row refuses without older-row fallback.
- ✅ Repeating an append preserves bytes.

**Architecture:** ✅ One shared current-row selector feeds display, replay and append. Iter registers choose the greatest nonnegative Iter; other registers retain last-in-file order. Search across the repository found the selector and its three intended consumer paths in `tools/round_close.py`; no duplicate implementation remains.

**Notes:** The card's pattern has one shared implementation, so the three-occurrence rule is satisfied at the shared mechanism rather than by three inline copies. Managed probes ran only through the shipped scratch-workspace route. No repository code, fixture, configuration, commit, push or memory was changed by this verifier.

---

## Holistic audit

### Consistency across cards — ✅
The sole in-scope card has one selector contract across progress display, replay and append. The source observable, focused tests and two mutation red sets agree on the same current-row semantics.

### Regressions — ✅
The fresh permanent local release record ran 3502 tests in 329.8s across 57 modules with 0 failed. All 12 published commands exited 0 in 350.623s. The five path-specific branch-coverage floors reported 93%, 86%, 88%, 87% and 98%; `tools/round_close.py` itself reported 93%. `finding guard: ok (1205 findings, 1256 cards, 46 open); 1016 artifacts in scope, 1016 Git-visible, 0 changed since the base`. D5's unpaid-CI-billing decision was already settled, so this pass performed no network, authentication or payment investigation; the published local block is the verdict of record.

### Missed aspects — ✅
The source report's OP-12 intent is covered: replay, progress and append read the same selected register row, including headerless continuation blocks. This invocation is scoped only to current round-28 IMPL-1; it performs no historical-card reconciliation and infers no historical outcome.

### Implementation cleanliness — ✅
The production change remains in `tools/round_close.py` with focused coverage in `tests/test_round_close.py`. No debug residue, TODO, new dependency, speculative abstraction or secondary state store was found.

### Quality metrics — ✅
`tools/round_close.py` reports 93% branch coverage from the full run. Four sampled assertion identities were discriminated by two compile-safe pilots; both predictions matched exactly, all four expected test identities reddened, and both restores were byte-identical.

### Security & performance of new code — ✅
The reader operates on local Markdown paths already supplied by trusted callers, scans bounded file content once, validates schema before selection, and adds no network, authorization or retry surface. Numeric ordering uses integer conversion over candidate rows; no unbounded external loop was introduced.

### Independent-invocation prefix — ✅
The canonical protocol digest recomputed as `8ca7443f473912beeaea3c53b5112e954f38518e435df69aee985e84c5c0b9c5`, then the full protocol was read before semantic work. `context_packet.py full-prefix` produced exactly 26,979 B with sha256 `77c08cc77d933b8082de745d00adc523e7297b8699ff97c6a5657af43e034b5a`. The exact planned launch message is 30,876 B, begins byte-for-byte with that full prefix, and its visible first line is `Worker protocol: references/worker-execution-protocol.md`; the received task text visible to this verifier starts with that same header and contains the canonical protocol in full. The native rollout stores the initial task body only as `encrypted_content`, so no unavailable plaintext comparison or decryption is claimed. The prior verification report remains immutable at commit `a19cfefab98326f5f5b274f1c137a6ebb458da26`; `F-134` records that launch's actual missing-prefix defect. This new full pass remedies F-134 by re-running current IMPL-1 under the canonical prefix; it neither erases the prior record nor claims any historical card was re-verified.

## Findings (sorted by severity)

No target IV finding was emitted.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

## Recommendation

✅ **Implementation complete for `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`** — the card is independently verified at `8c89bb72553a75066b3dbe1a1cd06d09256748a7`, every global local gate is green, both managed probe groups match, and the full canonical verifier prefix is present. No target repair or IV plan is required.

## Code-owned cost evidence

```json
{"artifact_commit":"8c89bb72553a75066b3dbe1a1cd06d09256748a7","artifact_path":"docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-verify-report-20260910-0028.md","artifact_sha256":"sha256:dde216991bf2b860b7ab179c7b60685a1b9c84e32cd6b1bd126554ada489a139","coordination":{"handoffs":0,"launches":1,"provenance":"event-identities","retries":1,"waits":1},"events":[{"id":"round28-final-native:launch:verifier","kind":"launch"},{"id":"round28-final-native:wait:full-release-01","kind":"wait"},{"id":"round28-final-native:retry:canonical-prefix","kind":"retry"},{"id":"round28-final-native:close:report","kind":"close"}],"local":{"context_bytes":{"provenance":"context_packet.py full-prefix exact stdout bytes","value":26979},"prompt_bytes":{"provenance":"/private/tmp/plumbrule-20260909-flow/verifier-final-launch-planned-arguments.json message UTF-8 bytes","value":30876},"wall_clock_seconds":{"provenance":"UTC elapsed from direct admission 2026-09-09T22:32:32.610Z to report allocation 2026-09-09T23:09:10.489320+00:00","value":2197.879}},"native":{},"schema":"runtime-cost-receipt-v1"}
```

## Handoff
- Source: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md`, `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md`, `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-verify-report-20260909-2303.md`
- Scope: `docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md#IMPL-1`
- State: `verified`
- Evidence: `8c89bb72553a75066b3dbe1a1cd06d09256748a7`; three exact guide readings exit 0; `python3 tools/concurrent_test_run.py` records 3502 tests across 57 modules with 0 failed; all 12 permanent local-gate commands exit 0; managed probes `A=13`, `S=4`, `G=2`, `C=1`, `F=0` both match.
- Next: `none`
