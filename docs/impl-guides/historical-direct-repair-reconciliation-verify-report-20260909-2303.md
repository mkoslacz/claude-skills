# Targeted Historical Card Reconciliation Verification Report

**Delivery round:** 28 of 50 (bounded reconciliation; not a full pass over the three historical guides)
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md`, `none`

## Verification moment
- **Date:** 2026-09-10 00:10:48 +0200
- **Branch:** codex/review-cycle-r28
- **Commit:** `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`
- **Impl guide:** three exact historical guides listed in `Source`; this report does not synthesize a combined guide.
- **Implementation report:** `none` — the bounded reconciliation does not invent an implementation report for unattempted historical cards.
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md` for the round-12 and round-25 guides; `none` for the pre-cycle merged-v5 guide.
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md` for the round-12 and round-25 guides; `none` for the pre-cycle merged-v5 guide.
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md` for the round-12 and round-25 guides; `none` for the pre-cycle merged-v5 guide.
- **Severity floor:** exact card severities retained from each historical guide; this reconciliation applies no new filter.
- **Start profile:** default where the guide declares it.
- **Previous verification-chain head:** `none` — this is a targeted reconciliation, not a fabricated implementation chain.
- **Attempted cards:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-19`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-26`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-61`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-72`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-9`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-42`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-45`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-62`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11`
- **Source reports:** exact source finding for each of the nine named cards, listed in their detailed sections below.
- **Reviewer:** Codex (independent bounded historical reconciliation under impl-verify)
- **Toolkit version:** 14.0.0
- **Reasoning tier applied:** final/default, `gpt-5.6-sol` at `ultra`; no historical implementation rung is invented.
- **Protected admission:** complete; `resolved_model=gpt-5.6-sol`; `resolved_effort=ultra`; `expected_base=49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; `no_history_run_id=01a087fc-3513-7672-8ab9-2a94c8d1252d`; `execution_owner=verifier:round28-native`; `verdict_owner=verdict:round28-native`
- **Round evidence collection:** the same independently admitted current-HEAD verifier batch; collection exit 0 at `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; exact command is reproduced under `## Round evidence collection command`.
- **Routing receipt:** nine explicitly supplied card refs from `/private/tmp/plumbrule-20260909-flow/historical-reconciliation-scope.json`; current HEAD `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; workspace `/Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909`; execution owner `verifier:round28-native`; verdict owner `verdict:round28-native`; no fallback or escalation.
- **Cost vector:** runtime token count unavailable; spend unavailable; local full-gate command time 301.893 s shared with the admitted verification pass; eight original local source commands executed, one network command withheld by settled D5 scope, plus four literal-DoD reconciliation reads; prompt/context bytes: 6,625 B; launch-argument record 561 B; no runtime-cost receipt claimed.
- **Managed-probe capacity evidence:** not applicable to the historical card judgments; the managed batch belongs only to the new round-28 card.
- **Managed-probe owner closeout:** not applicable; no historical mutation workspace was allocated.
- **Source-integrity evidence:** same byte-identical before/after snapshots as the main pass: clean status/index/worktree, zero untracked bytes, same HEAD/tree/index/config/refs/Git administration.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909 --assert-clean --json` exited 0 with zero managed paths, registrations, bytes and violations.

## Protected independent admission

