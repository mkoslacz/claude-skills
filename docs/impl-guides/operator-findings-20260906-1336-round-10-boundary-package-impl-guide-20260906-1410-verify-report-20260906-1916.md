*plumbrule v13.0.0*

# Implementation Verification Report — the round-11 repair of `IMPL-3`: the four corpus sweeps declared for the staged gate

**Delivery round:** 11 of 50
**Source:** `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-impl-report-20260906-1843.md`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md`

## Verification moment
- **Date:** 2026-09-06 19:16:43
- **Branch:** main
- **Commit:** `2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce` — ledger: round 10 closes 16 refs and enters 6 — O(10) 165 open; F-33..F-37 and D-28/D-29 recorded; the stage table carries the verification, the outcome review and the round-11 repair
- **Impl guide:** docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md
- **Implementation report:** docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-impl-report-20260906-1843.md
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md
- **Attempted cards:** `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-3`
- **Source reports:** `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md` (the card's own source, `#OP-03`); the guide's remaining ten sources are unread this pass because no card of theirs is re-measured
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 13.0.0
- **Reasoning tier applied:** verifier `final` / default profile / `claude-opus-5` / `xhigh`, read from this run's own native record `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/f748a809-216c-47b0-9c7b-f3949655d274/subagents/workflows/wf_b2965292-5bc/agent-aa6b18c2e0a6b3e03.jsonl` (164 assistant records, every one `claude-opus-5`). The final implementing rung the implementation report records for `IMPL-3` is the standard row's **promoted** rung, `claude-opus-5`/`medium` (`D-15` after the recorded partial), so this verifier is strictly stronger on the effort half and equal on the model half, and never `economy`.
- **Protected admission:** `resolved_model=claude-opus-5`, `resolved_effort=xhigh`, `expected_base=2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce`, `no_history_run_id=aa6b18c2e0a6b3e03`, `execution_owner=verifier:aa6b18c2e0a6b3e03`, `verdict_owner=verifier:aa6b18c2e0a6b3e03` — each value exactly equal to the record below, whose code-owned `issued_at` `2026-09-06T16:50:40.378Z` exactly equals `admission_started_at`. `task_class` is independent verification and `route` the Claude harness Workflow subagent; `authority` final; `capability` the accepted model/effort pair above; `reasoning_tier` = `required_reasoning_tier` = final, at or above the `standard/promoted` floor and above the implementing rung; `start_profile` default; `workspace_mode` the physical checkout, read-only for measurement, plus one managed detached probe worktree per owner for every mutation. `started_head` = `recovered_head` = `head` = `expected_base` = `2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce`; `head_tree` = `index_tree` = `c873fcb44ab46d44b60dbf8b589e5c96a7544ab9`; `staged_paths`, `tracked_worktree_diff` and `untracked_paths` were all empty at admission; `canonical_cwd` and `worktree_git_dir` are `/Users/botmateusz/workspaces/claude/claude-skills` and its `.git`. `no_history_semantic_inputs` are this run's launching brief: the two exact ordered paths under test, the repair selection `IMPL-3`, the `references/untrusted-content.md` rule and the ban on implementation reasoning before admission. `mechanical_launch_envelope` is the Workflow launch record named under **Reasoning tier applied**. `writer_terminal_evidence` is the round's own collection: two duplicate-free writers — the repair writer `a07cbe2f0dd97eac9` and `orchestrator:integration` — both terminal `complete` with a clean closeout, the integration writer's `final_head` reaching HEAD. `fallback` none; `escalation` none.
- **Round evidence collection:** the round produced its collection before this launch; this verifier re-ran the probe against current HEAD rather than trusting it — `python3 tools/round_evidence.py admitted-state --root . --collected /private/tmp/claude-501/-Users-botmateusz-workspaces-claude-claude-skills/f748a809-216c-47b0-9c7b-f3949655d274/scratchpad/round10/repair/report/collected-head.json --probe --head 2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce` → exit 0 against HEAD `2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce`; then `python3 tools/round_evidence.py admitted-state --root . --collected <that collection> --runtime claude --native <this run's own record> --execution-owner verifier:aa6b18c2e0a6b3e03 --verdict-owner verifier:aa6b18c2e0a6b3e03 --output <state.json>` → exit 0, and `python3 tools/protected_runtime_record.py --runtime claude --native <this run's own record> --state <state.json>` → exit 0. The wave gate was re-run independently here, not copied: `python3 tools/worker_terminal_record.py --manifest <manifest.json> --terminal-records <records.json> --changed-inventory <git diff --name-status --no-renames -z 8de4a48 047dc95> --expected-base 8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21 --root . --workspace-mode isolated` → exit 0, two `worker-terminal-receipt-v1` receipts, the writer owning exactly `tests/test_gate_reader_scope_contract.py` and `tests/test_report_content_contract.py`.
- **Routing receipt:** source — the two exact paths in `## Verification moment`; open set read with `python3 references/finding_guard.py open` and with `check` (165 open at HEAD). Route: independent verification / `final`, Claude harness Workflow subagent, capability floor `standard/promoted` satisfied at `claude-opus-5`/`xhigh`. Expected base `2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce`; started HEAD `2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce` (equal, no recovery needed); workspace mode: the primary checkout read-only for measurement, one managed detached probe worktree per owner for every mutation. Execution owner `verifier:aa6b18c2e0a6b3e03`; verdict owner `verifier:aa6b18c2e0a6b3e03`. Fallback: none taken. Escalation: none.
- **Cost vector:** this run's own native record reports 164 assistant records, 328 input tokens, 44,932 output tokens, 461,007 cache-creation tokens and 28,479,025 cache-read tokens (28,985,292 total), first record `2026-09-06T16:50:38.321Z`. Wall clock to this report: about 45 min. Coordination: this verifier launched no delegated runtime — every measurement below is this session's own. Prompt/context bytes: the launching brief is 8,252 B; this run's own record file is 818,619 B at the time of reading. Money: `unavailable`.
- **Managed-probe capacity evidence:** limits `--max-live-owners 1`, `--max-managed-bytes 500000000`, `--min-free-bytes 1000000000` on every call. Conservative estimate 37,486,592 allocated / 33,903,487 logical bytes, method: git ls-tree blob sizes rounded to the 4096-byte allocation unit plus directory and `.git` overhead, CRLF / `$Id$` / working-tree-encoding worst cases applied to 0 paths each, 0 declared checkout filters, sparse checkout disabled, 0 submodule entries. Observed free bytes 5,686,550,528 → 5,649,403,904 (batch 1), 5,683,564,544 → 5,644,886,016 (batch 2), 5,679,325,184 → 5,642,010,624 (batch 3); managed allocated bytes 0 → 36,884,480 / 36,892,672 / 36,884,480, and 0 again after each closeout. Live owner concurrency: 1 throughout (3 serial allocations, one per owner). No refusal. Result: 5 probes executed, 5 `match`, 0 `mismatch`, 0 refused, 0 skipped, 5 of 5 restorations verified byte-identical.
- **Managed-probe owner closeout:** `verifier:aa6b18c2e0a6b3e03` — `{"clean": true, "lease_absent": true, "owner": "verifier:aa6b18c2e0a6b3e03", "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-fc5e0b3713b6ff27566e34a4024bf9e7", "path_absent": true, "proof_error": null, "registration_absent": true}`; the two serial siblings `verifier:aa6b18c2e0a6b3e03-b02` and `-b03` returned the same shape, `clean` and `path_absent` true, at `verifier-a012ad14655e6f92e08e4ef72023073f` and `verifier-349452f53de25a01d0c16fff55f7fd5d`.
- **Source-integrity evidence:** before and after the probe batches — HEAD `2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce` unchanged; `git rev-parse HEAD^{tree}` and `git write-tree` both `c873fcb44ab46d44b60dbf8b589e5c96a7544ab9`, so the index equals the head tree and no path is staged; tracked bytes 33,902,363 across 1,432 files, identical before and after; `git for-each-ref | wc -l` 96; `git worktree list | wc -l` 14 (the pre-existing harness worktrees, none created or removed by this run); local and shared Git configuration untouched, no private object store. The only working-tree difference this run produced was its own five untracked probe-spec files under `.verify-probe-specs/` (a directory `.gitignore` already covers, so `git status --porcelain` stayed empty throughout); they were removed before this report was staged, and two files under that directory that an earlier session left are deliberately untouched.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` → exit 0, `managed_path_count: 0`, `managed_registered_count: 0`, `allocated_bytes: 0`, `logical_bytes: 0`, `violations: []`, `private_object_stores: []`, `duplicate_owners: []`, `registry_path_divergence: []`.

## Protected independent admission

```json
{"admission_started_at":"2026-09-06T16:50:40.378Z","admitted_writer_rows":[{"final_head":"b47e28627ef768d9a7e4fa38e7c042b19a1878eb","joined_at":"2026-09-06T16:13:55.406485+00:00","owner":"a07cbe2f0dd97eac9","terminal_receipt":{"actual_changed_paths":["tests/test_gate_reader_scope_contract.py","tests/test_report_content_contract.py"],"cards":["IMPL-3"],"collector_status":"normal","expected_base":"8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21","final_head":"b47e28627ef768d9a7e4fa38e7c042b19a1878eb","owner":"a07cbe2f0dd97eac9","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce","joined_at":"2026-09-06T16:50:00.096217+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["docs/audits/outcome-review-operator-findings-20260906-1336-round-10-boundary-package-20260906-1750.md","docs/cycle-state/review-cycle-delivery-20260904-2130-decisions-20260904-2130.md","docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md","docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md","docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-impl-report-20260906-1843.md","tests/test_round_evidence.py","tests/test_tier_honouring.py","tools/round_evidence.py","tools/tier_honouring.py"],"cards":[],"collector_status":"normal","expected_base":"b47e28627ef768d9a7e4fa38e7c042b19a1878eb","final_head":"2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["a07cbe2f0dd97eac9","orchestrator:integration"],"execution_owner":"verifier:aa6b18c2e0a6b3e03","expected_base":"2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce","issued_at":"2026-09-06T16:50:40.378Z","no_history_run_id":"aa6b18c2e0a6b3e03","verdict_owner":"verifier:aa6b18c2e0a6b3e03"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 20 |
| ✅ Implemented | 20 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 105 |
| DoD points met | 105 (100%) |
| Tests required | 20 |
| Tests existing | 20 (100%) |
| Tests passing | 3029 / 3029 |
| Falsifiability samples recorded | 1 of 1 walked cards |
| Branch coverage (changed files) | 93% / 85% / 88% / 87% / 98% against floors 91 / 83 / 83 / 85 / 95 |
| Mutation score (changed files) | N/A — no mutation-testing tool is configured; the 5 managed product mutations below are the falsifiability evidence |
| New findings (holistic audit) | 0 |

Every row above is the **cumulative** figure through this head. This pass re-measured exactly one
card, `IMPL-3`; the other nineteen abstain as `not checked` and keep the `verified` outcome the
previous chain head recorded. The two DoD points that were unmet there are the two this pass
measured met, which is why 103/105 becomes 105/105.

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-1` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-2` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-3` | verified | Re-measured at `2e78b05`: the card's own reading returns `{'gate_reader_scope_module_green': True, 'report_content_module_green': True, 'control_both_modules_ran': True}`; `python3 -m unittest tests.test_report_content_contract tests.test_gate_reader_scope_contract` → `Ran 287 tests in 274.951s` / `OK`, exit 0; my own whole-tree run `Ran 3029 tests in 631.8s across 59 modules (0 failed)` with an empty `Failing records:` block; the four sweeps read `corpus-sweep` and are collected by the staged-artifact selector (4 of 4); every declared pre-rule floor equals my independent measurement at the moved boundary `8de4a48` (135 / 3 / 45 / 5 / 114 / 114); five product mutations, five `match`, five byte-identical restorations. DoD 6/6 |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-4` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-5` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-6` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-7` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-8` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-9` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-10` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-11` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-12` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-13` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-14` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-15` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-16` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-17` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-18` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-19` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-20` | not checked | Outside the admitted repair selection (`IMPL-3` alone); no file in this card's declared scope changed since `2e2eb4b`, the commit the previous chain head names. Its `verified` outcome in `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` stands in the cumulative set. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-impl-report-20260906-1843.md`
- Previous verification-chain head: `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md`
- New head: `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1916.md`
- Attempted set: `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-3`
- Re-measured set: `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-3` — the attempted set alone. `git diff --name-status 2e2eb4b..HEAD` names thirteen paths; the only two that are any card's declared scope are `IMPL-3`'s own. `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md` is `IMPL-18`'s declared scope and did change, but the phase contract's `record_verification` refuses a selective verification that measures a card outside the admitted attempted set, so `IMPL-18` abstains; its subject is unchanged and the reading is recorded in `### Regressions` below rather than as an outcome.
- Cumulative verified set: all twenty cards `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-1` … `#IMPL-20` — nineteen closed by the previous head, `IMPL-3` closed here.

### Target IV findings carried open on entry

This repair verification emits no new `IV-nn`. The five target IVs open on entry are carried
forward by their exact refs; a repaired IV stays open until a card in a later guide closes it.

| Carried ref | Status at this head | What this round did to it |
|---|---|---|
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-01` | open | Symptom gone, finding not closed. Its `Read how` cell now exits 0 instead of 1: the sole post-rule offender, `…-1410-impl-report-20260906-1619.md`, is pre-rule at the moved boundary `8de4a48` and is counted in `PRE_RULE_DOD_FIGURE_VIOLATION_FLOOR`, which the repair raised 4 → 5 and I measured at exactly 5. The offence is retained as a frozen control, not erased. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-02` | open | Repaired in substance. Its own `Read how` cell now returns `[('InstallationEvidenceFieldTests', ('corpus-sweep',)), ('ProbeRowPerDodNamedProbeTests', ('corpus-sweep',)), ('ReportedArtifactIsCarriedOrDeviatedTests', ('corpus-sweep',)), ('WholeTreeReadingPreconditionTests', ('corpus-sweep',))]` against `('whole-tree',)` four times at emission, and the reader `IV-02` asked for exists as `MisdeclaredCorpusSweepTests`. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-03` | open | Untouched by this round; no reader yet refuses a `Next:` naming an absent path. The defect does not recur in the round-11 report: its `Next:` names `…-impl-report-20260906-1843.md`, which exists. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-04` | open | Untouched by this round; no reader yet compares a report's wave-gate field against its Handoff evidence line. The defect does not recur: the round-11 report's wave-gate field records no blocked wave and its evidence line claims none. |
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-05` | open | Untouched by this round; no reader yet refuses a produced report whose displayed version is not the tree's own. The defect does not recur: the round-11 report carries `**Toolkit version:** 13.0.0` and its banner reads `*plumbrule v13.0.0*` against `version.txt` `13.0.0`. |

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-3` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBAZ2F0ZV9zY29wZShXSE9MRV9UUkVFX1NDT1BFKVxuICAgIGRlZiB0ZXN0X3RoZV9jb21taXR0ZWRfY29ycHVzX2lzX3Njb3BlZF9hdF90aGVfcnVsZV9jb21taXQoc2VsZikgLT4gTm9uZTpcbiAgICAgICAgY29ycHVzID0gdHJhY2tlZF9yZXBvcnRfY29ycHVzKFxuICAgICAgICAgICAgUFJPQkVfQ09WRVJBR0VfUlVMRV9DT01NSVQsIHJvbGU9SU1QTEVNRU5UQVRJT05fUkVQT1JUX1JPTEVcbiAgICAgICAgKVxuIiwib2xkIjoiICAgIEBnYXRlX3Njb3BlKENPUlBVU19TV0VFUF9TQ09QRSlcbiAgICBkZWYgdGVzdF90aGVfY29tbWl0dGVkX2NvcnB1c19pc19zY29wZWRfYXRfdGhlX3J1bGVfY29tbWl0KHNlbGYpIC0-IE5vbmU6XG4gICAgICAgIGNvcnB1cyA9IHRyYWNrZWRfcmVwb3J0X2NvcnB1cyhcbiAgICAgICAgICAgIFBST0JFX0NPVkVSQUdFX1JVTEVfQ09NTUlULCByb2xlPUlNUExFTUVOVEFUSU9OX1JFUE9SVF9ST0xFXG4gICAgICAgIClcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce --owner verifier:aa6b18c2e0a6b3e03 --spec .verify-probe-specs/probe-01.json --max-live-owners 1 --max-managed-bytes 500000000 --min-free-bytes 1000000000 --json` | match | `test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths` |
| `PROBE-02` | `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-3` | `tests/test_gate_reader_scope_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgXCJ0cmFja2VkX2d1aWRlX2FkZGl0aW9uc1wiLFxuIiwib2xkIjoiICAgICAgICBcInRyYWNrZWRfcmVwb3J0X2NvcnB1c1wiLFxuICAgICAgICBcInRyYWNrZWRfZ3VpZGVfYWRkaXRpb25zXCIsXG4iLCJ0YXJnZXQiOiJ0ZXN0cy90ZXN0X2dhdGVfcmVhZGVyX3Njb3BlX2NvbnRyYWN0LnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce --owner verifier:aa6b18c2e0a6b3e03-b02 --spec .verify-probe-specs/probe-02.json --spec .verify-probe-specs/probe-03.json --spec .verify-probe-specs/probe-04.json --max-live-owners 1 --max-managed-bytes 500000000 --min-free-bytes 1000000000 --json` | match | `test_a_fixture_module_carrying_the_base_declarations_is_flagged` |
| `PROBE-03` | `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-3` | `tests/test_gate_reader_scope_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGlmIGRlY2xhcmVkIGlzIE5vbmU6XG4gICAgICAgICAgICAgICAgY29udGludWVcbiIsIm9sZCI6IiAgICAgICAgICAgIGlmIGRlY2xhcmVkIGlzIE5vbmUgb3IgV0hPTEVfVFJFRV9ERUNMQVJBVElPTiBub3QgaW4gZGVjbGFyZWQ6XG4gICAgICAgICAgICAgICAgY29udGludWVcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfZ2F0ZV9yZWFkZXJfc2NvcGVfY29udHJhY3QucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce --owner verifier:aa6b18c2e0a6b3e03-b02 --spec .verify-probe-specs/probe-02.json --spec .verify-probe-specs/probe-03.json --spec .verify-probe-specs/probe-04.json --max-live-owners 1 --max-managed-bytes 500000000 --min-free-bytes 1000000000 --json` | match | `test_a_method_declaration_overrides_its_class`, `test_the_correct_declaration_and_the_two_halves_alone_are_clean`, `test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths` |
| `PROBE-04` | `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-3` | `tests/test_gate_reader_scope_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGlmIGRlY2xhcmVkIGlzIG5vdCBOb25lOlxuICAgICAgICAgICAgICAgIGRlY2xhcmVkID0gY2xhc3Nfc2NvcGVcbiIsIm9sZCI6IiAgICAgICAgICAgIGlmIGRlY2xhcmVkIGlzIE5vbmU6XG4gICAgICAgICAgICAgICAgZGVjbGFyZWQgPSBjbGFzc19zY29wZVxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9nYXRlX3JlYWRlcl9zY29wZV9jb250cmFjdC5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce --owner verifier:aa6b18c2e0a6b3e03-b02 --spec .verify-probe-specs/probe-02.json --spec .verify-probe-specs/probe-03.json --spec .verify-probe-specs/probe-04.json --max-live-owners 1 --max-managed-bytes 500000000 --min-free-bytes 1000000000 --json` | match | `test_a_fixture_module_carrying_the_base_declarations_is_flagged`, `test_a_method_declaration_overrides_its_class` |
| `PROBE-05` | `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-3` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlBSRV9SVUxFX0RPRF9GSUdVUkVfVklPTEFUSU9OX0ZMT09SID0gNlxuIiwib2xkIjoiUFJFX1JVTEVfRE9EX0ZJR1VSRV9WSU9MQVRJT05fRkxPT1IgPSA1XG4iLCJ0YXJnZXQiOiJ0ZXN0cy90ZXN0X3JlcG9ydF9jb250ZW50X2NvbnRyYWN0LnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref 2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce --owner verifier:aa6b18c2e0a6b3e03-b03 --spec .verify-probe-specs/probe-05.json --max-live-owners 1 --max-managed-bytes 500000000 --min-free-bytes 1000000000 --json` | match | `test_the_committed_corpus_is_scoped_at_the_rule_commit` |

The inner command each probe measured, recorded here because the `Command` cell is the `run-probes`
call alone: `PROBE-01`..`PROBE-04` ran `/usr/local/opt/python@3.14/bin/python3.14 -m unittest tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests`;
`PROBE-05` ran `/usr/local/opt/python@3.14/bin/python3.14 -m unittest tests.test_report_content_contract.ProbeRowPerDodNamedProbeTests.test_the_committed_corpus_is_scoped_at_the_rule_commit`.
Every spec was a singleton — no top-level `evidence_plan` — so each Probe was measured on its own
against its own measured baseline: `baselines_measured: 1`, `mutation_actions: 1`,
`restorations_verified: 1` per group, and the batch counters read `groups_matched` equal to
`groups_planned` with `groups_skipped: 0` and `fail_stop.triggered: false` on all three calls. The
five spec files were written under `.verify-probe-specs/` in the source root, declared to the child
as spec paths, and deleted before this report was staged; the staged and untracked sets were empty
before and after.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-3` | 21 | 5 — `MisdeclaredCorpusSweepTests::test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths::assertEqual(defects, [])`, `MisdeclaredCorpusSweepTests::test_a_fixture_module_carrying_the_base_declarations_is_flagged::assertEqual(len(defects), 4, defects)`, `MisdeclaredCorpusSweepTests::test_the_correct_declaration_and_the_two_halves_alone_are_clean::assertEqual(misdeclared_corpus_sweeps(corrected, module='tests/test_fixture.py'), [])`, `MisdeclaredCorpusSweepTests::test_a_method_declaration_overrides_its_class::assertEqual(misdeclared_corpus_sweeps(source, module='tests/test_fixture.py'), [])`, `ProbeRowPerDodNamedProbeTests::test_the_committed_corpus_is_scoped_at_the_rule_commit::assertGreaterEqual(sum(dod_figure_errors over pre), PRE_RULE_DOD_FIGURE_VIOLATION_FLOOR)` | five byte-exact product mutations, one per sampled identity, each the `Payload` cell of the `PROBE-0n` row above: `tests/test_report_content_contract.py` `@gate_scope(CORPUS_SWEEP_SCOPE)` → `@gate_scope(WHOLE_TREE_SCOPE)` on `ProbeRowPerDodNamedProbeTests`; `CORPUS_SUBJECT_HELPERS` drops `"tracked_report_corpus"`; `if declared is None or WHOLE_TREE_DECLARATION not in declared:` → `if declared is None:`; `if declared is None:` → `if declared is not None:` on the class-scope fallback; `PRE_RULE_DOD_FIGURE_VIOLATION_FLOOR = 5` → `= 6` | `test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths` (PROBE-01); `test_a_fixture_module_carrying_the_base_declarations_is_flagged` (PROBE-02); `test_a_method_declaration_overrides_its_class` + `test_the_correct_declaration_and_the_two_halves_alone_are_clean` + `test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths` (PROBE-03); `test_a_fixture_module_carrying_the_base_declarations_is_flagged` + `test_a_method_declaration_overrides_its_class` (PROBE-04); `test_the_committed_corpus_is_scoped_at_the_rule_commit` (PROBE-05) — measured, never predicted; every group's observation discriminated its single member | byte-identical |

`A = 21` is the raw count of assertions this repair added or changed inside a test method:
12 assertions new in `MisdeclaredCorpusSweepTests`, derived by comparing the AST of every
`Class::method`'s `self.assert*` calls between `8de4a48` and the writer's producing commit
`b47e286` (the four moved sweep assertions are byte-identical under `ast.unparse` — their message
literals were only re-wrapped — so they do not appear in that difference), plus the 9 assertions the
repair moved under the new `if sweeping_the_whole_corpus():` guard, counted as changed because the
condition under which they execute changed. `S = ceil(sqrt(21)) = 5`. One serial owner per batch;
`PROBE-01` was the compile-safe pilot and matched, so the remaining four ran.

---

## Per-card verification

### IMPL-3 — The two reserved modules look only forward: rule commits move to the staged gate's coverage, pre-rule floors re-recorded ✅

**Status:** The four misdeclared corpus sweeps are `CORPUS_SWEEP_SCOPE`, each boundary is the card's own step-1 derivation re-applied at `8de4a48`, every re-recorded pre-rule floor equals my own independent measurement, a new AST reader refuses the misdeclaration, and both reserved modules exit 0 inside a whole tree whose `Failing records:` block is empty.

**DoD checklist:**
- [x] The card's own reading returns `gate_reader_scope_module_green: True` and `report_content_module_green: True` — run verbatim from the guide at `2e78b05`: `{'gate_reader_scope_module_green': True, 'report_content_module_green': True, 'control_both_modules_ran': True}`. Value at emission was `{False, False, True}`; the control key stayed `True` on both sides, so the two that moved are not a collapsed run.
- [x] `python3 -m unittest tests.test_report_content_contract tests.test_gate_reader_scope_contract` exits 0 — `Ran 287 tests in 274.951s` / `OK`, exit 0, in one process at `2e78b05`.
- [x] The whole-tree `Failing records:` block at the round's result commit is empty — my own `python3 tools/concurrent_test_run.py` on Node v22.22.3 read `Ran 3029 tests in 631.8s across 59 modules (0 failed)`, exit 0, and the `Failing records:` block that follows it carries no line. I measured at `2e78b05`, not at the result commit `047dc95`: HEAD is three commits ahead and every one of them adds Markdown the four sweeps read, so this is the strictly larger corpus and a strictly stronger reading of the same DoD line. The count matches the implementation report's own reading at `047dc95` exactly (3029, 0 failed).
- [x] Existing tests pass — the same whole-tree run; `references/finding_guard.py check --root . --base HEAD` → `ok (1064 findings, 1014 cards, 165 open); 935 artifacts in scope, 935 Git-visible, 0 changed since the base`, exit 0.
- [x] New tests cover the change — `MisdeclaredCorpusSweepTests` adds four tests (`tests/test_gate_reader_scope_contract.py`, module total 20). Five mutation probes reddened them: the reader's corpus half, its rule-predicate half, its whole-tree membership test, its class-scope fallback, and one of the moved boundaries' own re-measured floors. None was neutral.
- [x] Linting / CI passes — `ruff format --check .` 0 (209 files), `ruff check .` 0, `mypy` 0 (23 source files), `shellcheck --severity=error` over every tracked `*.sh` 0, `tools/skill_payload_budget.py` 0, and the six Node gates 0 (below). CI itself is red for the infrastructure reason `CLAUDE.md` records — every `tests.yml` run concludes `failure` with `jobs.total_count: 0` — which predates this card and is unaffected by it.

**Tests:**
- Unit: ✅ 4/4 new tests exist in `MisdeclaredCorpusSweepTests` and pass; the fixture reproduces the exact four declarations `IV-02` measured (one inherited from its class, three declared per method) and the three negative controls each remove exactly one condition.
- Integration: ✅ the four re-declared sweeps run green in both gates. I proved the staged half directly rather than by reading the declaration: with `LIFECYCLE_GATE_SCOPE=staged-artifact` and `LIFECYCLE_GATE_STAGED_PATHS` naming the round's own implementation report, `unittest`'s loader collects 221 tests from `tests.test_report_content_contract`, and all four `test_the_committed_corpus_is_scoped_at_the_rule_commit` are among them. Under `WHOLE_TREE_SCOPE` they could not be, because `SCOPE_GATES[WHOLE_TREE_SCOPE]` is `{whole-tree}`. `_ROLE_GATES[StagedRole.IMPLEMENTATION]` includes `GateId.REPORT_READER`, which is the command that carries that selector, so an implementation report staged from here on is read by all four.
- E2E: N/A (not required by the card).

**Edge cases:**
- ✅ *"A reader whose only violating subject is a report this round commits is not moved — the staged gate catches that report before commit."* The premise did not hold for these four, and that is the whole of `IV-02`: they were declared `whole-tree`, so the staged gate never ran them and could not have caught anything. What applies to them is the card's own step 1 — *the first commit at which the staged gate ran that reader over every new artifact of its role* — and for a class that has never been in the staged gate, that commit is the one this repair was written against. I read both texts before measuring, as the implementation report's Warning 1 asks, and I agree with the reading: the exception is not being taken, the general rule is. The consequence is checkable and I checked it: the post-rule set of all four is now exactly one report, `…-1410-impl-report-20260906-1843.md` — this round's own — and it is clean under all five rules (`reported_artifact_errors`, `probe_coverage_errors`, `dod_figure_errors`, `installation_field_errors`, `whole_tree_reading_errors` each return `{}` over it).
- ✅ *"A pre-rule floor that would drop below its measured value is a sign the wrong commit was chosen; re-derive."* No floor dropped. I re-measured `tracked_report_corpus('8de4a48', role=IMPLEMENTATION_REPORT_ROLE)` myself: 135 pre-rule reports, of which 3 violate the reported-artifact rule, 45 leave a DoD-named probe uncovered, 5 record an inflated DoD figure, 114 omit the installation evidence and 114 omit the whole-tree reading. The declared floors are 135 / 3 / 135 / 45 / 5 / 135 / 114 / 135 / 114 — every one exactly equal to my measurement, and every one at or above its predecessor (112 → 135, 134 → 135, 134 → 135, 114 → 135; violation floors 3 → 3, 45 → 45, 4 → 5, 114 → 114, 114 → 114).

**The two reserved rules, checked directly.** No `unittest.skip` and no `expectedFailure` appears anywhere in the repair's added lines; no ceiling or baseline file was created — the only two files added between `8de4a48` and HEAD are the round's outcome-review report and its implementation report, and `tests/fixtures/` is untouched; and no rule text was widened — comparing the AST of every module-level function in `tests/test_report_content_contract.py` between `8de4a48` and `b47e286` returns an empty changed set, so `reported_artifact_errors`, `probe_coverage_errors`, `dod_figure_errors`, `installation_field_errors` and `whole_tree_reading_errors` are byte-identical in behaviour. What changed is four decorators, four boundary constants with their comments, five floor constants, and four `if sweeping_the_whole_corpus():` guards.

**On that guard.** It is not new machinery and not a narrowing of the rule. `sweeping_the_whole_corpus()` is a pre-existing helper defined at `tests/test_report_content_contract.py:1073` (and in `tests/gate_scope.py:277`), already used by `tests/test_falsifiable_card_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_goal_loop_contract.py` and `tests/test_finding_guard.py` for exactly this purpose: a pre-rule floor is a parser-drift alarm over the *whole* corpus and is trivially satisfiable once the corpus is narrowed to one staged path, so it is asserted in the gate that has the corpus and skipped in the one that does not. The offender check itself — the part that is the rule — stays outside the guard and runs in both gates. `PROBE-05` shows the guarded floor is still alive where it matters: raising `PRE_RULE_DOD_FIGURE_VIOLATION_FLOOR` by one reddens the sweep in the whole-tree gate.

**Architecture:** ✅ The writer changed exactly the two files the card's `Scope` declares, and nothing else: the round's independently re-run wave gate returns `actual_changed_paths: ["tests/test_gate_reader_scope_contract.py", "tests/test_report_content_contract.py"]` for owner `a07cbe2f0dd97eac9`. The new reader is an AST reader that never imports or executes its subject, so a red or slow module is still read; membership needs both a corpus-helper call and a rule-predicate call in the test's own body, and only direct calls count — the same "declared, never inferred" discipline `tests/gate_scope.py` documents.

**Notes:** The round's result commit `047dc95` carries a second writer's work beside the card's: the orchestrator's own integration commit adding `--cards` to `round_evidence.py declare`/`collect` and `tier_honouring.py report`, because the wave-only forms refused a one-agent repair (`F-37`). I measured it as part of the tree it is in — `tests.test_round_evidence` and `tests.test_tier_honouring` are green inside the whole-tree run, `ruff` and `mypy` are clean — and I read it as the integration writer's repair, not as this card's work; it touches no file the card declares.

---

## Holistic audit

### Consistency across cards — ✅

The repair touches two files, both owned by `IMPL-3` alone; no other card of this guide declares
either, so there is no cross-workstream conflict to resolve. The one adjacency worth naming is
inside the round rather than across cards: the integration writer's `--cards` subset form
(`tools/round_evidence.py`, `tools/tier_honouring.py` and their two test modules) landed in the same
result commit. It shares no file with the card, and both its modules are green in my whole-tree run.
No duplication was introduced: the guard the repair adds is the module's own pre-existing
`sweeping_the_whole_corpus()`, and the new reader is the only AST walker of its kind in
`tests/test_gate_reader_scope_contract.py`.

### Regressions — ✅

`python3 tools/concurrent_test_run.py` at `2e78b05` on Node v22.22.3: `Ran 3029 tests in 631.8s
across 59 modules (0 failed)`, exit 0, `Failing records:` empty, `Combined 39 files, skipped 20`
(duplicate-hash elision, not loss). Against the previous chain head's reading of `Ran 3023 tests …
(1 failed)` at `2e2eb4b`, this is +6 tests and −1 failing record: the four new
`MisdeclaredCorpusSweepTests` cases and the two the integration writer added, and the one record
that was red is now green. No card an earlier committed report marked `verified` is downgraded here,
so no `IV-nn` is owed under the downgrade rule, and none is emitted.

One abstention deserves its reading rather than silence. `IMPL-18`'s declared scope is
`docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md`, and that file did
change since `2e2eb4b` — which is normally the trigger to re-measure a previously `verified` card.
The phase contract forbids it: `record_verification` refuses a selective verification whose outcomes
name any card outside the admitted attempted set, and the admitted set is `IMPL-3` alone. So the row
is `not checked`. For the record, and outside the outcome: the change is the round-11 bookkeeping
appended to the round-10 stage row, and the card's own subject is untouched —
`docs/audits/tests-review-report-v1.md` still exists at its admitting commit `37d2668`, and the
stage row still names it.

### Missed aspects — ✅

The card's source finding is `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-03`,
whose repair shape (`D5-A`) is "each such reader class moves its rule commit forward to the first
commit at which the staged-role gate ran it over every new artifact of its role … no baseline file,
no rule widened; both modules exit 0", and whose assumption `A-02` is "the reserved readers' forward
boundary is the staged-role gate's coverage of their role, not a hand-picked commit". Both are
satisfied, and the second is satisfied more literally than round 10 managed: round 10 moved two of
these boundaries to a hand-picked round base while recording that the reader "has never been a
staged-role gate … by design", which is the misdeclaration `IV-02` then measured. The source
report's own `OP-03` expected-effect cell — the same reading as the card's — returns both keys
`True` here.

Nothing in `OP-03` was skipped. The one item the round left open by choice is `IV-01`'s recommended
route: it asked for the single committed offender's disposition to be "an operator decision recorded
in the round's decisions file", and the repair disposed of it by the boundary move instead. That is
inside the card's own step-1 rule and inside its step-3 constraints, the offence is retained rather
than erased (the violation floor rose 4 → 5 and I measured exactly 5, so a reader that stopped
matching that report would redden), and `IV-01` stays open here for a later guide to close. It is
recorded, not emitted as a finding: it is a disposition of an already-open target IV, not a new
defect of this implementation.

### Implementation cleanliness — ✅

No debug or WIP code, no commented-out code, no TODO added. The four moved boundaries each carry
their derivation and their re-measurement in the constant's own comment, which is what the card's
step 2 asks for, and one stale cross-reference was corrected in an owned file
(`GATE_READER_SCOPE_RULE_COMMIT`'s comment no longer cites `PROBE_COVERAGE_RULE_COMMIT` as a
whole-tree-only sibling) — a deviation the implementation report declares.

One documentation item is stale and is **not** repaired here: `CLAUDE.md:650-655` still says the two
modules "are red over artifacts that are already committed and therefore immutable" and that their
disposition is "an **open operator decision**". Read from disk at the commit under test, that
paragraph is now false in both halves — both modules exit 0, and `D5-A` settled the disposition. I
record it under `## Suggested CLAUDE.md Updates` and state there why I did not apply it in this
commit.

### Quality metrics — ✅

One whole-suite run, not two: `python3 tools/concurrent_test_run.py` wrote one combined coverage
dataset and all five floors read it — `references/finding_guard.py` 93% ≥ 91,
`tools/*` 85% ≥ 83, `references/scratch_workspace.py` 88% ≥ 83,
`references/review-cycle-phase-contract.py` 87% ≥ 85, `references/learning_report_guard.py` 98% ≥
95, each exit 0 and each equal to the implementation report's recorded figure. Node block on
v22.22.3, from `design-prototype/tools`: `npm ci` 0; `npm audit --json` captured with its stderr and
exit status, `node quality/check-npm-audit.js` 0 (`accepted 1 advisory paths with 1 approved
exceptions`); `npm run test` 0 (`tests 379`, `pass 374`, `fail 0`, `skipped 5`, 118.0 s);
`npm run test:coverage` 0 (`{"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":379,…}`);
`npm run format:check` 0; `npm run lint` 0. `python3 tools/skill_payload_budget.py` 0.
`python3 tools/context_budget_rerecord.py check` → `OK; 0 files changed`. No mutation-testing tool is
configured; the five managed product mutations above stand in its place and none was neutral.

### Security & performance of new code — ✅

The new reader takes no input from outside the repository, executes nothing, and imports nothing it
reads — `ast.parse` over `tests/test_*.py` only, with the module name passed in for the message. It
adds no loop without a bound (one pass per module, one pass per class body) and no network or
filesystem write. Cost measured inside the whole-tree run:
`tests.test_gate_reader_scope_contract` 20 tests in 52.7 s, against 12 tests before; the four new
cases are the only ones that walk 59 modules and they are the cheap half of that figure.
`tests.test_report_content_contract` 267 tests in 629.6 s — the module is the suite's slowest and
the four re-declared sweeps now also run in the staged gate, where they read a corpus narrowed to
the staged subject and skip the ungated floors, which is exactly the cost `OP-01` of
`…-1405-staged-gate-runs-whole-modules.md` was protecting. No prompt-injection surface: the reader
never renders what it reads into a model-visible instruction, and nothing in the two modules
interpolates untrusted text into a command.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|

No new target `IV-nn` is emitted by this report. `IMPL-3` is `verified` on all six DoD lines, no card
was downgraded, and every global check is green, so nothing here is new finding lineage. The five
target IVs open on entry are carried forward by their exact refs in `### Target IV findings carried
open on entry` above; only a card in a later guide closes them. They are deliberately **not** in the
Handoff Scope line: the lossless guard requires every exact ref there to have its own
`## Card verification` row, and a carried IV of the previous head has none here.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

No row, because no finding is emitted.

## Recommendation

- ✅ **Implementation complete** — cumulative closure covers every target card of
  `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md`: nineteen closed by
  `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md` and `IMPL-3`
  closed here. No target IV is emitted by this report, and every global check is green — whole tree
  `Ran 3029 tests … (0 failed)` with an empty `Failing records:` block, five coverage floors, the
  six Node gates, `finding_guard.py check`, the payload budget, ruff, mypy and shellcheck.

  The five target IVs of the previous head stay **open** and are the next planning input, not a
  repair input: `IV-01` and `IV-02` as record-only readings of this repair, `IV-03`..`IV-05` as
  readers still owed over produced implementation reports. Run
  `/impl-guide docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md {floor}{PROFILE}`
  in-package for them. There is no dirty card left to repair on this guide.

## Suggested CLAUDE.md Updates

### Known Issues — RESOLVED

- `CLAUDE.md:650-655` — the paragraph beginning "`tests/test_report_content_contract.py` and
  `tests/test_gate_reader_scope_contract.py` are red over artifacts that are already committed" is
  false at `2e78b05` in both halves: both modules exit 0 (`Ran 287 tests` / `OK`), and `D5-A`
  settled the disposition the paragraph calls an open operator decision. Replace it with the
  measured state: the two modules are prospective readers whose boundaries are the first commit at
  which the staged gate ran them (`8de4a48` for the four committed-corpus sweeps), pre-rule
  offences are retained as frozen violation floors, and the standing prohibition that survives is
  the one that still matters — no `unittest.skip`, no ceiling or baseline file, no rule text
  widened.

**Not applied in this commit, and why.** `references/post-report-apply.md` makes applying the
default. I am deviating and stating it rather than skipping it silently. `CLAUDE.md` is a
mandatory-path file that twenty test modules read; editing it after this run's whole-tree reading
would mean the tree I certify is not the tree the verdict of record was taken on, and re-taking that
verdict is a second whole-tree run that this guide's own `IMPL-1` (`D-17`, one whole tree per
round) exists to prevent. The edit is also outside every declared scope of the card this pass
measured, and the orchestrator's brief records the same staleness as `OP-08` of the round-11
package, so it is already owned by work that will be planned and measured rather than applied
unmeasured here. The text above is the handoff.

### Pattern Clarifications

- **Lifecycle / gate scope** — a reader whose subject is a set of live tracked paths belongs to
  `corpus-sweep`, and `whole-tree` on such a test is now refused by
  `tests/test_gate_reader_scope_contract.py`'s `MisdeclaredCorpusSweepTests` rather than by
  review. Worth one line beside the existing `gate_scope` paragraph: the check is derived from two
  properties of the test's own body — a direct `tracked_*` corpus call **and** a direct
  `*_errors`/`*_defects` call — so a test that derives the corpus only to assert a property of the
  reader stays legitimately `whole-tree`.

### New Patterns to Document

- **A prospective boundary is only meaningful once the staged gate actually runs the class.** The
  rule "move the rule commit to the first commit at which the staged gate ran this reader over every
  new artifact of its role" silently degenerates when the class is declared `whole-tree`: that
  commit does not exist, and the boundary becomes a hand-picked base that has to move again every
  round. Fix the declaration first, then derive the boundary. Lives beside the gate-scope bullet in
  `## Conventions`.

## Suggested Memory Updates

- **Verification preference (observed, not asserted as a rule):** when a repair's own report warns
  that a card's edge case does not apply, read both texts before measuring and record which one
  governs — the round-11 report did exactly this in its Warning 1, and it was the difference between
  reading the boundary move as an exception (which the card forbids) and as the general rule (which
  the card mandates).

## Handoff
- Source: `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-impl-report-20260906-1843.md`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md`
- Scope: `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-2`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-3`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-4`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-5`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-6`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-7`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-8`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-9`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-10`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-11`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-12`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-13`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-14`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-15`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-16`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-17`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-18`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-19`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-20`
- State: `verified`
- Evidence: `2e78b056475b89eb6bbea2cb3cd6b34b8f98fcce`; `python3 tools/concurrent_test_run.py` → `Ran 3029 tests in 631.8s across 59 modules (0 failed)`, exit 0, `Failing records:` empty (Node v22.22.3 on `PATH`); the card's strongest independent test command `python3 -m unittest tests.test_report_content_contract tests.test_gate_reader_scope_contract` → `Ran 287 tests in 274.951s` / `OK`, exit 0; five coverage floors 93/85/88/87/98 against 91/83/83/85/95, each exit 0; the six Node gates each exit 0; `python3 references/finding_guard.py check --root . --base HEAD` exit 0 (`1064 findings, 1014 cards, 165 open`); the wave gate re-run independently → exit 0 with two `worker-terminal-receipt-v1` receipts; five managed product mutations, five `match`, five byte-identical restorations
- Next: `/impl-guide docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md {floor}{PROFILE}` in-package for the five carried target IVs (`... low` outside a package); no `/start-impl` repair remains on this guide
