# Implementation Report — Bounded reference reader repair and carried scoped-outcome conformance

**Delivery round:** 3 of 5
**Source:** `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md`, `none`

## Summary
- **Source guide:** `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md`
- **Source report:** `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`, `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md`
- **Goal doc:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137-goal.md`
- **First guide:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20260917-1137.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** none
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-01`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-02`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-03`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-04`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-05`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-06`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-07`
- **Worker terminal receipts:** 1 canonical worker-terminal-receipt-v1 receipt(s) from `/tmp/scoped-outcome-continuation/round3-integration/collection.json`, reproduced under Follow-up.
- **Integration writer:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/tools/round_evidence.py capture --root /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --expected-base 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --integration-owner orchestrator:scoped-outcome-reader-report` after this implementation report commit; capture is necessarily future evidence and will be recollected before protected verification.
- **Ownership result:** Canonical collection `/tmp/scoped-outcome-continuation/round3-integration/collection.json` records 1 writer(s), owned changed-path union `tests/test_falsifiable_card_contract.py`, matching the exact captured/committed bytes. No concurrent-writer attribution is inferred.
- **Wave gate exit status:** wave 1: 0 — canonical worker_terminal_record.py terminal/ownership gate result `/tmp/scoped-outcome-continuation/round3-integration/wave-gate.json` (marker present, log 429B, 0.242s) agrees with collected receipts. This is the terminal/ownership check; the complete published regression block remains pending, with no full-block completion marker claimed.
- **Installation:** `not applicable` — this delivery changes only tests/test_falsifiable_card_contract.py; no skill payload or installation link changed.
- **Result commit:** `53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f`
- **Toolkit version:** 15.0.0
- **Runtime and workspace mode:** Codex app-server via target tools/codex_thread.py; one native workspace-write implementation worker `01a0afcd-0bc1-7ff0-908f-220b92de5c4c` completed in retained isolated `/Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome`. Root committed its exact bytes; no production or integration edit was added.
- **Reasoning tier applied:** Agent 1 high/default; explicit per-worker gpt-5.6-sol/ultra. Canonical target resolution and actual tier-honouring agree. Initial Astra/ultra prelaunch was refused before a native task existed; it is not an additional implementation attempt. The separate final verifier may retain the stronger Astra/ultra rung under the runtime at-least/max rule; that is not the high/default implementation mapping.
- **Agent bases:** Agent 1 expected and reported `f58f5973e60866a6ecfcf39ffed3a5d4b373a797`; sole changed file committed byte-identically as `53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f` and matched by capture-clean.json. No mismatch.
- **Routing receipt:** All seven cards: high/default implementation worker, canonical codex_thread.py app-server, explicit gpt-5.6-sol/ultra, expected and started `f58f5973e60866a6ecfcf39ffed3a5d4b373a797`, workspace `/Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome`, execution owner `01a0afcd-0bc1-7ff0-908f-220b92de5c4c`. It read the three finding sources and authored two new assertion callsites. Root hosted 16 integrator mutations; independent verification/effect judgments remain separately owned. DELEGATED_PAIR_DISAGREES refused the first request before native launch; corrected canonical resolution used the same admitted round3/5 with prior cost2.
- **Cost vector:** prompt/context bytes: 34465 B — exact worker prompt `/private/tmp/scoped-outcome-continuation/reader-worker-sol/prompt.txt`, SHA256 d63b3d6cd189d67639477885a1013439fff8857428fad2b26f85aaaafd983e01; additional consumed context bytes unavailable. Tokens: worker native cumulative {"cacheWriteInputTokens": 0, "cachedInputTokens": 6803328, "inputTokens": 7116607, "outputTokens": 33045, "reasoningOutputTokens": 19070, "totalTokens": 7149652}; money/spend: unavailable. Wall clock: native turn 959.457s; separate integrator batch 68.009s. Coordination: two documented launcher requests (one prelaunch refusal, one native launch), one completed native turn, no native children; integrator one child, 16 singleton mutations and 30 command actions. Parent wait/handoff totals unavailable. These bounded worker/probe sources are not all-session totals.
- **Baseline tests:** 3,433 completed tests across 58 modules (one failed module; 188 classified methods timed out), `python3 tools/concurrent_test_run.py`, measured at `20972faa0d56e6078924b366cad120db5b27d221`. Complete coverage combination was refused; this recorded failed baseline is not a full passing suite.
- **Final tests:** 18 passing test executions in 14 measured managed baselines, plus two explicitly inherited baselines and seven successful source readers, measured at `53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f`; two new regression methods (+2). Baseline counts include repeated methods, not a distinct whole-suite total. The final-byte long-run test also passed once in the worker (0.282s); the earlier seven-test class pass (1.004s) preceded the numeric-only 1MiB fixture adjustment. The full class/module and published block are pending fresh protected verification, not declared passed.
- **Branch coverage (changed files):** No fresh complete coverage dataset yet; this round changes only the reader/test module. The unchanged full block and every published floor remain pending; no prior partial dataset is reused as current coverage.
- **Mutation score (changed files):** No conventional mutation-score percentage was measured. Sixteen managed discriminations matched with verified restoration; these do not replace the fresh independent sample.
- **Managed-probe capacity evidence:** 
```json
{
  "owner": "integrator:scoped-outcome-reader-round3",
  "admission": {
    "admitted": true,
    "estimate": {
      "allocated_bytes": 46612480,
      "lfs_bytes": 0,
      "logical_bytes": 42216199,
      "method": "git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case (every LF doubled) applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case (four bytes per code point plus a byte-order mark) applied to 0 paths; 0 declared checkout filters neutralized per command (none), so every filtered path — a Git LFS pointer file included — materializes as its raw blob at exactly this size; sparse checkout enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes, symlink targets, and parent directories rounded to filesystem allocation unit 4096",
      "neutralized_filters": []
    },
    "free_bytes_after": 32150327296,
    "free_bytes_before": 32196698112,
    "limits": {
      "max_live_owners": 1,
      "max_managed_bytes": 2147483648,
      "min_free_bytes": 1073741824
    },
    "live_owners_after": [
      "integrator:scoped-outcome-reader-round3"
    ],
    "live_owners_before": [],
    "managed_allocated_bytes_after": 46063616,
    "managed_allocated_bytes_before": 0,
    "managed_logical_bytes_after": 42282134,
    "managed_logical_bytes_before": 0,
    "refusal_reason": null
  },
  "batch_evidence": {
    "automatic_fallback_executed": false,
    "children_started": 1,
    "children_without_validated_evidence": 0,
    "clock": "time.monotonic",
    "command_action_evidence": "complete",
    "command_actions": 30,
    "duration_seconds": 67.80975322704762,
    "ended_seconds": 1359243.094588998,
    "failed_child_attempts": 0,
    "grouped_fail_stop": false,
    "known_command_actions": 30,
    "recommendation": null,
    "reset_count": 1,
    "reset_duration_seconds": 0.49662867304868996,
    "reset_failures": 0,
    "restorations_verified": 16,
    "specs_planned": 1,
    "specs_skipped": 0,
    "specs_started": 1,
    "started_seconds": 1359175.284835771
  }
}
```
- **Managed-probe owner closeout:** 
```json
{
  "clean": true,
  "lease_absent": true,
  "owner": "integrator:scoped-outcome-reader-round3",
  "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/integrator-d0276e05a95d85b56dae206a323977ba",
  "path_absent": true,
  "proof_error": null,
  "registration_absent": true
}
```
- **Source-integrity evidence:** `python3 /private/tmp/scoped-outcome-continuation/source_integrity.py` produced byte-identical `/private/tmp/scoped-outcome-continuation/round3-probes/before.json` and `/private/tmp/scoped-outcome-continuation/round3-probes/after.json` at `53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f` (SHA256 d98b441f6cb43b0d93ca8a1b7832c74f466447f848a583af8447f408bf8f26e7); numeric counts {"impl_save_tag_count": 0, "worktree_count_beyond_primary": 82, "worktree_wf_branch_count": 86}. Tracked/untracked content, stage entries, Git config, refs, Git administration and object/worktree inventory remain equal across this completed integrator batch. Measured subprocess readings: worktrees beyond primary 82 via `git worktree list --porcelain`; impl-save tags 0 via `git tag --list 'impl-save/*'`; worktree-wf branches 86 via `git branch --list 'worktree-wf_*'`.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --json`, retained `/private/tmp/scoped-outcome-continuation/round3-probes/audit.json`: 0 managed paths, 0 registrations, 0 violations. This is the integrator post-join cutoff; the later verifier owes its own audit.
- **Total cards:** 7 | ✅ 0 | ❌ 0 | ⏸️ 7 — code/source readers and 28-point implementation walk completed; complete published block and fresh verification remain pending.
- **Cards merged (shared root cause):** none — seven source identities and seven cards remain distinct in one declared workstream

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-01` | blocked | Current source `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md#IV-01` reading exit0 at `53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f`; full immutable report returned [] in 0.31801215396262705s. All four implementation-side walk points have matching restored evidence below. DoD1 and implementation-side targeted behavior are evidenced; DoD3 fresh verifier judgment and DoD4 complete global block remain owed. The full module component of DoD3 and a final whole-class run also remain pending; earlier class and final single-test readings are distinguished in Final tests. |
| `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-02` | blocked | Current source `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md#IV-01` reading exit0 at `53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f`; its explicit source target was observed. All four implementation-side walk points have matching restored evidence below. DoD1 and implementation-side targeted behavior are evidenced; DoD3 fresh verifier judgment and DoD4 complete global block remain owed. Earlier criterion evidence is retained with its original report/commit, never relabeled as this round. |
| `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-03` | blocked | Current source `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-01` reading exit0 at `53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f`; its explicit source target was observed. All four implementation-side walk points have matching restored evidence below. DoD1 and implementation-side targeted behavior are evidenced; DoD3 fresh verifier judgment and DoD4 complete global block remain owed. Earlier criterion evidence is retained with its original report/commit, never relabeled as this round. |
| `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-04` | blocked | Current source `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-02` reading exit0 at `53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f`; its explicit source target was observed. All four implementation-side walk points have matching restored evidence below. DoD1 and implementation-side targeted behavior are evidenced; DoD3 fresh verifier judgment and DoD4 complete global block remain owed. Earlier criterion evidence is retained with its original report/commit, never relabeled as this round. |
| `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-05` | blocked | Current source `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-03` reading exit0 at `53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f`; its explicit source target was observed. All four implementation-side walk points have matching restored evidence below. DoD1 and implementation-side targeted behavior are evidenced; DoD3 fresh verifier judgment and DoD4 complete global block remain owed. Earlier criterion evidence is retained with its original report/commit, never relabeled as this round. |
| `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-06` | blocked | Current source `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-04` reading exit0 at `53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f`; its explicit source target was observed. All four implementation-side walk points have matching restored evidence below. DoD1 and implementation-side targeted behavior are evidenced; DoD3 fresh verifier judgment and DoD4 complete global block remain owed. Earlier criterion evidence is retained with its original report/commit, never relabeled as this round. |
| `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-07` | blocked | Current source `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-05` reading exit0 at `53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f`; its explicit source target was observed. All four implementation-side walk points have matching restored evidence below. DoD1 and implementation-side targeted behavior are evidenced; DoD3 fresh verifier judgment and DoD4 complete global block remain owed. Earlier criterion evidence is retained with its original report/commit, never relabeled as this round. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|---|---|---|---|---|
| `edge 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-01` | `tests.test_falsifiable_card_contract.FindingReferenceMintingTests.test_three_digit_reader_preserves_captured_reference_semantics` | `R3-READER-CAPTURE-SEMANTICS` (exact executed payload in Probe results) | R3-READER-CAPTURE-SEMANTICS: match; observed difference test_three_digit_reader_preserves_captured_reference_semantics; restored true |
| `edge 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-01` | `tests.test_falsifiable_card_contract.FindingReferenceMintingTests.test_three_digit_reader_bounds_long_path_runs` | `R3-READER-BOUNDED-LONG-RUN` (exact executed payload in Probe results) | R3-READER-BOUNDED-LONG-RUN: match; observed difference test_three_digit_reader_bounds_long_path_runs; restored true |
| `scenario 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-01` | `tests.test_falsifiable_card_contract.FindingReferenceMintingTests.test_three_digit_reader_preserves_captured_reference_semantics` | `R3-READER-CAPTURE-SEMANTICS` (exact executed payload in Probe results) | R3-READER-CAPTURE-SEMANTICS: match; observed difference test_three_digit_reader_preserves_captured_reference_semantics; restored true |
| `scenario 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-01` | `tests.test_falsifiable_card_contract.FindingReferenceMintingTests.test_three_digit_reader_bounds_long_path_runs` | `R3-READER-BOUNDED-LONG-RUN` (exact executed payload in Probe results) | R3-READER-BOUNDED-LONG-RUN: match; observed difference test_three_digit_reader_bounds_long_path_runs; restored true |
| `edge 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-02` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_preserves_carried_iv_provenance` | `WALK-CARRIED-PUBLIC-PROVENANCE` (exact executed payload in Probe results) | WALK-CARRIED-PUBLIC-PROVENANCE: match; observed difference test_scoped_preserves_carried_iv_provenance; restored true |
| `edge 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-02` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_carried_provenance_refusals_are_atomic` | `REPAIR-CARRIED-PROVENANCE-FORGERY` (exact executed payload in Probe results) | REPAIR-CARRIED-PROVENANCE-FORGERY: match; observed difference test_scoped_carried_provenance_refusals_are_atomic; restored true |
| `scenario 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-02` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_preserves_carried_iv_provenance` | `WALK-CARRIED-PUBLIC-PROVENANCE` (exact executed payload in Probe results) | WALK-CARRIED-PUBLIC-PROVENANCE: match; observed difference test_scoped_preserves_carried_iv_provenance; restored true |
| `scenario 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-02` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_preserves_carried_iv_provenance; tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_carried_provenance_refusals_are_atomic` | `WALK-CARRIED-PUBLIC-PROVENANCE` (exact executed payload in Probe results); `REPAIR-CARRIED-PROVENANCE-FORGERY` (exact executed payload in Probe results) | WALK-CARRIED-PUBLIC-PROVENANCE: match; observed difference test_scoped_preserves_carried_iv_provenance; restored true; REPAIR-CARRIED-PROVENANCE-FORGERY: match; observed difference test_scoped_carried_provenance_refusals_are_atomic; restored true |
| `edge 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-03` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_carried_provenance_refusals_are_atomic` | `WALK-DIRTY-SHARED-CURRENT-CARD-OUTCOMES` (exact executed payload in Probe results) | WALK-DIRTY-SHARED-CURRENT-CARD-OUTCOMES: match; observed difference test_new_scoped_begin_cannot_use_historical_union_or_stale_report,test_scoped_carried_provenance_refusals_are_atomic,test_scoped_dirty_cards_are_refused_with_outcome; restored true |
| `edge 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-03` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_absent_stale_foreign_empty_and_incomplete_mapping_are_atomic` | `WALK-CURRENT-VERIFICATION-ARGUMENT` (exact executed payload in Probe results) | WALK-CURRENT-VERIFICATION-ARGUMENT: match; observed difference test_scoped_absent_stale_foreign_empty_and_incomplete_mapping_are_atomic; restored true |
| `scenario 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-03` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_verified_subset_is_exact` | `WALK-EXACT-SCOPED-COMMAND-SUBSET` (exact executed payload in Probe results) | WALK-EXACT-SCOPED-COMMAND-SUBSET: match; observed difference test_scoped_verified_subset_is_exact; restored true |
| `scenario 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-03` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_verified_subset_is_exact` | `WALK-EXACT-SCOPED-COMMAND-SUBSET` (exact executed payload in Probe results) | WALK-EXACT-SCOPED-COMMAND-SUBSET: match; observed difference test_scoped_verified_subset_is_exact; restored true. Current targeted behavior plus the explicitly retained prior production-revert proof; no fresh full-file baseline-revert result is claimed. |
| `edge 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-04` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_new_scoped_begin_cannot_use_historical_union_or_stale_report` | `WALK-DIRTY-SHARED-CURRENT-CARD-OUTCOMES` (exact executed payload in Probe results) | WALK-DIRTY-SHARED-CURRENT-CARD-OUTCOMES: match; observed difference test_new_scoped_begin_cannot_use_historical_union_or_stale_report,test_scoped_carried_provenance_refusals_are_atomic,test_scoped_dirty_cards_are_refused_with_outcome; restored true |
| `edge 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-04` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_carried_provenance_refusals_are_atomic` | `WALK-DIRTY-SHARED-CURRENT-CARD-OUTCOMES` (exact executed payload in Probe results) | WALK-DIRTY-SHARED-CURRENT-CARD-OUTCOMES: match; observed difference test_new_scoped_begin_cannot_use_historical_union_or_stale_report,test_scoped_carried_provenance_refusals_are_atomic,test_scoped_dirty_cards_are_refused_with_outcome; restored true |
| `scenario 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-04` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_dirty_cards_are_refused_with_outcome` | `WALK-DIRTY-SHARED-CURRENT-CARD-OUTCOMES` (exact executed payload in Probe results) | WALK-DIRTY-SHARED-CURRENT-CARD-OUTCOMES: match; observed difference test_new_scoped_begin_cannot_use_historical_union_or_stale_report,test_scoped_carried_provenance_refusals_are_atomic,test_scoped_dirty_cards_are_refused_with_outcome; restored true |
| `scenario 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-04` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_dirty_cards_are_refused_with_outcome` | `WALK-DIRTY-SHARED-CURRENT-CARD-OUTCOMES` (exact executed payload in Probe results) | WALK-DIRTY-SHARED-CURRENT-CARD-OUTCOMES: match; observed difference test_new_scoped_begin_cannot_use_historical_union_or_stale_report,test_scoped_carried_provenance_refusals_are_atomic,test_scoped_dirty_cards_are_refused_with_outcome; restored true. Current targeted behavior plus the explicitly retained prior production-revert proof; no fresh full-file baseline-revert result is claimed. |
| `edge 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-05` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_late_scoped_finish_uses_frozen_admission_and_joins_before_closing` | `WALK-LATE-FROZEN-VERIFICATION` (exact executed payload in Probe results) | WALK-LATE-FROZEN-VERIFICATION: match; observed difference test_late_scoped_finish_uses_frozen_admission_and_joins_before_closing; restored true |
| `edge 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-05` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_outcome_and_repair_coexist` | `WALK-ORDINARY-EFF-QUEUE` (exact executed payload in Probe results) | WALK-ORDINARY-EFF-QUEUE: match; observed difference test_scoped_eff_drains_normally_and_preserves_active_effect_repair,test_scoped_outcome_and_repair_coexist; restored true |
| `scenario 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-05` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_outcome_and_repair_coexist` | `WALK-ORDINARY-EFF-QUEUE` (exact executed payload in Probe results) | WALK-ORDINARY-EFF-QUEUE: match; observed difference test_scoped_eff_drains_normally_and_preserves_active_effect_repair,test_scoped_outcome_and_repair_coexist; restored true |
| `scenario 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-05` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_outcome_and_repair_coexist` | `WALK-ORDINARY-EFF-QUEUE` (exact executed payload in Probe results) | WALK-ORDINARY-EFF-QUEUE: match; observed difference test_scoped_eff_drains_normally_and_preserves_active_effect_repair,test_scoped_outcome_and_repair_coexist; restored true. Current targeted behavior plus the explicitly retained prior production-revert proof; no fresh full-file baseline-revert result is claimed. |
| `edge 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-06` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_scope_is_derived_from_committed_git_paths` | `REPAIR-TOUCHED-AND-UNTOUCHED-REUSE` (exact executed payload in Probe results) | REPAIR-TOUCHED-AND-UNTOUCHED-REUSE: match; observed difference test_closing_scope_is_derived_from_committed_git_paths; restored true |
| `edge 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-06` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_refuses_missing_wrong_and_foreign_baseline_facts` | `WALK-CONTRADICTORY-CLOSING-BASELINE` (exact executed payload in Probe results) | WALK-CONTRADICTORY-CLOSING-BASELINE: match; observed difference test_closing_refuses_missing_wrong_and_foreign_baseline_facts; restored true |
| `scenario 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-06` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_remeasures_only_changed_scoped_achievements` | `WALK-ORIGINAL-CHANGED-SCOPE-UNIT` (exact executed payload in Probe results) | WALK-ORIGINAL-CHANGED-SCOPE-UNIT: match; observed difference test_closing_remeasures_only_changed_scoped_achievements; restored true |
| `scenario 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-06` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_scope_is_derived_from_committed_git_paths` | `REPAIR-TOUCHED-AND-UNTOUCHED-REUSE` (exact executed payload in Probe results) | REPAIR-TOUCHED-AND-UNTOUCHED-REUSE: match; observed difference test_closing_scope_is_derived_from_committed_git_paths; restored true |
| `edge 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-07` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots; tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_eff_drains_normally_and_preserves_active_effect_repair` | `WALK-DISPATCH-EVERY-ROOT-AND-EFFECT` (exact executed payload in Probe results); `WALK-DISPATCH-EVERY-ROOT-AND-EFFECT` (exact executed payload in Probe results) | WALK-DISPATCH-EVERY-ROOT-AND-EFFECT: match; observed difference test_closing_requires_clean_and_covers_all_roots,test_scoped_eff_drains_normally_and_preserves_active_effect_repair; restored true; WALK-DISPATCH-EVERY-ROOT-AND-EFFECT: match; observed difference test_closing_requires_clean_and_covers_all_roots,test_scoped_eff_drains_normally_and_preserves_active_effect_repair; restored true |
| `edge 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-07` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_late_scoped_finish_uses_frozen_admission_and_joins_before_closing; tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots` | `WALK-JOIN-PENDING-SCOPED-WORK` (exact executed payload in Probe results); `WALK-CLOSING-EXACT-FRESH-MEASUREMENT` (exact executed payload in Probe results) | WALK-JOIN-PENDING-SCOPED-WORK: match; observed difference test_late_scoped_finish_uses_frozen_admission_and_joins_before_closing; restored true; WALK-CLOSING-EXACT-FRESH-MEASUREMENT: match; observed difference test_closing_requires_clean_and_covers_all_roots; restored true |
| `scenario 1` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-07` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots` | `WALK-CLOSING-CUMULATIVE-CLEAN` (exact executed payload in Probe results) | WALK-CLOSING-CUMULATIVE-CLEAN: match; observed difference test_closing_requires_clean_and_covers_all_roots; restored true |
| `scenario 2` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-07` | `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots` | `WALK-CLOSING-CUMULATIVE-CLEAN` (exact executed payload in Probe results); `WALK-DISPATCH-EVERY-ROOT-AND-EFFECT` (exact executed payload in Probe results) | WALK-CLOSING-CUMULATIVE-CLEAN: match; observed difference test_closing_requires_clean_and_covers_all_roots; restored true; WALK-DISPATCH-EVERY-ROOT-AND-EFFECT: match; observed difference test_closing_requires_clean_and_covers_all_roots,test_scoped_eff_drains_normally_and_preserves_active_effect_repair; restored true. Current targeted behavior plus the explicitly retained prior production-revert proof; no fresh full-file baseline-revert result is claimed. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|
| `R3-READER-CAPTURE-SEMANTICS` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-01` | `tests/test_falsifiable_card_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlRIUkVFX0RJR0lUX1JFRkVSRU5DRSA9IHJlLmNvbXBpbGUoclwiKD88IVtBLVphLXowLTlfLi8tXSlbQS1aYS16MC05Xy4vLV0rXFwubWQjKFtBLVpdezIsNH0tMFxcZFxcZClcIikiLCJvbGQiOiJUSFJFRV9ESUdJVF9SRUZFUkVOQ0UgPSByZS5jb21waWxlKHJcIltBLVphLXowLTlfLi8tXVxcLm1kIyhbQS1aXXsyLDR9LTBcXGRcXGQpXCIpIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9mYWxzaWZpYWJsZV9jYXJkX2NvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_three_digit_reader_preserves_captured_reference_semantics` |
| `R3-READER-BOUNDED-LONG-RUN` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-01` | `tests/test_falsifiable_card_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlRIUkVFX0RJR0lUX1JFRkVSRU5DRSA9IHJlLmNvbXBpbGUoclwiW0EtWmEtejAtOV8uLy1dK1xcLm1kIyhbQS1aXXsyLDR9LTBcXGRcXGQpXCIpIiwib2xkIjoiVEhSRUVfRElHSVRfUkVGRVJFTkNFID0gcmUuY29tcGlsZShyXCJbQS1aYS16MC05Xy4vLV1cXC5tZCMoW0EtWl17Miw0fS0wXFxkXFxkKVwiKSIsInRhcmdldCI6InRlc3RzL3Rlc3RfZmFsc2lmaWFibGVfY2FyZF9jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_three_digit_reader_bounds_long_path_runs` |
| `WALK-CARRIED-PUBLIC-PROVENANCE` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-02` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InJldHVybiByZXBsYWNlKFxuICAgICAgICAgICAgYWRtaXNzaW9uLFxuICAgICAgICAgICAgY2FyZF9zb3VyY2VzPXR1cGxlKFxuICAgICAgICAgICAgICAgIChjYXJkLCByZWZzICYgc2VsZi50YXJnZXRfZmluZGluZ3MpXG4gICAgICAgICAgICAgICAgZm9yIGNhcmQsIHJlZnMgaW4gYWRtaXNzaW9uLmNhcmRfc291cmNlc1xuICAgICAgICAgICAgKSxcbiAgICAgICAgKSIsIm9sZCI6InJldHVybiBfbm9ybWFsaXNlX3Njb3BlZF9hZG1pc3Npb24oYWRtaXNzaW9uKSIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_preserves_carried_iv_provenance` |
| `WALK-DIRTY-SHARED-CURRENT-CARD-OUTCOMES` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-03`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-04` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIEZhbHNlOiIsIm9sZCI6ImlmIHZhbHVlcyAmIHJlZnMgYW5kIG91dGNvbWVzW2NhcmRdIGlzIG5vdCBDYXJkT3V0Y29tZS5WRVJJRklFRDoiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_new_scoped_begin_cannot_use_historical_union_or_stale_report`, `test_scoped_carried_provenance_refusals_are_atomic`, `test_scoped_dirty_cards_are_refused_with_outcome` |
| `WALK-ORDINARY-EFF-QUEUE` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-05` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InBhc3MiLCJvbGQiOiJzZWxmLm91dGNvbWVzLmVmZmVjdF9wZW5kaW5nLmFwcGVuZChiYXRjaCkiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_eff_drains_normally_and_preserves_active_effect_repair`, `test_scoped_outcome_and_repair_coexist` |
| `WALK-LATE-FROZEN-VERIFICATION` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-05` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InNlbGYuX3Njb3BlZF9yZXN1bHRzW3JlcG9ydF0gPSByZXBsYWNlKFxuICAgICAgICAgICAgcmVzdWx0LFxuICAgICAgICAgICAgYWRtaXNzaW9uPXJlcGxhY2UoXG4gICAgICAgICAgICAgICAgYWRtaXNzaW9uLFxuICAgICAgICAgICAgICAgIHZlcmlmaWNhdGlvbl9yZXBvcnQ9c2VsZi5wb2ludGVycy52ZXJpZmljYXRpb25fY2hhaW5faGVhZCxcbiAgICAgICAgICAgICksXG4gICAgICAgICkiLCJvbGQiOiJzZWxmLl9zY29wZWRfcmVzdWx0c1tyZXBvcnRdID0gcmVzdWx0IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_late_scoped_finish_uses_frozen_admission_and_joins_before_closing` |
| `WALK-JOIN-PENDING-SCOPED-WORK` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-07` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBkZWYgZW50ZXJfb3V0Y29tZShzZWxmKSAtPiBOb25lOlxuICAgICAgICBpZiBGYWxzZToiLCJvbGQiOiIgICAgZGVmIGVudGVyX291dGNvbWUoc2VsZikgLT4gTm9uZTpcbiAgICAgICAgaWYgc2VsZi5wZW5kaW5nX3Njb3BlZF9vdXRjb21lczoiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_late_scoped_finish_uses_frozen_admission_and_joins_before_closing` |
| `WALK-CLOSING-CUMULATIVE-CLEAN` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-07` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgc2VsZi5waGFzZSBpcyBub3QgUGhhc2UuVkVSSUZZX0NMRUFOOlxuICAgICAgICAgICAgc2VsZi5waGFzZSA9IFBoYXNlLk9VVENPTUVcbiAgICAgICAgICAgIHJldHVybiIsIm9sZCI6IiAgICAgICAgaWYgc2VsZi5waGFzZSBpcyBub3QgUGhhc2UuVkVSSUZZX0NMRUFOOlxuICAgICAgICAgICAgcmFpc2UgVHJhbnNpdGlvblZpb2xhdGlvbihcbiAgICAgICAgICAgICAgICBcIm91dGNvbWUgcmVxdWlyZXMgYSBjdW11bGF0aXZlIGNsZWFuIHZlcmlmaWNhdGlvbiBjaGFpblwiXG4gICAgICAgICAgICApIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_requires_clean_and_covers_all_roots` |
| `WALK-CLOSING-EXACT-FRESH-MEASUREMENT` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-07` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIEZhbHNlOiIsIm9sZCI6ImlmIG1lYXN1cmVkICE9IHNjb3BlLmZyZXNoX3JlZnM6IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_requires_clean_and_covers_all_roots` |
| `WALK-DISPATCH-EVERY-ROOT-AND-EFFECT` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-07` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgc2VsZi5fc3luY19vdXRjb21lX3BvaW50ZXJzKClcbiAgICAgICAgcmV0dXJuIHNlbGYucG9pbnRlcnMucm9vdF9zb3VyY2VzWzBdIiwib2xkIjoiICAgICAgICBzZWxmLl9zeW5jX291dGNvbWVfcG9pbnRlcnMoKVxuICAgICAgICByZXR1cm4gc291cmNlIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_requires_clean_and_covers_all_roots`, `test_scoped_eff_drains_normally_and_preserves_active_effect_repair` |
| `WALK-CURRENT-VERIFICATION-ARGUMENT` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-03` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgc2VsZi5fYWNjZXB0ZWRfdmVyaWZpY2F0aW9uX3JlcG9ydCBpcyBOb25lOiIsIm9sZCI6IiAgICAgICAgaWYgKFxuICAgICAgICAgICAgc2VsZi5fYWNjZXB0ZWRfdmVyaWZpY2F0aW9uX3JlcG9ydCBpcyBOb25lXG4gICAgICAgICAgICBvciB2ZXJpZmljYXRpb25fcmVwb3J0ICE9IHNlbGYuX2FjY2VwdGVkX3ZlcmlmaWNhdGlvbl9yZXBvcnRcbiAgICAgICAgICAgIG9yIHZlcmlmaWNhdGlvbl9yZXBvcnQgIT0gc2VsZi5wb2ludGVycy52ZXJpZmljYXRpb25fY2hhaW5faGVhZFxuICAgICAgICApOiIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_absent_stale_foreign_empty_and_incomplete_mapping_are_atomic` |
| `WALK-CONTRADICTORY-CLOSING-BASELINE` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-06` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGlmIEZhbHNlOiIsIm9sZCI6IiAgICAgICAgICAgIGlmIChcbiAgICAgICAgICAgICAgICBmYWN0Lm1lYXN1cmVtZW50X2NvbW1pdCAhPSBhZG1pc3Npb24ubWVhc3VyZW1lbnRfY29tbWl0XG4gICAgICAgICAgICAgICAgb3IgZmFjdC5jbG9zaW5nX3ZlcmlmaWNhdGlvbl9yZXBvcnRcbiAgICAgICAgICAgICAgICAhPSBzZWxmLnBvaW50ZXJzLnZlcmlmaWNhdGlvbl9jaGFpbl9oZWFkXG4gICAgICAgICAgICApOiIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_refuses_missing_wrong_and_foreign_baseline_facts` |
| `WALK-ORIGINAL-CHANGED-SCOPE-UNIT` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-06` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIFRydWU6Iiwib2xkIjoiaWYgbm90IG93bl9jYXJkcyAmIGNoYW5nZWQ6IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_remeasures_only_changed_scoped_achievements` |
| `WALK-EXACT-SCOPED-COMMAND-SUBSET` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-03` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImZcIi0tc2NvcGVkIHsnLCcuam9pbihzb3J0ZWQoc2VsZi5maW5kaW5nX3JlZnMpWzE6XSl9XCIiLCJvbGQiOiJmXCItLXNjb3BlZCB7JywnLmpvaW4oc29ydGVkKHNlbGYuZmluZGluZ19yZWZzKSl9XCIiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_verified_subset_is_exact` |
| `REPAIR-CARRIED-PROVENANCE-FORGERY` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-02` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIEZhbHNlOiIsIm9sZCI6ImlmIHR1cGxlKHNvcnRlZChzb3VyY2VzLml0ZW1zKCkpKSAhPSBzZWxmLl9hZG1pdHRlZF9jYXJkX3NvdXJjZXM6IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_carried_provenance_refusals_are_atomic` |
| `REPAIR-TOUCHED-AND-UNTOUCHED-REUSE` | `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-06` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIG93bl9jYXJkcyAmIGNoYW5nZWQ6Iiwib2xkIjoiaWYgbm90IG93bl9jYXJkcyAmIGNoYW5nZWQ6IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f --owner integrator:scoped-outcome-reader-round3 --spec .ruff_cache/scoped-outcome-reader-round3/walk.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_scope_is_derived_from_committed_git_paths` |

## Diff review evidence

```json
{
  "comment_decisions": [
    {
      "decision": "Keep the unchanged historical rationale: it distinguishes prefix filtering from consumption of a single wildcard result and explains why the corpus classifier covers both. The adjacent classifier code alone does not preserve that measured history.",
      "judgment": "legitimate-why",
      "lines": 19,
      "path": "tests/test_falsifiable_card_contract.py",
      "start": 5183
    }
  ],
  "judgments": [
    {
      "decision": "pass",
      "evidence": "The actual immutable source report timed out at 30 seconds before repair. Consumers use captured finding IDs only, so the repair removes the redundant greedy path run while retaining the required nonempty qualifier. The current source report now completes in 0.318 seconds with no defects.",
      "rule": "Think Before Coding",
      "subject": "tests/test_falsifiable_card_contract.py:THREE_DIGIT_REFERENCE"
    },
    {
      "decision": "pass",
      "evidence": "One quantifier is removed from the existing reader; there is no alternate parser, report exemption, timeout increase or second state store. Existing deduplication and ordering remain unchanged.",
      "rule": "Simplicity First",
      "subject": "tests/test_falsifiable_card_contract.py:three_digit_reference_defects"
    },
    {
      "decision": "pass",
      "evidence": "The committed diff changes only the named test reader, imports sys, adds the two public regression tests and explains the capture-only contract. It preserves the existing historical report and the previously approved exact filename policy.",
      "rule": "Surgical Changes",
      "subject": "tests/test_falsifiable_card_contract.py:FindingReferenceMintingTests"
    },
    {
      "decision": "pass",
      "evidence": "Two fresh mutations independently falsify captured-reference semantics and bounded long-run execution at the final commit. The managed 16-probe walk matches and restores all 28 guide points, source-integrity snapshots are identical, and all seven current source conformance readers pass. The full repository block remains owed to the fresh verifier and is not claimed green.",
      "rule": "Goal-Driven Execution",
      "subject": "tests/test_falsifiable_card_contract.py:FindingReferenceMintingTests"
    }
  ],
  "measurement": {
    "base": "f58f5973e60866a6ecfcf39ffed3a5d4b373a797",
    "changed_paths": [
      {
        "base": {
          "blob_oid": "f766ffe12446045f482423a4e692573b329ee0e7",
          "bytes": 267076,
          "sha256": "ab1fd4b460ddb7f31ca64cb801fba5dddfbc631f9a629142c42b8fb3144e369e"
        },
        "head": {
          "blob_oid": "f840fbdb88bc0ef381f2c0c91ce256f33f07efe0",
          "bytes": 270209,
          "sha256": "e0acc62c2967150dfa47c39b33b08102275aff2b8422ed9f67635f9f63419127"
        },
        "old_path": "tests/test_falsifiable_card_contract.py",
        "path": "tests/test_falsifiable_card_contract.py",
        "status": "M"
      }
    ],
    "changed_source": [
      {
        "head": {
          "blob_oid": "f840fbdb88bc0ef381f2c0c91ce256f33f07efe0",
          "bytes": 270209,
          "sha256": "e0acc62c2967150dfa47c39b33b08102275aff2b8422ed9f67635f9f63419127"
        },
        "metrics": {
          "code_lines": 5437,
          "comment_lines": 312,
          "comment_to_code": "312/5437",
          "longest_comment_block": {
            "end": 5201,
            "lines": 19,
            "start": 5183
          },
          "parser": "python-tokenize"
        },
        "path": "tests/test_falsifiable_card_contract.py",
        "status": "M"
      }
    ],
    "head": "53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f",
    "repository_distribution": {
      "longest_comment_block": {
        "count": 97,
        "max": 142,
        "median": "6/1",
        "p90": 23
      },
      "ratio": {
        "count": 97,
        "max": "170/161",
        "median": "56/1585",
        "p90": "10/79"
      }
    },
    "schema": "review-diff-measurement-v1"
  },
  "schema": "review-evidence-v1"
}
```

## Architectural changes

The raw malformed-reference reader now tests one allowed path character immediately before the literal Markdown suffix instead of greedily retrying a variable-length path prefix. Its sole consumer still extracts the same captured finding IDs. Two public-reader regressions preserve exact order/per-record deduplication and bound the long-run child, including adjacent references and existing Unicode-digit behavior. No phase-machine or measurement semantics changed in this round.

## Warnings

No new warning or unrelated repair is introduced. The prior full-block timeout and incomplete coverage are retained as historical baseline evidence; only the forthcoming full block can establish their current status.

## CLAUDE.md Changes Made

None. Context apply/check both exited0 with changed_paths=[] (`/private/tmp/scoped-outcome-continuation/round3-integration/context-apply.json`, `/private/tmp/scoped-outcome-continuation/round3-integration/context-check.json`); no context writer or installation action was needed.

## Deviations from plan

The initial Astra/ultra request was refused by current target high/default calibration before native launch (DELEGATED_PAIR_DISAGREES). Canonical resolution selected Sol/ultra and used the same admitted round; no extra spent attempt or guide-profile change is inferred.

The one complete published block is deliberately sequenced after this implementation report is committed and fresh protected verification is dispatched. Thus all seven implementation outcomes are blocked at this cutoff, rather than claiming that the full module, complete coverage, all global gates or independent sampling already passed. The final 1MiB fixture adjustment was followed by its targeted long-run method, not a repeated whole-class run.

All 28 implementation walk points have executed matching restored evidence. Four carried original-criterion integration points retain the exact prior production-revert proof from `docs/impl-guides/scoped-outcome-repair-impl-report-20260917-1509.md` alongside this round's fresh targeted mutations; that historical full-file proof was not rerun or relabeled. Selected assertion identities are source anchors; observed evidence is the named-method baseline set difference, not a separate per-line execution trace.

Raw malformed-reference fixture strings are carried only in canonical encoded probe payloads, not emitted as apparent lifecycle links in report prose.

## Failed / skipped cards

All seven cards remain blocked only by the explicitly outstanding complete class/module/global checks and fresh independent verification components. No implementation-side walk row is skipped. This report closes no finding and does not assert cumulative clean or a closing outcome.

## Suggested Memory Updates

None. This implementation evidence establishes no new personal preference or personal anti-pattern.

## Follow-up

Fresh protected `/impl-verify docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md docs/impl-guides/scoped-outcome-reader-repair-impl-report-20260917-1705.md` follows the implementation-report commit, integration capture, recollection and current admitted-state check. Root mechanically runs one complete published block plus exactly the verifier-authored managed sample; the verifier owns semantic judgments. No outcome has run.

Exact worker final retained durably at `/Users/botmateusz/.codex/artifacts/scoped-outcome-20260917/reader-worker-sol/worker-final-verbatim.md` (6784B; SHA256 f3d09105f27dfef04dae35d5f939253919757c560916a25999c627540a931a95).

Actual source-reader argv/stdout/timing are retained at `/private/tmp/scoped-outcome-continuation/round3-integration/source-readings.json`; the source measurements are conformance readings, not effect verdicts. Raw new-diff assertion inventory: two callsites, current IMPL-01 lines6105 and6158; carried six cards introduce zero new-diff assertions. Fresh verifier derives its own inventory/sample.

Canonical worker terminal receipts:

```json
{
  "actual_changed_paths": [
    "tests/test_falsifiable_card_contract.py"
  ],
  "cards": [
    "IMPL-1",
    "IMPL-2",
    "IMPL-3",
    "IMPL-4",
    "IMPL-5",
    "IMPL-6",
    "IMPL-7"
  ],
  "collector_status": "normal",
  "expected_base": "f58f5973e60866a6ecfcf39ffed3a5d4b373a797",
  "final_head": "53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f",
  "owner": "01a0afcd-0bc1-7ff0-908f-220b92de5c4c",
  "schema": "worker-terminal-receipt-v1",
  "terminal_state": "complete",
  "workspace_closeout": "clean"
}
```

## Handoff

- Source: `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md`
- Scope: `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-01`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-02`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-03`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-04`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-05`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-06`, `docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md#IMPL-07`
- State: `blocked`
- Evidence: `53114ed2802f34e5a8be7cce8780c4f4a0f1bc1f`; seven successful current source readers and 16 matching restored mutations across 28 walk points; full published block/fresh independent verification pending
- Next: `/impl-verify docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md docs/impl-guides/scoped-outcome-reader-repair-impl-report-20260917-1705.md`