```json
{"admission_started_at":"2026-09-09T21:04:11.161Z","admitted_writer_rows":[{"final_head":"46edbd4a598c9dc04d57913ed43e9635f5381113","joined_at":"2026-09-09T21:03:02.755960+00:00","owner":"01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-1"],"collector_status":"no-op","expected_base":"46edbd4a598c9dc04d57913ed43e9635f5381113","final_head":"46edbd4a598c9dc04d57913ed43e9635f5381113","owner":"01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"49baae9bb7bb7884a9f40956ff5ce66852f4afe9","joined_at":"2026-09-09T21:03:03.794774+00:00","owner":"orchestrator:integration-r28","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/evidence/round-28/open-refs-25.json","docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md","docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md","tests/test_brain_memory_contract.py","tests/test_brain_memory_setup_contract.py","tests/test_codex_thread.py","tests/test_context_budget_rerecord.py","tests/test_continuous_mode_contract.py","tests/test_launch_preconditions.py","tests/test_report_content_contract.py","tests/test_round_close.py","tests/test_runtime_execution_contract.py"],"cards":[],"collector_status":"normal","expected_base":"46edbd4a598c9dc04d57913ed43e9635f5381113","final_head":"49baae9bb7bb7884a9f40956ff5ce66852f4afe9","owner":"orchestrator:integration-r28","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"ultra","accepted_model":"gpt-5.6-sol","admitted_writer_owners":["01a087ad-9c6d-7fa0-8b6b-0ea8273b4a70","orchestrator:integration-r28"],"execution_owner":"verifier:round28-native","expected_base":"49baae9bb7bb7884a9f40956ff5ce66852f4afe9","issued_at":"2026-09-09T21:04:11.161Z","no_history_run_id":"01a087fc-3513-7672-8ab9-2a94c8d1252d","verdict_owner":"verdict:round28-native"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"ultra","verifier_resolved_model":"gpt-5.6-sol"}
```

## Round evidence collection command

```text
python3 tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909 --guide /Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r28-20260909/docs/impl-guides/round-28-register-reader-impl-guide-20260909-1949.md --wave 1 --capture /private/tmp/plumbrule-20260909-flow/collection-ready-verification-2/writer-capture.json --capture /private/tmp/plumbrule-20260909-flow/collection-ready-verification-2/integration-capture.json --admitted-head 49baae9bb7bb7884a9f40956ff5ce66852f4afe9 --integration-path tests/test_brain_memory_contract.py --integration-repair 'tests/test_brain_memory_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) ReceiptProfileContractTests.test_both_skills_apply_profiles_only_to_qualifying_tasks' --integration-path tests/test_brain_memory_setup_contract.py --integration-repair 'tests/test_brain_memory_setup_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) SelectiveSessionNoteContractTests.test_both_session_start_hooks_apply_the_same_selective_gate, SelectiveSessionNoteContractTests.test_both_skills_select_a_profile_only_after_qualification, SelectiveSessionNoteContractTests.test_the_injected_pointer_block_applies_the_selective_gate, SelectiveSessionNoteContractTests.test_the_marker_check_is_derived_rather_than_pinned_to_one_version' --integration-path tests/test_codex_thread.py --integration-repair 'tests/test_codex_thread.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) CodexThreadTests.test_same_host_verifier_binds_its_native_rollout_without_a_worker' --integration-path tests/test_context_budget_rerecord.py --integration-repair 'tests/test_context_budget_rerecord.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) ContextBudgetRerecordTests.test_explicit_provenance_advance_uses_two_real_committed_git_passes' --integration-path tests/test_continuous_mode_contract.py --integration-repair 'tests/test_continuous_mode_contract.py=/private/tmp/plumbrule-20260909-flow/observation-gate-failure.txt: tests.test_continuous_mode_contract.ProgressStatusDisplayTests.test_the_live_ledger_reads_its_newest_observation refused the legitimate new observation because it pinned an earlier round'"'"'s whole status sentence; retain the reader equality and derive its expected value from the live highest Iter row' --integration-path tests/test_launch_preconditions.py --integration-repair 'tests/test_launch_preconditions.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) HeadResolutionTests.test_a_dirty_ancestor_tree_does_not_auto_recover, ManagedCodexLauncherTests.test_a_same_host_verifier_records_no_worker_declaration' --integration-path tests/test_report_content_contract.py --integration-repair 'tests/test_report_content_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) CardResultReadingTests.test_the_round_23_dict_comprehension_requires_all_five_output_keys' --integration-path tests/test_runtime_execution_contract.py --integration-repair 'tests/test_runtime_execution_contract.py=/private/tmp/plumbrule-20260909-flow/full-release-1/01.log: failing test(s) tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean, tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths; /private/tmp/plumbrule-20260909-flow/full-release-1/declaration-defects.json: affected declaration test(s) GuideTimeSourceFindingFloorTests.test_round_23_op_04_is_read_at_its_adding_commit, ReadingAtGuideTimeScopeTests.test_round_23_defects_live_in_the_shared_composed_scope_ceiling'
```

