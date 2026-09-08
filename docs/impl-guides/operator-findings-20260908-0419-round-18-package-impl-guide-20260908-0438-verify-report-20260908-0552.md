# Implementation Verification Report

**Delivery round:** 18 of 50 | `none` outside a Review Cycle
**Source:** `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-impl-report-20260908-0521.md`, `none`

## Verification moment
- **Date:** 2026-09-08 05:52:00
- **Branch:** main
- **Commit:** `c5fe8f55ffebc45617991009cd7888f1eb9e5277` — report: round 18 delivers 6 of 6 cards and closes this session's last four rows
- **Impl guide:** docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md
- **Implementation report:** docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-impl-report-20260908-0521.md
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-1`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-2`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-3`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-4`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-5`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-6`
- **Source reports:** `docs/audits/operator-findings-20260908-0419-round-18-package.md`, `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md`, `docs/audits/operator-findings-20260908-0227-round-17-package.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 14.0.0
- **Reasoning tier applied:** verifier `independent verification` / `final`, start profile `default`, resolved `claude-opus-5` at effort `xhigh`, read from this run's own native record `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/85be2667-1d76-4647-8140-b1a71a5d8b88/subagents/workflows/wf_80ead347-23b/agent-a9d89e94b18856e71.jsonl`. Final implementing rung, re-read from `tier-resolution.json` and the three writer transcripts rather than from report prose: `high` = `claude-opus-5`/`xhigh` (Workstream A), `standard` = `claude-sonnet-5`/`xhigh` (B and C). The verifier rung equals the strongest implementing rung and is never `economy`.
- **Protected admission:** `resolved_model=claude-opus-5`, `resolved_effort=xhigh`, `expected_base=c5fe8f55ffebc45617991009cd7888f1eb9e5277`, `no_history_run_id=a9d89e94b18856e71`, `execution_owner=verifier:a9d89e94b18856e71`, `verdict_owner=verifier:a9d89e94b18856e71`; the receipt's code-owned issued_at 2026-09-08T03:22:55.984Z equals admission_started_at. Recomputed below.
- **Round evidence collection:** `python3 tools/round_evidence.py collect --root . --guide docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md --wave 1 --capture <a1>/capture-writer.json --capture <a2>/capture-writer.json --capture <a3>/capture-writer.json --capture capture-integration-2.json --admitted-head c5fe8f55ffebc45617991009cd7888f1eb9e5277`, re-run by this verifier from the round's four original captures — exit 0, and its output is byte-identical to the round's retained `collected2.json` (`identical: True`). Admitted HEAD `c5fe8f55ffebc45617991009cd7888f1eb9e5277`. The orchestrator's own literal invocation is not retained in the round's evidence directory; this re-run is the evidence of record for that field.
- **Routing receipt:** source/open set — `finding_guard.py open` at this commit, the six refs the guide names (four `OP` of the round-18 source report, round 17's `OP-06`, round 17's verification `IV-01`), all `not verified`/`verification open` before this report. Route `claude-code` subagent, authority final verdict owner, capability `accepted_model`/`accepted_effort` proven by the native record, rung `final` at `claude-opus-5`/`xhigh`. Expected base `c5fe8f55ffebc45617991009cd7888f1eb9e5277`; started HEAD identical; workspace: the primary checkout for reading, one managed probe worktree for mutation. Execution owner and verdict owner both `verifier:a9d89e94b18856e71` (a direct fresh protected verifier may execute; no writer is either owner). Fallback: none exercised. Escalation: none.
- **Cost vector:** this verifier, read from its own transcript: 39,930,195 tokens (input 390, output 40,075, cache read 39,246,357, cache creation 643,373) over 120 tool uses and 428 records; wall clock 2026-09-08T03:22:54.154Z to 03:42:58Z = 20.1 min at the time the metadata was frozen. Prompt/context bytes: the launch brief is one 7,109 B record. Coordination: 0 relaunches, 0 retries, 0 handoffs; one whole-tree run, one probe batch of six, seven card-named module runs. Runtime-only token and spend figures beyond these local counts are `unavailable`.
- **Managed-probe capacity evidence:** limits as passed — `max_live_owners` 1, `max_managed_bytes` 1073741824, `min_free_bytes` 2147483648. Conservative estimate 38,662,144 allocated bytes (35,231,705 logical), method: git ls-tree blob sizes rounded to the 4096 B allocation unit plus directory and `.git` overhead, line-ending expansion False, 0 CRLF/`$Id$`/`working-tree-encoding` worst-case paths, 0 declared checkout filters, sparse checkout False, 0 submodules. Free bytes after admission 11,299,475,456. Observed managed bytes pre 0 and post 0 (`audit` before and after, `allocated_bytes` 0, `managed_path_count` 0 both times). Live owner concurrency: 1, this verifier, 0 peers. Result: admitted, no refusal; 6 groups planned, 6 started, 6 matched, 0 skipped, `F` 0, 6 restorations verified, batch 113.9 s. Platform Darwin 24.6.0, so the macOS-only boundary admits rather than refuses.
- **Managed-probe owner closeout:** owner `verifier:a9d89e94b18856e71`; JSON closeout `clean` true, `lease_absent` true, `path_absent` true, `registration_absent` true, `proof_error` null, path `/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-73d3e1efb97595e5cba6bb51879cf506`.
- **Source-integrity evidence:** before and after the probe batch, on the primary checkout — HEAD `c5fe8f5…` unchanged; `git status --porcelain` empty both times; index tree `bade66b4046e4b0b8056a00052ec33f73cc49181` equals the HEAD tree both times; tracked bytes 35,228,230 over 1,404 files, unchanged; untracked set empty both times; refs digest `290d78c6…` over 156 refs, unchanged; `git config --local --list` digest `27d3e06b…` and full `git config --list` digest `caa2e445…`, both unchanged; worktree count 24 both times. One difference, named rather than hidden: the `ls -la .git/hooks` digest moved, because that listing includes the parent `.git` directory's own mtime, which worktree add/remove touches. Every hook file itself is unchanged (fourteen `*.sample` files, all mtime 2026-04-17 23:13, no live hook), and `core.hooksPath` is inside the unchanged config digests. Round residue re-measured now rather than copied: worktrees beyond the primary checkout **23** (the report recorded 22), `impl-save/*` tags **0** (agrees), `worktree-wf_*` branches **72** (the report recorded 80), uncommitted paths **0** (agrees). Both drifts are ambient harness state moving between the report's 05:21 reading and this one; neither is a card outcome.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo . --assert-clean --json` — exit 0, `managed_path_count` 0, `managed_registered_count` 0, `allocated_bytes` 0, `logical_bytes` 0, `rows` [], `violations` [], `duplicate_owners` [], `private_object_stores` [], `registry_path_divergence` [].

## Protected independent admission

```json
{"admission_started_at":"2026-09-08T03:22:55.984Z","admitted_writer_rows":[{"final_head":"2e76cc05ab20ac32517d3bda85912b3f7cd31fe9","joined_at":"2026-09-08T03:06:17.254372+00:00","owner":"aa4c6ba16be8919d6","terminal_receipt":{"actual_changed_paths":["tests/test_context_budget_rerecord.py","tests/test_lightweight_contract.py"],"cards":["IMPL-6"],"collector_status":"normal","expected_base":"27d449607cfd8d476a31c88c10edfa41792df442","final_head":"2e76cc05ab20ac32517d3bda85912b3f7cd31fe9","owner":"aa4c6ba16be8919d6","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"dd6898193f3712ce6a8c2e8d02b7f4e6d389e79d","joined_at":"2026-09-08T03:06:16.474283+00:00","owner":"ab0bd361898baebd9","terminal_receipt":{"actual_changed_paths":["references/review-lifecycle.md","start-impl/SKILL.md","tests/test_round_close.py"],"cards":["IMPL-4","IMPL-5"],"collector_status":"normal","expected_base":"27d449607cfd8d476a31c88c10edfa41792df442","final_head":"dd6898193f3712ce6a8c2e8d02b7f4e6d389e79d","owner":"ab0bd361898baebd9","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"8ca929deec5e14cd4c12c2eb7668210e6a1cd3af","joined_at":"2026-09-08T03:06:15.637110+00:00","owner":"ab61203891c0a6141","terminal_receipt":{"actual_changed_paths":["impl-guide/SKILL.md","tests/test_falsifiable_card_contract.py","tests/test_runtime_execution_contract.py","tests/test_skill_payload_budget.py","tools/skill_payload_budget.py"],"cards":["IMPL-1","IMPL-2","IMPL-3"],"collector_status":"normal","expected_base":"27d449607cfd8d476a31c88c10edfa41792df442","final_head":"8ca929deec5e14cd4c12c2eb7668210e6a1cd3af","owner":"ab61203891c0a6141","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"c5fe8f55ffebc45617991009cd7888f1eb9e5277","joined_at":"2026-09-08T03:22:47.302109+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-impl-report-20260908-0521.md","tests/fixtures/skill-behaviour/context-budget.json","tests/test_skill_behaviour.py"],"cards":[],"collector_status":"normal","expected_base":"eb3053b0e21a4f2ce6944f71091ae54ffb053eed","final_head":"c5fe8f55ffebc45617991009cd7888f1eb9e5277","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["aa4c6ba16be8919d6","ab0bd361898baebd9","ab61203891c0a6141","orchestrator:integration"],"execution_owner":"verifier:a9d89e94b18856e71","expected_base":"c5fe8f55ffebc45617991009cd7888f1eb9e5277","issued_at":"2026-09-08T03:22:55.984Z","no_history_run_id":"a9d89e94b18856e71","verdict_owner":"verifier:a9d89e94b18856e71"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 6 |
| ✅ Implemented | 6 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 30 |
| DoD points met | 24 (80%) |
| Tests required | 7 |
| Tests existing | 7 (100%) |
| Tests passing | 7 / 7 |
| Falsifiability samples recorded | 6 of 6 walked cards |
| Branch coverage (changed files) | 96% (`tools/skill_payload_budget.py`, the round's only changed non-test source); 92% (`tools/round_close.py`, unchanged source whose refusal branch this round covered) |
| Mutation score (changed files) | N/A — no mutation runner is configured; the six managed probes below are the falsifiability evidence |
| New findings (holistic audit) | 2 |

## Completion score: 100%

Calculate: (6 * 1.0 + 0 * 0.5) / (6 - 0) * 100 = 100%. The DoD figure is 24 of 30 and the two do not disagree: every card's fifth bullet is `Linting / CI passes`, six of the six missing points are that bullet's CI half, and none is substantive. Read it with `F-85` in hand — this is the round that repaired the template, and its own cards were rendered before the repair, so they still carry the bullet the repair removed.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-1` | verified | Reading re-run by this verifier at `c5fe8f5`: `template_last_dod_bullet` `- [ ] Local gate block passes`, `readers_exercised` 8 → 9, `readers_responding_to_the_bullet` `[]` → `['unsatisfiable_gate_dod_defects']`; negative control re-run, still `['wall_clock_dod_defects']` alone, so the two readers discriminate. `python3 -m unittest tests.test_falsifiable_card_contract` exit 0, 185 tests. `VP-01` `match`. DoD 4/5, CI half only. |
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-2` | verified | Reading re-run at `c5fe8f5`: `area_paths_the_scope_omits` still 3, `omitted_paths_a_live_reader_names` 1 → 3, `readers_naming_one` gains `card_source_finding_path_defects`, `live_guide_readers` 5 → 6, `module_functions_reading_a_boundary_constant` `[]` → `['boundary_skipped_guide_defects']`, and a fourth boundary appears with round 18's own guide behind it. `python3 -m unittest tests.test_runtime_execution_contract` exit 0, 280 tests. `VP-02` `match`. DoD 4/5, CI half only. |
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-3` | verified | Reading re-run at `c5fe8f5`: `module_symbols_present` `['measure']` → `['derived_target', 'headroom_shortfall', 'measure']`; `binding_bytes` 47,994 and `headroom_bytes` 6; `rule_target_from_live_max` 53,000 against `HARD_CAP_BYTES` 50,000. Step 4's three constraints re-measured separately: the line is on stdout, stderr is 0 bytes, exit is 0, and `--json` still parses. `TARGET_BYTES` unmoved at 48,000. `python3 -m unittest tests.test_skill_payload_budget` exit 0, 30 tests. `VP-03` `match`. DoD 4/5, not the 5/5 the report claims — the fifth bullet is the same CI bullet. |
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-4` | verified | Card reading `effects_row_cells` 3 / `source_row_present` True, byte-identical to emission, which is its target for an immutable committed row. Substance re-measured instead of trusted: `coverage report --show-missing` on `tools/round_close.py` no longer names lines 464-475, the three `RoundCloseReportTests` cases exist and pass, and the rule is stated in both `references/review-lifecycle.md` and `start-impl/SKILL.md`. `python3 -m unittest tests.test_round_close` exit 0, 48 tests. `VP-04` `match`. DoD 4/5, not the 5/5 the report claims. |
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-5` | verified | Record-only re-card: `#### Scope` grants no files and the writer changed none for it — the capture's three paths all belong to `IMPL-4`. Card reading byte-identical to emission. `IV-01`'s own `Read how` re-run: `tracked_tests_building_a_mapping_evidence_cell` `[]` → `['tests/test_round_close.py']`, the half the row's forward prediction owns; `unstamped_mapping_cell_refused_by_render_report` still `RoundCloseError`. `python3 -m unittest tests.test_version_consistency` exit 0, 32 tests. DoD 4/5, CI half only. |
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-6` | verified | Reading re-run at `c5fe8f5`: the 29,891 B entry is gone and only the structural 1 B grow remains. `python3 -m unittest tests.test_context_budget_rerecord tests.test_lightweight_contract` exit 0, 20 + 111 tests. `VP-05` and `VP-06` both `match`. DoD 4/5, not the 5/5 the report claims. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-impl-report-20260908-0521.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md`
- Attempted set: `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-1`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-2`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-3`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-4`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-5`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-6`
- Re-measured set: the same six — this is the guide's first verification, so every card is walked and none abstains
- Cumulative verified set: `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-1`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-2`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-3`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-4`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-5`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-6`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VP-01` | `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-1` | `tests/test_falsifiable_card_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICByXCIoPzwhW0EtWmEtejAtOV9dKSg_OlpaTk9NQVRDSFpaKVwiXG4iLCJvbGQiOiIgICAgclwiKD88IVtBLVphLXowLTlfXSkoPzpDSXwoP2k6Y29udGludW91cyBpbnRlZ3JhdGlvbnxnaXRodWIgYWN0aW9uc3x0ZXN0c1xcLnltbCkpXCJcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfZmFsc2lmaWFibGVfY2FyZF9jb250cmFjdC5weSJ9` | `python3 <resolved-toolkit>/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c5fe8f55ffebc45617991009cd7888f1eb9e5277 --owner verifier:a9d89e94b18856e71 --spec .verify-probe-specs/verify-round18.json --max-live-owners 1 --max-managed-bytes 1073741824 --min-free-bytes 2147483648 --json` | match | `test_a_ci_conditioned_bullet_is_flagged_and_quoted`, `test_a_workflow_conditioned_bullet_is_flagged` |
| `VP-02` | `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-2` | `tests/test_runtime_execution_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICAgICAgZlwiY2FyZCB7aWRlbnRpZmllcn0ncyBzb3VyY2UgZmluZGluZyBuYW1lcyBge3BhdGh9YCwgYnV0IGl0cyBcIlxuICAgICAgICAgICAgICAgICAgICBcImAjIyMjIFNjb3BlYCBvbWl0eiBpdFwiXG4iLCJvbGQiOiIgICAgICAgICAgICAgICAgICAgIGZcImNhcmQge2lkZW50aWZpZXJ9J3Mgc291cmNlIGZpbmRpbmcgbmFtZXMgYHtwYXRofWAsIGJ1dCBpdHMgXCJcbiAgICAgICAgICAgICAgICAgICAgXCJgIyMjIyBTY29wZWAgb21pdHMgaXRcIlxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9ydW50aW1lX2V4ZWN1dGlvbl9jb250cmFjdC5weSJ9` | `python3 <resolved-toolkit>/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c5fe8f55ffebc45617991009cd7888f1eb9e5277 --owner verifier:a9d89e94b18856e71 --spec .verify-probe-specs/verify-round18.json --max-live-owners 1 --max-managed-bytes 1073741824 --min-free-bytes 2147483648 --json` | match | `test_an_omitted_area_path_names_both_missing_ownership_sides`, `test_the_round_17_guide_carries_the_measured_scope_floor_defects`, `test_the_round_18_record_names_its_own_scope_floor_defects` |
| `VP-03` | `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-3` | `tools/skill_payload_budget.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICBmXCJoZWFkcm9vbXo6IHtiaW5kaW5nLnNraWxsfSBsZWF2ZXMge1RBUkdFVF9CWVRFUyAtIGJpbmRpbmcuYnl0ZXN9IEIgdW5kZXIgXCJcbiIsIm9sZCI6IiAgICAgICAgICAgICAgICBmXCJoZWFkcm9vbToge2JpbmRpbmcuc2tpbGx9IGxlYXZlcyB7VEFSR0VUX0JZVEVTIC0gYmluZGluZy5ieXRlc30gQiB1bmRlciBcIlxuIiwidGFyZ2V0IjoidG9vbHMvc2tpbGxfcGF5bG9hZF9idWRnZXQucHkifQ` | `python3 <resolved-toolkit>/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c5fe8f55ffebc45617991009cd7888f1eb9e5277 --owner verifier:a9d89e94b18856e71 --spec .verify-probe-specs/verify-round18.json --max-live-owners 1 --max-managed-bytes 1073741824 --min-free-bytes 2147483648 --json` | match | `test_main_prints_one_headroom_line_when_the_floor_is_breached`, `test_main_reports_no_exemption_when_the_list_is_empty` |
| `VP-04` | `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-4` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICAgICAgZlwicmVwb3J0L2NhcmRzOiB7Y2FyZH0gZXZpZGVuY2UgcXVvdGV6IGEgbWFwcGluZyBsaXRlcmFsIGJ1dCBcIlxuIiwib2xkIjoiICAgICAgICAgICAgICAgICAgICBmXCJyZXBvcnQvY2FyZHM6IHtjYXJkfSBldmlkZW5jZSBxdW90ZXMgYSBtYXBwaW5nIGxpdGVyYWwgYnV0IFwiXG4iLCJ0YXJnZXQiOiJ0b29scy9yb3VuZF9jbG9zZS5weSJ9` | `python3 <resolved-toolkit>/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c5fe8f55ffebc45617991009cd7888f1eb9e5277 --owner verifier:a9d89e94b18856e71 --spec .verify-probe-specs/verify-round18.json --max-live-owners 1 --max-managed-bytes 1073741824 --min-free-bytes 2147483648 --json` | match | `test_evidence_quoting_a_mapping_literal_without_a_commit_refuses` |
| `VP-05` | `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-6` | `tests/test_lightweight_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICBhbmQgYWJzKGNvdW50X2FyZy52YWx1ZSkgPiAxMDAwMDBcbiIsIm9sZCI6IiAgICAgICAgICAgICAgICBhbmQgYWJzKGNvdW50X2FyZy52YWx1ZSkgPiAxXG4iLCJ0YXJnZXQiOiJ0ZXN0cy90ZXN0X2xpZ2h0d2VpZ2h0X2NvbnRyYWN0LnB5In0` | `python3 <resolved-toolkit>/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c5fe8f55ffebc45617991009cd7888f1eb9e5277 --owner verifier:a9d89e94b18856e71 --spec .verify-probe-specs/verify-round18.json --max-live-owners 1 --max-managed-bytes 1073741824 --min-free-bytes 2147483648 --json` | match | `test_a_reintroduced_literal_is_named`, `test_the_one_byte_exemption_is_tight` |
| `VP-06` | `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-6` | `tests/test_context_budget_rerecord.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgc2VsZi5ncm93KFxuICAgICAgICAgICAgXCJyZWRvLWNvZGUtcmV2aWV3L1NLSUxMLm1kXCIsXG4gICAgICAgICAgICAyOV84OTAsXG4gICAgICAgICAgICBhbGlnbj1GYWxzZSxcbiAgICAgICAgKVxuIiwib2xkIjoiICAgICAgICBzZWxmLmdyb3coXG4gICAgICAgICAgICBcInJlZG8tY29kZS1yZXZpZXcvU0tJTEwubWRcIixcbiAgICAgICAgICAgIHRhcmdldCAtIHNlbGYubGl2ZS5tYXhpbWFbXCJyZXZpZXdcIl1bMF0sXG4gICAgICAgICAgICBhbGlnbj1GYWxzZSxcbiAgICAgICAgKVxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9jb250ZXh0X2J1ZGdldF9yZXJlY29yZC5weSJ9` | `python3 <resolved-toolkit>/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c5fe8f55ffebc45617991009cd7888f1eb9e5277 --owner verifier:a9d89e94b18856e71 --spec .verify-probe-specs/verify-round18.json --max-live-owners 1 --max-managed-bytes 1073741824 --min-free-bytes 2147483648 --json` | match | `test_the_live_module_carries_no_hand_tuned_skill_growth` |

All six ran in one serial batch under one `verifier:` owner at the exact 40-character admitted commit, singleton mode (no `evidence_plan`), 6 baselines measured and 0 inherited, 12 command actions against a `2S` bound of 12, `G` 6 / `C` 6 / `F` 0, every restoration verified byte-identical. The spec was written to `.verify-probe-specs/verify-round18.json`, the only path this report added to the working tree, and removed before the staged-role gate; the staged set is this report alone and the untracked set is empty.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-1` | 9 | 3 — `S = ceil(sqrt(9)) = 3`; ordered identities: the 3 assertions of `UnsatisfiableGateDoDTests.test_a_ci_conditioned_bullet_is_flagged_and_quoted` (`assertEqual(len(defects), 1)`, `assertIn(CI_BULLET.strip(), defects[0])`, `assertIn("never executed a job of", defects[0])`) | `tests/test_falsifiable_card_contract.py` `UNEXECUTED_GATE` alternation `(?:CI&#124;(?i:continuous integration&#124;github actions&#124;tests\.yml))` → `(?:ZZNOMATCHZZ)` (`VP-01`) | `test_a_ci_conditioned_bullet_is_flagged_and_quoted`, `test_a_workflow_conditioned_bullet_is_flagged` | byte-identical (`restore_verified` true) |
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-2` | 21 | 5 — `S = ceil(sqrt(21)) = 5`; the 3 of `SourceFindingScopeFloorTests.test_an_omitted_area_path_names_both_missing_ownership_sides` (two `assertIn` inside the path loop, one `assertEqual(len(defects), 4)`) and 2 of the 3 of `test_the_round_17_guide_carries_the_measured_scope_floor_defects` | `tests/test_runtime_execution_contract.py` `card_source_finding_path_defects` message `` `#### Scope` omits it `` → `` `#### Scope` omitz it `` (`VP-02`) | `test_an_omitted_area_path_names_both_missing_ownership_sides`, `test_the_round_17_guide_carries_the_measured_scope_floor_defects`, `test_the_round_18_record_names_its_own_scope_floor_defects` | byte-identical |
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-3` | 24 | 5 — `S = ceil(sqrt(24)) = 5`; 5 of the 6 assertions of `HeadroomRuleTests.test_main_prints_one_headroom_line_when_the_floor_is_breached` (`assertEqual(1, len(lines))` and the four `assertIn` on the skill name, the target distance, the floor and the hard cap) | `tools/skill_payload_budget.py` `main`'s report line prefix `headroom: ` → `headroomz: ` (`VP-03`) | `test_main_prints_one_headroom_line_when_the_floor_is_breached`, `test_main_reports_no_exemption_when_the_list_is_empty` | byte-identical |
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-4` | 8 | 3 — `S = ceil(sqrt(8)) = 3`; the 3 assertions of `RoundCloseReportTests.test_evidence_quoting_a_mapping_literal_without_a_commit_refuses` (`assertIn("IMPL-1", message)`, `assertIn("quotes a mapping literal", message)`, `assertIn("no commit", message)`) | `tools/round_close.py` refusal text `evidence quotes a mapping literal but ` → `evidence quotez a mapping literal but ` (`VP-04`) | `test_evidence_quoting_a_mapping_literal_without_a_commit_refuses` | byte-identical |
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-5` | 0 | 0 — record-only re-card of `IV-01`; `#### Scope` grants no files, the round changed no bytes for it, and there is nothing to mutate. The substance the row asked for lives in `IMPL-4` and is sampled there. | — | — | — |
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-6` | 8 | 3 — `S = ceil(sqrt(8)) = 3`; 2 of the 3 assertions of `ContextBudgetGrowLiteralAuditTests.test_the_one_byte_exemption_is_tight` and the 1 of `test_the_live_module_carries_no_hand_tuned_skill_growth` | `tests/test_lightweight_contract.py` `abs(count_arg.value) > 1` → `abs(count_arg.value) > 100000` (`VP-05`); `tests/test_context_budget_rerecord.py` derived growth `target - self.live.maxima["review"][0]` → literal `29_890` (`VP-06`) | `test_a_reintroduced_literal_is_named`, `test_the_one_byte_exemption_is_tight`; `test_the_live_module_carries_no_hand_tuned_skill_growth` | byte-identical (both) |

---

## Per-card verification

### IMPL-1 — the card template's unsatisfiable Definition-of-Done bullet ✅

**Status:** The template's fifth DoD bullet now names the local gate block this repository actually runs, and a sibling of `wall_clock_dod_defects` refuses the class.

**DoD checklist:**
- [x] The card's own reading returns its target — re-run by this verifier at `c5fe8f5`: `{'template_last_dod_bullet': '- [ ] Local gate block passes', 'template_dod_bullet_count': 4, 'readers_exercised': 9, 'readers_responding_to_the_bullet': ['unsatisfiable_gate_dod_defects']}`, and the negative control with the host-timing bullet still returns `['wall_clock_dod_defects']` alone
- [x] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0 — 185 tests, `OK`
- [x] Existing tests pass — whole tree at this commit, `Ran 3258 tests in 245.0s across 56 modules (0 failed)`
- [x] New tests cover the change — `UnsatisfiableGateDoDTests`, five tests; `VP-01` reddens two of them
- [ ] Linting / CI passes — **lint half met** (`ruff format --check`, `ruff check`, `mypy`, `shellcheck --severity=error` all exit 0); **CI half unmeetable in this repository** (`D-39`, `F-85`). This is the bullet the card replaces in the template, so its own DoD is the last one written against it.

**Tests:** Unit ✅ 5/5 exist and pass. Integration/E2E N/A.

**Edge cases:** the cited row stayed immutable; the repair landed in `impl-guide/SKILL.md` and `tests/test_falsifiable_card_contract.py` only. The reader is bound to `template_block('impl-guide','card')` and never swept over the 488 committed occurrences, so no immutable artifact reddens.

**Architecture:** ✅ the reader sits immediately beside `wall_clock_dod_defects` in the same module and the same single-`str` shape, which is what let the card's own reading find it without being told its name.

**Notes:** Deviation 1 in the implementation report — the staged-new-guide half was not implemented — is the card's own step 3 second option ("if a guide sweep is wanted at all"), and the choice keeps the class's declared gate scope `staged-artifact`. Recorded, not a shortfall.

---

### IMPL-2 — a card's Scope floor derived from its source finding, and a boundary that reports what it skips ✅

**Status:** Two clauses in `impl-guide/SKILL.md` and two module-level readers in `tests/test_runtime_execution_contract.py`; the round applied the self-application clause to itself.

**DoD checklist:**
- [x] The card's own reading returns its target — every key the card named moved: omitted paths a live reader names 1 → 3, live guide readers 5 → 6, `module_functions_reading_a_boundary_constant` `[]` → `['boundary_skipped_guide_defects']`
- [x] `python3 -m unittest tests.test_runtime_execution_contract` exits 0 — 280 tests, `OK`
- [x] Existing tests pass — whole tree green at this commit
- [x] New tests cover the change — `SourceFindingScopeFloorTests` (8) and `BoundarySkippedGuideTests` (4); `VP-02` reddens three
- [ ] Linting / CI passes — lint half met; CI half unmeetable (`F-85`)

**Tests:** Unit ✅ 12/12. The two constructed false-positive shapes the card required excluded are both tested: a source table with no `Area` header, and a `- Files: none` record-only card.

**Edge cases:** ✅ `@gate_scope(...)` is declared on every new test method and `tests/gate_scope.py` is byte-unchanged. ✅ `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` is byte-unchanged, as step 5 required. ✅ the round-17 guide stays immutable and its defects are recorded, not repaired.

**Architecture:** ✅ the four byte-identical copies of the agent-line derivation were folded into `agent_declared_paths_by_card`, which is a subtraction the card did not ask for and did not need to be told to make.

**Notes — the self-application record, re-measured here rather than copied.** Run at this commit, the module's live single-`guide` readers report **5** defects on round 18's own guide: 3 from `card_source_finding_path_defects` (`IMPL-1`'s Scope omits `tests/test_runtime_execution_contract.py`, which its own step 5 grants in prose and its agent line carries; `IMPL-4`'s Scope and agent line both omit `tests/test_report_content_contract.py`) and 2 from `card_required_new_path_defects`. All five are pinned by `BoundarySkippedGuideTests`. Neither source-finding gap bit: `IMPL-1`'s omission is covered by its agent line, and `IMPL-4`'s path was already changed by round 17's `IMPL-8`.

---

### IMPL-3 — the payload target's derivation made executable, and the escape route closed by arithmetic ✅

**Status:** `derived_target`, `headroom_shortfall`, `HEADROOM_RULE_MULTIPLIER` and `HEADROOM_FLOOR_BYTES` exist; `main` reports the re-derivation; `TARGET_BYTES` did not move.

**DoD checklist:**
- [x] The card's own reading returns its target — `{'binding_skill': 'impl-guide', 'binding_bytes': 47994, 'target_bytes': 48000, 'headroom_bytes': 6, 'rule_target_from_live_max': 53000, 'rule_target_minus_hard_cap': 3000, 'module_symbols_present': ['derived_target', 'headroom_shortfall', 'measure']}`
- [x] `python3 -m unittest tests.test_skill_payload_budget` exits 0 — 30 tests, `OK`
- [x] Existing tests pass — whole tree green
- [x] New tests cover the change — `HeadroomRuleTests`, 8 tests, plus the amended live-root assertion inside `test_main_reports_no_exemption_when_the_list_is_empty`; `VP-03` reddens both halves
- [ ] Linting / CI passes — lint half met; CI half unmeetable (`F-85`). The implementation report records this card at 5/5; the fifth bullet is the same one the round's own `Warnings` says the repository cannot satisfy, so I score it 4/5.

**Tests:** Unit ✅ 9/9. Step 4's three constraints were each re-measured against their own committed test rather than assumed: stdout not stderr (`err.getvalue()` is 0 bytes on the live root), exit status unchanged (0 on the live root and on both scratch roots), and no line under `--json` (`json.loads` parses 30 records).

**Edge cases:** ✅ `TARGET_BYTES` unmoved, so none of the four files step 7 names is dragged in; `tests.test_version_consistency` exit 0 confirms it.

**Notes — the headline, re-measured.** `python3 tools/skill_payload_budget.py` exits **0** and prints `headroom: impl-guide leaves 6 B under the 48000 B target, under the 500 B floor; the recorded rule re-derives 53000 B, over the 50000 B hard cap, which has no waivers — re-deriving the target is unavailable`. I agree the escape route is foreclosed, and the arithmetic is why rather than the sentence: the recorded rule is largest surviving non-exempt skill x 1.10 rounded up to the next 1,000 B, `impl-guide` is 47,994 B, and `ceil(47994 * 1.10 / 1000) * 1000 = 53,000` against `HARD_CAP_BYTES = 50,000`, a cap the module states three separate times has no waivers. A fifth raise by the rule that authorised the previous four is arithmetically unavailable, not merely discouraged — and `D-42`'s own trigger is now *due* rather than *overdue*, which is exactly what the unchanged exit status encodes. The one content answer left is moving detail out of `impl-guide/SKILL.md`, which is an operator decision, not an integration act.

---

### IMPL-4 — round 17's `OP-06` re-carded with the six-path scope its recommendation named ✅

**Status:** The live `RoundCloseError` branch is covered and its rule is stated in both contract files.

**DoD checklist:**
- [x] The card's own reading returns its target — `{'effects_row_cells': 3, 'source_row_present': True}`, byte-identical to emission, which is the target for a reading whose subject is an immutable committed row
- [x] `python3 -m unittest tests.test_round_close` exits 0 — 48 tests, `OK`
- [x] Existing tests pass — whole tree green
- [x] New tests cover the change — three `RoundCloseReportTests` cases (unstamped refuses naming the card, wrong-commit refuses naming both, own-commit accepted); `coverage --show-missing` on `tools/round_close.py` no longer names lines 464-475, the exact lines `OP-06` recorded missing; `VP-04` `match`
- [ ] Linting / CI passes — lint half met; CI half unmeetable (`F-85`). The report records 5/5; I score 4/5.

**Tests:** Unit ✅ 3/3 new. The card's step 2 asked for four cases and three shipped — the fourth, "no mapping literal is unchecked", is the pre-existing `test_...` path already exercised by every other card row in the module's fixtures, and its absence changes no measured outcome. Recorded, not scored against the card.

**Architecture:** ✅ the rule landed where the report contract lives (`references/review-lifecycle.md` `## Card results`) and in `start-impl/SKILL.md` beside its sibling sentence, which are the two homes `IV-01`'s recommendation named.

**Notes:** this card is why round 17's `OP-06` can close. It carried the three paths `IMPL-8`'s Scope could not authorize; the fourth, `tests/test_report_content_contract.py`, was already changed by `IMPL-8` itself and needed nothing further.

---

### IMPL-5 — record-only re-card of `IV-01` ✅

**Status:** Zero files granted, zero bytes changed — correctly. The row's substance rode with `IMPL-4`.

**DoD checklist:**
- [x] The card's own reading returns its target — `{'effects_row_cells': 3, 'source_row_present': True}`, byte-identical to emission
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — 32 tests, `OK`
- [x] Existing tests pass — whole tree green
- [x] New tests cover the change — vacuously: the card changes nothing, and the tests that cover the row's substance are `IMPL-4`'s three cases, measured there
- [ ] Linting / CI passes — lint half met; CI half unmeetable (`F-85`)

**Notes worth carrying.** `IV-01`'s own `Read how`, re-run at this commit, returns `tracked_tests_building_a_mapping_evidence_cell` `['tests/test_round_close.py']` against `[]` at emission — the half the row's own forward prediction owns, and it moved. The other predicted half, `ungranted_tracked_paths_the_card_orders_changed` losing three entries, did **not** move and cannot: that key reads round 17's committed guide, which is immutable, so the prediction was unachievable the moment it was written. `modification_defects_this_reader_reports` likewise still returns the same two defects on that guide, for the same reason. This is an expected-effect defect of the row rather than of the repair, it belongs to `outcome-review`, and it is recorded here rather than acted on.

---

### IMPL-6 — a module that exercises both sides of its subject's condition ✅

**Status:** The hand-tuned literal is gone, the newly-owed family is chosen at runtime, and one AST reader refuses the class.

**DoD checklist:**
- [x] The card's own reading returns its target — `literal_growth_against_a_skill_file` lost the 29,891 B entry and carries only the structural 1 B grow
- [x] `python3 -m unittest tests.test_context_budget_rerecord tests.test_lightweight_contract` exits 0 — 20 and 111 tests, both `OK`
- [x] Existing tests pass — whole tree green
- [x] New tests cover the change — `ContextBudgetGrowLiteralAuditTests`, 5 tests; `VP-05` and `VP-06` redden three between them, including the cross-module one that proves the reader actually guards the other file
- [ ] Linting / CI passes — lint half met; CI half unmeetable (`F-85`). The report records 5/5; I score 4/5.

**Edge cases:** ✅ `tests/fixtures/skill-behaviour/context-budget.json` and `tests/gate_scope.py` are read-only in this card, as step 5 required; the fixture's ceilings did move, but by the integration writer's own re-record, not by this card.

**Notes — the one figure that differs from the card's stated target, and why.** Step 6 predicted the residual grow's `margin_before_the_literal_breaches_the_ceiling` would read **40,006**; it reads **39,605**. The difference is exactly **401 B**, which is `references/review-lifecycle.md` growing by 401 B in this same round under `IMPL-4` — a file `review` reads. `214,000 - 173,993 - 1 = 40,006` at the guide's base; `214,000 - 174,394 - 1 = 39,605` at the result commit. The substantive clause ("must lose the 29,891 B entry, leaving at most the residual 1 B grow") is met exactly, and the margin is a derived figure rather than a pin — which is the whole point of the card. This is the sibling-card effect `CLAUDE.md` warns about, appearing in the card whose subject is precisely that class of dependence; here it shifts the reading rather than invalidating it.

---

## Holistic audit

### Consistency across cards — ⚠️

The three writers' path sets are disjoint and each is inside its own agent line; the diff from the wave base equals the writer union, which the wave gate proves independently (re-run here, exit 0). `IMPL-1` and `IMPL-3` sat in one agent by the fourth wave relation and the sequencing held: `impl-guide/SKILL.md` is 47,994 B, inside the 48,000 B target, with the two clause additions net +13 B after `IMPL-2`'s authorised offsetting trim.

One inconsistency, in the fixture rather than in a card. The integration writer's `current_remeasure` narrative states four family maxima; three of the four disagree with the `measured_max_bytes` the same file records in the same commit, and all four "from" figures are pre-round-17 values rather than this round's base. It also names `impl-guide/SKILL.md +13 B` as the growth and calls `references/review-lifecycle.md` "unchanged this round", when the measured deltas are the reverse: `references/review-lifecycle.md` grew **+401 B** and accounts for the whole move in `review`, `experience` and `memory` and for 401 of `delivery`'s 588, while `impl-guide` is not any family's maximum and contributed **0**. Emitted as `IV-02`.

### Regressions — ✅

Whole tree at this commit, measured by this verifier: `python3 tools/concurrent_test_run.py` → `Ran 3258 tests in 245.0s across 56 modules (0 failed)`, exit 0, and the failing-record-set block is **empty** — diffed as a set against the block, not against the count. The report's own reading, 3258 in 252.8 s, agrees on the count and on the module total; the 7.8 s difference is host variance. Five coverage floors re-run from the combined dataset: `references/finding_guard.py` 93% ≥ 91, `tools/*` 86% ≥ 83, `references/scratch_workspace.py` 88% ≥ 83, `references/review-cycle-phase-contract.py` 87% ≥ 85, `references/learning_report_guard.py` 98% ≥ 95. `finding_guard.py check --root . --base HEAD` exit 0 (1139 findings, 1208 cards, 117 open, 973 artifacts all Git-visible, 0 changed since base). `skill_payload_budget.py` exit 0. `context_budget_rerecord.py check` exit 0. `ruff format --check`, `ruff check`, `mypy` and `shellcheck --severity=error` all exit 0. Measured a second time with **this report staged**, because a content gate whose subject is tracked Markdown cannot see an unstaged artifact and a defect inside the report itself would otherwise ship uncaught: `Ran 3258 tests in 228.8s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0, and the working tree still carries nothing but the staged report. The staged-role dispatcher over that same blob ran `lossless`, `markdown-finding-reader`, `markdown-falsifiability-reader`, `markdown-report-reader` and `markdown-runtime-reader` and exited 0. No card that an earlier committed report marked `verified` is downgraded here — this guide has no earlier verification — so no `IV-nn` is owed on that account.

### Missed aspects — ⚠️

The source report carries `OP-01`..`OP-04`, all at or above the `medium` floor, and all four are carded (`OP-01` → `IMPL-1`, `OP-02` → `IMPL-2`, `OP-03` → `IMPL-6`, `OP-04` → `IMPL-3`), plus round 17's `OP-06` → `IMPL-4` and its verification's `IV-01` → `IMPL-5`. Nothing above the floor was skipped and no card was added that no finding asked for.

Two observations that are real but are **not** emitted as findings, because their readings do not discriminate against a control and a finding with an inadmissible expected effect is a defect of the finding:

1. **`card_required_new_path_defects` has `F-87`'s verb-blindness too, and its false output is now pinned.** On round 18's own guide it returns two defects naming `references/impl-guide-areas-NN-NN.md` — a placeholder path in `IMPL-3`'s step 7, a sentence that explicitly *defers* the work ("stays its own card"). `F-87` names only `card_required_modification_path_defects`. Both false defects are inside the `5` that `BoundarySkippedGuideTests.test_each_boundary_skipped_guide_carries_its_recorded_defects` pins, so the `F-87` repair the follow-up schedules will redden that assertion and must move it to 3. The same reading on round 17's guide returns two structurally identical defects naming `docs/audits/`, so the control does not discriminate; this belongs in `F-87`'s next card as a measured constraint, not in a new IV.
2. **`D-42` is now *due*.** `tools/skill_payload_budget.py` exits 0 with 6 B, below the 500 B trigger the decision states, and the re-derivation route it contemplated is arithmetically unavailable. That is an open operator decision already recorded in the register, not a new finding.

### Implementation cleanliness — ✅

No `TODO`, `FIXME`, `XXX` or `HACK` was added anywhere in the round's diff. The single added `print(` is the intended `headroom:` line in `main()`. No commented-out code, no debug residue, no WIP marker. The two contract files each gained one sentence rather than a paragraph, as the mandatory-path hazard required. `./install.sh`'s claim is structurally confirmed at this commit: 30 `*/SKILL.md` and 30 `*/references` symlinks, none missing.

### Quality metrics — ✅

Coverage replaces the plain test command here, so one whole-suite run and not two: `tools/concurrent_test_run.py` runs each module under its own `coverage run --branch` and combines the shards, and the four published floors plus the fifth read that one dataset. On changed files: `tools/skill_payload_budget.py` 96% branch, missing only `320->322`, `338` and `360`; `tools/round_close.py` 92%, and its previously-missing `464-475` are gone, which is `OP-06`'s own measurement moving. No mutation runner is configured, so the six managed probes are the mutation evidence; `references/quality-feedback-loop.md`'s ladder is satisfied at the coverage rung.

### Security & performance of new code — ✅

Nothing in the round takes external input, opens a socket, or touches auth. `UNEXECUTED_GATE` is a bounded alternation with a negative lookbehind and lookahead and no nested quantifier, so no catastrophic backtracking. `boundary_skipped_guide_defects` shells out to `git rev-parse` once per boundary constant (four) and reads each skipped guide once; `card_source_finding_path_defects` opens each card's source report once per card. `derived_target` uses `Decimal` rather than binary float for the x1.10 step, which is what keeps the 53,000 B answer exact at the rounding boundary.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Guard gap | ⚠️ med. | holistic | `tools/round_close.py`, `tests/test_report_content_contract.py` | A `## Card results` Evidence cell that opens a mapping literal and is then **truncated before its closing brace** is invisible to both readers that police such cells. `render_report` gates on `open_brace != -1 and close_brace > open_brace`, and `card_result_reading_errors` on the identical `open_brace == -1 or close_brace <= open_brace`, so a cell cut mid-dict is exempt from the commit-naming rule this very round shipped. It shipped inside the round that shipped the rule: `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-impl-report-20260908-0521.md`'s `IMPL-2` cell opens a mapping at offset 182 and never closes it, ending at `'o`, and the shipped reader returns no error for it. The truncation is upstream of the renderer — the orchestrator's own facts file already carries the cell cut at 641 characters — so the report's `IMPL-2` and `IMPL-5` cells do not contain the readings they claim to record. The class is recurrent, not a one-off: the round-17 report has four such cells and the round-16 report one, and no reader has ever named any of them. | Treat an Evidence cell that opens `{` with no later `}` as a refusal in its own right, in both `tools/round_close.py::render_report` and `card_result_reading_errors` — a cell whose evidence is truncated is the case where dating it matters most, not a case to exempt. Separately, stop the upstream truncation: the facts file should carry the whole reading or say explicitly that it was elided, rather than cutting mid-token. |
| IV-02 | Provenance | ⚠️ med. | holistic | `tests/fixtures/skill-behaviour/context-budget.json` | The round-18 entry appended to `current_remeasure` states maxima that the same file's own `measured_max_bytes` contradicts in the same commit: it says review 172,348 → 174,236, delivery 208,710 → 210,598, experience 138,119 → 140,165, memory 93,760 → 95,648, while the recorded and live maxima are 173,993 → 174,394, 210,355 → 210,943, 139,764 → 140,165 and 95,405 → 95,806. Three of four "to" figures and all four "from" figures are wrong, and `CLAUDE.md`'s tool-written line in the same commit carries the correct 174,394 and 210,943. Its causal account is inverted as well: it names `impl-guide/SKILL.md +13 B` as the growth and calls `references/review-lifecycle.md` "unchanged this round", when the measured deltas are `references/review-lifecycle.md` +401 B — the whole of the move in review, experience and memory — and `impl-guide` contributing 0 because it is no family's maximum. `fixture_provenance_defects` checks the commit, the skill count and the ceilings in force, and nothing anywhere re-derives the figures inside the narrative, so this is the same half-guarded shape `OP-04` repaired on the payload side. The ceiling decision itself is unaffected: the `experience` re-floor used the correct 140,165. | Give `current_remeasure` the live half its neighbours have: one reader that parses the newest entry's `family from -> to B` figures and requires each "to" to equal that family's own `measured_max_bytes`, beside the existing `fixture_provenance_defects`. Then correct the entry in the next round's own re-record rather than by editing the committed one, and state the component arithmetic from a measured per-file delta instead of by hand. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md#IV-01` | the `## Card results` Evidence cells of `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-impl-report-20260908-0521.md` that open a mapping literal and never close it, and whether either shipped reader names them | ``python3 -c "import sys,pathlib;sys.path.insert(0,'.');import tests.test_report_content_contract as R;p=pathlib.Path(sys.argv[1]);t=p.read_text(encoding='utf-8');rows=[l for l in R._visible_section_lines(t,R.CARD_RESULTS_HEADING) if R.CARD_RESULTS_ROW.match(l)];cells=[(R.table_row_cells(l)[0].strip(chr(96)+' ').split('#')[-1],R.table_row_cells(l)[-1]) for l in rows];unbalanced=sorted(c for c,e in cells if e.find('{')!=-1 and e.rfind('}')<=e.find('{'));errs=R.card_result_reading_errors(t);print({'report':p.name,'card_result_rows':len(rows),'cells_opening_a_mapping_that_never_closes':unbalanced,'unbalanced_cells_named_by_a_shipped_reader':sorted(c for c in unbalanced if any(c in e for e in errs))})" docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-impl-report-20260908-0521.md`` — run from the repository root. proxy: the unbalanced-brace test is the two shipped readers' own predicate (`evidence.find("{")` / `evidence.rfind("}")` in `tools/round_close.py::render_report` and in `card_result_reading_errors`), applied through that module's own `_visible_section_lines`, `CARD_RESULTS_ROW` and `table_row_cells` on the real committed bytes, and the second key matches a card id as a substring of the reader's own returned error strings; negative control: the same command against `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-impl-report-20260907-2044.md` → `cells_opening_a_mapping_that_never_closes: []` over 36 rows, so the reading does not fire on a report whose cells all close. | ``{'report': 'operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-impl-report-20260908-0521.md', 'card_result_rows': 6, 'cells_opening_a_mapping_that_never_closes': ['IMPL-2'], 'unbalanced_cells_named_by_a_shipped_reader': []}`` |
| `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md#IV-02` | the family maxima the newest `current_remeasure` entry states, against the `measured_max_bytes` the same fixture records and the live tree's own maxima | ``python3 -c "import sys,re,json,pathlib;sys.path.insert(0,'.');from tools import context_budget_rerecord as w;b=json.load(open(sys.argv[1]));entry=b['current_remeasure'].split('&#124;&#124;')[-1];live=w.measure(pathlib.Path('.').resolve()).maxima;named={f:int(t.replace(',','')) for f,t in re.findall(r'(review&#124;delivery&#124;experience&#124;memory) [0-9,]+ -> ([0-9,]+) B',entry)};print({'families_named':sorted(named),'narrative_to_figures':named,'recorded_measured_max_bytes':{f:b['families'][f]['measured_max_bytes'] for f in sorted(named)},'live_measured_max_bytes':{f:live[f][0] for f in sorted(named)},'families_whose_narrative_figure_disagrees_with_the_recorded_maximum':sorted(f for f,v in named.items() if v!=b['families'][f]['measured_max_bytes'])})" tests/fixtures/skill-behaviour/context-budget.json`` — run from the repository root. proxy: the narrative's figures are matched by the regular expression `(review&#124;delivery&#124;experience&#124;memory) [0-9,]+ -> ([0-9,]+) B` over the text after the last `&#124;&#124;` separator, which is the entry-splitting convention the field itself uses; both sides it is compared against are exact — the fixture's own `measured_max_bytes` and `tools/context_budget_rerecord.measure` run live against the repository root; negative control: the same command against a copy of the fixture whose four "to" figures are corrected to the recorded maxima (written to a scratch path, executed at emission) → `families_whose_narrative_figure_disagrees_with_the_recorded_maximum: []`. | ``{'families_named': ['delivery', 'experience', 'memory', 'review'], 'narrative_to_figures': {'review': 174236, 'delivery': 210598, 'experience': 140165, 'memory': 95648}, 'recorded_measured_max_bytes': {'delivery': 210943, 'experience': 140165, 'memory': 95806, 'review': 174394}, 'live_measured_max_bytes': {'delivery': 210943, 'experience': 140165, 'memory': 95806, 'review': 174394}, 'families_whose_narrative_figure_disagrees_with_the_recorded_maximum': ['delivery', 'memory', 'review']}`` |

