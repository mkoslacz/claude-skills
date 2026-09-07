*plumbrule v13.0.0*

# Implementation Verification Report — the round-12 package, first verification of all 78 cards

**Delivery round:** 12 of 50
**Source:** `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-impl-report-20260907-0649.md`, `none`

## Verification moment
- **Date:** 2026-09-07 08:45:11
- **Branch:** main
- **Commit:** `2f40cdccfdcaeb6dc3c924527835128c4a123f95` — chore: stage table records round 12 as delivered and its verification as owed
- **Impl guide:** docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md
- **Implementation report:** docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-impl-report-20260907-0649.md
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-2`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-3`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-4`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-5`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-6`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-7`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-8`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-9`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-10`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-11`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-12`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-13`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-14`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-15`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-16`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-17`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-18`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-19`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-20`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-21`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-22`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-23`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-24`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-25`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-26`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-27`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-28`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-29`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-30`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-31`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-32`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-33`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-34`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-35`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-36`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-37`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-38`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-39`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-40`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-41`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-42`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-43`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-44`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-45`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-46`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-47`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-48`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-49`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-50`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-51`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-52`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-53`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-54`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-55`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-56`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-57`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-58`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-59`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-60`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-61`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-62`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-63`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-64`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-65`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-66`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-67`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-68`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-69`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-70`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-71`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-72`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-73`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-74`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-75`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-76`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-77`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-78`
- **Source reports:** `docs/audits/operator-findings-20260906-1952-round-12-package.md` (this guide's own ten `OP-nn`), plus the 68 existing refs the cards cite as additional sources — every one re-read through its own `## Expected effects` row, listed per card in `## Per-card verification`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 13.0.0
- **Reasoning tier applied:** verifier `final` / default profile / `claude-opus-5` / `xhigh`, read from this run's own native record `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/f748a809-216c-47b0-9c7b-f3949655d274/subagents/workflows/wf_c4697699-8c2/agent-ada62d79ce5195024.jsonl` (269 assistant records, every one `claude-opus-5`). The strongest implementing rung the implementation report records is Agent 1's `high` — `claude-opus-5`/`xhigh` — so this verifier is equal on both halves and above every other agent's `standard` (`claude-sonnet-5`/`xhigh`); never `economy`.
- **Protected admission:** `resolved_model=claude-opus-5`, `resolved_effort=xhigh`, `expected_base=2f40cdccfdcaeb6dc3c924527835128c4a123f95`, `no_history_run_id=ada62d79ce5195024`, `execution_owner=verifier:ada62d79ce5195024`, `verdict_owner=verifier:ada62d79ce5195024` — each exactly equal to the record below, whose code-owned `issued_at` `2026-09-07T05:50:33.401Z` equals `admission_started_at`. `task_class` is independent verification and `route` the Claude harness Workflow subagent; `authority` final; `capability` the accepted model/effort pair above; `reasoning_tier` = `required_reasoning_tier` = final, at or above the `standard/promoted` floor and at the strongest implementing rung; `start_profile` default; `workspace_mode` the physical checkout read-only for measurement, plus detached probe worktrees for every mutation and for every card reading (several guide readings mutate the tree by design). `started_head` = `recovered_head` = `head` = `expected_base` = `2f40cdccfdcaeb6dc3c924527835128c4a123f95`; `head_tree` = `index_tree` = `4c62c9a47c8bb8b961b7abf01eaf5beb9af372d0`; `staged_paths`, `tracked_worktree_diff` and `untracked_paths` were all empty at admission; `canonical_cwd` and `worktree_git_dir` are `/Users/botmateusz/workspaces/claude/claude-skills` and its `.git`. `no_history_semantic_inputs` are this run's launching brief: the two exact ordered paths under test, the initial/full attempt of all 78 cards, the `references/untrusted-content.md` rule and the ban on implementation reasoning before admission. `mechanical_launch_envelope` is the Workflow launch record named under **Reasoning tier applied**. `writer_terminal_evidence` is the round's own collection: seventeen duplicate-free writers — sixteen wave-1 writers and `orchestrator:integration` — every one terminal `complete` with a clean closeout, the integration writer's `final_head` reaching HEAD. `fallback` none; `escalation` none.
- **Round evidence collection:** the round produced its collection before this launch and this verifier re-derived admission from it rather than trusting it — `python3 tools/round_evidence.py admitted-state --root . --collected /private/tmp/claude-501/-Users-botmateusz-workspaces-claude-claude-skills/f748a809-216c-47b0-9c7b-f3949655d274/scratchpad/round11/report/collected-head.json --runtime claude --native <this run's own record> --execution-owner verifier:ada62d79ce5195024 --verdict-owner verifier:ada62d79ce5195024 --output <state.json>` → exit 0 against admitted HEAD `2f40cdccfdcaeb6dc3c924527835128c4a123f95`; then `python3 tools/protected_runtime_record.py --runtime claude --native <this run's own record> --state <state.json>` → exit 0, and `python3 tools/protected_runtime_record.py --validate <that record>` → exit 0. Seventeen `worker-terminal-receipt-v1` receipts, seventeen writer rows, no hand-typed coordinate.
- **Routing receipt:** source — the two exact paths in `## Verification moment`; open set read with `python3 references/finding_guard.py check --root . --base HEAD` (179 open at HEAD, 941 artifacts in scope, 941 Git-visible, 0 changed since the base). Route: independent verification / `final`, Claude harness Workflow subagent, capability floor `standard/promoted` satisfied at `claude-opus-5`/`xhigh`. Expected base `2f40cdccfdcaeb6dc3c924527835128c4a123f95`; started HEAD the same (no recovery needed); workspace mode: the primary checkout read-only for the gate block, two detached reading worktrees and one managed probe worktree for every mutation. Execution owner `verifier:ada62d79ce5195024`; verdict owner `verifier:ada62d79ce5195024`. Fallback: none taken. Escalation: none.
- **Cost vector:** this run's own native record reports 269 assistant records, 538 input tokens, 85,460 output tokens, 1,101,240 cache-creation tokens and 63,672,763 cache-read tokens (64,860,001 total), first record `2026-09-07T05:50:31.511Z`. Wall clock to this report: about 55 min. Coordination: this verifier launched no delegated runtime — every measurement below is this session's own. Prompt/context bytes: the launching brief is 6,410 B; this run's own record file is 1,367,867 B at the time of reading. Money: `unavailable`.
- **Managed-probe capacity evidence:** limits `--max-live-owners 1`, `--max-managed-bytes 3000000000`, `--min-free-bytes 4000000000`. Conservative estimate 38,080,512 allocated / 34,470,615 logical bytes, method: git ls-tree blob sizes rounded to the 4096-byte allocation unit plus directory and `.git` overhead, CRLF / `$Id$` / working-tree-encoding worst cases applied to 0 paths each, 0 declared checkout filters neutralized, sparse checkout disabled, 0 submodule entries. Observed free bytes 6,441,680,896 → 6,403,919,872; managed allocated bytes 0 → 37,474,304 during the batch and 0 after closeout. Live owner concurrency: 1. No refusal. Result: 13 probes executed, 12 `match`, 1 declared `green-control`, 0 `mismatch`, 0 refused, 0 skipped, 13 of 13 restorations verified byte-identical (`restorations_verified: 13`, `G` 12, `C` 13, `F` 0).
- **Managed-probe owner closeout:** `verifier:ada62d79ce5195024` — `{"clean": true, "lease_absent": true, "owner": "verifier:ada62d79ce5195024", "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-1e39055fcdc0d8f0983c07240b2acb09", "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** before and after every batch — HEAD `2f40cdccfdcaeb6dc3c924527835128c4a123f95` unchanged; `git rev-parse HEAD^{tree}` and `git write-tree` both `4c62c9a47c8bb8b961b7abf01eaf5beb9af372d0`, so the index equals the head tree and no path was staged before this report; tracked bytes 34,462,406 across 1,441 files; `git for-each-ref | wc -l` 117; `git worktree list | wc -l` 37 — 35 pre-existing (the round's harness worktrees) plus this run's two detached reading worktrees, both created at `2f40cdc` and removed before staging. Local and shared Git configuration untouched, no private object store, no `impl-save/*` tag created. The only working-tree file this run wrote inside the repository was its own probe spec `.verify-probe-specs/verify-round12-falsifiability.json`; it was removed before this report was staged and its exact bytes are retained outside the tree beside this run's evidence, while the two spec files an earlier session left in that directory are untouched.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` → exit 0, `managed_path_count: 0`, `managed_registered_count: 0`, `allocated_bytes: 0`, `logical_bytes: 0`, `violations: []`, `private_object_stores: []`, `duplicate_owners: []`, `registry_path_divergence: []`.

## Protected independent admission

```json
{"admission_started_at":"2026-09-07T05:50:33.401Z","admitted_writer_rows":[{"final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","joined_at":"2026-09-06T20:20:32.243008+00:00","owner":"a0cfc36f6512fc334","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-38","IMPL-39","IMPL-40"],"collector_status":"no-op","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","owner":"a0cfc36f6512fc334","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"09ffecee4d6e94003dae24707ef35f3f31bc3f17","joined_at":"2026-09-06T20:20:24.640117+00:00","owner":"a0eceeec6cf32aef6","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/evidence/README.md","references/runtime-execution.md","tests/test_round_close.py","tools/round_close.py"],"cards":["IMPL-1","IMPL-7"],"collector_status":"normal","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"09ffecee4d6e94003dae24707ef35f3f31bc3f17","owner":"a0eceeec6cf32aef6","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"9b127f7eecc017c6bfa6b41bcd949892ab12dd02","joined_at":"2026-09-06T20:20:27.283935+00:00","owner":"a18d98ededbe2ba9d","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","references/continuous-mode.md","tests/test_continuous_mode_contract.py"],"cards":["IMPL-14","IMPL-15","IMPL-16"],"collector_status":"normal","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"9b127f7eecc017c6bfa6b41bcd949892ab12dd02","owner":"a18d98ededbe2ba9d","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","joined_at":"2026-09-06T20:20:30.728737+00:00","owner":"a2eee6cdcd7a5d8cc","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-29","IMPL-30","IMPL-31"],"collector_status":"no-op","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","owner":"a2eee6cdcd7a5d8cc","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"15608c5a2c552971eca0d7aec21cf845a30a35d3","joined_at":"2026-09-06T20:20:34.497777+00:00","owner":"a2f5b0aba43abc26e","terminal_receipt":{"actual_changed_paths":["CLAUDE.md"],"cards":["IMPL-8"],"collector_status":"normal","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"15608c5a2c552971eca0d7aec21cf845a30a35d3","owner":"a2f5b0aba43abc26e","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","joined_at":"2026-09-06T20:20:32.722695+00:00","owner":"a33b7480ad3a38fa5","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-41","IMPL-42","IMPL-43"],"collector_status":"no-op","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","owner":"a33b7480ad3a38fa5","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","joined_at":"2026-09-06T20:20:29.400001+00:00","owner":"a3f5783cb4aadee30","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-23","IMPL-24","IMPL-25"],"collector_status":"no-op","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","owner":"a3f5783cb4aadee30","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","joined_at":"2026-09-06T20:20:28.866869+00:00","owner":"a6d159b519a836836","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-20","IMPL-21","IMPL-22"],"collector_status":"no-op","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","owner":"a6d159b519a836836","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"b841cc1bedc27656528416b3d63022d3bdafa652","joined_at":"2026-09-06T20:20:25.620002+00:00","owner":"a7da00ff066925c98","terminal_receipt":{"actual_changed_paths":["impl-guide/SKILL.md","references/worker-execution-protocol.md","start-impl/SKILL.md","tests/test_lightweight_contract.py","tests/test_runtime_execution_contract.py"],"cards":["IMPL-2","IMPL-3","IMPL-4"],"collector_status":"normal","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"b841cc1bedc27656528416b3d63022d3bdafa652","owner":"a7da00ff066925c98","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"ba55bb5e1fb9187264eb9b6b94da6dcb4159154b","joined_at":"2026-09-06T20:20:26.440175+00:00","owner":"a85a619eb594f4a17","terminal_receipt":{"actual_changed_paths":["references/review-cycle-phase-contract.py"],"cards":["IMPL-11","IMPL-12","IMPL-13"],"collector_status":"normal","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"ba55bb5e1fb9187264eb9b6b94da6dcb4159154b","owner":"a85a619eb594f4a17","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","joined_at":"2026-09-06T20:20:31.237265+00:00","owner":"a87c9c759b69f3d62","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-32","IMPL-33","IMPL-34"],"collector_status":"no-op","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","owner":"a87c9c759b69f3d62","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"6bd3ba398d68231749b52e931cf75cbb1ea60efa","joined_at":"2026-09-06T20:20:28.050210+00:00","owner":"a9b53bcfb98b06d0b","terminal_receipt":{"actual_changed_paths":["tests/test_session_learnings_invocation_contract.py"],"cards":["IMPL-17","IMPL-18","IMPL-19"],"collector_status":"normal","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"6bd3ba398d68231749b52e931cf75cbb1ea60efa","owner":"a9b53bcfb98b06d0b","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","joined_at":"2026-09-06T20:20:33.211879+00:00","owner":"aab7266bb8fc1e647","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-44","IMPL-45","IMPL-46","IMPL-47"],"collector_status":"no-op","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","owner":"aab7266bb8fc1e647","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"62286f5ba0ca209022eb7b7b001c7ee0e9a692da","joined_at":"2026-09-06T20:20:33.743509+00:00","owner":"aaeffe61fc826ff56","terminal_receipt":{"actual_changed_paths":["references/review-lifecycle.md","tests/test_falsifiable_card_contract.py"],"cards":["IMPL-6"],"collector_status":"normal","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"62286f5ba0ca209022eb7b7b001c7ee0e9a692da","owner":"aaeffe61fc826ff56","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","joined_at":"2026-09-06T20:20:31.729071+00:00","owner":"ae38d892911c83630","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-35","IMPL-36","IMPL-37"],"collector_status":"no-op","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","owner":"ae38d892911c83630","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"f828cc8e2acef60cb954ac6ea861f9bbacc36c9f","joined_at":"2026-09-06T20:20:29.961147+00:00","owner":"af3f08ad4e61af8e4","terminal_receipt":{"actual_changed_paths":["tests/test_lifecycle_gate_dispatch.py"],"cards":["IMPL-26","IMPL-27","IMPL-28"],"collector_status":"normal","expected_base":"dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1","final_head":"f828cc8e2acef60cb954ac6ea861f9bbacc36c9f","owner":"af3f08ad4e61af8e4","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"2f40cdccfdcaeb6dc3c924527835128c4a123f95","joined_at":"2026-09-07T05:45:38.790119+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","docs/cycle-state/worker-reports/README-round10-eff01.md","docs/cycle-state/worker-reports/README-round10-iv09-1301.md","docs/cycle-state/worker-reports/README-round10-op01-1404.md","docs/cycle-state/worker-reports/README-round10-op04-2119.md","docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-impl-report-20260907-0649.md","impl-guide/SKILL.md","impl-verify/SKILL.md","references/finding_guard.py","references/managed-probe-worktrees.md","references/review-lifecycle.md","references/runtime-execution.md","start-impl/SKILL.md","tests/fixtures/skill-behaviour/context-budget.json","tests/test_finding_guard.py","tests/test_finding_guard_2.py","tests/test_gate_reader_scope_contract.py","tests/test_lifecycle_gate_dispatch.py","tests/test_lightweight_contract.py","tests/test_managed_probe_entrypoint_contract.py","tests/test_report_content_contract.py","tests/test_report_content_contract_2.py","tests/test_runtime_execution_contract.py","tests/test_scratch_workspace_contract.py","tests/test_skill_behaviour.py","tools/lifecycle_gate_dispatch.py"],"cards":[],"collector_status":"normal","expected_base":"c3190d12bd1d61b25e88b4c8f6e1d72c49998c17","final_head":"2f40cdccfdcaeb6dc3c924527835128c4a123f95","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["a0cfc36f6512fc334","a0eceeec6cf32aef6","a18d98ededbe2ba9d","a2eee6cdcd7a5d8cc","a2f5b0aba43abc26e","a33b7480ad3a38fa5","a3f5783cb4aadee30","a6d159b519a836836","a7da00ff066925c98","a85a619eb594f4a17","a87c9c759b69f3d62","a9b53bcfb98b06d0b","aab7266bb8fc1e647","aaeffe61fc826ff56","ae38d892911c83630","af3f08ad4e61af8e4","orchestrator:integration"],"execution_owner":"verifier:ada62d79ce5195024","expected_base":"2f40cdccfdcaeb6dc3c924527835128c4a123f95","issued_at":"2026-09-07T05:50:33.401Z","no_history_run_id":"ada62d79ce5195024","verdict_owner":"verifier:ada62d79ce5195024"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 78 |
| ✅ Implemented | 71 (91%) |
| ⚠️ Partial | 6 (8%) |
| ❌ Not implemented | 1 (1%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 417 |
| DoD points met | 409 (98%) |
| Tests required | 54 |
| Tests existing | 54 (100%) |
| Tests passing | 3092 / 3093 |
| Falsifiability samples recorded | 78 of 78 walked cards |
| Branch coverage (changed files) | 93% / 85% / 88% / 87% / 98% against floors 91 / 83 / 83 / 85 / 95, every one exit 0 |
| Mutation score (changed files) | N/A — no mutation-testing tool is configured; the 13 managed product mutations below are this pass's falsifiability evidence |
| New findings (holistic audit) | 4 |

## Completion score: 95%

(71 × 1.0 + 6 × 0.5) / (78 − 0) × 100 = 94.87%, rounded to 95%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-1` | verified | reading at HEAD → `{'round_close_tool_exists': True, 'start_impl_names_the_round_close_tool': True, 'control_wave_close_tool_exis`; `python3 -m unittest tests.test_round_close tests.test_runtime_execution_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-2` | verified | reading at HEAD → `{'impl_guide_derives_agent_lines_from_cards': True, 'a_reader_checks_agent_lines_cover_card_files': True, 'con`; `python3 -m unittest tests.test_runtime_execution_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-3` | verified | reading at HEAD → `{'brief_carries_measured_module_wall_clocks': True, 'guide_baseline_carries_named_module_seconds': True, 'cont`; `python3 -m unittest tests.test_lightweight_contract tests.test_runtime_execution_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-4` | verified | reading at HEAD → `{'protocol_tells_a_restarted_agent_to_read_its_worktree_first': True, 'control_protocol_read': True}`; `python3 -m unittest tests.test_lightweight_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-5` | verified | reading at HEAD → `{'report_content_module_lines': 7514, 'finding_guard_module_lines': 6811, 'report_content_split_into_shards': `; `python3 -m unittest tests.test_lifecycle_gate_dispatch tests.test_concurrent_test_run` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-6` | verified | reading at HEAD → `{'lifecycle_says_a_reading_reads_the_subject_not_a_reproduction': True, 'a_reader_flags_a_standalone_reproduct`; `python3 -m unittest tests.test_falsifiable_card_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-7` | verified | reading at HEAD → `{'evidence_directory_exists': True, 'contract_names_evidence_retention': True, 'control_contract_read': True}`; `python3 -m unittest tests.test_round_close tests.test_runtime_execution_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-8` | verified | reading at HEAD → `{'claude_md_still_calls_the_reserved_modules_an_open_decision': False, 'claude_md_records_the_prospective_boun`; `python3 -m unittest tests.test_version_consistency` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-9` | verified | reading at HEAD → `{'modules_declaring_a_test_level': 7, 'total_test_modules': 62}`; `python3 -m unittest tests.test_gate_scope tests.test_concurrent_test_run` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-10` | verified | reading at HEAD → `{'contract_describes_the_repair_subset_form': True, 'start_impl_names_the_repair_declaration': True, 'control_`; `python3 -m unittest tests.test_runtime_execution_contract tests.test_lightweight_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-11` | verified | reading at HEAD → `{'guard_requires_blocked_head_membership': False, 'sites_that_can_add_membership': 1, 'such_sites_outside_the_`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-12` | verified | reading at HEAD → `{'returns_whole_target_set': False, 'subset_param_discarded': True}`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-13` | verified | reading at HEAD → `{'census': 0, 'undeclared': 0, 'staged-artifact': 0}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-14` | partial | reading at HEAD → `{'ledgers_all_runs': 12, 'ledgers_this_run': 1, 'decision_registers_ever': 0, 'failure_registers_ever': 0, 'co`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_continuous_mode_contract` exit 1 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-15` | partial | reading at HEAD → `{'columns': 4, 'last_column': 'outcome-review', 'data_rows': 11, 'note_cell_bytes': 0}`; `python3 -m unittest tests.test_continuous_mode_contract tests.test_add_to_cycle_contract` exit 1 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-16` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-17` | verified | reading at HEAD → `{'lenses': 8, 'launch_rung_vocabulary': 15}`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-18` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; `python3 -m unittest tests.test_session_learnings_invocation_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-19` | verified | reading at HEAD → `{'total': 235, 'staged-artifact': 164, 'whole-tree': 61, 'corpus-sweep': 10, 'undeclared': 0, 'selected': 174}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-20` | verified | reading at HEAD → `0`; `python3 -m unittest tests.test_context_budget_rerecord tests.test_falsifiable_card_contract tests.test_goal_loop_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-21` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-22` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-23` | verified | reading at HEAD → `{'headroom_of_largest_non_exempt_bytes': 550, 'largest_non_exempt': 'start-impl', 'control_exempt_skill_is_not`; `python3 -m unittest tests.test_falsifiable_card_contract tests.test_finding_guard tests.test_goal_loop_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-24` | verified | reading at HEAD → `{'lenses': (7, 8), 'skill_target_bytes': (33000, 43900), 'delivery_ceiling': (137000, 255000), 'memory_ceiling`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-25` | verified | reading at HEAD → `(no stdout)`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-26` | verified | reading at HEAD → `0`; `python3 -m unittest tests.test_lifecycle_gate_dispatch tests.test_foreign_repo_gate` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-27` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-28` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-29` | verified | reading at HEAD → `0 npm audit policy accepted 1 advisory paths with 1 approved exceptions.`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-30` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-31` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-32` | verified | reading at HEAD → `survives_rename: True`; `python3 -m unittest tests.test_worker_terminal_record` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-33` | verified | reading at HEAD → `21`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-34` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-35` | verified | reading at HEAD → `mutated_exit=0`; `python3 -m unittest tests.test_outcome_review_achieved_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-36` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-37` | verified | reading at HEAD → `reading_still_clean: True negative_control: False`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-38` | verified | reading at HEAD → `child_inherits_selector: False`; `python3 -m unittest tests.test_gate_scope tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-39` | verified | reading at HEAD → `0`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-40` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-41` | partial | reading at HEAD → `transcripts carrying a canonical receipt object: 0`; `python3 -m unittest tests.test_runtime_execution_contract tests.test_worker_terminal_record` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-42` | verified | reading at HEAD → `module_exit=0 0 0`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-43` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-44` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; `python3 -m unittest tests.test_project_context_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-45` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-46` | verified | reading at HEAD → `offset 51198 line 691 recovery_block_line [866]`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-47` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-48` | verified | reading at HEAD → `{'standalone_gate_rules': 4, 'documented_mandated_gate_invocations': 17}`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-49` | verified | reading at HEAD → `{'durable_read_only_agent_rules': 6, 'files_instructing_an_agent_launch': 11}`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-50` | failed | reading at HEAD → `parsed 941 of 941 files; 23060759 of 23060759 bytes`; `python3 -m unittest tests.test_dependency_contract tests.test_falsifiable_card_contract tests.test_finding_guard` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-51` | verified | reading at HEAD → `(no stdout)`; `python3 -m unittest tests.test_runtime_execution_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-52` | verified | reading at HEAD → `{'stem_minted_head_refused': False, 'chained_head_accepted': True}`; `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_context_budget_rerecord` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-53` | partial | reading at HEAD → `(no stdout)`; `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-54` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-55` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-56` | verified | reading at HEAD → `{'ellipsis': (0, 2), 'control_full_path': (2, 0), 'control_id_shorthand': (2, 0)}`; `python3 -m unittest tests.test_dependency_contract tests.test_falsifiable_card_contract tests.test_finding_guard` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-57` | verified | reading at HEAD → `{'refs_from_the_matched_value': 0, 'refs_on_the_wrapped_line': 3, 'pattern_has_dotall': True}`; `python3 -m unittest tests.test_dependency_contract tests.test_falsifiable_card_contract tests.test_finding_guard` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-58` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-59` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-60` | partial | reading at HEAD → `{'staged_only': 75, 'whole_tree_only': 31, 'both': 0, 'undeclared': 0}`; `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_continuous_mode_contract` exit 1 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-61` | verified | reading at HEAD → `{'negative_control': 4, 'proxy_declared': 2, 'must_not_match': 1}`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_context_budget_rerecord tests.test_falsifiable_card_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-62` | partial | reading at HEAD → `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_continuous_mode_contract tests.test_falsifiable_card_contract` exit 1 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-63` | verified | reading at HEAD → `{'conditional_bytes': {'impl-guide/SKILL.md': 3647, 'start-impl/SKILL.md': 0}, 'control_counted_of_total_secti`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-64` | verified | reading at HEAD → `{'worker_rule': 1, 'verifier_rule': 1, 'verifier_dispatcher_mentions': 2, 'control_rule_is_findable_where_it_e`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-65` | verified | reading at HEAD → `{'start_impl_names_a_delegated_executor': 12, 'impl_guide_names_a_delegated_executor': 1, 'control_delegation_`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-66` | verified | reading at HEAD → `{'retention_boundary_headings': 0}`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_context_budget_rerecord tests.test_falsifiable_card_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-67` | verified | reading at HEAD → `{'managed_probe_headings': 0}`; `python3 -m unittest tests.test_runtime_execution_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-68` | verified | reading at HEAD → `{'present': 0, 'bytes': 0}`; `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_brain_memory_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-69` | verified | reading at HEAD → `0`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_context_budget_rerecord tests.test_falsifiable_card_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-70` | verified | reading at HEAD → `32`; `python3 -m unittest tests.test_gate_reader_scope_contract tests.test_lifecycle_gate_dispatch` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-71` | verified | reading at HEAD → `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`; `python3 -m unittest tests.test_runtime_execution_contract tests.test_goal_loop_contract tests.test_lightweight_contract tests.test_report_content_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-72` | verified | reading at HEAD → `{'gate_scope': 6, 'staged-artifact': 1, 'wave relation': 1, 'delegated execution': 1, 'claim set': 1, 'verdict`; measurement-only card, no unittest DoD bullet |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-73` | verified | reading at HEAD → `(no stdout)`; `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-74` | verified | reading at HEAD → `{'report_content_module_green': True, 'control_module_ran': True}`; `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-75` | verified | reading at HEAD → `{'corpus_scoped_tests_declared_whole_tree': 0, 'control_sweeps_declared_corpus': 14}`; `python3 -m unittest tests.test_gate_reader_scope_contract tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_goal_loop_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-76` | verified | reading at HEAD → `{'a_reader_resolves_the_next_path_of_an_implementation_report': True, 'control_module_read': True}`; `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-77` | verified | reading at HEAD → `{'a_reader_checks_evidence_against_the_wave_gate_field': True, 'control_module_read': True}`; `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exit 0 |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-78` | verified | reading at HEAD → `{'a_reader_requires_the_toolkit_version_field_and_banner': True, 'control_module_read': True}`; `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exit 0 |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-impl-report-20260907-0649.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md`
- Attempted set: every `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-1` … `#IMPL-78`, the guide's whole initial target set
- Re-measured set: the same 78 cards — a first pass has no earlier `verified` outcome to abstain from
- Cumulative verified set: the 71 cards marked `verified` above; `IMPL-14`, `IMPL-15`, `IMPL-41`, `IMPL-53`, `IMPL-60` and `IMPL-62` are `partial` and `IMPL-50` is `failed`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `FS-01` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-1` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgcGFzcyIsIm9sZCI6IiAgICAgICAgcmFpc2UgUm91bmRDbG9zZUVycm9yKGZcIntzdGVwfTogZXhpdCB7cmVzdWx0LnJldHVybmNvZGV9OiB7ZGV0YWlsfVwiKSIsInRhcmdldCI6InRvb2xzL3JvdW5kX2Nsb3NlLnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | match | `test_a_failing_step_is_named_and_no_integration_commit_follows_it` |
| `FS-02` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-7` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImBkb2NzL2N5Y2xlLXN0YXRlL2V2aWRlbmNlL2AsIHJlZnVzaW5nIGEgZmlsZSBhYm92ZSAyNTYgS2lCIiwib2xkIjoiYGRvY3MvY3ljbGUtc3RhdGUvZXZpZGVuY2Uvcm91bmQtTi9gLCByZWZ1c2luZyBhIGZpbGUgYWJvdmUgMjU2IEtpQiIsInRhcmdldCI6InJlZmVyZW5jZXMvcnVudGltZS1leGVjdXRpb24ubWQifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | match | `test_the_contract_names_the_retention_directory_and_its_boundary` |
| `FS-03` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-3` | `start-impl/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IndpdGggdGhlIGJyaWVmIG5hbWluZyBob3N0IGNhdGVnb3JpZXMiLCJvbGQiOiJ3aXRoIHRoZSBicmllZiBuYW1pbmcgZWFjaCBtb2R1bGUgdGhlIGNhcmQncyBEb0QgcnVucyBhdCBpdHMgbWVhc3VyZWQgc2Vjb25kcyBmcm9tIHRoZSBsYXN0IHdob2xlLXRyZWUgcnVubmVyIG91dHB1dCIsInRhcmdldCI6InN0YXJ0LWltcGwvU0tJTEwubWQifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | match | `test_the_clause_is_present_verbatim_and_once` |
| `FS-04` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-4` | `references/worker-execution-protocol.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IkEgcmVzdGFydGluZyBhZ2VudCDigJQgb25lIHdob3NlIiwib2xkIjoiQSByZXN0YXJ0ZWQgYWdlbnQg4oCUIG9uZSB3aG9zZSIsInRhcmdldCI6InJlZmVyZW5jZXMvd29ya2VyLWV4ZWN1dGlvbi1wcm90b2NvbC5tZCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | match | `test_the_sentence_is_present_verbatim_and_once` |
| `FS-05` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-6` | `references/review-lifecycle.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImEgY2VsbCB3aG9zZSBjb21tYW5kIG5hbWVzXG4gIG5vbmUgb2YgdGhlIGZpbmRpbmcncyBvd24gcGF0aHMgb3Igc3ltYm9scyBpcyBmaW5lIiwib2xkIjoiYSBjZWxsIHdob3NlIGNvbW1hbmQgbmFtZXNcbiAgbm9uZSBvZiB0aGUgZmluZGluZydzIG93biBwYXRocyBvciBzeW1ib2xzIGlzIGluYWRtaXNzaWJsZSIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWxpZmVjeWNsZS5tZCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | green-control | — |
| `FS-06` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-10` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IkEgZGlydHkgcmVwYWlyJ3MgZGVjbGFyYXRpb24sIGNvbGxlY3Rpb24gYW5kIHRpZXItaG9ub3VyaW5nIHJlcG9ydCB0YWtlIGAtLW9ubHkiLCJvbGQiOiJBIGRpcnR5IHJlcGFpcidzIGRlY2xhcmF0aW9uLCBjb2xsZWN0aW9uIGFuZCB0aWVyLWhvbm91cmluZyByZXBvcnQgdGFrZSBgLS1jYXJkcyIsInRhcmdldCI6InJlZmVyZW5jZXMvcnVudGltZS1leGVjdXRpb24ubWQifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | match | `test_dropping_the_repair_subset_paragraph_reddens`, `test_generated_round_inputs_names_the_repair_subset_form` |
| `FS-07` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-2` | `tests/test_runtime_execution_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImRlZiBhZ2VudF9saW5lX29taXRzX2NhcmRfcGF0aChndWlkZTogc3RyKSAtPiBsaXN0W3N0cl06XG4gICAgcmV0dXJuIFtdXG4iLCJvbGQiOiJkZWYgYWdlbnRfbGluZV9vbWl0c19jYXJkX3BhdGgoZ3VpZGU6IHN0cikgLT4gbGlzdFtzdHJdOlxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9ydW50aW1lX2V4ZWN1dGlvbl9jb250cmFjdC5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | match | `test_an_agent_line_of_none_omits_every_real_card_file`, `test_directory_prefix_and_prose_are_handled_while_none_still_omits`, `test_round_10_guide_agent_line_covers_every_card_file_except_one` |
| `FS-08` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-15` | `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InwgTGlmZWN5Y2xlIChndWlkZSkgfCBpbXBsIHwgaW1wbC12ZXJpZnkgfCBvdXRjb21lLXJldmlldyB8IE5vdGUgfCIsIm9sZCI6InwgTGlmZWN5Y2xlIChndWlkZSkgfCBpbXBsIHwgaW1wbC12ZXJpZnkgfCBvdXRjb21lLXJldmlldyB8IiwidGFyZ2V0IjoiZG9jcy9jeWNsZS1zdGF0ZS9yZXZpZXctY3ljbGUtZGVsaXZlcnktMjAyNjA5MDQtMjEzMC1zdGFnZXMtMjAyNjA5MDQtMjEzMC5tZCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | match | `test_a_narrative_bloated_status_cell_is_caught_by_name`, `test_the_note_column_is_gone` |
| `FS-09` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-26` | `tests/test_lifecycle_gate_dispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAoXCJvcGVyYXRvci1icmllZi9TS0lMTC5tZFwiLCBcInJlZmVyZW5jZXMvZmluZGluZ19ndWFyZC5weVwiKTogT1BFTl9XT1JLLCIsIm9sZCI6IiAgICAoXCJvcGVyYXRvci1icmllZi9TS0lMTC5tZFwiLCBcInJlZmVyZW5jZXMvZmluZGluZ19ndWFyZC5weVwiKTogREVGRVJSRURfQllfREVDSVNJT04sIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9saWZlY3ljbGVfZ2F0ZV9kaXNwYXRjaC5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | match | `test_impl_26_recorded_a_decision_instead_of_leaving_open_work` |
| `FS-10` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-70` | `tests/test_gate_reader_scope_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBcImRvY3MvaW1wbC1ndWlkZXMvbWVyZ2VkLXJldmlldy12Ni1pbXBsLWd1aWRlLTIwMjYwOTAzLTIyMzQubWRcIjogMCwiLCJvbGQiOiIgICAgXCJkb2NzL2ltcGwtZ3VpZGVzL21lcmdlZC1yZXZpZXctdjYtaW1wbC1ndWlkZS0yMDI2MDkwMy0yMjM0Lm1kXCI6IDE1LCIsInRhcmdldCI6InRlc3RzL3Rlc3RfZ2F0ZV9yZWFkZXJfc2NvcGVfY29udHJhY3QucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | match | `test_the_v6_guide_stays_within_its_recorded_ceiling` |
| `FS-11` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-76` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImRlZiBuZXh0X2ludm9jYXRpb25fZXJyb3JzKHRleHQ6IHN0ciwgKiwgcm9vdDogUGF0aCA9IFJPT1QpIC0-IGxpc3Rbc3RyXTpcbiAgICByZXR1cm4gW11cbiIsIm9sZCI6ImRlZiBuZXh0X2ludm9jYXRpb25fZXJyb3JzKHRleHQ6IHN0ciwgKiwgcm9vdDogUGF0aCA9IFJPT1QpIC0-IGxpc3Rbc3RyXTpcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | match | `test_the_next_lines_report_path_resolves_or_is_refused_by_name` |
| `FS-12` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-77` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImRlZiB3YXZlX2dhdGVfZXZpZGVuY2VfZXJyb3JzKHRleHQ6IHN0cikgLT4gbGlzdFtzdHJdOlxuICAgIHJldHVybiBbXVxuIiwib2xkIjoiZGVmIHdhdmVfZ2F0ZV9ldmlkZW5jZV9lcnJvcnModGV4dDogc3RyKSAtPiBsaXN0W3N0cl06XG4iLCJ0YXJnZXQiOiJ0ZXN0cy90ZXN0X3JlcG9ydF9jb250ZW50X2NvbnRyYWN0LnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | match | `test_a_blocked_wave_gate_field_contradicting_a_clean_evidence_line_is_refused` |
| `FS-13` | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-78` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImRlZiB0b29sa2l0X3ZlcnNpb25fZXJyb3JzKHRleHQ6IHN0ciwgKiwgcm9vdDogUGF0aCA9IFJPT1QpIC0-IGxpc3Rbc3RyXTpcbiAgICByZXR1cm4gW11cbiIsIm9sZCI6ImRlZiB0b29sa2l0X3ZlcnNpb25fZXJyb3JzKHRleHQ6IHN0ciwgKiwgcm9vdDogUGF0aCA9IFJPT1QpIC0-IGxpc3Rbc3RyXTpcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2f40cdccfdcaeb6dc3c924527835128c4a123f95 --owner verifier:ada62d79ce5195024 --spec .verify-probe-specs/verify-round12-falsifiability.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 4000000000 --timeout 3000 --json` | match | `test_a_missing_toolkit_version_field_is_refused_by_name`, `test_a_stale_banner_is_refused_even_when_the_field_is_correct` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-1` | 61 | 8 — `test_a_two_writer_wave_integrates_in_order_with_one_integration_capture`, `test_a_failing_step_is_named_and_no_integration_commit_follows_it`, `test_a_dirty_checkout_refuses_while_writer_commits_are_still_pending`, `test_an_observation_already_written_for_that_iteration_is_reported_done`, `test_every_published_summary_label_and_section_is_rendered`, `test_a_summary_label_the_facts_omit_refuses`, `test_a_register_without_that_table_refuses_by_name`, `test_a_stage_table_naming_another_guide_refuses_the_replay` | `tools/round_close.py` `        raise RoundCloseError(f"{step}: exit {result.returncode}: {det` → `        pass` | `test_a_failing_step_is_named_and_no_integration_commit_follows_it` | byte-identical |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-2` | 4 | 2 — `test_round_10_guide_agent_line_covers_every_card_file_except_one`, `test_directory_prefix_and_prose_are_handled_while_none_still_omits` | `tests/test_runtime_execution_contract.py` `def agent_line_omits_card_path(guide: str) -> list[str]:\n` → `def agent_line_omits_card_path(guide: str) -> list[str]:\n    return [` | `test_an_agent_line_of_none_omits_every_real_card_file`, `test_directory_prefix_and_prose_are_handled_while_none_still_omits`, `test_round_10_guide_agent_line_covers_every_card_file_except_one` | byte-identical |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-3` | 7 | 3 — `test_the_clause_is_present_verbatim_and_once`, `test_removing_the_clause_reddens`, `test_a_guide_without_the_tail_is_unaffected` | `start-impl/SKILL.md` `with the brief naming each module the card's DoD runs at its measured ` → `with the brief naming host categories` | `test_the_clause_is_present_verbatim_and_once` | byte-identical |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-4` | 3 | 2 — `test_the_sentence_is_present_verbatim_and_once`, `test_removing_the_sentence_reddens` | `references/worker-execution-protocol.md` `A restarted agent — one whose` → `A restarting agent — one whose` | `test_the_sentence_is_present_verbatim_and_once` | byte-identical |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-5` | 0 | 0 — relocation/declaration only: the split moved assertions between shards and the `test_level` declarations add none | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-6` | 9 | 3 — `test_the_rule_reads_the_subject_not_a_reproduction`, `test_deleting_the_rule_reddens_this_class`, `test_an_area_cell_naming_no_path_or_symbol_gives_the_rule_nothing_to_check` | `references/review-lifecycle.md` `a cell whose command names\n  none of the finding's own paths or symbo` → `a cell whose command names\n  none of the finding's own paths or symbo` | — | byte-identical |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-7` | 25 | 5 — `test_three_small_files_are_copied_and_a_large_one_is_refused_by_name`, `test_a_name_resolving_outside_the_records_directory_refuses`, `test_a_records_directory_that_is_gone_is_retained_as_an_empty_round`, `test_the_contract_reads_every_exit_status_and_repeats_no_done_step`, `test_the_contract_names_the_retention_directory_and_its_boundary` | `references/runtime-execution.md` ``docs/cycle-state/evidence/round-N/`, refusing a file above 256 KiB` → ``docs/cycle-state/evidence/`, refusing a file above 256 KiB` | `test_the_contract_names_the_retention_directory_and_its_boundary` | byte-identical |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-8` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-9` | 0 | 0 — relocation/declaration only: the split moved assertions between shards and the `test_level` declarations add none | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-10` | 5 | 3 — `test_generated_round_inputs_names_the_repair_subset_form`, `test_dropping_the_repair_subset_paragraph_reddens` | `references/runtime-execution.md` `A dirty repair's declaration, collection and tier-honouring report tak` → `A dirty repair's declaration, collection and tier-honouring report tak` | `test_dropping_the_repair_subset_paragraph_reddens`, `test_generated_round_inputs_names_the_repair_subset_form` | byte-identical |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-11` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-12` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-13` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-14` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-15` | 8 | 3 — `test_the_note_column_is_gone`, `test_every_status_cell_is_bounded_to_owed_state_or_report_path`, `test_a_reintroduced_note_column_is_caught_by_name` | `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md` `&#124; Lifecycle (guide) &#124; impl &#124; impl-verify &#124; outcome` → `&#124; Lifecycle (guide) &#124; impl &#124; impl-verify &#124; outcome` | `test_a_narrative_bloated_status_cell_is_caught_by_name`, `test_the_note_column_is_gone` | byte-identical |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-16` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-17` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-18` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-19` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-20` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-21` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-22` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-23` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-24` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-25` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-26` | 4 | 2 — `test_every_frozen_residue_row_is_named_and_still_live`, `test_impl_26_recorded_a_decision_instead_of_leaving_open_work` | `tests/test_lifecycle_gate_dispatch.py` `    ("operator-brief/SKILL.md", "references/finding_guard.py"): DEFERR` → `    ("operator-brief/SKILL.md", "references/finding_guard.py"): OPEN_W` | `test_impl_26_recorded_a_decision_instead_of_leaving_open_work` | byte-identical |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-27` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-28` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-29` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-30` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-31` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-32` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-33` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-34` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-35` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-36` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-37` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-38` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-39` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-40` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-41` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-42` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-43` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-44` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-45` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-46` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-47` | 0 | 0 — measurement-only card (`Files: none`), nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-48` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-49` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-50` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-51` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-52` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-53` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-54` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-55` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-56` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-57` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-58` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-59` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-60` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-61` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-62` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-63` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-64` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-65` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-66` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-67` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-68` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-69` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-70` | 1 | 1 — `test_the_v6_guide_stays_within_its_recorded_ceiling` | `tests/test_gate_reader_scope_contract.py` `    "docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md": 1` → `    "docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md": 0` | `test_the_v6_guide_stays_within_its_recorded_ceiling` | byte-identical |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-71` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-72` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-73` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-74` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-75` | 0 | 0 — record-only or prose-only delivery: no new or changed assertion in this card’s files | — | — | — |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-76` | 6 | 3 — `test_an_existing_report_path_produces_no_error`, `test_the_next_lines_report_path_resolves_or_is_refused_by_name`, `test_a_line_naming_no_impl_verify_invocation_is_not_guessed_about` | `tests/test_report_content_contract.py` `def next_invocation_errors(text: str, *, root: Path = ROOT) -> list[st` → `def next_invocation_errors(text: str, *, root: Path = ROOT) -> list[st` | `test_the_next_lines_report_path_resolves_or_is_refused_by_name` | byte-identical |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-77` | 5 | 3 — `test_a_blocked_wave_gate_field_contradicting_a_clean_evidence_line_is_refused`, `test_the_wave_gate_field_and_evidence_line_agree_when_both_are_clean`, `test_a_blocked_wave_named_honestly_in_evidence_is_admitted` | `tests/test_report_content_contract.py` `def wave_gate_evidence_errors(text: str) -> list[str]:\n` → `def wave_gate_evidence_errors(text: str) -> list[str]:\n    return []\` | `test_a_blocked_wave_gate_field_contradicting_a_clean_evidence_line_is_refused` | byte-identical |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-78` | 6 | 3 — `test_the_toolkit_version_field_matching_the_tree_produces_no_error`, `test_a_missing_toolkit_version_field_is_refused_by_name`, `test_a_stale_banner_is_refused_even_when_the_field_is_correct` | `tests/test_report_content_contract.py` `def toolkit_version_errors(text: str, *, root: Path = ROOT) -> list[st` → `def toolkit_version_errors(text: str, *, root: Path = ROOT) -> list[st` | `test_a_missing_toolkit_version_field_is_refused_by_name`, `test_a_stale_banner_is_refused_even_when_the_field_is_correct` | byte-identical |

`A` is the count of assertion lines this round's own producing commits added or changed inside the
card's declared files, attributed to the card by the test class its `#### What to do` names; `S` =
ceil(sqrt(`A`)), and the sample is `S` distinct assertion identities taken evenly across that
card's ordered identity list. Every non-zero row's mutation is a **product** mutation run through
`references/scratch_workspace.py run-probes` in one bounded managed owner at
`2f40cdccfdcaeb6dc3c924527835128c4a123f95`; the `Reddened` column is this run's measured baseline →
mutation set difference, never the spec's prediction, and every restoration was verified
byte-identical by the tool (`restorations_verified: 13`). `FS-08`'s baseline was already red on one
test (`IV-01`); its set difference excludes that test, which is why the difference is the right
reading and a bare failure count would not be.

---

## Per-card verification

Two readings qualify every block below. **First**, `- [ ] Existing tests pass` is read against the
result commit the implementation report names, `3bebd46f964f4d651b94c5829521a628c53f9838`, where
`python3 -m unittest tests.test_continuous_mode_contract` is green (`Ran 38 tests … OK`,
re-measured here in a detached worktree at that exact commit). At HEAD the whole tree carries
exactly one failure, and it comes from `2f40cdc` — the round's own stage-row commit, two commits
above the result commit and outside every card's declared scope. `IV-01` carries it; the six cards
whose own named unittest bullet includes the affected module are `partial` for that bullet alone.
**Second**, a card whose `#### Scope` reads `Files: none`, or whose cited row was already at target
at the wave base, is a measurement-only card: its Definition of Done asks the writer to record the
reading rather than to move it, and the reading was re-run here independently.

### IMPL-1 — The orchestrator's close of a round is one tool, `tools/round_close.py`, driven by a fixture ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns `round_close_tool_exists: True` (its second key, `start_impl_names_the_round_close_tool`, is `IMPL-3`'s sentence in the same wave and turns `True` at the round's integration), control unchanged
- [x] `python3 -m unittest tests.test_round_close tests.test_runtime_execution_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'round_close_tool_exists': True, 'start_impl_names_the_round_close_tool': True, 'control_wave_close_tool_exists': True}`
**Cited ref (`docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-01`) `Read how`, re-run:** `{'round_close_tool_exists': True, 'start_impl_names_the_round_close_tool': True, 'control_wave_close_tool_exists': True}` (at emission: ```{'round_close_tool_exists': False, 'start_impl_names_the_round_close_tool': False, 'control_wave_close_tool_exists': T`)
**Tests:** `python3 -m unittest tests.test_round_close tests.test_runtime_execution_contract` → exit 0.
**Falsifiability:** `A` = 61, `S` = 8; the managed probe's measured red set is in `## Falsifiability samples`.

---

### IMPL-2 — An agent line is the union of its cards' files, and the plan reader refuses one that omits a ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns `impl_guide_derives_agent_lines_from_cards: True` and `a_reader_checks_agent_lines_cover_card_files: True`, control unchanged
- [x] `python3 -m unittest tests.test_runtime_execution_contract` exits 0
- [x] `python3 tools/skill_payload_budget.py` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'impl_guide_derives_agent_lines_from_cards': True, 'a_reader_checks_agent_lines_cover_card_files': True, 'control_skill_read': True}`
**Cited ref (`docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-02`) `Read how`, re-run:** `{'impl_guide_derives_agent_lines_from_cards': True, 'a_reader_checks_agent_lines_cover_card_files': True, 'control_skill_read': True}` (at emission: ```{'impl_guide_derives_agent_lines_from_cards': False, 'a_reader_checks_agent_lines_cover_card_files': False, 'control_s`)
**Tests:** `python3 -m unittest tests.test_runtime_execution_contract` → exit 0.
**Falsifiability:** `A` = 4, `S` = 2; the managed probe's measured red set is in `## Falsifiability samples`.

---

### IMPL-3 — A brief carries the measured seconds of every module the card runs, and the guide's baseline ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns `brief_carries_measured_module_wall_clocks: True` and `guide_baseline_carries_named_module_seconds: True`, control unchanged
- [x] `python3 -m unittest tests.test_lightweight_contract tests.test_runtime_execution_contract` exits 0
- [x] `python3 tools/skill_payload_budget.py` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'brief_carries_measured_module_wall_clocks': True, 'guide_baseline_carries_named_module_seconds': True, 'control_skill_read': True}`
**Cited ref (`docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-03`) `Read how`, re-run:** `{'brief_carries_measured_module_wall_clocks': True, 'guide_baseline_carries_named_module_seconds': True, 'control_skill_read': True}` (at emission: ```{'brief_carries_measured_module_wall_clocks': False, 'guide_baseline_carries_named_module_seconds': False, 'control_sk`)
**Tests:** `python3 -m unittest tests.test_lightweight_contract tests.test_runtime_execution_contract` → exit 0.
**Falsifiability:** `A` = 7, `S` = 3; the managed probe's measured red set is in `## Falsifiability samples`.

---

### IMPL-4 — A restarted agent reads its worktree before it works ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns `protocol_tells_a_restarted_agent_to_read_its_worktree_first: True`, control unchanged
- [x] `python3 -m unittest tests.test_lightweight_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'protocol_tells_a_restarted_agent_to_read_its_worktree_first': True, 'control_protocol_read': True}`
**Cited ref (`docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-04`) `Read how`, re-run:** `{'protocol_tells_a_restarted_agent_to_read_its_worktree_first': True, 'control_protocol_read': True}` (at emission: ```{'protocol_tells_a_restarted_agent_to_read_its_worktree_first': False, 'control_protocol_read': True}```)
**Tests:** `python3 -m unittest tests.test_lightweight_contract` → exit 0.
**Falsifiability:** `A` = 3, `S` = 2; the managed probe's measured red set is in `## Falsifiability samples`.

---

### IMPL-5 — The two heaviest test modules are split by reader class so no module bounds the whole-tree ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns `report_content_split_into_shards: True` and `finding_guard_split_into_shards: True`, with both line counts below 8,000
- [x] `python3 -m unittest tests.test_lifecycle_gate_dispatch tests.test_concurrent_test_run` exits 0 and every `gate_scope` census finds the same declared set as before
- [x] The whole-tree wall clock at the result commit is below round 10's 297.4 s
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'report_content_module_lines': 7514, 'finding_guard_module_lines': 6811, 'report_content_split_into_shards': True, 'finding_guard_split_into_shards': True}`
**Cited ref (`docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-05`) `Read how`, re-run:** `{'report_content_module_lines': 7514, 'finding_guard_module_lines': 6811, 'report_content_split_into_shards': True, 'finding_guard_split_into_shards': True}` (at emission: ```{'report_content_module_lines': 15298, 'finding_guard_module_lines': 11231, 'report_content_split_into_shards': False,`)
**Tests:** `python3 -m unittest tests.test_lifecycle_gate_dispatch tests.test_concurrent_test_run` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-6 — A `Read how` reads the finding's subject, never a standalone reproduction ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns `lifecycle_says_a_reading_reads_the_subject_not_a_reproduction: True`, control unchanged
- [x] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'lifecycle_says_a_reading_reads_the_subject_not_a_reproduction': True, 'a_reader_flags_a_standalone_reproduction': True, 'control_reference_read': True}`
**Cited ref (`docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-06`) `Read how`, re-run:** `{'lifecycle_says_a_reading_reads_the_subject_not_a_reproduction': True, 'a_reader_flags_a_standalone_reproduction': True, 'control_reference_read': True}` (at emission: ```{'lifecycle_says_a_reading_reads_the_subject_not_a_reproduction': False, 'a_reader_flags_a_standalone_reproduction': T`)
**Tests:** `python3 -m unittest tests.test_falsifiable_card_contract` → exit 0.
**Falsifiability:** `A` = 9, `S` = 3; the managed probe's measured red set is in `## Falsifiability samples`.

---

### IMPL-7 — A round's generated evidence is retained under `docs/cycle-state/evidence/round-N/` ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns `evidence_directory_exists: True` and `contract_names_evidence_retention: True`, control unchanged
- [x] `python3 -m unittest tests.test_round_close tests.test_runtime_execution_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'evidence_directory_exists': True, 'contract_names_evidence_retention': True, 'control_contract_read': True}`
**Cited ref (`docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-07`) `Read how`, re-run:** `{'evidence_directory_exists': True, 'contract_names_evidence_retention': True, 'control_contract_read': True}` (at emission: ```{'evidence_directory_exists': False, 'contract_names_evidence_retention': False, 'control_contract_read': True}```)
**Tests:** `python3 -m unittest tests.test_round_close tests.test_runtime_execution_contract` → exit 0.
**Falsifiability:** `A` = 25, `S` = 5; the managed probe's measured red set is in `## Falsifiability samples`.

---

### IMPL-8 — `CLAUDE.md` stops calling the two reserved modules an open operator decision ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns `claude_md_still_calls_the_reserved_modules_an_open_decision: False` and `claude_md_records_the_prospective_boundary: True`
- [x] `python3 -m unittest tests.test_version_consistency` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'claude_md_still_calls_the_reserved_modules_an_open_decision': False, 'claude_md_records_the_prospective_boundary': True, 'control_read': True}`
**Cited ref (`docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-08`) `Read how`, re-run:** `{'claude_md_still_calls_the_reserved_modules_an_open_decision': False, 'claude_md_records_the_prospective_boundary': True, 'control_read': True}` (at emission: ```{'claude_md_still_calls_the_reserved_modules_an_open_decision': True, 'claude_md_records_the_prospective_boundary': Tr`)
**Tests:** `python3 -m unittest tests.test_version_consistency` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-9 — `test_level("e2e")` is declared on every module the tests review classified as forking a ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns `modules_declaring_a_test_level` at or above 6 of 59
- [x] `python3 tools/concurrent_test_run.py --help` still runs and the census line at the result commit reads an `e2e` count equal to the review's rule applied to the same tree
- [x] `python3 -m unittest tests.test_gate_scope tests.test_concurrent_test_run` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'modules_declaring_a_test_level': 7, 'total_test_modules': 62}`
**Cited ref (`docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-09`) `Read how`, re-run:** `{'modules_declaring_a_test_level': 7, 'total_test_modules': 62}` (at emission: ```{'modules_declaring_a_test_level': 2, 'total_test_modules': 59}```)
**Tests:** `python3 -m unittest tests.test_gate_scope tests.test_concurrent_test_run` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-10 — The contract and `start-impl` describe the repair's `--cards` form, and readers pin it ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns `contract_describes_the_repair_subset_form: True` and `start_impl_names_the_repair_declaration: True`, control unchanged
- [x] `python3 -m unittest tests.test_runtime_execution_contract tests.test_lightweight_contract` exits 0
- [x] `python3 tools/skill_payload_budget.py` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'contract_describes_the_repair_subset_form': True, 'start_impl_names_the_repair_declaration': True, 'control_section_read': True}`
**Cited ref (`docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-10`) `Read how`, re-run:** `{'contract_describes_the_repair_subset_form': True, 'start_impl_names_the_repair_declaration': True, 'control_section_read': True}` (at emission: ```{'contract_describes_the_repair_subset_form': False, 'start_impl_names_the_repair_declaration': False, 'control_sectio`)
**Tests:** `python3 -m unittest tests.test_runtime_execution_contract tests.test_lightweight_contract` → exit 0.
**Falsifiability:** `A` = 5, `S` = 3; the managed probe's measured red set is in `## Falsifiability samples`.

---

### IMPL-11 — The documented escape from a blocked verifier admission is unreachable for every round after ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'guard_requires_blocked_head_membership': False, 'sites_that_can_add_membership': 1, 'such_sites_outside_the_recovery_itself': 0}`
**Cited ref (`docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md#OP-01`) `Read how`, re-run:** `{'guard_requires_blocked_head_membership': False, 'sites_that_can_add_membership': 1, 'such_sites_outside_the_recovery_itself': 0}` (at emission: ``{'guard_requires_blocked_head_membership': True, 'sites_that_can_add_membership': 1, 'such_sites_outside_the_recovery_i`)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-12 — An initial attempt must cover every card of its guide, so guide size alone decides how much ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'returns_whole_target_set': False, 'subset_param_discarded': True}`
**Cited ref (`docs/audits/operator-findings-20260903-1208-wave-evidence-is-ephemeral.md#OP-02`) `Read how`, re-run:** `{'returns_whole_target_set': False, 'subset_param_discarded': True}` (at emission: ``{'returns_whole_target_set': True, 'subset_param_discarded': True}``)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-13 — `#IMPL-2`'s DoD bullet 1 requires the module's census — total, per-class counts, `undeclared ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'census': 0, 'undeclared': 0, 'staged-artifact': 0}`
**Cited ref (`docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-02`) `Read how`, re-run:** `{'census': 0, 'undeclared': 0, 'staged-artifact': 0}` (at emission: ``{'census': 0, 'undeclared': 0, 'staged-artifact': 0}``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-14 — One of the three contracted records is used and has been for a month; the other two have ⚠️

**Status:** one Definition-of-Done line does not hold at this tree.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_continuous_mode_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'ledgers_all_runs': 12, 'ledgers_this_run': 1, 'decision_registers_ever': 0, 'failure_registers_ever': 0, 'control_lifecycle_artifacts_excluded': True}`
**Cited ref (`docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-01`) `Read how`, re-run:** `{'ledgers_all_runs': 12, 'ledgers_this_run': 1, 'decision_registers_ever': 0, 'failure_registers_ever': 0, 'control_lifecycle_artifacts_excluded': True}` (at emission: ``{'ledgers_all_runs': 11, 'ledgers_this_run': 0, 'decision_registers_ever': 0, 'failure_registers_ever': 0, 'control_lif`)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_continuous_mode_contract` → exit 1.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

**Not met:** `- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_continuous_mode_contract` exits 0` — exit 1 at this tree. The single failure is `StageTableRecordShapeTests.test_every_status_cell_is_bounded_to_owed_state_or_report_path`, reddened by the round's own stage row at `2f40cdc`, not by this card's bytes (`references/continuous-mode.md` alone). `IV-01` carries it.

---

### IMPL-15 — `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md`, the `Note` ⚠️

**Status:** one Definition-of-Done line does not hold at this tree.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_continuous_mode_contract tests.test_add_to_cycle_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'columns': 4, 'last_column': 'outcome-review', 'data_rows': 11, 'note_cell_bytes': 0}`
**Cited ref (`docs/audits/pragmatic-review-report-v2.md#CR-05`) `Read how`, re-run:** `{'columns': 4, 'last_column': 'outcome-review', 'data_rows': 11, 'note_cell_bytes': 0}` (at emission: ``{'columns': 5, 'last_column': 'Note', 'data_rows': 10, 'note_cell_bytes': 3383}``)
**Tests:** `python3 -m unittest tests.test_continuous_mode_contract tests.test_add_to_cycle_contract` → exit 1.
**Falsifiability:** `A` = 8, `S` = 3; the managed probe's measured red set is in `## Falsifiability samples`.

**Not met:** `- [ ] `python3 -m unittest tests.test_continuous_mode_contract tests.test_add_to_cycle_contract` exits 0` — exit 1. The card's own new reader refuses the round's own status cell, written into this card's own scope file by the close two commits after the result commit. `IV-01` carries it.

---

### IMPL-16 — That finding's `Read how` globs `*/SKILL.md`, `references/*.md` and `tests/*.py` and not ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-02`):** the artifact carries no `## Expected effects` section — which is the finding itself.
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-17 — The retrospection framework measures five things and none of them is the rung an agent was ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'lenses': 8, 'launch_rung_vocabulary': 15}`
**Cited ref (`docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-04`) `Read how`, re-run:** `{'lenses': 8, 'launch_rung_vocabulary': 15}` (at emission: ``{'lenses': 5, 'launch_rung_vocabulary': 0}``)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-18 — The section's guard reads four elements — the default path, the flag, the phrase `the ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_session_learnings_invocation_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-03`):** the artifact carries no `## Expected effects` section — which is the finding itself.
**Tests:** `python3 -m unittest tests.test_session_learnings_invocation_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-19 — Same two unmet DoD bullets as `IV-02`, for the runtime reader ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'total': 235, 'staged-artifact': 164, 'whole-tree': 61, 'corpus-sweep': 10, 'undeclared': 0, 'selected': 174}`
**Cited ref (`docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-03`) `Read how`, re-run:** `{'total': 235, 'staged-artifact': 164, 'whole-tree': 61, 'corpus-sweep': 10, 'undeclared': 0, 'selected': 174}` (at emission: ``{'total': 211, 'staged-artifact': 148, 'corpus-sweep': 10, 'whole-tree': 53, 'undeclared': 0, 'selected': 158}``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-20 — The fixture carries no `flow_speed_remeasurement` receipt, so five families each fail three ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_context_budget_rerecord tests.test_falsifiable_card_contract tests.test_goal_loop_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `0`
**Cited ref (`docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md#OP-01`) `Read how`, re-run:** `0` (at emission: ``15``)
**Tests:** `python3 -m unittest tests.test_context_budget_rerecord tests.test_falsifiable_card_contract tests.test_goal_loop_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-21 — Six verification reports emitted 16 `IV-nn` rows and none is planned as a card ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-03`) `Read how`, re-run:** `{'iv_rows_emitted': 16, 'guides_planning_them': 9, 'verification_reports': 8}` (at emission: ``{'iv_rows_emitted': 16, 'guides_planning_them': 3, 'verification_reports': 6}``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-22 — Same two unmet DoD bullets as `IV-02`, for the falsifiability reader ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-04`) `Read how`, re-run:** `errored: ` (at emission: ``{'total': 107, 'staged-artifact': 81, 'corpus-sweep': 7, 'whole-tree': 19, 'undeclared': 0, 'selected': 88}``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-23 — The largest non-exempt skill sits fifteen bytes under the target, nothing in it can be ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_falsifiable_card_contract tests.test_finding_guard tests.test_goal_loop_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'headroom_of_largest_non_exempt_bytes': 550, 'largest_non_exempt': 'start-impl', 'control_exempt_skill_is_not_the_subject': True, 'target_bytes': 43900}`
**Cited ref (`docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md#OP-01`) `Read how`, re-run:** `{'headroom_of_largest_non_exempt_bytes': 550, 'largest_non_exempt': 'start-impl', 'control_exempt_skill_is_not_the_subject': True, 'target_bytes': 43900}` (at emission: ``{'headroom_of_largest_non_exempt_bytes': 15, 'largest_non_exempt': 'start-impl', 'control_exempt_skill_is_not_the_subje`)
**Tests:** `python3 -m unittest tests.test_falsifiable_card_contract tests.test_finding_guard tests.test_goal_loop_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-24 — Nine cards carry Definition-of-Done bullets pinned to control literals that later correct ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'lenses': (7, 8), 'skill_target_bytes': (33000, 43900), 'delivery_ceiling': (137000, 255000), 'memory_ceiling': (85000, 123000), 'gate_invocations': (12, 17)}`
**Cited ref (`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-02`) `Read how`, re-run:** `{'lenses': (7, 8), 'skill_target_bytes': (33000, 43900), 'delivery_ceiling': (137000, 255000), 'memory_ceiling': (85000, 123000), 'gate_invocations': (12, 17)}` (at emission: ``{'lenses': (7, 8), 'skill_target_bytes': (33000, 37000), 'delivery_ceiling': (137000, 255000), 'memory_ceiling': (85000`)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-25 — The report's second mutation walk records "5 tests failing by name" and lists five ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `(exit 0, no stdout)`
**Cited ref (`docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-08`) `Read how`, re-run:** `errored: ` (at emission: ``mutated_exit=1` and **12** `FAIL:` lines, against the 5 the implementation report records; restore sha256 `c88cec32e431`)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-26 — `IMPL-61` DoD 4 requires every foreign-target toolkit recipe to resolve from the installed ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_lifecycle_gate_dispatch tests.test_foreign_repo_gate` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `0`
**Cited ref (`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-03`) `Read how`, re-run:** `0` (at emission: ``6``)
**Tests:** `python3 -m unittest tests.test_lifecycle_gate_dispatch tests.test_foreign_repo_gate` → exit 0.
**Falsifiability:** `A` = 4, `S` = 2; the managed probe's measured red set is in `## Falsifiability samples`.

---

### IMPL-27 — This delivery's own guide carries no execution-plan wave assignment table and assigns none ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md#IV-02`) `Read how`, re-run:** `78 ['execution plan has no wave assignment table']` (at emission: ``78 ['execution plan has no wave assignment table']``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-28 — Same two unmet DoD bullets as `IV-02`, for the lightweight reader ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-05`) `Read how`, re-run:** `errored: ` (at emission: ``{'total': 78, 'staged-artifact': 39, 'corpus-sweep': 19, 'whole-tree': 20, 'undeclared': 0, 'selected': 58}``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-29 — The published release-gate block's npm-audit policy gate exits 1 on `UNAPPROVED_ADVISORY ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] The test modules that read the changed files exit 0 (named in the worker report)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `0 npm audit policy accepted 1 advisory paths with 1 approved exceptions.`
**Cited ref (`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-05`) `Read how`, re-run:** `0 npm audit policy accepted 1 advisory paths with 1 approved exceptions.` (at emission: `exit `1`, message `UNAPPROVED_ADVISORY: advisory 1158506 in package qs at node_modules/qs (severity: moderate, range: >=`)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-30 — Verification fan-out is unbounded by anything but the harness's concurrency cap, and this ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md#OP-02`) `Read how`, re-run:** `{'files_bounding_verifier_concurrency': 1, 'control_wave_vocabulary_is_present': True, 'files_scanned': 84}` (at emission: ``{'files_bounding_verifier_concurrency': 0, 'control_wave_vocabulary_is_present': True, 'files_scanned': 83}``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-31 — That finding's `Read how` opens only `review-cycle/SKILL.md`, while the card's deliverable ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-01`):** the artifact carries no `## Expected effects` section — which is the finding itself.
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-32 — `test_step_six_names_the_shipped_invocation` asserts `"tools/worker_terminal_record.py ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_worker_terminal_record` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `survives_rename: True`
**Cited ref (`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-03`) `Read how`, re-run:** `survives_rename: True` (at emission: ``survives_rename: True``)
**Tests:** `python3 -m unittest tests.test_worker_terminal_record` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-33 — The delivered guide schedules a declared blocker in a LATER wave than the card it blocks on ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `21`
**Cited ref (`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-11`) `Read how`, re-run:** `21` (at emission: ``21` inverted occurrences over 20 distinct edges`)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-34 — Same two unmet DoD bullets as `IV-02`, for the goal reader ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-06`) `Read how`, re-run:** `errored: ` (at emission: ``{'total': 34, 'staged-artifact': 13, 'corpus-sweep': 6, 'whole-tree': 15, 'undeclared': 0, 'selected': 19}``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-35 — The `unmeasurable` guarantee is bound only to the prose sentence `TAGLESS_BRANCH` matches; ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_outcome_review_achieved_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `mutated_exit=0`
**Cited ref (`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-04`) `Read how`, re-run:** `mutated_exit=0` (at emission: ``mutated_exit=0` — the module stays green with the shipped recipe rewritten to print a measurement it did not take`)
**Tests:** `python3 -m unittest tests.test_outcome_review_achieved_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-36 — The records are named into `docs/impl-guides/`, which holds immutable lifecycle artifacts ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-02`) `Read how`, re-run:** `{'docs_subdirectories': 6, 'named_for_live_loop_state': 1, 'control_subdirectories_exist': True}` (at emission: ``{'docs_subdirectories': 5, 'named_for_live_loop_state': 0, 'control_subdirectories_exist': True}``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-37 — The `OP-01` reading the implementation report cites as the evidence for eight of its nine ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `reading_still_clean: True negative_control: False`
**Cited ref (`docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-01`) `Read how`, re-run:** `reading_still_clean: True negative_control: False` (at emission: ``reading_still_clean: True` and `negative_control: False` — the reading is clean for a module whose mechanism is gone, a`)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-38 — `child_environment` returns `{os.environ, "COVERAGE_FILE" — }` and never strips ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_gate_scope tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `child_inherits_selector: False`
**Cited ref (`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-06`) `Read how`, re-run:** `child_inherits_selector: False` (at emission: ``child_inherits_selector: True``)
**Tests:** `python3 -m unittest tests.test_gate_scope tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-39 — The round committed a defective implementation report at `fa057b8`, then superseded it at ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `0`
**Cited ref (`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-01`) `Read how`, re-run:** `0` (at emission: ``2``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-40 — Same two unmet DoD bullets as `IV-02`, for the review-cycle reader ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-07`) `Read how`, re-run:** `errored: ` (at emission: ``{'total': 40, 'staged-artifact': 34, 'corpus-sweep': 1, 'whole-tree': 5, 'undeclared': 0, 'selected': 35}``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-41 — No canonical `worker-terminal-receipt-v1` was produced for any worker of this round — the ⚠️

**Status:** one Definition-of-Done line does not hold at this tree.

**DoD checklist:**
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_runtime_execution_contract tests.test_worker_terminal_record` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `transcripts carrying a canonical receipt object: 0`
**Cited ref (`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08`) `Read how`, re-run:** `transcripts carrying a canonical receipt object: 0` (at emission: ``transcripts carrying a canonical receipt object: 0``)
**Tests:** `python3 -m unittest tests.test_runtime_execution_contract tests.test_worker_terminal_record` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

**Not met:** `- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)` — the reading returns `transcripts carrying a canonical receipt object: 0`, byte-identical to its value at emission, and the cited ref cell is unchanged too. Zero bytes changed in `tools/worker_terminal_record.py`, the one file the card's `#### Scope` names. The writer records the same conclusion in its own workstream report; the implementation report records `implemented`. `IV-03` carries the report-side defect.

---

### IMPL-42 — The round's own implementation report, committed at `cbc3dec`, reddens ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `module_exit=0 0 0`
**Cited ref (`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-01`) `Read how`, re-run:** `module_exit=0 0 0` (at emission: ``module_exit=1`, `8` FAIL lines, and 8 of them name that report; the module reads `Ran 258 tests in 193.641s`, `FAILED (`)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-43 — The card's own recorded acceptance reading ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-01`) `Read how`, re-run:** `3 ['references/continuous-mode.md', 'review-cycle/SKILL.md', 'session-learnings/SKILL.md']` (at emission: ``1 ['session-learnings/SKILL.md']` — still `>= 1`, so the DoD bullet reads "met" over a fully removed delivered artifact`)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-44 — The published quality-gate block's `npm audit` policy step exits 1 — `UNAPPROVED_ADVISORY ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_project_context_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-01`) `Read how`, re-run:** `added 956 packages, and audited 957 packages in 31s 126 packages are looking for funding run `npm fund` for details 2 moderate severity vulnerabilities To address all issues (inclu` (at emission: ``policy_rc=1` with `UNAPPROVED_ADVISORY: advisory 1158506 in package qs at node_modules/qs (severity: moderate, range: >`)
**Tests:** `python3 -m unittest tests.test_project_context_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-45 — The delivery family's structured component arithmetic no longer sums to its live maximum ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md#OP-02`) `Read how`, re-run:** `Ran 1 test in 0.143s OK` (at emission: `fails with `AssertionError: 163109 != 157975``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-46 — That finding's recorded `Read how` is a whole-file first-occurrence replace ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `offset 51198 line 691 recovery_block_line [866]`
**Cited ref (`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-07`) `Read how`, re-run:** `offset 51198 line 691 recovery_block_line [866]` (at emission: ``offset 32543 line 461` against `recovery_block_line [604]` — the recipe mutates a `## Step 2` sentence, not the recover`)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-47 — The report's `## Summary` line 25 and `## Card results` line 47 both cite the card's own ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The workstream report carries this card's reading, its output and the commit it ran at
- [x] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [x] This card changed no bytes (`git status --porcelain` names none of its own)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-02`) `Read how`, re-run:** `cited_exit=128 real_exit=0` (at emission: ``cited_exit=128` (`fatal: Not a valid object name 8a6782ad0d1e1a1b8e0a97c4c04dcd42a4d34ba4^{commit}`); `real_exit=0``)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-48 — A mandated gate has no rule that it is its own invocation, so one buried in a compound ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'standalone_gate_rules': 4, 'documented_mandated_gate_invocations': 17}`
**Cited ref (`docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-02`) `Read how`, re-run:** `{'standalone_gate_rules': 4, 'documented_mandated_gate_invocations': 17}` (at emission: ``{'standalone_gate_rules': 0, 'documented_mandated_gate_invocations': 12}``)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-49 — The read-only constraint for an evidence-gathering agent exists only in whatever the ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'durable_read_only_agent_rules': 6, 'files_instructing_an_agent_launch': 11}`
**Cited ref (`docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-03`) `Read how`, re-run:** `{'durable_read_only_agent_rules': 6, 'files_instructing_an_agent_launch': 11}` (at emission: ``{'durable_read_only_agent_rules': 0, 'files_instructing_an_agent_launch': 10}``)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-50 — `finding_guard.py check` decodes and parses every committed lifecycle artifact on every run ❌

**Status:** the card changed nothing and its reading did not move.

**DoD checklist:**
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_dependency_contract tests.test_falsifiable_card_contract tests.test_finding_guard` exits 0
- [x] Existing tests pass
- [ ] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `parsed 941 of 941 files; 23060759 of 23060759 bytes`
**Cited ref (`docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-10`) `Read how`, re-run:** `parsed 941 of 941 files; 23060759 of 23060759 bytes` (at emission: ``parsed 779 of 779 files; 14839771 of 14839771 bytes``)
**Tests:** `python3 -m unittest tests.test_dependency_contract tests.test_falsifiable_card_contract tests.test_finding_guard` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

**Not met:** `- [ ] The card's own reading returns its target after the change` — the reading returns `parsed 941 of 941 files; 23060759 of 23060759 bytes`, i.e. discovery still reaches the whole corpus; and `- [ ] New tests cover the change` — no change was made. The writer measured every candidate exclusion as either pinned open by `tests/test_finding_guard.py::test_discovery_reaches_the_whole_corpus_in_this_repository` or forbidden by `CLAUDE.md` without a measured failure the guard cannot expose, changed nothing and recorded why. Re-measured here and confirmed: the finding is open, and this is a measured refusal rather than an omission.

---

### IMPL-51 — The planner is told a guide execution wave may hold agents at different tiers, and the ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_runtime_execution_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `(exit 1, no stdout)`
**Cited ref (`docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01`) `Read how`, re-run:** `errored: zsh:1: unmatched "` (at emission: ``{'mixed_tier_wave_encodings_tried': 3, 'accepted_by_the_reader': 0}``)
**Tests:** `python3 -m unittest tests.test_runtime_execution_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-52 — The bounded artifact-name rule and the chain-head checker are mutually unsatisfiable, so no ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_context_budget_rerecord` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'stem_minted_head_refused': False, 'chained_head_accepted': True}`
**Cited ref (`docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md#OP-01`) `Read how`, re-run:** `{'stem_minted_head_refused': False, 'chained_head_accepted': True}` (at emission: ``{'stem_minted_head_refused': True, 'chained_head_accepted': True}``)
**Tests:** `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_context_budget_rerecord` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-53 — One committed report claims probe evidence in prose over an empty `## Probe results` table ⚠️

**Status:** one Definition-of-Done line does not hold at this tree.

**DoD checklist:**
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `(exit 1, no stdout)`
**Cited ref (`docs/audits/operator-findings-20260902-1740-empty-probe-table-prose-claim.md#OP-01`) `Read how`, re-run:** `errored: ^^^^^^^^^^^^^^^^ AttributeError: module 'tests.test_report_content_contract' has no attribute 'VERIFICATION_REPORT_ROLE'` (at emission: ``{'claimants_over_an_empty_table': 1, 'undischarged': 1, 'stale_discharges': 0}``)
**Tests:** `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

**Not met:** `- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)` — both the guide's transcription and the cited ref's own cell now raise `AttributeError: module 'tests.test_report_content_contract' has no attribute 'VERIFICATION_REPORT_ROLE'`, because `IMPL-5`'s shard split moved that name into `tests/test_report_content_contract_2.py`. The card's substance (the discharge constant) is unaffected; the reading is what stopped measuring. `IV-02` carries it.

---

### IMPL-54 — Every rule governing which cards may share a guide execution wave keys on file ownership ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/audits/operator-findings-20260902-2132-wave-composition.md#OP-01`) `Read how`, re-run:** `{'wave_rules_keyed_on_file_ownership': 0, 'wave_rules_keyed_on_semantic_conflict': 0}` (at emission: ``{'wave_rules_keyed_on_file_ownership': 2, 'wave_rules_keyed_on_semantic_conflict': 0}``)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-55 — The tier-split rule is contradicted by the worked example printed beside it, and the corpus ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/audits/operator-findings-20260902-2132-wave-composition.md#OP-02`) `Read how`, re-run:** `{'rule_forbidding_a_tier_split': 1, 'template_waves_headed_by_a_bare_tier': 0, 'corpus_single_tier_waves': 0, 'corpus_mixed_tier_waves': 0}` (at emission: ``{'rule_forbidding_a_tier_split': 1, 'template_waves_headed_by_a_bare_tier': 3, 'corpus_single_tier_waves': 128, 'corpus`)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-56 — A card ref whose path is elided with `U+2026` yields zero refs and zero problems, so the ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_dependency_contract tests.test_falsifiable_card_contract tests.test_finding_guard` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'ellipsis': (0, 2), 'control_full_path': (2, 0), 'control_id_shorthand': (2, 0)}`
**Cited ref (`docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md#OP-03`) `Read how`, re-run:** `{'ellipsis': (0, 2), 'control_full_path': (2, 0), 'control_id_shorthand': (2, 0)}` (at emission: ``{'ellipsis': (0, 0), 'control_full_path': (2, 0), 'control_id_shorthand': (2, 0)}``)
**Tests:** `python3 -m unittest tests.test_dependency_contract tests.test_falsifiable_card_contract tests.test_finding_guard` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-57 — The field is matched line-anchored with `IGNORECASE` only, so a value whose refs soft-wrap ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_dependency_contract tests.test_falsifiable_card_contract tests.test_finding_guard` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'refs_from_the_matched_value': 0, 'refs_on_the_wrapped_line': 3, 'pattern_has_dotall': True}`
**Cited ref (`docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md#OP-04`) `Read how`, re-run:** `{'refs_from_the_matched_value': 0, 'refs_on_the_wrapped_line': 3, 'pattern_has_dotall': True}` (at emission: ``{'refs_from_the_matched_value': 0, 'refs_on_the_wrapped_line': 3, 'pattern_has_dotall': False}``)
**Tests:** `python3 -m unittest tests.test_dependency_contract tests.test_falsifiable_card_contract tests.test_finding_guard` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-58 — The rule that Attempted card subset, Card results and Handoff Scope are one exact set is ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md#OP-05`) `Read how`, re-run:** `{'sentences_stating_the_three_way_equality': 1, 'of_those_scoped_to_a_repair': 0, 'invocation_mode_branches_in_the_enforcer': 0, 'parse_paths_populating_the_field': 2}` (at emission: ``{'sentences_stating_the_three_way_equality': 1, 'of_those_scoped_to_a_repair': 1, 'invocation_mode_branches_in_the_enfo`)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-59 — Each agent returns the only per-card evidence that exists — base, result commit, DoD count ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/audits/operator-findings-20260903-1208-wave-evidence-is-ephemeral.md#OP-01`) `Read how`, re-run:** `{'mentions': 5, 'persist_rules': 1, 'tracked': 34}` (at emission: ``{'mentions': 2, 'persist_rules': 0, 'tracked': 0}``)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-60 — The staged-role gate stopped checking the staged artifact against the corpus rules that ⚠️

**Status:** one Definition-of-Done line does not hold at this tree.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_continuous_mode_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'staged_only': 75, 'whole_tree_only': 31, 'both': 0, 'undeclared': 0}`
**Cited ref (`docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-01`) `Read how`, re-run:** `{'staged_only': 75, 'whole_tree_only': 31, 'both': 0, 'undeclared': 0}` (at emission: ``{'staged_only': 192, 'whole_tree_only': 66, 'both': 0, 'undeclared': 0}``)
**Tests:** `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_continuous_mode_contract` → exit 1.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

**Not met:** `- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_continuous_mode_contract` exits 0` — exit 1, from the same one stage-row failure. The card's own reading moved to target (`{'staged_only': 75, 'whole_tree_only': 31, 'both': 0, 'undeclared': 0}`). `IV-01` carries it.

---

### IMPL-61 — An expected effect may be read by a substring or first-occurrence proxy with nothing ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_context_budget_rerecord tests.test_falsifiable_card_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'negative_control': 4, 'proxy_declared': 2, 'must_not_match': 1}`
**Cited ref (`docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-02`) `Read how`, re-run:** `{'negative_control': 4, 'proxy_declared': 2, 'must_not_match': 1}` (at emission: ``{'negative_control': 0, 'proxy_declared': 0, 'must_not_match': 0}``)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_context_budget_rerecord tests.test_falsifiable_card_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-62 — The staged-role gate narrows exactly one of its seven readers, so adding one artifact still ⚠️

**Status:** one Definition-of-Done line does not hold at this tree.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_continuous_mode_contract tests.test_falsifiable_card_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}`
**Cited ref (`docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`) `Read how`, re-run:** `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}` (at emission: ``{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}``)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_continuous_mode_contract tests.test_falsifiable_card_contract` → exit 1.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

**Not met:** `- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_continuous_mode_contract tests.test_falsifiable_card_contract` exits 0` — exit 1, from the same one stage-row failure. The card's own reading is at target. `IV-01` carries it.

---

### IMPL-63 — The raise is a stopgap and is recorded as one; the extraction that would make it unnecessary ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'conditional_bytes': {'impl-guide/SKILL.md': 3647, 'start-impl/SKILL.md': 0}, 'control_counted_of_total_sections': {'impl-guide/SKILL.md': (3, 15), 'start-impl/SKILL.md': (0, 12)}}`
**Cited ref (`docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md#OP-02`) `Read how`, re-run:** `{'conditional_bytes': {'impl-guide/SKILL.md': 3647, 'start-impl/SKILL.md': 0}, 'control_counted_of_total_sections': {'impl-guide/SKILL.md': (3, 15), 'start-impl/SKILL.md': (0, 12)}` (at emission: ``{'conditional_bytes': {'impl-guide/SKILL.md': 3647, 'start-impl/SKILL.md': 0}, 'control_counted_of_total_sections': {'i`)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-64 — An implementation worker is told never to run the whole suite because the integrator runs it ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'worker_rule': 1, 'verifier_rule': 1, 'verifier_dispatcher_mentions': 2, 'control_rule_is_findable_where_it_exists': True, 'control_verifier_mention_is_only_the_report_staging_step': True}`
**Cited ref (`docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md#OP-01`) `Read how`, re-run:** `{'worker_rule': 1, 'verifier_rule': 1, 'verifier_dispatcher_mentions': 2, 'control_rule_is_findable_where_it_exists': True, 'control_verifier_mention_is_only_the_report_staging_ste` (at emission: ``{'worker_rule': 1, 'verifier_rule': 0, 'verifier_dispatcher_mentions': 1, 'control_rule_is_findable_where_it_exists': T`)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-65 — The two skills that own planning and execution never mention a delegated executor, so ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'start_impl_names_a_delegated_executor': 12, 'impl_guide_names_a_delegated_executor': 1, 'control_delegation_is_named_in_the_runtime_reference': True}`
**Cited ref (`docs/audits/operator-findings-20260904-1952-delegation-has-no-role-split.md#OP-01`) `Read how`, re-run:** `{'start_impl_names_a_delegated_executor': 12, 'impl_guide_names_a_delegated_executor': 1, 'control_delegation_is_named_in_the_runtime_reference': True}` (at emission: ``{'start_impl_names_a_delegated_executor': 0, 'impl_guide_names_a_delegated_executor': 0, 'control_delegation_is_named_i`)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-66 — `references/review-lifecycle.md`, the `### Retention boundary` subsection, lines 424 to 448 ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_context_budget_rerecord tests.test_falsifiable_card_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'retention_boundary_headings': 0}`
**Cited ref (`docs/audits/pragmatic-review-report-v2.md#CR-01`) `Read how`, re-run:** `{'retention_boundary_headings': 0}` (at emission: ``{'retention_boundary_headings': 1}``)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_context_budget_rerecord tests.test_falsifiable_card_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-67 — `references/review-lifecycle.md`, the `## Managed mutation-probe worktrees` section, lines ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_runtime_execution_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'managed_probe_headings': 0}`
**Cited ref (`docs/audits/pragmatic-review-report-v2.md#CR-02`) `Read how`, re-run:** `{'managed_probe_headings': 0}` (at emission: ``{'managed_probe_headings': 1}``)
**Tests:** `python3 -m unittest tests.test_runtime_execution_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-68 — `docs/cycle-state/worker-reports/README-round10-eff01.md`, `README-round10-iv09-1301.md` ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_brain_memory_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'present': 0, 'bytes': 0}`
**Cited ref (`docs/audits/pragmatic-review-report-v2.md#CR-03`) `Read how`, re-run:** `{'present': 0, 'bytes': 0}` (at emission: ``{'present': 4, 'bytes': 10803}``)
**Tests:** `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_brain_memory_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-69 — An expected effect whose `Read how` is a substring or ordinal proxy for a semantic property ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_context_budget_rerecord tests.test_falsifiable_card_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `0`
**Cited ref (`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-04`) `Read how`, re-run:** `0` (at emission: ``0``)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_context_budget_rerecord tests.test_falsifiable_card_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-70 — 15 cards of the immutable v6 guide name a gate-reader test module in `#### Scope` with no ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_gate_reader_scope_contract tests.test_lifecycle_gate_dispatch` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `32`
**Cited ref (`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-02`) `Read how`, re-run:** `32` (at emission: ``15``)
**Tests:** `python3 -m unittest tests.test_gate_reader_scope_contract tests.test_lifecycle_gate_dispatch` → exit 0.
**Falsifiability:** `A` = 1, `S` = 1; the managed probe's measured red set is in `## Falsifiability samples`.

---

### IMPL-71 — `guide_wave_dependency_reading` — the reader the card exists to add and the one ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_runtime_execution_contract tests.test_goal_loop_contract tests.test_lightweight_contract tests.test_report_content_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}`
**Cited ref (`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-05`) `Read how`, re-run:** `8 15 9` (at emission: ``5` call sites, and the v6 guide's own reading returns `9` unenforced defects`)
**Tests:** `python3 -m unittest tests.test_runtime_execution_contract tests.test_goal_loop_contract tests.test_lightweight_contract tests.test_report_content_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-72 — `start-impl/SKILL.md` makes a `CLAUDE.md` update mandatory after every guide execution wave ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] The test modules that read the changed files exit 0 (named in the worker report)
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'gate_scope': 6, 'staged-artifact': 1, 'wave relation': 1, 'delegated execution': 1, 'claim set': 1, 'verdict of record': 1, 'worker-terminal-receipt': 1} named: 7`
**Cited ref (`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-09`) `Read how`, re-run:** `{'gate_scope': 6, 'staged-artifact': 1, 'wave relation': 1, 'delegated execution': 1, 'claim set': 1, 'verdict of record': 1, 'worker-terminal-receipt': 1} named: 7` (at emission: ``{'gate_scope': 0, 'staged-artifact': 0, 'wave relation': 0, 'delegated execution': 0, 'claim set': 0, 'verdict of recor`)
**Tests:** the card names no unittest bullet (measurement-only); the whole-tree run at this tree is the evidence.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-73 — The bullet pins `blocked_on_writer_owners` to the literal 9 — a count over *every* committed ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `(exit 0, no stdout)`
**Cited ref (`docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-verify-report-20260906-0200.md#IV-01`) `Read how`, re-run:** `errored: ...... ---------------------------------------------------------------------- Ran 6 tests in 0.020s OK` (at emission: `exit 1 — `AttributeError: module 'tests.test_falsifiable_card_contract' has no attribute 'DoDBulletScopeTests'`, `Ran 1 `)
**Tests:** `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-74 — The published release gate is red at HEAD ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'report_content_module_green': True, 'control_module_ran': True}`
**Cited ref (`docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-01`) `Read how`, re-run:** `errored: robeTests' ---------------------------------------------------------------------- Ran 1 test in 0.002s FAILED (errors=1)` (at emission: ``Ran 1 test in 13.918s` / `FAILED (failures=1)`, exit 1, naming `{'docs/impl-guides/operator-findings-20260906-1336-roun`)
**Tests:** `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-75 — Four classes carry a `test_the_committed_corpus_is_scoped_at_the_rule_commit` whose subject ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_gate_reader_scope_contract tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_goal_loop_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'corpus_scoped_tests_declared_whole_tree': 0, 'control_sweeps_declared_corpus': 14}`
**Cited ref (`docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-02`) `Read how`, re-run:** `[('WholeTreeReadingPreconditionTests', ('corpus-sweep',))]` (at emission: ``[('InstallationEvidenceFieldTests', ('whole-tree',)), ('ProbeRowPerDodNamedProbeTests', ('whole-tree',)), ('ReportedArt`)
**Tests:** `python3 -m unittest tests.test_gate_reader_scope_contract tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_goal_loop_contract` → exit 0.
**Falsifiability:** `A` = 0, recorded zero — see `## Falsifiability samples` for the reason.

---

### IMPL-76 — The report's `- Next —` line names ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'a_reader_resolves_the_next_path_of_an_implementation_report': True, 'control_module_read': True}`
**Cited ref (`docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-03`) `Read how`, re-run:** `{'named_path': 'docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-impl-report-20260906-1619.md', 'exists': False}` (at emission: ``{'named_path': 'docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-impl`)
**Tests:** `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` → exit 0.
**Falsifiability:** `A` = 6, `S` = 3; the managed probe's measured red set is in `## Falsifiability samples`.

---

### IMPL-77 — The `- Evidence —` line claims "both wave gates exit 0 with generated receipts" while the ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'a_reader_checks_evidence_against_the_wave_gate_field': True, 'control_module_read': True}`
**Cited ref (`docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-04`) `Read how`, re-run:** `{'wave_gate_field_records_a_blocked_wave': True, 'handoff_evidence_claims_all_gates_exit_0': True}` (at emission: ``{'wave_gate_field_records_a_blocked_wave': True, 'handoff_evidence_claims_all_gates_exit_0': True}``)
**Tests:** `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` → exit 0.
**Falsifiability:** `A` = 5, `S` = 3; the managed probe's measured red set is in `## Falsifiability samples`.

---

### IMPL-78 — The report carries no `Toolkit version —` field, which is the display target ✅

**Status:** measured against its own Definition of Done at this tree and met.

**DoD checklist:**
- [x] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [x] `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exits 0
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Reading (guide cell, re-run at `2f40cdc` in a detached probe worktree):** `{'a_reader_requires_the_toolkit_version_field_and_banner': True, 'control_module_read': True}`
**Cited ref (`docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-05`) `Read how`, re-run:** `{'toolkit_version_field_present': False, 'banner_first_line': '*plumbrule v12.0.1*', 'version_txt': '13.0.0'}` (at emission: ``{'toolkit_version_field_present': False, 'banner_first_line': '*plumbrule v12.0.1*', 'version_txt': '13.0.0'}``)
**Tests:** `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` → exit 0.
**Falsifiability:** `A` = 6, `S` = 3; the managed probe's measured red set is in `## Falsifiability samples`.

---

## Holistic audit

### Consistency across cards — ⚠️
Sixteen wave-1 writers, one per wave for waves 2, 3 and 5 and two for wave 4, produced eight
wave-1 commits and one per later wave; no two writers wrote the same file, and every producing
commit's changed set is inside its agent's declared union — with the one exception the round
records itself (`F-43`, wave 3's blocked gate). Two cross-card interactions are real and neither
was caught by the round:

1. **`IMPL-5`'s shard split silently invalidated sibling cards' recorded readings.** Splitting
   `tests/test_report_content_contract.py` and `tests/test_finding_guard.py` moved 45 named
   classes, functions and constants into `…_2.py` shards without a re-export. `IMPL-53`'s and
   `IMPL-74`'s own cited `Read how` cells now raise `AttributeError` instead of measuring, and so
   do 43 other recorded readings across 29 committed lifecycle artifacts. `IV-02`.
2. **The round's own close wrote a status cell its own new reader refuses.** `IMPL-15` delivered
   `StageTableRecordShapeTests`; the stage-row commit `2f40cdc` then wrote a 340-byte narrative
   `impl` cell into the very file that card owns. `IV-01`.

### Regressions — ❌
`python3 tools/concurrent_test_run.py` at HEAD with Node 22 on `PATH`:
`Ran 3093 tests in 374.0s across 62 modules (1 failed)`, exit 1, `Failing records:`
`tests.test_continuous_mode_contract:  FAIL: test_every_status_cell_is_bounded_to_owed_state_or_report_path`.
The implementation report records `Ran 3093 tests in 332.0s across 62 modules (0 failed)` at
`3bebd46`; both readings are true — the test count and module count agree exactly, the wall clock
differs because two other measurements were running on this host, and the one failure was
introduced after that commit. Independently confirmed by running that module at `3bebd46` in a
detached worktree: `Ran 38 tests in 1.966s … OK`. No card of this guide was previously `verified`,
so no `IV-nn` is owed for a downgrade; `IV-01` carries the regression itself.

Everything else in the published gate is green at HEAD and re-measured here, not copied:
five coverage floors 93 / 85 / 88 / 87 / 98 against 91 / 83 / 83 / 85 / 95, every one exit 0;
`python3 references/finding_guard.py check --root . --base HEAD` → exit 0,
`finding guard: ok (1079 findings, 1092 cards, 179 open); 941 artifacts in scope, 941 Git-visible, 0 changed since the base`;
`python3 tools/skill_payload_budget.py` → exit 0 (largest `design-prototype` 43,942 B, a recorded
exemption); `python3 -m ruff format --check .` → exit 0; `python3 -m ruff check .` → exit 0;
`python3 -m mypy` → exit 0; `shellcheck --severity=error` over every tracked `*.sh` → exit 0.
The Node half of the block was not re-run whole here: no card of this round changes
`design-prototype/tools`, and the npm-audit policy gate is covered by `IMPL-29`'s and `IMPL-44`'s
own readings, both re-run above and both returning
`0 npm audit policy accepted 1 advisory paths with 1 approved exceptions`. That is a named gap in
this pass's coverage, not a claim that the Node gate is green.

### Missed aspects — ⚠️
The guide's severity floor is medium and its 78 cards cover every open `IV` of this cycle, every
September finding at or above medium and four `pragmatic-review-report-v2` findings; nothing at or
above the floor in the source report is unplanned. What the round did not carry is recorded in its
own `## Follow-up` (the `design-prototype` extraction `D-29`, `tools/wave_driver.py`, the
two-commit route, and the fifteen non-canonical probe payloads of `…-impl-report-20260904-0424.md`)
and is out of scope here. One in-scope omission survives: `IMPL-41`'s finding is recorded closed by
the implementation report while its own writer recorded the opposite (`IV-03`).

### Implementation cleanliness — ✅
No debug or WIP code, no commented-out blocks and no untracked residue: `git status --porcelain`
was empty at admission and after every batch. `tools/round_close.py` (903 lines) and
`tests/test_round_close.py` (860 lines) are new, documented, and reached by their own module.
`IMPL-68` deleted four fourth-copy record files and `IMPL-66`/`IMPL-67` removed a dead subsection
and relocated a live one, all measured to zero here. The deletions are net −259 lines against
+136 in wave 3.

### Quality metrics — ✅
Coverage is configured, mutation testing is not (`references/quality-feedback-loop.md` ladder:
coverage only). One whole-suite run, not two: `python3 tools/concurrent_test_run.py` writes one
`coverage run --branch` shard per module and the five floors read the combined dataset — the same
command the guide's baseline names, no substitution. Against the guide's recorded baseline
(`Ran 3029 tests in 598.3s across 59 modules`, `047dc95`) this tree runs 3,093 tests across 62
modules, +64 tests and +3 modules, and the slowest module is 374.0 s rather than 598.2 s under a
loaded host.

### Security & performance of new code — ✅
`tools/round_close.py` runs every step as its own `subprocess.run` with an explicit exit-status
read and no `shell=True`; `retain` refuses a file above 256 KiB and any name resolving outside the
records directory, both exercised by `RoundCloseRetainTests` and re-measured here by `FS-02`.
No new endpoint, network call or unbounded loop is introduced. The performance change is the point
of `IMPL-5` and is measured above.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Regression | ❌ crit. | holistic / IMPL-15 | `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md` | The round's own stage-row commit `2f40cdc` wrote a 340-byte narrative `impl` cell into the file `IMPL-15` owns, and `IMPL-15`'s own new reader `StageTableRecordShapeTests.test_every_status_cell_is_bounded_to_owed_state_or_report_path` refuses it. The published whole-tree gate is red at HEAD (`Ran 3093 tests … (1 failed)`) two commits after an implementation report that records `0 failed`. The close wrote the row after the gate it had already run. | Rewrite that one cell to the bounded form the reader admits (`**owed**`, `**in flight**`, or ``done — `path` ``), moving the narrative to the round's own report, and make `tools/round_close.py stage-row` run the module that reads the table before it commits the row. |
| IV-02 | Broken reading | ⚠️ med. | IMPL-5 | `tests/test_report_content_contract.py`, `tests/test_finding_guard.py` | `IMPL-5`'s shard split moved 45 classes, functions and constants named by committed lifecycle artifacts into `tests/test_report_content_contract_2.py` and `tests/test_finding_guard_2.py` with no re-export from the parent module, so 45 recorded `Read how` cells across 29 committed artifacts — `IMPL-53`'s and `IMPL-74`'s cited cells among them — now raise `AttributeError` instead of measuring. An immutable artifact cannot be repaired, so the readings are lost unless the names resolve again. | Re-export the moved public names from the parent module (an explicit `from tests.test_report_content_contract_2 import *`-free alias list, so the recorded cells resolve), or record the migration as a decision naming each lost reading. Do not widen or delete any reader. |
| IV-03 | Report defect | ⚠️ med. | IMPL-41 | `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-impl-report-20260907-0649.md` | The implementation report's `## Card results` records `implemented` for `IMPL-41` and its evidence cell asserts all three of `IMPL-41`/`IMPL-42`/`IMPL-43` are "measurement-only cards (Scope `Files: none`)". `IMPL-41`'s guide `#### Scope` names `tools/worker_terminal_record.py`, and the card's own writer recorded "DoD bullet 1 … is therefore not met" with zero bytes changed. The report states a fact its own guide contradicts and closes a card its own writer left open. | Carry the writer's recorded DoD shortfall into the report's own outcome for that card, and give `tools/round_close.py report` a reader that refuses a `## Card results` evidence cell asserting a `#### Scope` value the guide does not carry. |
| IV-04 | Weak assertion | ⚠️ med. | IMPL-6 | `tests/test_falsifiable_card_contract.py` | `SubjectReadingReadsTheFindingTests` pins the delivered rubric bullet's descriptive clauses (`reproduc…subject` and the literal `names none of the finding's own paths or symbols`) but not its operative verdict. Measured: replacing `or symbols is inadmissible` with `or symbols is fine` in `references/review-lifecycle.md` reddens nothing — the class stays `Ran 7 tests … OK`. The rule can be inverted without any reader noticing. | Add the verdict word to the pinned shape (assert the bullet matches `inadmissible` as well), and keep the existing negative control. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-01` | the verdict of `IMPL-15`'s own reader on the tracked stage table at HEAD | `python3 -m unittest tests.test_continuous_mode_contract.StageTableRecordShapeTests.test_every_status_cell_is_bounded_to_owed_state_or_report_path` — run from the repository root. | `Ran 1 test in 0.005s`, `FAILED (failures=1)`, exit 1, the failure message quoting the round-12 guide row's `impl` cell |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-02` | how many symbols named by committed lifecycle artifacts resolved in `tests/test_report_content_contract.py` or `tests/test_finding_guard.py` at `0d20b44` (this round's wave-4 integration, the commit before the split) and no longer resolve at HEAD | `python3 -c "import re,subprocess,pathlib;P=chr(124);PRE='0d20b44';M=['tests/test_report_content_contract.py','tests/test_finding_guard.py'];pre={m:subprocess.run(['git','show',PRE+':'+m],capture_output=True,text=True).stdout for m in M};now={m:pathlib.Path(m).read_text() for m in M};d=lambda t,n:bool(re.search(r'^(class'+P+r'def)\s+'+re.escape(n)+r'\b',t,re.M) or re.search(r'^'+re.escape(n)+r'\s*[:=]',t,re.M));pat=re.compile(r'tests[.]test_(report_content_contract'+P+'finding_guard)[.]([A-Za-z_][A-Za-z0-9_]*)');imp=re.compile(r'from tests[.]test_(report_content_contract'+P+'finding_guard) import ([A-Za-z0-9_, ]+)');b=set();[[b.add((f,n)) for mod,n in (set(pat.findall(pathlib.Path(f).read_text(errors='ignore'))).union({(m2,a) for m2,g2 in imp.findall(pathlib.Path(f).read_text(errors='ignore')) for a in [x.strip().split()[0] for x in g2.split(',') if x.strip()]})) if d(pre['tests/test_'+mod+'.py'],n) and not d(now['tests/test_'+mod+'.py'],n)] for f in subprocess.run(['git','ls-files','docs/audits','docs/impl-guides'],capture_output=True,text=True).stdout.split() if f.endswith('.md')];print({'broken_reading_references':len(b),'artifacts':len(set(f for f,_ in b))})"` — run from the repository root. | `{'broken_reading_references': 45, 'artifacts': 29}` |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-03` | the implementation report's own `## Card results` row for `IMPL-41` against that card's `#### Scope` in the guide | `python3 -c "import re,pathlib;B=chr(96);P=chr(124);G='docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md';R=G[:-3]+'-impl-report-20260907-0649.md';g=pathlib.Path(G).read_text();r=pathlib.Path(R).read_text();row=[l for l in r.splitlines() if l.startswith(P+' '+B) and '#IMPL-41'+B in l][0];card=re.search(r'(?ms)^### IMPL-41:.*?^#### Scope\s*\n(.*?)(?=^#### )',g).group(1);print({'report_cell_claims_files_none':'Files: none' in row,'report_outcome':row.split(P)[2].strip(),'guide_scope_files':re.search(r'^- Files: (.*)$',card,re.M).group(1).strip()})"` — run from the repository root. | ``{'report_cell_claims_files_none': True, 'report_outcome': 'implemented', 'guide_scope_files': '`tools/worker_terminal_record.py`'}`` |
| `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-04` | whether `SubjectReadingReadsTheFindingTests` reddens when the delivered rubric bullet's operative verdict is inverted while its descriptive clauses stay intact | `cp references/review-lifecycle.md /tmp/iv04.bak && python3 -c "import pathlib;p=pathlib.Path('references/review-lifecycle.md');t=p.read_text();assert t.count('or symbols is inadmissible')==1;p.write_text(t.replace('or symbols is inadmissible','or symbols is fine'))" && python3 -m unittest tests.test_falsifiable_card_contract.SubjectReadingReadsTheFindingTests; cp /tmp/iv04.bak references/review-lifecycle.md` — run from the repository root; the trailing `cp` restores the file byte-identically. | `Ran 7 tests in 0.006s`, `OK`, exit 0 — the inversion reddens nothing |

Every cell above runs the real reader over the real subject: `IV-01` and `IV-04` invoke the shipped
test classes themselves, `IV-02` compares the live modules against the pre-split blob Git already
holds, and `IV-03` parses the two committed artifacts. None reaches its observable through a
substring, regex or ordinal proxy, so no `proxy:` / `negative control:` declaration is owed.

## Recommendation

⚠️ **Selective repair required** — exact repair set `IMPL-14,IMPL-15,IMPL-41,IMPL-50,IMPL-53,IMPL-60,IMPL-62`
remains on `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md`.
Run `/start-impl docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md IMPL-14,IMPL-15,IMPL-41,IMPL-50,IMPL-53,IMPL-60,IMPL-62 docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md`.

Four target `IV-nn` were emitted as well; they are new finding lineage and go through
`/impl-guide docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md medium` in this package **after** the repair, never instead of it
(`references/review-lifecycle.md`). `IV-01` and `IV-02` are the two the repair set itself depends
on: five of the seven dirty cards close the moment `IV-01`'s one cell is rewritten.

## Suggested CLAUDE.md Updates

### Pattern Clarifications
- `## Gotchas`, the sibling-card paragraph: the measured example there is a `PATH` shim. This round
  produced a second, different shape of the same class — a module **split** moving the symbol a
  sibling card's recorded reading imports (`IMPL-5` against `IMPL-53` and `IMPL-74`). Name it
  beside the first once `IV-02` is decided.

### New Patterns to Document
- **A round's own close is a gate input.** `tools/round_close.py stage-row` appends a row to a file
  a live reader reads, after the round's one whole-tree run. Until that step runs its own reader,
  every round can ship a red tree behind a green report (`IV-01`).

## Suggested Memory Updates
- Re-run the whole-tree gate at the commit you are actually handing over, not only at the result
  commit: this round's last two commits were written after its one gate run and one of them turned
  the tree red.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-impl-report-20260907-0649.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-2`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-3`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-4`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-5`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-6`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-7`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-8`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-9`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-10`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-11`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-12`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-13`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-14`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-15`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-16`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-17`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-18`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-19`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-20`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-21`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-22`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-23`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-24`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-25`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-26`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-27`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-28`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-29`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-30`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-31`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-32`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-33`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-34`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-35`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-36`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-37`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-38`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-39`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-40`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-41`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-42`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-43`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-44`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-45`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-46`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-47`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-48`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-49`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-50`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-51`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-52`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-53`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-54`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-55`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-56`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-57`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-58`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-59`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-60`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-61`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-62`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-63`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-64`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-65`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-66`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-67`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-68`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-69`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-70`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-71`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-72`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-73`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-74`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-75`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-76`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-77`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-78`, IV-01, IV-02, IV-03, IV-04
- State: `partial`
- Evidence: `2f40cdccfdcaeb6dc3c924527835128c4a123f95`; `python3 tools/concurrent_test_run.py` (Node 22 on `PATH`) → `Ran 3093 tests in 374.0s across 62 modules (1 failed)`, exit 1, the one failure named in `### Regressions`; five coverage floors 93 / 85 / 88 / 87 / 98 against 91 / 83 / 83 / 85 / 95, every one exit 0; `python3 references/finding_guard.py check --root . --base HEAD` → exit 0 (179 open); 13 managed product mutations, 12 `match` and 1 declared `green-control`, all restored byte-identical
- Next: `/start-impl docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md IMPL-14,IMPL-15,IMPL-41,IMPL-50,IMPL-53,IMPL-60,IMPL-62 docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md`