## Reconciliation boundary

This report independently re-reads only the nine explicitly supplied historical cards at the current commit. It is not a full `/impl-verify` pass over any of the three guides, it creates no implementation report, and it does not re-measure the other 157 cards. Those rows are present as `not checked` so this cumulative artifact cannot erase or silently replace their prior outcomes. A useful surviving behavior does not turn a false literal DoD into `verified`; seven cards therefore remain `partial`.

## Dashboard

| Metric | Value |
|--------|-------|
| Targeted cards | 9 |
| ✅ Implemented / verified | 2 (22.2%) |
| ⚠️ Partial | 7 (77.8%) |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 — retired literals are recorded as unmet, not silently discarded |
| Other guide cards | 157 `not checked` |
| Targeted source readings | 9 total; 8 local commands exit 0, 1 D5-settled network read intentionally not executed |
| Falsifiability samples recorded | 9 rows; 0 mutations because this is bounded current-conformance reconciliation |
| Full regression gate | 3,502 tests / 57 modules / 0 failed; all 12 exits 0 |
| New findings (holistic audit) | 0 |

## Completion score: 61.1% of the nine-card reconciliation set

Calculation: `(2 * 1.0 + 7 * 0.5) / 9 * 100 = 61.1%`. This is not a whole-guide completion score; 157 card rows abstain.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-8` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-9` | partial | `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; cheapness, `needs execution`, two-route and single-pass producer/consumer rules survive, but the named probe-baseline ref the DoD requires to remain open is absent from the current open set. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-10` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-11` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-12` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-13` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-80` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-81` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-82` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-83` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-85` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-14` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-15` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-16` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-17` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-18` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-84` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-19` | partial | `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; permanent local-release policy and deletion-sensitive gate-region tests hold, but this 1905 guide has no implementation report carrying the later operator answer plus the required verbatim billing read; network reading intentionally not repeated. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-20` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-21` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-22` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-23` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-24` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-25` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-26` | partial | `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; scheduling heading, three reasons and phase-contract derivation survive and gates pass, but `review-cycle/SKILL.md` is 42,926 B rather than the card’s literal 33,000-B maximum. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-27` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-28` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-29` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-30` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-31` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-32` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-33` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-34` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-35` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-36` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-37` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-38` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-39` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-40` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-41` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-42` | partial | `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; the live mandated-round tuple is consistent and explicitly unbounded, but the card’s literal `delivery.ceiling_bytes == 137000` is false at the current 255,000-B ceiling. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-43` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-44` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-45` | partial | `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; intake refusal and its deletion-sensitive test survive, but `impl-guide/SKILL.md` is 47,009 B rather than the literal 33,000-B maximum and the extracted matcher subject no longer reproduces the frozen scores. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-46` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-47` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-48` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-49` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-50` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-51` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-52` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-53` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-54` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-55` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-56` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-57` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-58` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-59` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-60` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-61` | partial | `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; installed guard dispatch and planted lookalike tests pass, but the independent corpus sweep finds six live decision-deferred target-relative foreign-target recipes, falsifying the universal recipe DoD. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-62` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-63` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-64` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-65` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-72` | partial | `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; live maxima and successor receipts agree and the source drift reader returns an empty list, but `ContextCostTests` now reports 46 rather than the literal 25 and current evidence does not prove the protected historical diff constraint. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-73` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-74` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-75` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-76` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-66` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-67` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-68` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-69` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-70` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-71` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-1` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-2` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-3` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-4` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-5` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-6` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-7` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-8` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-9` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-10` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-11` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-12` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-13` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-14` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-15` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-16` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-17` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-18` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-19` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-20` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-21` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-22` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-23` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-24` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-25` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-26` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-27` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-28` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-29` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-30` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-31` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-32` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-33` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-34` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-35` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-36` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-37` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-38` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-39` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-40` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-41` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-42` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-43` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-44` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-45` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-46` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-47` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-48` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-49` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-50` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-51` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-52` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-53` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-54` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-55` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-56` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-57` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-58` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-59` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-60` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-61` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-62` | verified | `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; own reader exit 0 returns zero unscoped gate readers, zero whole tests and excludes the control report reader; required modules and the complete local gate pass. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-63` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-64` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-65` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-66` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-67` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-68` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-69` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-70` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-71` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-72` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-73` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-74` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-75` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-76` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-77` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-78` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-1` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-2` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-3` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-4` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-5` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-6` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-7` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-8` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-9` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-10` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11` | verified | `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; the shared artifact-root reference exists, current adoption is 19 skills including both required writers, both-root directions have focused tests, and the lossless gate passes. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-12` | not checked | Outside the explicitly supplied nine-card reconciliation set; no current outcome inferred. |