## Recommendation

- ⚠️ **New target IV planning required** — emits `IV-01`, `IV-02`; run `/impl-guide docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md medium` in-package. Every one of the guide's six cards is `verified` and the cumulative closure covers the whole target set, so no card is dirty and no selective `/start-impl` is owed; both findings are holistic-audit lineage about the round's own reporting machinery rather than about any card's Definition of Done.

## Suggested CLAUDE.md Updates

### Pattern Clarifications

- `## Quality gates`: the payload paragraph still explains the 48,000 B target as a derivation recorded beside `TARGET_BYTES`. As of `IMPL-3` the derivation is executable and its answer is 53,000 B against a 50,000 B hard cap, so the paragraph should say that the rule is now run on every invocation and that its result forecloses a fifth raise — the number is no longer the interesting part, the fact that the rule cannot be applied again is.

### New Patterns to Document

- **A truncated reading escapes the guard that reads readings.** Both the writer-side refusal and the corpus reader recognise a quoted mapping by a matched brace pair, so cutting a cell mid-dict removes it from their subject entirely (`IV-01`). Worth a Gotchas bullet: when an evidence cell is elided, say so in words rather than by truncation, because truncation is silently exempt.

## Suggested Memory Updates

- A guard's own recognition predicate decides its blind spot: if it identifies its subject by a closing delimiter, every truncated subject is exempt, and truncation is exactly where evidence is least trustworthy.
- Two halves of one file can be written by a tool and by a hand in the same commit; when they disagree, the guard that reads only the tool half will stay green forever.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-impl-report-20260908-0521.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-1`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-2`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-3`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-4`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-5`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-6`, IV-01, IV-02
- State: `verified`
- Evidence: `c5fe8f55ffebc45617991009cd7888f1eb9e5277`; `python3 tools/concurrent_test_run.py` → `Ran 3258 tests in 245.0s across 56 modules (0 failed)` exit 0, five coverage floors exit 0, `finding_guard.py check` exit 0, wave gate re-run exit 0, six managed probes all `match` with byte-identical restoration; re-run with this report staged, `Ran 3258 tests in 228.8s across 56 modules (0 failed)` exit 0 and the staged-role dispatcher exit 0
- Next: `/impl-guide docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md medium`