## Verification chain

- Report under test: `none — targeted reconciliation has no implementation report`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/historical-direct-repair-reconciliation-verify-report-20260909-2303.md`
- Attempted set: `none — no implementation report invented`
- Re-measured set: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-19`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-26`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-61`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-72`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-9`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-42`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-45`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-62`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11`
- Cumulative verified set contributed by this report: `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-62`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-19` | not derived | not sampled — bounded current-conformance reconciliation | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-26` | not derived | not sampled — bounded current-conformance reconciliation | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-61` | not derived | not sampled — bounded current-conformance reconciliation | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-72` | not derived | not sampled — bounded current-conformance reconciliation | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-9` | not derived | not sampled — bounded current-conformance reconciliation | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-42` | not derived | not sampled — bounded current-conformance reconciliation | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-45` | not derived | not sampled — bounded current-conformance reconciliation | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-62` | not derived | not sampled — bounded current-conformance reconciliation | — | — | — |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11` | not derived | not sampled — bounded current-conformance reconciliation | — | — | — |

## Per-card verification

### IMPL-19 — Say what the release gate is while CI has never executed ⚠️

**Card:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-19`
**Source:** `docs/audits/code-review-report-v15.md#CR-01`
**Status:** partial.

Current surviving behavior: all three gate regions call the published local block the permanent release gate, name the workflow-scoped `gh api` route and reject whole-account `gh run list`; deletion-sensitive tests and gate-fence identity pass.

Current source reading: intentionally not executed. Operator D5 already settled billing and the verifier prompt forbids a new CI/billing/auth investigation.

Unmet literal DoD: this 1905 guide has no implementation report that carries the later operator decision answer together with the billing read exit/body verbatim. The prior 1818 report records the billing refusal and explicitly says the operator decision was unanswered; later D5 policy does not rewrite that immutable evidence carrier.

### IMPL-26 — Give review-cycle a derived scheduling step ⚠️

**Card:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-26`
**Source:** `docs/audits/operator-findings-20260819-1713-launch-and-concurrency.md#OP-03`
**Status:** partial.

Current source reading exit 0: the heading list is exactly `['## Scheduling the next invocations']`.

Current surviving behavior: the on-demand scheduling reference distinguishes `not legal yet`, `legal but conflicting` and `deliberately serialised`, calls the phase-contract machinery, and the review-cycle brief-contract module passes.

Unmet literal DoD: `review-cycle/SKILL.md` is 42,926 B, above the immutable card’s 33,000-B maximum. The repository later raised `TARGET_BYTES` to 48,000; that reviewed later policy explains the drift but does not make this card’s literal bound true.

### IMPL-61 — Measure the planted-lookalike half of installed-toolkit gate resolution ⚠️

**Card:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-61`
**Source:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-13`
**Status:** partial.

Current scoped reading exit 0: target-relative recipes in the three protected files are zero, resolved-toolkit recipes are four, and the dispatcher plans the installed absolute `finding_guard.py` with toolkit cwd.

Current surviving behavior: executable and non-executable planted lookalikes are covered; foreign-repository and lifecycle-dispatch tests pass.

Unmet literal DoD: the independently executed derived corpus sweep reports nine unresolved recipes, including six live `DEFERRED_BY_DECISION` target-relative foreign-target recipes in `ingest-learnings/SKILL.md` (two), `operator-brief/SKILL.md`, `progress-status/SKILL.md`, `references/review-areas.md`, and `references/review-lifecycle.md`. Therefore “every recipe” is false at this HEAD.

### IMPL-72 — Re-record the four drifted context-budget maxima ⚠️

**Card:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-72`
**Source:** `docs/audits/operator-findings-20260831-1449-tests-review-and-delegated-execution.md#OP-01`
**Status:** partial.

Current source reading exit 0 returns `[]`; every current family maximum equals its recorded value. Current flow-speed successor rationales still name `7060814` and their arithmetic is accepted by the live tests.

Unmet literal DoD: `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` exits 0 but prints `Ran 46 tests`, not `Ran 25 tests`.

Unproven historical DoD: current drift and successor receipts do not establish the card’s separate `git diff 86969a2` protected-record constraint at its delivering change-set. Later re-records substantially changed the fixture, so no current-HEAD `verified` claim is made for that frozen change-set invariant.

### IMPL-9 — Bound the re-measure procedure’s own cost ⚠️

**Card:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-9`
**Source:** `docs/audits/operator-findings-20260831-1626-learning-ingest.md#OP-02`
**Status:** partial.

Current source reading exit 0 returns `2`; the section contains the cheapness condition, `needs execution` disposition, “Two routes, no third”, and one-pass producer/consumer rule without a persisted result.

Unmet literal DoD: `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01` is absent from the current `finding_guard.py open` set, while this card explicitly requires it still to be listed open. Later closure can be valid lifecycle progress, but it makes this immutable current-HEAD criterion false.

### IMPL-42 — Replace the context-budget rationale with the mandated round reading ⚠️

**Card:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-42`
**Source:** `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-11`
**Status:** partial.

Current source reading exit 0 returns `(4, 790833, 373682, 255000)`; `mandated_delivery_round` records the first three values and states explicitly that no aggregate ceiling applies. Mutation and equality coverage for that record pass.

Unmet literal DoD: the immutable card requires `families.delivery.ceiling_bytes` to remain exactly `137000`; the current value is `255000`. Later approved re-flooring explains the current number but does not satisfy the old literal.

### IMPL-45 — Refuse a prototype comment dump at intake ⚠️

**Card:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-45`
**Source:** `docs/audits/outcome-review-operator-findings-20260806-1400-20260806-2007.md#EFF-01`
**Status:** partial.

Current surviving behavior: `impl-guide/SKILL.md`’s `## INPUT` refuses a prototype comment dump, names `design-prototype`, `/ux-review`, `/conversion-review`, and `/legal-review`, and the deletion-sensitive contract test passes.

Unmet literal DoD: `impl-guide/SKILL.md` is 47,009 B, above the immutable 33,000-B maximum.

Retired/unreproducible literal: `design-prototype/SKILL.md` no longer exists in this repository, so the original four matcher scores cannot remain byte-identical or be reproduced against the same subject; the current matcher output has a different skill corpus. The intake refusal alone does not prove that frozen routing invariant.

### IMPL-62 — Narrow all staged-role gate readers ✅

**Card:** `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-62`
**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
**Status:** verified.

Current source reading exit 0 returns all three target values: zero unscoped gate readers, zero whole tests for such readers, and the report-content control excluded.

The card’s own edge says a base already at target makes it record-only. The required three contract modules pass in the 3,502-test run, the dispatcher remains covered, and the complete published gate is green.

### IMPL-11 — docs/plumbrule has a reader half and no writer half ✅

**Card:** `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11`
**Source:** `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-11`
**Status:** verified.

Current source reading exit 0 shows the reference exists and 19 skills resolve through it, including the two required writer skills.

`tests/test_artifact_roots.py` covers legacy-only, new-only and both-root routing; the current full suite records its three tests passing. Broader adoption from two to 19 skills does not invalidate the card’s minimum boundary, and the lossless guard passes.

## Holistic audit

### Consistency across cards — ⚠️
Two cards meet their current literal DoD. Seven retain useful behavior but fail at least one explicit immutable criterion, so they remain partial. No operator decision or later policy was treated as if it rewrote old card text.

### Regressions — ✅
The same fresh full release run records 3,502 tests in 286.8 s across 57 modules, 0 failed, all 12 command exits 0 and all five coverage floors cleared. This supports surviving behavior but does not override the seven literal mismatches.

### Missed aspects — ⚠️
The six decision-deferred foreign-target recipes remain live and the CR-01 and EFF-01 source refs remain open. The old probe-baseline ref is no longer open. These facts are kept explicit for the operator decision report; this reconciliation does not close them by prose.

### Implementation cleanliness — ✅
No repository bytes were changed by this reconciliation. All evidence lives under the supplied scratch directory, and source-integrity snapshots match.

### Quality metrics — ✅
All permanent local gates are green. No mutation score is claimed for historical cards because this bounded reconciliation ran no historical mutation workspaces.

### Security & performance — ✅
No new code or execution surface was introduced by this read-only reconciliation.

### Independent-invocation prefix — ⚠️
The direct protected-admission record is valid, but the 26,979-B required full verifier prefix was absent from both the prompt file and the actual spawn message. D-07 is not fully discharged, and this report makes no such claim.

## Findings (sorted by severity)

No new target IV finding was emitted. The seven partial rows preserve unmet historical DoD for the existing guides and source findings; they do not mint replacement findings.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

## Recommendation

⚠️ **Targeted reconciliation remains partial.** Retain the seven partial outcomes and the six live deferred foreign-target recipes as actual evidence. The operator’s separately authorized decision report may record frozen-subject dispositions, but this report does not make the old literals true and does not authorize a fabricated `/start-impl` command without an implementation-report chain.

## Handoff
- Source: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md`, `none`
- Scope: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-8`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-9`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-10`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-11`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-12`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-13`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-80`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-81`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-82`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-83`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-85`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-14`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-15`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-16`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-17`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-18`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-84`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-19`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-20`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-21`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-22`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-23`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-24`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-25`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-26`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-27`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-28`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-29`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-30`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-31`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-32`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-33`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-34`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-35`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-36`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-37`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-38`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-39`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-40`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-41`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-42`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-43`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-44`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-45`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-46`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-47`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-48`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-49`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-50`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-51`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-52`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-53`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-54`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-55`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-56`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-57`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-58`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-59`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-60`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-61`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-62`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-63`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-64`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-65`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-72`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-73`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-74`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-75`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-76`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-66`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-67`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-68`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-69`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-70`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-71`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-2`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-3`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-4`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-5`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-6`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-7`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-8`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-9`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-10`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-11`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-12`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-13`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-14`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-15`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-16`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-17`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-18`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-19`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-20`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-21`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-22`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-23`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-24`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-25`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-26`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-27`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-28`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-29`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-30`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-31`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-32`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-33`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-34`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-35`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-36`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-37`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-38`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-39`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-40`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-41`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-42`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-43`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-44`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-45`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-46`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-47`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-48`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-49`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-50`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-51`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-52`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-53`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-54`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-55`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-56`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-57`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-58`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-59`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-60`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-61`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-62`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-63`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-64`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-65`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-66`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-67`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-68`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-69`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-70`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-71`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-72`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-73`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-74`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-75`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-76`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-77`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-78`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-1`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-2`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-3`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-4`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-5`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-6`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-7`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-8`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-9`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-10`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-12`
- State: `partial`
- Evidence: `49baae9bb7bb7884a9f40956ff5ce66852f4afe9`; exact readings in `/private/tmp/plumbrule-20260909-flow/verification/historical-source-readings.json` and `/private/tmp/plumbrule-20260909-flow/verification/historical-literal-dod-readings.json`; fresh 3,502-test suite and all 12 permanent local gates exit 0.
- Next: retain the seven partial card outcomes in the operator’s separately authorized frozen-subject decision process; do not claim D-07 discharged.
