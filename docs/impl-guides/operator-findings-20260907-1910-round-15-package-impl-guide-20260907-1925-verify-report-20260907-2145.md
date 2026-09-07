*plumbrule v14.0.0*

# Implementation Verification Report — the round-15 package, the first admitted verification of all 36 cards

**Delivery round:** 15 of 50
**Source:** `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-impl-report-20260907-2044.md`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2057.md`

## Verification moment
- **Date:** 2026-09-07 21:45:00
- **Branch:** main
- **Commit:** `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` — verify: round 15 — PRE-ADMISSION BLOCKED on the report commit, not on the round
- **Impl guide:** docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md
- **Implementation report:** docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-impl-report-20260907-2044.md
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2057.md` — the pre-admission `BLOCKED` attempt of 20:57, which recorded `not checked` for all 36 cards and therefore no verdict. The two-argument contract's ancestry clause is satisfied in the form that applies to a repeat after a non-verdict: the implementation report's adding commit `508dfd5` is a descendant of the guide's adding commit `1e5cf07` (`git merge-base --is-ancestor` exits 0), and it is reused unchanged because the predecessor produced no verdict for a repair to answer — the same reuse `CLAUDE.md` records for the `…-1108` and `…-0805` re-measurements.
- **Attempted cards:** `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-1`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-2`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-3`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-4`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-5`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-6`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-7`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-8`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-9`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-11`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-12`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-13`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-14`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-15`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-16`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-17`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-18`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-19`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-20`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-21`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-22`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-23`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-24`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-25`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-26`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-27`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-28`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-29`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-30`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-31`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-32`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-33`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-34`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-35`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-36`
- **Source reports:** `docs/audits/operator-findings-20260907-1910-round-15-package.md` (4 `OP-nn`), `docs/audits/operator-findings-20260907-1003-round-13-package.md` (20 `OP-nn`), `docs/audits/operator-findings-20260907-1545-round-14-package.md` (7 `OP-nn`), `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md` (4 `IV-nn`) and `docs/audits/outcome-review-operator-findings-20260907-1003-round-13-package-20260907-1500.md` (1 `EFF-nn`) — 4 + 20 + 7 + 4 + 1 = 36, exactly the guide's card count, each re-read through its own reading in `## Per-card verification`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 14.0.0
- **Reasoning tier applied:** verifier `independent verification` / `final` / default profile / `claude-opus-5` / `xhigh`, read from this run's own native record `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/85be2667-1d76-4647-8140-b1a71a5d8b88/subagents/workflows/wf_b90c481e-915/agent-ac8b6b034957b8774.jsonl` (`message.model` `claude-opus-5`, top-level `effort` `xhigh`, `agentId` `ac8b6b034957b8774`, first assistant record `2026-09-07T19:01:34.479Z`). Final implementing rung from the implementation report: `high` — `claude-opus-5` at `xhigh` for Workstreams A, B and D, `claude-sonnet-5` at `xhigh` for Workstream C. The verifier rung is at least as strong as every card's final implementation rung and is not `economy`.
- **Protected admission:** `resolved_model=claude-opus-5`, `resolved_effort=xhigh`, `expected_base=efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, `no_history_run_id=ac8b6b034957b8774`, `execution_owner=verifier:ac8b6b034957b8774`, `verdict_owner=verifier:ac8b6b034957b8774` — each exactly equal to the direct record below, whose code-owned `issued_at` `2026-09-07T19:01:34.479Z` equals its `admission_started_at`. Produced by `python3 tools/protected_runtime_record.py --runtime claude --native <this run's record> --state <state.json>` (exit 0) and re-validated with `--validate` (exit 0, `valid`).
- **Round evidence collection:** the round produced its collection before this launch; this verifier re-derived it rather than trusting it. `python3 tools/round_evidence.py collect --root . --guide docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md --wave 1 --capture <a1..a4>/capture-writer.json --capture capture-integration.json --capture capture-report-writer.json --admitted-head efd475f5f1ac58fe4392849b23fdcd34d5ff0669` — exit 0, and byte-identical to the round's own `collected2.json` (`sha256 df13b2bb731935b762bcd49bb2b2f2db0ce410ed2e63270d0059e613e8423d3a` on both). `python3 tools/round_evidence.py admitted-state --root . --collected <collected2.json> --probe --head efd475f5f1ac58fe4392849b23fdcd34d5ff0669` — exit 0. The admitted HEAD is `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, which is this checkout's HEAD.
- **Routing receipt:** source — the two exact paths above. Open set read with `python3 references/finding_guard.py open --root .` (144 open at HEAD; the 36 subjects of this guide all in state `verification open`) and `python3 references/finding_guard.py check --root . --base HEAD` (exit 0, 1,115 findings, 1,183 cards, 144 open, 957 artifacts in scope, 957 Git-visible, 0 changed since the base). Route: independent verification / `final`, Claude harness, authority `direct fresh protected verifier`, capability `preflight_launch` satisfied through the launch call's own accepted `model`/`effort` pair, rung `claude-opus-5` / `xhigh`. Expected base `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`; started HEAD `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`; `recovered_head == head == expected_base`, `head_tree == index_tree == fc60d50f59e6a33e4a91ff3482bbc8996528eaf3`. Workspace: the physical checkout `/Users/botmateusz/workspaces/claude/claude-skills` for reading, one managed detached probe worktree for every mutation. Execution owner `verifier:ac8b6b034957b8774`; verdict owner `verifier:ac8b6b034957b8774`; neither is any of the six admitted writers. Fallback: none taken. Escalation: none.
- **Cost vector:** this run's own native record carries 514 records (39 assistant), 143 tool uses, first record `2026-09-07T19:01:31.995Z`; runtime token and spend totals are `unavailable` from this harness, and the last assistant record's usage block reads `input_tokens 2`, `cache_creation_input_tokens 2227`, `cache_read_input_tokens 342398`, `output_tokens 3`. Prompt/context bytes: 6,299 B — this verifier's whole launch brief, the only prompt text it was given, measured from its own native record; the record file itself is 1,224,658 B. Wall clock to this report: about 45 min. Local counts: 1 whole-tree gate run (309.7 s), 5 standalone module runs, 37 card readings executed by hand, 1 managed probe batch of 21 probes (460.4 s, 27 command actions, 6 baselines measured and 15 inherited), 2 global audits, 4 lint/type/shell gates, 5 coverage floors. Coordination: 0 sub-agents launched, 0 retries, 0 handoffs.
- **Managed-probe capacity evidence:** limits `--max-live-owners 1`, `--max-managed-bytes 3000000000`, `--min-free-bytes 1000000000`. Conservative estimate 37,048,320 allocated / 33,787,020 logical bytes; method: `git ls-tree` blob sizes rounded to the 4,096-byte allocation unit plus directory and `.git` overhead, line-ending expansion `False`, CRLF worst case applied to 0 paths, `$Id$` worst case applied to 0 paths, `working-tree-encoding` worst case applied to 0 paths, 0 declared checkout filters neutralized, sparse checkout `False`, 0 submodules, plus live declared spec bytes and parent directories. Observed managed bytes before 0 allocated / 0 logical, after 36,548,608 allocated / 33,838,277 logical; free bytes before 9,257,857,024, after 9,220,288,512. Live owners before `[]`, after `[verifier:ac8b6b034957b8774]` — concurrency 1, never above the limit. `admitted: true`, `refusal_reason: null`; result: 21 of 21 probes started, 0 skipped, 0 failed child attempts, 21 restorations verified, no fail-stop. Platform: Darwin 24.6.0, so the macOS-only managed-probe route is admitted rather than refused before allocation.
- **Managed-probe owner closeout:** `verifier:ac8b6b034957b8774` — `{"clean": true, "lease_absent": true, "owner": "verifier:ac8b6b034957b8774", "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-b3fd6dc2a7340a4b3634b3a68011bdec", "path_absent": true, "proof_error": null, "registration_absent": true}`
- **Source-integrity evidence:** measured before and after the probe batch and identical on both sides — HEAD `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`; `git rev-parse HEAD^{tree}` and `git write-tree` both `fc60d50f59e6a33e4a91ff3482bbc8996528eaf3`, so the index equalled the head tree throughout and nothing was staged while any probe ran; tracked bytes 33,775,721; `git status --porcelain` 1 line and `--untracked-files=all` 1 line, that one line being this verification's own ephemeral probe spec `.verify-probe-specs/verify-2110-round15.json`, which was removed after the batch and before this report was staged; 141 refs; local Git configuration digest `27d3e06bc3a3e94fd0973382fc8ffc79474325c8d94206cf7b64fe54f23be4f0`; 47 entries in `git worktree list`, unchanged. No shared Git administration was touched and no private object store exists.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` → exit 0, `managed_path_count: 0`, `managed_registered_count: 0`, `allocated_bytes: 0`, `logical_bytes: 0`, `rows: []`, `violations: []`, `private_object_stores: []`, `duplicate_owners: []`, `registry_path_divergence: []`.

## Protected independent admission

```json
{"admission_started_at":"2026-09-07T19:01:34.479Z","admitted_writer_rows":[{"final_head":"07422f716335f42ace7a523c72068d04407a67c4","joined_at":"2026-09-07T18:05:32.463941+00:00","owner":"a4719031fd39761d1","terminal_receipt":{"actual_changed_paths":["impl-guide/SKILL.md","references/review-lifecycle.md","tests/test_runtime_execution_contract.py"],"cards":["IMPL-19","IMPL-20","IMPL-21","IMPL-22","IMPL-23","IMPL-24","IMPL-25","IMPL-26","IMPL-27"],"collector_status":"normal","expected_base":"1e5cf07110d0400a0fadd2d23645be7f738ff8e0","final_head":"07422f716335f42ace7a523c72068d04407a67c4","owner":"a4719031fd39761d1","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"c45b167c1388835bf7f9792077b8d23be7407b88","joined_at":"2026-09-07T18:05:31.230908+00:00","owner":"a596957f357350d39","terminal_receipt":{"actual_changed_paths":["references/runtime-execution.md","tests/test_round_evidence.py","tools/round_evidence.py"],"cards":["IMPL-10","IMPL-11","IMPL-12","IMPL-13","IMPL-14","IMPL-15","IMPL-16","IMPL-17","IMPL-18"],"collector_status":"normal","expected_base":"1e5cf07110d0400a0fadd2d23645be7f738ff8e0","final_head":"c45b167c1388835bf7f9792077b8d23be7407b88","owner":"a596957f357350d39","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"3b93813ef54f9234ebfa2cd890231e46707fd949","joined_at":"2026-09-07T18:05:30.082431+00:00","owner":"a7e001e6e2f326b5e","terminal_receipt":{"actual_changed_paths":["references/continuous-mode.md","review-cycle/SKILL.md","tests/test_continuous_mode_contract.py"],"cards":["IMPL-1","IMPL-2","IMPL-3","IMPL-4","IMPL-5","IMPL-6","IMPL-7","IMPL-8","IMPL-9"],"collector_status":"normal","expected_base":"1e5cf07110d0400a0fadd2d23645be7f738ff8e0","final_head":"3b93813ef54f9234ebfa2cd890231e46707fd949","owner":"a7e001e6e2f326b5e","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"fcbe1006fbbaed789e98dd35f81c9a88e752523e","joined_at":"2026-09-07T18:05:33.651485+00:00","owner":"ac12a4a4a6e898791","terminal_receipt":{"actual_changed_paths":["references/finding_guard.py","tests/test_finding_guard.py"],"cards":["IMPL-28","IMPL-29","IMPL-30","IMPL-31","IMPL-32","IMPL-33","IMPL-34","IMPL-35","IMPL-36"],"collector_status":"normal","expected_base":"1e5cf07110d0400a0fadd2d23645be7f738ff8e0","final_head":"fcbe1006fbbaed789e98dd35f81c9a88e752523e","owner":"ac12a4a4a6e898791","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"1f0d5fa00775078f0256ea7cf2b16aa54cbabafe","joined_at":"2026-09-07T18:35:51.871789+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","review-cycle/SKILL.md","tests/fixtures/skill-behaviour/context-budget.json","tests/test_continuous_mode_contract.py","tests/test_skill_behaviour.py"],"cards":[],"collector_status":"normal","expected_base":"6a4c8876e4e7d7e6b7d67c60514950c589622201","final_head":"1f0d5fa00775078f0256ea7cf2b16aa54cbabafe","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"efd475f5f1ac58fe4392849b23fdcd34d5ff0669","joined_at":"2026-09-07T19:00:50.258721+00:00","owner":"orchestrator:report","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-impl-report-20260907-2044.md","docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2057.md"],"cards":[],"collector_status":"normal","expected_base":"1f0d5fa00775078f0256ea7cf2b16aa54cbabafe","final_head":"efd475f5f1ac58fe4392849b23fdcd34d5ff0669","owner":"orchestrator:report","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["a4719031fd39761d1","a596957f357350d39","a7e001e6e2f326b5e","ac12a4a4a6e898791","orchestrator:integration","orchestrator:report"],"execution_owner":"verifier:ac8b6b034957b8774","expected_base":"efd475f5f1ac58fe4392849b23fdcd34d5ff0669","issued_at":"2026-09-07T19:01:34.479Z","no_history_run_id":"ac8b6b034957b8774","verdict_owner":"verifier:ac8b6b034957b8774"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 36 |
| ✅ Implemented | 36 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 180 |
| DoD points met | 180 (100%) |
| Tests required | 36 |
| Tests existing | 36 (100%) |
| Tests passing | 3145 / 3145 |
| Falsifiability samples recorded | 36 of 36 walked cards |
| Branch coverage (changed files) | `references/finding_guard.py` 93% against a 91% floor; `tools/*` 86% against 83%; `references/scratch_workspace.py` 88% against 83%; `references/review-cycle-phase-contract.py` 87% against 85%; `references/learning_report_guard.py` 98% against 95% |
| Mutation score (changed files) | N/A — no mutation tool is configured; 21 managed revert probes were run instead and all 21 matched |
| New findings (holistic audit) | 2 |

## Completion score: 100%

Calculate: (36 * 1.0 + 0 * 0.5) / (36 - 0) * 100 = 100%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-1` | verified | new work. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'tools_shipped': 19, 'tools_review_cycle_names': 19, 'skill_states_which_tool_owns_each_step': True, 'control_skill_read': True}` — at target against the guide's `Value at emission` `{'tools_shipped': 19, 'tools_review_cycle_names': 1, 'skill_states_which_tool_owns_each_step': False, 'control_skill_read': True}`. `python3 -m unittest tests.test_continuous_mode_contract` exit 0 (`Ran 48 tests in 0.397s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0; falsified by `VPROBE-01`, `VPROBE-02`, `VPROBE-03`, `VPROBE-04`, `VPROBE-05`, all `match` |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-2` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'npm_commands_in_the_published_block': 0, 'block_names_node_22': False, 'control_block_read': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-3` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'package_reference_names_the_split_repository': True, 'impl_guide_keeps_the_package_route': True, 'control_reference_read': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-4` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'lifecycle_says_a_non_executing_reading_is_a_refusal': True, 'a_reader_refuses_a_non_executing_value_cell': True, 'control_reference_read': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-5` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'violating_rows': 15, 'discharged_by_name': True, 'recorded_discharges': 1}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-6` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'contract_describes_a_sibling_closed_repair_card': True, 'start_impl_describes_it': True, 'admitted_state_accepts_more_than_one_collection': True, 'control_section_read': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-7` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'step_four_states_a_removal_relation': True, 'reader_derives_a_removal_relation': True, 'control_section_read': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-8` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'stage_row_kwargs': ['stages', 'guide', 'implementation', 'verification', 'outcome'], 'takes_a_note_column': False, 'derives_cells_from_the_header': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-9` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'effects_row_cells': 3, 'source_row_present': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` | verified | new work. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'collect_has_a_diagnose_mode': True, 'refusal_names_a_repair': True, 'a_guide_time_dry_run_exists': True, 'functions_read': 24}` — at target against the guide's `Value at emission` `{'collect_has_a_diagnose_mode': False, 'refusal_names_a_repair': False, 'a_guide_time_dry_run_exists': False, 'functions_read': 17}`. `python3 -m unittest tests.test_round_evidence` exit 0 (`Ran 50 tests in 36.246s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0; falsified by `VPROBE-06`, `VPROBE-07`, `VPROBE-08`, `VPROBE-09`, `VPROBE-10`, `VPROBE-11`, `VPROBE-12`, `VPROBE-13`, all `match` |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-11` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'target_exemptions': 0, 'exempt_names': [], 'target_bytes': 48000, 'hard_cap_bytes': 50000, 'largest_non_exempt': (45683, 'impl-guide/SKILL.md'), 'headroom_of_the_binding_skill': 2317}` — identical to the guide's recorded target, except the corpus/host keys named in `## Per-card verification`. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-12` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'wave_driver_exists': True, 'start_impl_names_the_wave_driver': True, 'control_round_close_tool_exists': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-13` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'skill_states_the_line_anchored_last_occurrence_rule': True, 'reader_anchors_the_plan_section': True, 'control_skill_read': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-14` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'exists': False, 'bytes': 0, 'referrers': 7, 'tracked_files_swept': 1306}` — identical to the guide's recorded target, except the corpus/host keys named in `## Per-card verification`. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-15` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'report_command_validates_facts_before_writing': True, 'report_command_can_overwrite_its_own_output': False, 'a_refused_gate_unstages_what_it_staged': True, 'functions_read': 37}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-16` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'harness_worktrees': 39, 'kilobytes': 1786424, 'reclaim_has_a_second_proof': True}` — identical to the guide's recorded target, except the corpus/host keys named in `## Per-card verification`. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-17` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `20` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-18` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'effects_row_cells': 3, 'source_row_present': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-19` | verified | new work. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'impl_guide_documents_the_re_carding_route': True, 'lifecycle_states_a_record_only_closure': True, 'a_reader_pins_it': True, 'control_skill_read': True}` — at target against the guide's `Value at emission` `{'impl_guide_documents_the_re_carding_route': False, 'lifecycle_states_a_record_only_closure': False, 'a_reader_pins_it': False, 'control_skill_read': True}`. `python3 -m unittest tests.test_runtime_execution_contract` exit 0 (`Ran 259 tests in 10.882s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0; falsified by `VPROBE-14`, `VPROBE-15`, `VPROBE-16`, all `match` |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-20` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'tracked_files_under_design_prototype': 0, 'readme_names_the_split_repository': True, 'control_readme_read': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-21` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'context_budget_families': ['delivery', 'experience', 'memory', 'review'], 'family_skill_counts': {'delivery': 10, 'experience': 4, 'memory': 5, 'review': 7}, 'design_ceiling_bytes': None}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-22` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'step_four_states_new_files_before_any_existence_filter': True, 'a_reader_checks_a_required_new_path': True, 'control_skill_read': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-23` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'headline': '0 collisions', 'collision_lines': 0, 'exit': 0}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-24` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'harness_worktrees': 39, 'kilobytes': 1786424, 'wave_driver_reclaims': True}` — identical to the guide's recorded target, except the corpus/host keys named in `## Per-card verification`. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-25` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'step_four_states_the_removal_union': True, 'a_reader_checks_a_required_removal_path': True, 'control_skill_read': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-26` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'installer_enumerates_the_agent_directory_for_stale_links': True, 'loops_found': ['  for entry in "$agent_dir"/*; do  # scan AGENT_DIR for retired skill links'], 'installer_reports_what_it_pruned': True, 'a_reader_pins_the_prune': True, 'control_installer_read': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-27` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'effects_row_cells': 3, 'source_row_present': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-28` | verified | new work. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'analyze_seconds': 7.9, 'parses_across_processes': True, 'artifacts': 957}` — at target against the guide's `Value at emission` `{'analyze_seconds': 12.8, 'parses_across_processes': False, 'artifacts': 954}`. `python3 -m unittest tests.test_finding_guard` exit 0 (`Ran 133 tests in 121.144s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0; falsified by `VPROBE-17`, `VPROBE-18`, `VPROBE-19`, `VPROBE-20`, `VPROBE-21`, all `match` |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-29` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'test_modules_resolving_a_design_prototype_path': 1, 'names': ['test_skill_behaviour.py'], 'total_test_files': 60}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-30` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'workflow_lines_naming_the_directory': 0, 'dependabot_lines_naming_the_directory': 0, 'control_workflow_read': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-31` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'a_reader_refuses_the_three_digit_shape': True, 'a_single_minting_helper_exists': True, 'minting_helpers': ['test_falsifiable_card_contract.py'], 'lifecycle_artifacts_carrying_a_three_digit_op_ref': 4, 'readers_swept': 76, 'artifacts_swept': 951}` — identical to the guide's recorded target, except the corpus/host keys named in `## Per-card verification`. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-32` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'operator_brief_states_the_two_commit_route': True, 'staged_gate_names_the_documentation_path_disposition': True, 'control_section_read': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-33` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'transcripts': 966, 'containing_the_bare_json_key': 0, 'containing_the_escaped_json_key': 238, 'containing_the_schema_name': 289}` — identical to the guide's recorded target, except the corpus/host keys named in `## Per-card verification`. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-34` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'guides_at_a_recorded_ceiling': 3, 'total_recorded_defects': 60, 'guide_gate_runs_the_reader': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-35` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'reads_the_live_tree_version': True, 'reads_the_reports_own_commit': True, 'tree_version': '14.0.0'}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-36` | verified | record-only re-card, zero bytes changed. Reading re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'effects_row_cells': 3, 'source_row_present': True}` — identical to the guide's recorded target. `python3 -m unittest tests.test_version_consistency` exit 0 (`Ran 32 tests in 0.364s OK`); whole tree `Ran 3145 tests in 309.7s across 56 modules (0 failed)` exit 0 |

Use exactly one row per guide card. All 36 rows are `verified`: each card's Definition of Done is that its
own reading returns its target, and this verifier executed all 36 readings itself rather than reading the
implementation report's copies of them.

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-impl-report-20260907-2044.md`
- Previous verification-chain head: `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2057.md`
- New head: `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md`
- Attempted set: `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-1`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-2`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-3`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-4`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-5`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-6`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-7`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-8`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-9`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-11`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-12`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-13`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-14`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-15`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-16`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-17`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-18`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-19`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-20`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-21`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-22`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-23`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-24`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-25`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-26`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-27`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-28`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-29`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-30`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-31`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-32`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-33`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-34`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-35`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-36`
- Re-measured set: all 36 cards. The previous head is a pre-admission `BLOCKED` abstention that recorded `not checked` for every card and closed nothing, so no card had an earlier `verified` outcome to abstain from and this is the guide's first semantic pass.
- Cumulative verified set: all 36 cards named above; nothing is `partial`, `failed`, `blocked` or `not checked`.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VPROBE-01` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-1` | `review-cycle/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InwgU3RlcCBvZiBhIHJvdW5kIHwgUGVyZm9ybWVyIHwiLCJvbGQiOiJ8IFN0ZXAgb2YgYSByb3VuZCB8IFBlcmZvcm1lZCBieSB8IiwidGFyZ2V0IjoicmV2aWV3LWN5Y2xlL1NLSUxMLm1kIn0` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_every_step_names_a_tool_an_operator_act_or_its_open_finding` |
| `VPROBE-02` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-1` | `review-cycle/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InwgbWVhc3VyZSBhIGNhcmQncyByZXZlcnQgcHJvYmUgfCBgPHJlc29sdmVkLXRvb2xraXQ-L3Rvb2xzL3Byb2JlX3J1bm5lcl92Mi5weWAgfCIsIm9sZCI6InwgbWVhc3VyZSBhIGNhcmQncyByZXZlcnQgcHJvYmUgfCBgPHJlc29sdmVkLXRvb2xraXQ-L3Rvb2xzL3Byb2JlX3J1bm5lci5weWAgfCIsInRhcmdldCI6InJldmlldy1jeWNsZS9TS0lMTC5tZCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_a_step_naming_a_module_that_does_not_exist_is_named`, `test_a_tool_whose_step_is_removed_is_named`, `test_every_shipped_tool_is_claimed_by_a_step`, `test_every_step_names_a_tool_an_operator_act_or_its_open_finding` |
| `VPROBE-03` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-1` | `review-cycle/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InwgcmVuZGVyIHRoZSBlaWdodC1maWVsZCBjb21wYWN0IHByb2plY3Rpb24gfCBgPHJlc29sdmVkLXRvb2xraXQ-L3Rvb2xzL2R1cmFibGVfcHJvamVjdGlvbi5weWAgIHwiLCJvbGQiOiJ8IHJlbmRlciB0aGUgZWlnaHQtZmllbGQgY29tcGFjdCBwcm9qZWN0aW9uIHwgYDxyZXNvbHZlZC10b29sa2l0Pi90b29scy9kdXJhYmxlX3Byb2plY3Rpb24ucHlgIHwiLCJ0YXJnZXQiOiJyZXZpZXctY3ljbGUvU0tJTEwubWQifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_a_performer_cell_that_is_prose_is_named` |
| `VPROBE-04` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-1` | `review-cycle/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InwgcGFjayBhIGd1aWRlJ3MgY2FyZHMgaW50byBhZ2VudHMgYW5kIHdhdmVzIHwgdW5vd25lZCDigJQgYGRvY3MvYXVkaXRzL29wZXJhdG9yLWZpbmRpbmdzLTIwMjYwOTA3LTE5MTAtcm91bmQtMTUtcGFja2FnZS5tZCNPUC0wMWAgIHwiLCJvbGQiOiJ8IHBhY2sgYSBndWlkZSdzIGNhcmRzIGludG8gYWdlbnRzIGFuZCB3YXZlcyB8IHVub3duZWQg4oCUIGBkb2NzL2F1ZGl0cy9vcGVyYXRvci1maW5kaW5ncy0yMDI2MDkwNy0xOTEwLXJvdW5kLTE1LXBhY2thZ2UubWQjT1AtMDFgIHwiLCJ0YXJnZXQiOiJyZXZpZXctY3ljbGUvU0tJTEwubWQifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_an_unowned_step_citing_no_live_report_is_named` |
| `VPROBE-05` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-1` | `review-cycle/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InwgY29uZmlybSBhIHByb3Bvc2VkIGRlY2lzaW9uIHJvdyB8IG9wZXJhdG9yIGFjdCDigJQgb25seSBhbiBvcGVyYXRvci1jb25maXJtZWQgcm93IGNsb3NlcyBhIGZpbmRpbmcgIHwiLCJvbGQiOiJ8IGNvbmZpcm0gYSBwcm9wb3NlZCBkZWNpc2lvbiByb3cgfCBvcGVyYXRvciBhY3Qg4oCUIG9ubHkgYW4gb3BlcmF0b3ItY29uZmlybWVkIHJvdyBjbG9zZXMgYSBmaW5kaW5nIHwiLCJ0YXJnZXQiOiJyZXZpZXctY3ljbGUvU0tJTEwubWQifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_a_reason_for_a_step_the_table_dropped_is_named`, `test_an_operator_act_stripped_of_its_reason_is_named` |
| `VPROBE-06` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IkRJQUdOT1NJU19TQ0hFTUEgPSBcImNvbGxlY3Qtb3duZXJzaGlwLWRpYWdub3Npcy12MlwiIiwib2xkIjoiRElBR05PU0lTX1NDSEVNQSA9IFwiY29sbGVjdC1vd25lcnNoaXAtZGlhZ25vc2lzLXYxXCIiLCJ0YXJnZXQiOiJ0b29scy9yb3VuZF9ldmlkZW5jZS5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_an_ownership_refusal_carries_the_repair_that_would_admit_the_bytes` |
| `VPROBE-07` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGVsc2UgXCJ0aGUgYCMjIyMgU2NvcGVgIG9mIHRoZSByZXNwb25zaWJsZSBjYXJkXCIiLCJvbGQiOiIgICAgICAgICAgICBlbHNlIFwidGhlIGAjIyMjIFNjb3BlYCBvZiB0aGUgY2FyZCB3aG9zZSBpbnN0cnVjdGlvbiByZXF1aXJlcyBpdFwiIiwidGFyZ2V0IjoidG9vbHMvcm91bmRfZXZpZGVuY2UucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_a_path_no_card_names_still_gets_an_edit_naming_the_agent_line` |
| `VPROBE-08` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIHtcInBhdGhcIjogcGF0aCwgXCJjYXJkc19uYW1pbmdfaXRcIjogbmFtaW5nLCBcImVkaXRcIjogZWRpdHNbLTFdfSIsIm9sZCI6IiAgICAgICAgICAgIHtcInBhdGhcIjogcGF0aCwgXCJjYXJkc19uYW1pbmdfaXRcIjogbmFtaW5nLCBcIm1pbmltYWxfZWRpdFwiOiBlZGl0c1stMV19IiwidGFyZ2V0IjoidG9vbHMvcm91bmRfZXZpZGVuY2UucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_a_path_no_card_names_still_gets_an_edit_naming_the_agent_line`, `test_an_ownership_refusal_carries_the_repair_that_would_admit_the_bytes`, `test_diagnose_emits_the_record_and_never_admits_the_refused_bytes` |
| `VPROBE-09` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBmb3IgbGluZSBpbiBTQ09QRV9GSUxFUy5maW5kYWxsKHNjb3BlLmdyb3VwKDEpKVs6MV06Iiwib2xkIjoiICAgIGZvciBsaW5lIGluIFNDT1BFX0ZJTEVTLmZpbmRhbGwoc2NvcGUuZ3JvdXAoMSkpOiIsInRhcmdldCI6InRvb2xzL3JvdW5kX2V2aWRlbmNlLnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_the_dry_run_admits_a_directory_boundary_and_reads_new_files` |
| `VPROBE-10` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICAgICAgXCJldmVyeSByZXF1aXJlZCBwYXRoXCIsIiwib2xkIjoiICAgICAgICAgICAgICAgICAgICBcImV2ZXJ5IHBhdGggaXRzIGNhcmRzIHJlcXVpcmVcIiwiLCJ0YXJnZXQiOiJ0b29scy9yb3VuZF9ldmlkZW5jZS5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_the_dry_run_cli_exits_on_the_guide_rather_than_on_the_round` |
| `VPROBE-11` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBjZWxscy5hcHBlbmQob2JzZXJ2ZWRfYWdhaW5zdC5zdHJpcCgpLnVwcGVyKCkpIiwib2xkIjoiICAgIGNlbGxzLmFwcGVuZChvYnNlcnZlZF9hZ2FpbnN0LnN0cmlwKCkpIiwidGFyZ2V0IjoidG9vbHMvcm91bmRfZXZpZGVuY2UucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_an_admission_refusal_appends_one_complete_failure_row` |
| `VPROBE-12` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBhbnkoXCJ8fFwiIGluIGNlbGwgZm9yIGNlbGwgaW4gY2VsbHMpOiIsIm9sZCI6IiAgICBpZiBhbnkoXCJ8XCIgaW4gY2VsbCBmb3IgY2VsbCBpbiBjZWxscyk6IiwidGFyZ2V0IjoidG9vbHMvcm91bmRfZXZpZGVuY2UucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_a_failure_entry_that_cannot_name_all_its_fields_is_not_written` |
| `VPROBE-13` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiMjIEFkbWlzc2lvbiByZWZ1c2FsIGRpYWdub3N0aWNzIiwib2xkIjoiIyMgQWRtaXNzaW9uIHJlZnVzYWwgZGlhZ25vc2lzIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9ydW50aW1lLWV4ZWN1dGlvbi5tZCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_the_reference_states_all_three_arms_of_the_refusal_contract` |
| `VPROBE-14` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-19` | `impl-guide/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiMjIyBCbG9ja2VkLXJvdW5kIHJlLWNhcmRpbmcgcm91dGUiLCJvbGQiOiIjIyMgQmxvY2tlZC1yb3VuZCByZS1jYXJkaW5nIHJvdXRlIChvbmx5IHdoZW4gdGhlIHByaW9yIHJvdW5kJ3MgdmVyaWZpY2F0aW9uIHdhcyBibG9ja2VkKSIsInRhcmdldCI6ImltcGwtZ3VpZGUvU0tJTEwubWQifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_impl_guide_documents_the_blocked_round_re_carding_route` |
| `VPROBE-15` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-19` | `impl-guide/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiMjIyBCbG9ja2VkLXJvdW5kIHJlLWNhcmRpbmcgcm91dGUgKG9ubHkgd2hlbiB0aGUgcHJpb3Igcm91bmQncyB2ZXJpZmljYXRpb24gd2FzIGJsb2NrZWQpXG5cbiMjIyBCbG9ja2VkLXJvdW5kIHJlLWNhcmRpbmcgcm91dGUgKG9ubHkgd2hlbiB0aGUgcHJpb3Igcm91bmQncyB2ZXJpZmljYXRpb24gd2FzIGJsb2NrZWQpXG4iLCJvbGQiOiIjIyMgQmxvY2tlZC1yb3VuZCByZS1jYXJkaW5nIHJvdXRlIChvbmx5IHdoZW4gdGhlIHByaW9yIHJvdW5kJ3MgdmVyaWZpY2F0aW9uIHdhcyBibG9ja2VkKVxuIiwidGFyZ2V0IjoiaW1wbC1ndWlkZS9TS0lMTC5tZCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_impl_guide_documents_the_blocked_round_re_carding_route` |
| `VPROBE-16` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-19` | `references/review-lifecycle.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IkEgcmVjb3JkLW9ubHkgcmUtY2FyZCBjbG9zZXMgaXRzIGZpbmRpbmcgb24gdGhlIHJlLXJlYWQsIG5vdCBvbiBuZXcgYnl0ZXM6Iiwib2xkIjoiQSByZWNvcmQtb25seSByZS1jYXJkIGNsb3NlcyBpdHMgZmluZGluZyBvbiB0aGUgcmVhZGluZywgbm90IG9uIG5ldyBieXRlczoiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1saWZlY3ljbGUubWQifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_lifecycle_states_a_record_only_re_card_closes_on_the_reading` |
| `VPROBE-17` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-28` | `references/finding_guard.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Il9QQVJBTExFTF9QQVJTRV9NSU5JTVVNID0gNjAwIiwib2xkIjoiX1BBUkFMTEVMX1BBUlNFX01JTklNVU0gPSA2NCIsInRhcmdldCI6InJlZmVyZW5jZXMvZmluZGluZ19ndWFyZC5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_the_pool_route_and_the_serial_route_return_the_same_parse` |
| `VPROBE-18` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-28` | `references/finding_guard.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICAgICAgICAgIGFyZ3VtZW50c1sxOl0sXG4gICAgICAgICAgICAgICAgICAgICAgICBjaHVua3NpemU9bWF4KDEsIGxlbihhcmd1bWVudHMpIC8vICh3b3JrZXJzICogNCkpLCIsIm9sZCI6IiAgICAgICAgICAgICAgICAgICAgICAgIGFyZ3VtZW50cyxcbiAgICAgICAgICAgICAgICAgICAgICAgIGNodW5rc2l6ZT1tYXgoMSwgbGVuKGFyZ3VtZW50cykgLy8gKHdvcmtlcnMgKiA0KSksIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9maW5kaW5nX2d1YXJkLnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_the_pool_route_and_the_serial_route_return_the_same_parse` |
| `VPROBE-19` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-28` | `references/finding_guard.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBhcmd1bWVudHMgPSBbKHN0cihyb290KSwgc3RyKHBhdGgpKSBmb3IgcGF0aCBpbiBkaXNjb3ZlcmVkXVsxOl0iLCJvbGQiOiIgICAgYXJndW1lbnRzID0gWyhzdHIocm9vdCksIHN0cihwYXRoKSkgZm9yIHBhdGggaW4gZGlzY292ZXJlZF0iLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL2ZpbmRpbmdfZ3VhcmQucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_a_pool_child_never_opens_a_pool_of_its_own`, `test_a_pool_that_cannot_start_falls_back_to_the_whole_serial_parse`, `test_the_pool_route_and_the_serial_route_return_the_same_parse` |
| `VPROBE-20` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-28` | `references/finding_guard.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgZXhjZXB0IChSdW50aW1lRXJyb3IsIEJyb2tlblByb2Nlc3NQb29sKToiLCJvbGQiOiIgICAgICAgIGV4Y2VwdCAoT1NFcnJvciwgUnVudGltZUVycm9yLCBCcm9rZW5Qcm9jZXNzUG9vbCk6IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9maW5kaW5nX2d1YXJkLnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_a_pool_that_cannot_start_falls_back_to_the_whole_serial_parse` |
| `VPROBE-21` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-28` | `references/finding_guard.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBfX25hbWVfXyA9PSBcIl9fbWFpbl9fXCI6XG4gICAgICAgIHJldHVybiBUcnVlXG4gICAgcmV0dXJuIFRydWVcbiAgICBwYXJlbnRfbmFtZSwgXywgY2hpbGRfbmFtZSA9IF9fbmFtZV9fLnJwYXJ0aXRpb24oXCIuXCIpIiwib2xkIjoiICAgIGlmIF9fbmFtZV9fID09IFwiX19tYWluX19cIjpcbiAgICAgICAgcmV0dXJuIFRydWVcbiAgICBwYXJlbnRfbmFtZSwgXywgY2hpbGRfbmFtZSA9IF9fbmFtZV9fLnJwYXJ0aXRpb24oXCIuXCIpIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9maW5kaW5nX2d1YXJkLnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref efd475f5f1ac58fe4392849b23fdcd34d5ff0669 --owner verifier:ac8b6b034957b8774 --spec .verify-probe-specs/verify-2110-round15.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | match | `test_the_fan_out_refuses_a_module_name_a_child_cannot_import` |

All 21 rows were produced by the single `run-probes` invocation above, against the pinned 40-character
commit `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` in one managed detached worktree owned by `verifier:ac8b6b034957b8774`. `Reddened` is
this run's measured baseline set difference, not the spec's predicted set; every row's measured set equalled
its prediction, which is what `match` records. Every payload is the canonical unpadded base64url of the
`after`/`before`/`new`/`old`/`target` object, so each row's exact mutation is recoverable from this table
alone — the ephemeral spec file the command names was removed after the batch. 21 restorations verified,
0 resets failed, no fail-stop, no green control declared. Staged inputs: this report is the only path this
verification stages; the tree was clean and the index equalled the head tree throughout the batch.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-1` | 18 | 5 — #1 `test_every_step_names_a_tool_an_operator_act_or_its_open_finding:1125`, #5 `test_a_step_naming_a_module_that_does_not_exist_is_named:1157`, #9 `test_a_performer_cell_that_is_prose_is_named:1173`, #13 `test_an_unowned_step_citing_no_live_report_is_named:1204`, #17 `test_a_reason_for_a_step_the_table_dropped_is_named:1232` | `VPROBE-01` `review-cycle/SKILL.md`; `VPROBE-02` `review-cycle/SKILL.md`; `VPROBE-03` `review-cycle/SKILL.md`; `VPROBE-04` `review-cycle/SKILL.md`; `VPROBE-05` `review-cycle/SKILL.md` — byte-exact payloads in `## Probe results` | `test_a_performer_cell_that_is_prose_is_named`, `test_a_reason_for_a_step_the_table_dropped_is_named`, `test_a_step_naming_a_module_that_does_not_exist_is_named`, `test_a_tool_whose_step_is_removed_is_named`, `test_an_operator_act_stripped_of_its_reason_is_named`, `test_an_unowned_step_citing_no_live_report_is_named`, `test_every_shipped_tool_is_claimed_by_a_step`, `test_every_step_names_a_tool_an_operator_act_or_its_open_finding` | byte-identical, 21 of 21 restorations verified by the runner |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-2` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-3` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-4` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-5` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-6` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-7` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-8` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-9` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` | 51 | 8 — #1 `ownership_refusal:1252` (the helper both refusal tests raise through), #8 `test_a_path_no_card_names_still_gets_an_edit_naming_the_agent_line:1306`, #15 `test_diagnose_emits_the_record_and_never_admits_the_refused_bytes:1351`, #22 `test_the_dry_run_admits_a_directory_boundary_and_reads_new_files:1376`, #29 `test_the_dry_run_cli_exits_on_the_guide_rather_than_on_the_round:1402`, #36 `test_an_admission_refusal_appends_one_complete_failure_row:1444`, #43 `test_a_failure_entry_that_cannot_name_all_its_fields_is_not_written:1501`, #50 `test_the_reference_states_all_three_arms_of_the_refusal_contract:1561` | `VPROBE-06` `tools/round_evidence.py`; `VPROBE-07` `tools/round_evidence.py`; `VPROBE-08` `tools/round_evidence.py`; `VPROBE-09` `tools/round_evidence.py`; `VPROBE-10` `tools/round_evidence.py`; `VPROBE-11` `tools/round_evidence.py`; `VPROBE-12` `tools/round_evidence.py`; `VPROBE-13` `references/runtime-execution.md` — byte-exact payloads in `## Probe results` | `test_a_failure_entry_that_cannot_name_all_its_fields_is_not_written`, `test_a_path_no_card_names_still_gets_an_edit_naming_the_agent_line`, `test_an_admission_refusal_appends_one_complete_failure_row`, `test_an_ownership_refusal_carries_the_repair_that_would_admit_the_bytes`, `test_diagnose_emits_the_record_and_never_admits_the_refused_bytes`, `test_the_dry_run_admits_a_directory_boundary_and_reads_new_files`, `test_the_dry_run_cli_exits_on_the_guide_rather_than_on_the_round`, `test_the_reference_states_all_three_arms_of_the_refusal_contract` | byte-identical, 21 of 21 restorations verified by the runner |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-11` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-12` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-13` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-14` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-15` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-16` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-17` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-18` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-19` | 6 | 3 — #1 `test_impl_guide_documents_the_blocked_round_re_carding_route:9893`, #3 `test_impl_guide_documents_the_blocked_round_re_carding_route:9896`, #5 `test_lifecycle_states_a_record_only_re_card_closes_on_the_reading:9904` | `VPROBE-14` `impl-guide/SKILL.md`; `VPROBE-15` `impl-guide/SKILL.md`; `VPROBE-16` `references/review-lifecycle.md` — byte-exact payloads in `## Probe results` | `test_impl_guide_documents_the_blocked_round_re_carding_route`, `test_lifecycle_states_a_record_only_re_card_closes_on_the_reading` | byte-identical, 21 of 21 restorations verified by the runner |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-20` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-21` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-22` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-23` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-24` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-25` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-26` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-27` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-28` | 18 | 5 — #1 `test_the_pool_route_and_the_serial_route_return_the_same_parse:5589`, #5 `test_the_pool_route_and_the_serial_route_return_the_same_parse:5619`, #9 `test_the_pool_route_and_the_serial_route_return_the_same_parse:5627`, #13 `test_a_pool_that_cannot_start_falls_back_to_the_whole_serial_parse:5659`, #17 `test_the_fan_out_refuses_a_module_name_a_child_cannot_import:5710` | `VPROBE-17` `references/finding_guard.py`; `VPROBE-18` `references/finding_guard.py`; `VPROBE-19` `references/finding_guard.py`; `VPROBE-20` `references/finding_guard.py`; `VPROBE-21` `references/finding_guard.py` — byte-exact payloads in `## Probe results` | `test_a_pool_child_never_opens_a_pool_of_its_own`, `test_a_pool_that_cannot_start_falls_back_to_the_whole_serial_parse`, `test_the_fan_out_refuses_a_module_name_a_child_cannot_import`, `test_the_pool_route_and_the_serial_route_return_the_same_parse` | byte-identical, 21 of 21 restorations verified by the runner |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-29` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-30` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-31` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-32` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-33` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-34` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-35` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-36` | 0 | 0 — record-only re-card, zero bytes changed, so no new or changed assertion exists to mutate | — | — | — |

`S = ceil(sqrt(A))` on each card's raw new/changed assertion count, taken from `git diff -U0 1e5cf07 efd475f5f1ac58fe4392849b23fdcd34d5ff0669`
over that card's own test file: `IMPL-1` 18 -> 5, `IMPL-10` 51 -> 8, `IMPL-19` 6 -> 3, `IMPL-28` 18 -> 5, 21 in
all, and the sampled identities are evenly spaced through each card's ordered assertion list. Every sample is
one singleton probe with its own product mutation, command and predicted set — the spec declared no
`evidence_plan`, so the runner measured each probe singly and recorded `singleton (no evidence plan; raw A
unavailable)` as its formula, `G` 21 planned and 21 started, `C` 6 baselines measured with 15 inherited,
`F` 0. The 32 zeros are recorded zeros, not skipped samples: a record-only re-card changes no byte, so its
assertion count is 0 by construction and there is nothing to mutate.

---

## Per-card verification

### IMPL-1 — `review-cycle` states which tool performs each step of a round ✅

**Status:** New work delivered in `d22298f` (Workstream A) plus the integration repair `1f0d5fa`, which prefixed each performer cell with `<resolved-toolkit>/` and widened the card's reader to accept both forms; the card's own reading moved from the guide's `Value at emission` to its target and this verifier re-executed it rather than reading the implementation report's copy.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'tools_shipped': 19, 'tools_review_cycle_names': 19, 'skill_states_which_tool_owns_each_step': True, 'control_skill_read': True}`
      Guide's `Value at emission`: `{'tools_shipped': 19, 'tools_review_cycle_names': 1, 'skill_states_which_tool_owns_each_step': False, 'control_skill_read': True}` — every key the finding is about moved to its target; the reading's own declared control key is unchanged by design, and `IMPL-28`'s corpus-size key is accounted for in **Notes**.
- [x] `python3 -m unittest tests.test_continuous_mode_contract` exits 0 — run standalone by this verifier: `Ran 48 tests in 0.397s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — 18 new or changed assertions in `tests/test_continuous_mode_contract.py`, and 5 of them were falsified by product mutation (`VPROBE-01`, `VPROBE-02`, `VPROBE-03`, `VPROBE-04`, `VPROBE-05`), every one `match`
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading plus `tests.test_continuous_mode_contract` — 1/1 required, passing, and 5 of its new assertions independently reddened under mutation
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ The repair landed in the files the card's `#### Scope` names and nowhere else

**Architecture:** ✅ The change landed in `references/continuous-mode.md`, `review-cycle/SKILL.md`, `tests/test_continuous_mode_contract.py` — exactly the card's `#### Scope` and its agent line, with no path outside it.

**Notes:** the integration commit `1f0d5fa` amended `review-cycle/SKILL.md` and `tests/test_continuous_mode_contract.py`, both Workstream A paths. That is admissible only because the structurally marked integration capture claims both, and it does — `orchestrator:integration`'s receipt names all five paths of `5ffe32b` and `1f0d5fa`. The card's own reading is unaffected at 19 of 19 tools named.

---

### IMPL-2 — Record-only re-card of round-13 `OP-02` — the published gate carries no npm work ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-02`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'npm_commands_in_the_published_block': 0, 'block_names_node_22': False, 'control_block_read': True}` (guide's recorded target: `{'npm_commands_in_the_published_block': 0, 'block_names_node_22': False, 'control_block_read': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-3 — Record-only re-card of round-13 `OP-06` — the package reference names the split repository ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-06`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'package_reference_names_the_split_repository': True, 'impl_guide_keeps_the_package_route': True, 'control_reference_read': True}` (guide's recorded target: `{'package_reference_names_the_split_repository': True, 'impl_guide_keeps_the_package_route': True, 'control_reference_read': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-4 — Record-only re-card of round-13 `OP-10` — a non-executing `Value at emission` is a refusal ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-10`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'lifecycle_says_a_non_executing_reading_is_a_refusal': True, 'a_reader_refuses_a_non_executing_value_cell': True, 'control_reference_read': True}` (guide's recorded target: `{'lifecycle_says_a_non_executing_reading_is_a_refusal': True, 'a_reader_refuses_a_non_executing_value_cell': True, 'control_reference_read': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-5 — Record-only re-card of round-13 `OP-14` — the canonical probe payload rule and its named discharge ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-14`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'violating_rows': 15, 'discharged_by_name': True, 'recorded_discharges': 1}` (guide's recorded target: `{'violating_rows': 15, 'discharged_by_name': True, 'recorded_discharges': 1}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-6 — Record-only re-card of round-13 `OP-18` — a sibling-closed repair card and the cross-wave collection ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-18`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'contract_describes_a_sibling_closed_repair_card': True, 'start_impl_describes_it': True, 'admitted_state_accepts_more_than_one_collection': True, 'control_section_read': True}` (guide's recorded target: `{'contract_describes_a_sibling_closed_repair_card': True, 'start_impl_describes_it': True, 'admitted_state_accepts_more_than_one_collection': True, 'control_section_read': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-7 — Record-only re-card of round-14 `OP-02` — Step 4 derives a removal relation ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-02`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'step_four_states_a_removal_relation': True, 'reader_derives_a_removal_relation': True, 'control_section_read': True}` (guide's recorded target: `{'step_four_states_a_removal_relation': True, 'reader_derives_a_removal_relation': True, 'control_section_read': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-8 — Record-only re-card of round-14 `OP-06` — `stage-row` derives its cells from the register header ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-06`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'stage_row_kwargs': ['stages', 'guide', 'implementation', 'verification', 'outcome'], 'takes_a_note_column': False, 'derives_cells_from_the_header': True}` (guide's recorded target: `{'stage_row_kwargs': ['stages', 'guide', 'implementation', 'verification', 'outcome'], 'takes_a_note_column': False, 'derives_cells_from_the_header': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-9 — Record-only re-card of round-12 `IV-02` — the split shard's symbols resolve again ✅

**Status:** Record-only re-card of `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-02`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'effects_row_cells': 3, 'source_row_present': True}` (guide's recorded target: `{'effects_row_cells': 3, 'source_row_present': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-10 — An admission refusal carries a diagnosis, a guide-time dry run and a register entry ✅

**Status:** New work delivered in `b9975c1` (Workstream B); the card's own reading moved from the guide's `Value at emission` to its target and this verifier re-executed it rather than reading the implementation report's copy.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'collect_has_a_diagnose_mode': True, 'refusal_names_a_repair': True, 'a_guide_time_dry_run_exists': True, 'functions_read': 24}`
      Guide's `Value at emission`: `{'collect_has_a_diagnose_mode': False, 'refusal_names_a_repair': False, 'a_guide_time_dry_run_exists': False, 'functions_read': 17}` — every key the finding is about moved to its target; the reading's own declared control key is unchanged by design, and `IMPL-28`'s corpus-size key is accounted for in **Notes**.
- [x] `python3 -m unittest tests.test_round_evidence` exits 0 — run standalone by this verifier: `Ran 50 tests in 36.246s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — 51 new or changed assertions in `tools/round_evidence.py`, and 8 of them were falsified by product mutation (`VPROBE-06`, `VPROBE-07`, `VPROBE-08`, `VPROBE-09`, `VPROBE-10`, `VPROBE-11`, `VPROBE-12`, `VPROBE-13`), every one `match`
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading plus `tests.test_round_evidence` — 1/1 required, passing, and 8 of its new assertions independently reddened under mutation
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ The repair landed in the files the card's `#### Scope` names and nowhere else

**Architecture:** ✅ The change landed in `references/runtime-execution.md`, `tests/test_round_evidence.py`, `tools/round_evidence.py` — exactly the card's `#### Scope` and its agent line, with no path outside it.

**Notes:** none.

---

### IMPL-11 — Record-only re-card of round-13 `OP-04` — `TARGET_EXEMPTIONS` is empty and no exemption is stale ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-04`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'target_exemptions': 0, 'exempt_names': [], 'target_bytes': 48000, 'hard_cap_bytes': 50000, 'largest_non_exempt': (45683, 'impl-guide/SKILL.md'), 'headroom_of_the_binding_skill': 2317}` (guide's recorded target: `{'target_exemptions': 0, 'exempt_names': [], 'target_bytes': 48000, 'hard_cap_bytes': 50000, 'largest_non_exempt': (44864, 'impl-guide/SKILL.md'), 'headroom_of_the_binding_skill': 3136}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it
- ⚠️ Reading drift on keys the finding is not about — `largest_non_exempt` 44,864 -> 45,683 B and `headroom_of_the_binding_skill` 3,136 -> 2,317 B: `impl-guide/SKILL.md` grew in this wave. The finding's own keys — `target_exemptions` 0 and `exempt_names` [] — are unmoved. The card's Definition of Done is that the reading returns its target, and it does

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-12 — Record-only re-card of round-13 `OP-08` — the wave boundary is a tool `start-impl` names ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-08`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'wave_driver_exists': True, 'start_impl_names_the_wave_driver': True, 'control_round_close_tool_exists': True}` (guide's recorded target: `{'wave_driver_exists': True, 'start_impl_names_the_wave_driver': True, 'control_round_close_tool_exists': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-13 — Record-only re-card of round-13 `OP-12` — the plan-section slice is line-anchored ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-12`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'skill_states_the_line_anchored_last_occurrence_rule': True, 'reader_anchors_the_plan_section': True, 'control_skill_read': True}` (guide's recorded target: `{'skill_states_the_line_anchored_last_occurrence_rule': True, 'reader_anchors_the_plan_section': True, 'control_skill_read': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-14 — Record-only re-card of round-13 `OP-16` — the unpromoted specification is gone ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-16`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'exists': False, 'bytes': 0, 'referrers': 7, 'tracked_files_swept': 1306}` (guide's recorded target: `{'exists': False, 'bytes': 0, 'referrers': 6, 'tracked_files_swept': 1303}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it
- ⚠️ Reading drift on keys the finding is not about — `referrers` 6 -> 7 and `tracked_files_swept` 1,303 -> 1,306: corpus size keys that move with the repository. The finding's own keys — `exists` False and `bytes` 0 — are unmoved. The card's Definition of Done is that the reading returns its target, and it does

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-15 — Record-only re-card of round-13 `OP-20` — `round_close.py report` validates before it writes ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-20`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'report_command_validates_facts_before_writing': True, 'report_command_can_overwrite_its_own_output': False, 'a_refused_gate_unstages_what_it_staged': True, 'functions_read': 37}` (guide's recorded target: `{'report_command_validates_facts_before_writing': True, 'report_command_can_overwrite_its_own_output': False, 'a_refused_gate_unstages_what_it_staged': True, 'functions_read': 37}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-16 — Record-only re-card of round-14 `OP-04` — reclamation has a second integration proof ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-04`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'harness_worktrees': 39, 'kilobytes': 1786424, 'reclaim_has_a_second_proof': True}` (guide's recorded target: `{'harness_worktrees': 35, 'kilobytes': 1601664, 'reclaim_has_a_second_proof': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it
- ⚠️ Reading drift on keys the finding is not about — `harness_worktrees` 35 -> 39 and `kilobytes` 1,601,664 -> 1,786,424: host keys that move with this machine's worktree residue. The finding's own key — `reclaim_has_a_second_proof` True — is unmoved. The card's Definition of Done is that the reading returns its target, and it does

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-17 — Record-only re-card of round-13 `EFF-01` — the deferred outcome debt is carried by exact ref ✅

**Status:** Record-only re-card of `docs/audits/outcome-review-operator-findings-20260907-1003-round-13-package-20260907-1500.md#EFF-01`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `20` (guide's recorded target: `20`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** the reading counts round-13 `OP-` refs still open and returns 20, identical to the guide's recorded value. Those twenty are the deferred outcome debt this card carries by exact ref, and this verification is what closes them — `finding_guard.py open` puts all twenty in state `verification open` at HEAD.

---

### IMPL-18 — Record-only re-card of round-12 `IV-04` — the rubric bullet's operative verdict is pinned ✅

**Status:** Record-only re-card of `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-04`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'effects_row_cells': 3, 'source_row_present': True}` (guide's recorded target: `{'effects_row_cells': 3, 'source_row_present': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-19 — The blocked-round re-carding route is documented and pinned ✅

**Status:** New work delivered in `c73c766` (Workstream C); the card's own reading moved from the guide's `Value at emission` to its target and this verifier re-executed it rather than reading the implementation report's copy.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'impl_guide_documents_the_re_carding_route': True, 'lifecycle_states_a_record_only_closure': True, 'a_reader_pins_it': True, 'control_skill_read': True}`
      Guide's `Value at emission`: `{'impl_guide_documents_the_re_carding_route': False, 'lifecycle_states_a_record_only_closure': False, 'a_reader_pins_it': False, 'control_skill_read': True}` — every key the finding is about moved to its target; the reading's own declared control key is unchanged by design, and `IMPL-28`'s corpus-size key is accounted for in **Notes**.
- [x] `python3 -m unittest tests.test_runtime_execution_contract` exits 0 — run standalone by this verifier: `Ran 259 tests in 10.882s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — 6 new or changed assertions in `tests/test_runtime_execution_contract.py`, and 3 of them were falsified by product mutation (`VPROBE-14`, `VPROBE-15`, `VPROBE-16`), every one `match`
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading plus `tests.test_runtime_execution_contract` — 1/1 required, passing, and 3 of its new assertions independently reddened under mutation
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ The repair landed in the files the card's `#### Scope` names and nowhere else

**Architecture:** ✅ The change landed in `impl-guide/SKILL.md`, `references/review-lifecycle.md`, `tests/test_runtime_execution_contract.py` — exactly the card's `#### Scope` and its agent line, with no path outside it.

**Notes:** none.

---

### IMPL-20 — Record-only re-card of round-13 `OP-01` — `design-prototype/` has left the repository ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'tracked_files_under_design_prototype': 0, 'readme_names_the_split_repository': True, 'control_readme_read': True}` (guide's recorded target: `{'tracked_files_under_design_prototype': 0, 'readme_names_the_split_repository': True, 'control_readme_read': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-21 — Record-only re-card of round-13 `OP-05` — the `design` context-budget family is gone ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-05`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'context_budget_families': ['delivery', 'experience', 'memory', 'review'], 'family_skill_counts': {'delivery': 10, 'experience': 4, 'memory': 5, 'review': 7}, 'design_ceiling_bytes': None}` (guide's recorded target: `{'context_budget_families': ['delivery', 'experience', 'memory', 'review'], 'family_skill_counts': {'delivery': 10, 'experience': 4, 'memory': 5, 'review': 7}, 'design_ceiling_bytes': None}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-22 — Record-only re-card of round-13 `OP-09` — `New files` is unioned before any existence filter ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-09`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'step_four_states_new_files_before_any_existence_filter': True, 'a_reader_checks_a_required_new_path': True, 'control_skill_read': True}` (guide's recorded target: `{'step_four_states_new_files_before_any_existence_filter': True, 'a_reader_checks_a_required_new_path': True, 'control_skill_read': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-23 — Record-only re-card of round-13 `OP-13` — Step 6's concurrent-pair recipe reads clean ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-13`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'headline': '0 collisions', 'collision_lines': 0, 'exit': 0}` (guide's recorded target: `{'headline': '0 collisions', 'collision_lines': 0, 'exit': 0}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-24 — Record-only re-card of round-13 `OP-17` — the wave driver reclaims its own worktrees ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-17`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'harness_worktrees': 39, 'kilobytes': 1786424, 'wave_driver_reclaims': True}` (guide's recorded target: `{'harness_worktrees': 35, 'kilobytes': 1601664, 'wave_driver_reclaims': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it
- ⚠️ Reading drift on keys the finding is not about — `harness_worktrees` 35 -> 39 and `kilobytes` 1,601,664 -> 1,786,424: the same two host keys `IMPL-16` reads. The finding's own key — `wave_driver_reclaims` True — is unmoved. The card's Definition of Done is that the reading returns its target, and it does

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-25 — Record-only re-card of round-14 `OP-01` — a required removal path is unioned and checked ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-01`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'step_four_states_the_removal_union': True, 'a_reader_checks_a_required_removal_path': True, 'control_skill_read': True}` (guide's recorded target: `{'step_four_states_the_removal_union': True, 'a_reader_checks_a_required_removal_path': True, 'control_skill_read': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-26 — Record-only re-card of round-14 `OP-05` — `install.sh` prunes a retired skill's links ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-05`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'installer_enumerates_the_agent_directory_for_stale_links': True, 'loops_found': ['  for entry in "$agent_dir"/*; do  # scan AGENT_DIR for retired skill links'], 'installer_reports_what_it_pruned': True, 'a_reader_pins_the_prune': True, 'control_installer_read': True}` (guide's recorded target: `{'installer_enumerates_the_agent_directory_for_stale_links': True, 'loops_found': ['  for entry in "$agent_dir"/*; do  # scan AGENT_DIR for retired skill links'], 'installer_reports_what_it_pruned': True, 'a_reader_pins_the_prune': True, 'control_installer_read': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-27 — Record-only re-card of round-12 `IV-01` — the stage table's status cells are bounded ✅

**Status:** Record-only re-card of `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-01`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'effects_row_cells': 3, 'source_row_present': True}` (guide's recorded target: `{'effects_row_cells': 3, 'source_row_present': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-28 — `finding_guard.py analyze` parses the corpus across processes ✅

**Status:** New work delivered in `6a4c887` (Workstream D); the card's own reading moved from the guide's `Value at emission` to its target and this verifier re-executed it rather than reading the implementation report's copy.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'analyze_seconds': 7.9, 'parses_across_processes': True, 'artifacts': 957}`
      Guide's `Value at emission`: `{'analyze_seconds': 12.8, 'parses_across_processes': False, 'artifacts': 954}` — every key the finding is about moved to its target; the reading's own declared control key is unchanged by design, and `IMPL-28`'s corpus-size key is accounted for in **Notes**.
- [x] `python3 -m unittest tests.test_finding_guard` exits 0 — run standalone by this verifier: `Ran 133 tests in 121.144s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — 18 new or changed assertions in `tests/test_finding_guard.py`, and 5 of them were falsified by product mutation (`VPROBE-17`, `VPROBE-18`, `VPROBE-19`, `VPROBE-20`, `VPROBE-21`), every one `match`
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading plus `tests.test_finding_guard` — 1/1 required, passing, and 5 of its new assertions independently reddened under mutation
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ The repair landed in the files the card's `#### Scope` names and nowhere else

**Architecture:** ✅ The change landed in `references/finding_guard.py`, `tests/test_finding_guard.py` — exactly the card's `#### Scope` and its agent line, with no path outside it.

**Notes:** the two keys the source finding's expected effect names both moved — `parses_across_processes` `False` -> `True` and `analyze_seconds` 12.8 -> 7.9 (a second run read 8.8; the implementation report recorded 8.3 and the writer 9.1, all below the 13.0 the effect asks it to fall from). `artifacts` reads 957 against the effect's `stays 953` and the guide's own 954: the corpus grew by the guide, the implementation report and the blocked verification report, so the count rose without anything being excluded — `finding_guard.py check` independently reports 957 artifacts in scope and 957 Git-visible, no gap. Byte-identical output between the two routes is not taken on the report's word: `VPROBE-18` truncates the pool's argument list by one and `test_the_pool_route_and_the_serial_route_return_the_same_parse` reddens, which is the differential the card exists to hold.

---

### IMPL-29 — Record-only re-card of round-13 `OP-03` — no test module resolves a removed subject ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-03`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'test_modules_resolving_a_design_prototype_path': 1, 'names': ['test_skill_behaviour.py'], 'total_test_files': 60}` (guide's recorded target: `{'test_modules_resolving_a_design_prototype_path': 1, 'names': ['test_skill_behaviour.py'], 'total_test_files': 60}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-30 — Record-only re-card of round-13 `OP-07` — CI and Dependabot no longer name the removed directory ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-07`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'workflow_lines_naming_the_directory': 0, 'dependabot_lines_naming_the_directory': 0, 'control_workflow_read': True}` (guide's recorded target: `{'workflow_lines_naming_the_directory': 0, 'dependabot_lines_naming_the_directory': 0, 'control_workflow_read': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-31 — Record-only re-card of round-13 `OP-11` — the three-digit finding reference is refused ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-11`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'a_reader_refuses_the_three_digit_shape': True, 'a_single_minting_helper_exists': True, 'minting_helpers': ['test_falsifiable_card_contract.py'], 'lifecycle_artifacts_carrying_a_three_digit_op_ref': 4, 'readers_swept': 76, 'artifacts_swept': 951}` (guide's recorded target: `{'a_reader_refuses_the_three_digit_shape': True, 'a_single_minting_helper_exists': True, 'minting_helpers': ['test_falsifiable_card_contract.py'], 'lifecycle_artifacts_carrying_a_three_digit_op_ref': 3, 'readers_swept': 76, 'artifacts_swept': 948}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it
- ⚠️ Reading drift on keys the finding is not about — `lifecycle_artifacts_carrying_a_three_digit_op_ref` 3 -> 4 and `artifacts_swept` 948 -> 951: the round-15 guide is the fourth artifact, and its only match is the literal `#OP-010` quoted inside this card's own Context paragraph as the example of the defect. A census that counts a quoted example is a property of the reading, not a new minting. The finding's own keys — the refusing reader and the single minting helper — are unmoved. The card's Definition of Done is that the reading returns its target, and it does

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-32 — Record-only re-card of round-13 `OP-15` — a specification and its source report are two commits ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-15`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'operator_brief_states_the_two_commit_route': True, 'staged_gate_names_the_documentation_path_disposition': True, 'control_section_read': True}` (guide's recorded target: `{'operator_brief_states_the_two_commit_route': True, 'staged_gate_names_the_documentation_path_disposition': True, 'control_section_read': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-33 — Record-only re-card of round-13 `OP-19` — the transcript reading counts the escaped key ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-19`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'transcripts': 966, 'containing_the_bare_json_key': 0, 'containing_the_escaped_json_key': 238, 'containing_the_schema_name': 289}` (guide's recorded target: `{'transcripts': 960, 'containing_the_bare_json_key': 0, 'containing_the_escaped_json_key': 234, 'containing_the_schema_name': 283}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it
- ⚠️ Reading drift on keys the finding is not about — `transcripts` 960 -> 966, `containing_the_escaped_json_key` 234 -> 238 and `containing_the_schema_name` 283 -> 289: host transcript-corpus keys. The finding's own key — `containing_the_bare_json_key` 0 — is unmoved. The card's Definition of Done is that the reading returns its target, and it does

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-34 — Record-only re-card of round-14 `OP-03` — the guide gate runs the wave-dependency reader ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-03`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'guides_at_a_recorded_ceiling': 3, 'total_recorded_defects': 60, 'guide_gate_runs_the_reader': True}` (guide's recorded target: `{'guides_at_a_recorded_ceiling': 3, 'total_recorded_defects': 60, 'guide_gate_runs_the_reader': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-35 — Record-only re-card of round-14 `OP-07` — the version rule reads a report's own commit ✅

**Status:** Record-only re-card of `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-07`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'reads_the_live_tree_version': True, 'reads_the_reports_own_commit': True, 'tree_version': '14.0.0'}` (guide's recorded target: `{'reads_the_live_tree_version': True, 'reads_the_reports_own_commit': True, 'tree_version': '14.0.0'}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

### IMPL-36 — Record-only re-card of round-12 `IV-03` — the measurement-only claim is discharged by name ✅

**Status:** Record-only re-card of `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-03`; the work landed in an earlier round, this round changed no byte for it, and the card closes on its own reading, which this verifier executed at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669` and found at target.

**DoD checklist:**
- [x] The card's own reading returns its target after the change — re-executed by this verifier at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `{'effects_row_cells': 3, 'source_row_present': True}` (guide's recorded target: `{'effects_row_cells': 3, 'source_row_present': True}`)
- [x] `python3 -m unittest tests.test_version_consistency` exits 0 — run standalone by this verifier: `Ran 32 tests in 0.364s OK`, exit 0
- [x] Existing tests pass — whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, all five coverage floors exit 0
- [x] New tests cover the change — vacuously met: this card's `#### Scope` grants no file and its writer changed zero bytes, which its own `#### Edge cases` names as the expected record-only outcome, so there is no change for a test to cover
- [x] Linting / CI passes — `ruff format --check` exit 0 (204 files already formatted), `ruff check` exit 0 (`All checks passed!`), `mypy` exit 0 (`Success: no issues found in 25 source files`), `shellcheck --severity=error` exit 0 over every tracked `*.sh`. GitHub CI is read workflow-scoped and is unchanged: `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` reports 0 successful runs and every run still concludes `failure` in the same second it started, so the published local block in `CLAUDE.md` is the gate this line is measured against, exactly as `CLAUDE.md` records

**Tests:**
- Unit: ✅ the card's own reading, executed by hand at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, plus `tests.test_version_consistency` — 1/1 required, passing
- Integration: ✅ the whole-tree gate at the admitted head, 56 modules, 0 failed
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ The cited row is immutable and no `docs/audits/**` or `docs/impl-guides/**` artifact was rewritten — `finding_guard.py check --base HEAD` reports 0 artifacts changed since the base
- ✅ A reading already at target at the base commit makes this a record-only card: it is, and nothing was changed for it

**Architecture:** ✅ Zero bytes changed, so no layer moved. The writer that carried this card changed only the three paths its agent line grants, and the round's diff equals the terminal writer union exactly.

**Notes:** none.

---

## Holistic audit

### Consistency across cards — ✅

Four delegated writers, one wave, thirty-six cards, and no file collision: `d22298f` changed exactly
`references/continuous-mode.md`, `review-cycle/SKILL.md` and `tests/test_continuous_mode_contract.py`;
`b9975c1` exactly `references/runtime-execution.md`, `tests/test_round_evidence.py` and
`tools/round_evidence.py`; `c73c766` exactly `impl-guide/SKILL.md`, `references/review-lifecycle.md` and
`tests/test_runtime_execution_contract.py`; `6a4c887` exactly `references/finding_guard.py` and
`tests/test_finding_guard.py`. Each set equals its agent line. `git diff --name-only 1e5cf07 1f0d5fa` is 14
paths and equals the union of the five non-report terminal writer receipts exactly, which is the property
`collect` refused on in rounds 13 and 14 and admits here. The one integration amendment to writer-owned
bytes (`1f0d5fa` over two Workstream A paths) is claimed by the structurally marked integration capture, so
it is admissible rather than an owner the caller chose. The thirty-two record-only cards carried zero bytes,
which is why four agents could hold thirty-six cards at all.

### Regressions — ✅

Whole tree at `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`: `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, taken by this verifier with `python3 tools/concurrent_test_run.py`
and Node v22.22.3 on `PATH`. The runner combined 43 shard files and skipped 13 as duplicate hashes; no module
produced no shard, so no floor is silently under-read. The `Failing records:` block is **empty**, and it was
empty in the implementation report's own run as well — a set difference of nothing against nothing, not an
unchanged count taken on trust. All five coverage floors exit 0 from the combined dataset:
`references/finding_guard.py` 93/91, `tools/*` 86/83, `references/scratch_workspace.py` 88/83,
`references/review-cycle-phase-contract.py` 87/85, `references/learning_report_guard.py` 98/95. Test count
(3,145) and module count (56) reproduce the implementation report exactly; only the wall clock differs
(309.7 s here against its 275.4 s), and this run overlapped the card readings, so it is not independent
evidence about that number either way. No card an earlier committed report marked `verified` was downgraded —
the only earlier report is the pre-admission `BLOCKED` abstention, whose 36 rows are all `not checked` — so no
`IV-nn` is owed for a downgrade, and neither finding below is one.

### Missed aspects — ⚠️

The card set is complete against its five source reports: 4 `OP-nn` from the round-15 package, 20 from
round 13, 7 from round 14, 4 `IV-nn` from the round-12 verification and 1 `EFF-nn` from the round-13 outcome
review — 36, one card each, no finding skipped and none below the `medium` floor left uncarded (`R13-OP-16`
is `low` and is carded anyway, as the guide's triage note states). What is missing is not a finding but two
of the round's own closing steps, and both are `IV-01` and `IV-02` below: the seven failure rows the
implementation report says were registered are not in the register, and the round's generated evidence was
never retained into the repository even though the guide's Integration step names the correct path for it.
Both are visible only from outside the guide's cards, which is what this subsection is for.

### Implementation cleanliness — ✅

`git diff 1e5cf07 1f0d5fa` introduces no `TODO`, `FIXME`, `XXX`, `breakpoint()`, `pdb.set_trace` or
`console.log`. No committed artifact under `docs/audits/**` or `docs/impl-guides/**` was rewritten
(`finding_guard.py check --base HEAD`: 0 changed since the base). `./install.sh`'s effect is verified by
reading rather than by re-running a command that writes outside the repository: 30 tracked `*/SKILL.md` and
30 `*/references` symlinks, and `IMPL-26`'s own reading confirms the installer now enumerates the agent
directory for retired links and reports what it pruned. The context budget is re-recorded and consistent:
`python3 tools/context_budget_rerecord.py check` prints `check OK; 0 files changed`, and the fixture's
`review` 169,366 / 214,000 B and `delivery` 204,170 / 255,000 B are the same figures `CLAUDE.md` now carries,
both inside their ceilings. `python3 tools/skill_payload_budget.py` exits 0 with `largest: impl-guide
(45683 B)` against the 48,000 B target and the 50,000 B hard cap.

### Quality metrics — ✅

Coverage is the configured quality tooling and it ran once, as the whole-tree gate, not twice:
`python3 tools/concurrent_test_run.py` runs one `coverage run --branch` per module and the five floors read
the combined dataset. No mutation-testing tool is configured, so the mutation row is `N/A`; in its place this
verification ran 21 managed revert probes over the four cards that changed bytes, all 21 `match`, all 21
restorations verified. Against the implementation report's own baseline claims — 93% and 86% on the two
floors it names — this verifier measures the same two figures and the three it recorded only as `exit 0`.

### Security & performance of new code — ✅

`IMPL-28` adds a process pool to a parser. Its fan-out is bounded three ways rather than trusted:
`min(os.cpu_count(), len(arguments))` workers, a `_PARALLEL_PARSE_MINIMUM` floor below which the serial route
runs, and `multiprocessing.parent_process() is None` plus `_child_can_import_this_module()` so a child never
opens a pool of its own and an unimportable module name never reaches a spawn. `OSError`, `RuntimeError` and
`BrokenProcessPool` all fall back to the whole serial parse rather than to a smaller answer, and `VPROBE-20`
proves the fallback is load-bearing by narrowing that tuple and reddening the test. No exclusion, cache,
manifest or narrowed discovery was introduced — `analyze` still parses every artifact `_discover` returns.
`IMPL-10` adds three CLI surfaces. `append_failure_row` refuses a cell carrying a table delimiter, refuses a
register with no table, and refuses an incomplete entry before it writes anything, so a half-row cannot be
appended; `--failure-register` needs `--observed-against`, which the CLI enforces with `SystemExit` rather
than deriving a value it cannot know. `--diagnose` widens no admission: the refusal's exit status is 1 with
and without it, which `VPROBE-08`'s three-test red set confirms is actually asserted. No new network call, no
new credential path, no unbounded loop or retry was added by any card.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Unrecorded feedback | ⚠️ med. | holistic | `docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md` | The implementation report's `## Follow-up` states that seven failure rows `F-64`..`F-70` **were registered** while round 15 ran, and names all seven subjects. The run's failure register carries none of them: its highest row is `F-63`, written by commit `2b5b573`, which predates this round's own guide commit `1e5cf07`. Nothing anywhere in the tree outside that one immutable paragraph mentions `F-64`. This is the exact failure mode this round's own `IMPL-10` was delivered to end — `OP-02` (c) asked that every refusal append its diagnosis to the register "so the loop's own correction is recorded rather than remembered", and the round then remembered seven of its own corrections in prose. | Append the seven rows to the register by the route `references/continuous-mode.md` fixes — one complete row each, append-only, four cells plus the observation target — before round 16 cards them, so that round's cards cite rows rather than a paragraph. |
| IV-02 | Unperformed close step | ⚠️ med. | holistic | `docs/cycle-state/evidence/`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-impl-report-20260907-2044.md` | The guide's Integration step requires the round's generated inputs to be retained under `docs/cycle-state/evidence/round-15/`. That directory does not exist and `docs/cycle-state/evidence/` holds only `README.md`. The implementation report's Deviation 1 excuses the omission by asserting "The plan's Integration step named `docs/cycle-state/evidence/round-13/`" — but the round-15 guide contains `docs/cycle-state/evidence/round-15/` and does not contain the round-13 string at all; the round-14 guide is where that literal lives, so the deviation's stated cause was carried forward from the previous round and is false against the guide it names. The consequence is measurable rather than clerical: this verifier could not read the round's collection, captures, declaration or gate line from the repository and had to be handed a session-local scratch path, which is precisely the read `retain` exists to make possible on another host. | Run `python3 tools/round_close.py retain --round 15 --from <records dir>` and commit `docs/cycle-state/evidence/round-15/`; where the records directory is gone, `retain` writes the empty-round line its own contract defines. Correct the deviation only by recording the true cause in a later artifact — the implementation report is immutable and must not be edited. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md#IV-01` | the failure-register rows that carry round 15's own seven recorded failures | `python3 -c "import pathlib,re;P=chr(124);r=pathlib.Path('docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md').read_text();ids=[int(n) for n in re.findall('^'+re.escape(P)+' F-([0-9]+) '+re.escape(P),r,re.M)];print({'rows':len(ids),'highest':max(ids,default=0),'round_15_rows_present':sorted(set(ids)&set(range(64,71))),'register_read':len(r)>2000})"` — run from the repository root. proxy: a line-anchored regex for a table row whose first cell is `F-` followed by digits, over the register's own bytes; negative control: `version.txt` in place of the register -> ``{'rows': 0, 'highest': 0, 'round_15_rows_present': [], 'register_read': False}``; unreached: `round_15_rows_present`, which is empty at emission and so cannot be moved further by a substitution | ``{'rows': 63, 'highest': 63, 'round_15_rows_present': [], 'register_read': True}`` |
| `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md#IV-02` | whether the round's generated evidence is in the repository, read beside the guide literal the deviation misquotes | `python3 -c "import pathlib;d=pathlib.Path('docs/cycle-state/evidence/round-15');g=pathlib.Path('docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md').read_text();print({'retained_directory_exists':d.is_dir(),'retained_files':len(list(d.iterdir())) if d.is_dir() else 0,'guide_names_round_15_path':'docs/cycle-state/evidence/round-15/' in g,'guide_names_round_13_path':'docs/cycle-state/evidence/round-13/' in g,'guide_read':len(g)>30000})"` — run from the repository root. proxy: two literal substring probes over the guide, beside an exact structural read of the directory; negative control: `references/version-display.md` in place of the guide -> ``{'retained_directory_exists': False, 'retained_files': 0, 'guide_names_round_15_path': False, 'guide_names_round_13_path': False, 'guide_read': False}``; unreached: `retained_directory_exists`, `retained_files` and `guide_names_round_13_path`, which the guide substitution does not touch | ``{'retained_directory_exists': False, 'retained_files': 0, 'guide_names_round_15_path': True, 'guide_names_round_13_path': False, 'guide_read': True}`` |

Both cells were executed from the repository root at this report's commit and both negative controls were
executed beside them, with their results recorded above. Neither finding is a regression of a card an earlier
committed report marked `verified`, so neither carries a downgrade: the only earlier report on this guide is
a pre-admission abstention. The observable in each row is the finding's own symptom — the register's rows and
the retained directory — not any card's Definition of Done, which `## Card verification` already covers.

## Recommendation

- ⚠️ **New target IV planning required** — emits `IV-01`, `IV-02`; run
  `/impl-guide docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md medium` in-package.
  Every one of the 36 cards is `verified` and the cumulative closure covers the whole guide, so no card
  returns to `/start-impl`: the repair set is empty and the two findings are new lineage about the round's
  own closing steps, not about any card.

## Suggested CLAUDE.md Updates

### Pattern Clarifications
- `## Lifecycle`: `IMPL-19` delivered the blocked-round re-carding route into `impl-guide/SKILL.md` and
  `references/review-lifecycle.md`, and this round is its first measured use — 32 record-only re-cards closed
  on their readings with zero bytes changed. One sentence in `## Lifecycle` pointing at that route would stop
  the next blocked round being re-planned by hand for a third time.

### New Patterns to Document
- **A record-only re-card is verified by its reading, not by a diff.** Where a card's `#### Scope` grants no
  file, its writer changes zero bytes and its Definition of Done is that its own `Read how` returns its
  target; the DoD line "New tests cover the change" is vacuously met because there is no change. Documenting
  that once would keep a future verifier from reading a zero-byte card as unimplemented.

## Suggested Memory Updates

- A verifier's own re-run of `round_evidence.py collect` over the round's original captures is cheap and is
  the difference between admitting a claim and admitting evidence: here it reproduced the round's collection
  byte-for-byte (`sha256 df13b2bb…`), which is a stronger statement than `exit 0`.
- A record-only round's readings drift on keys the finding is not about — corpus counts, host worktree counts,
  transcript counts. Name the finding's own keys before running the reading, or the drift reads as a failure.
- A guide-quoted example of a defect is counted by the census that looks for that defect. `IMPL-31`'s
  `#OP-010` census rose from 3 to 4 because the round-15 guide quotes the bad reference while explaining it.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-impl-report-20260907-2044.md`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2057.md`
- Scope: `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-1`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-2`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-3`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-4`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-5`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-6`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-7`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-8`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-9`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-11`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-12`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-13`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-14`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-15`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-16`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-17`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-18`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-19`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-20`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-21`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-22`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-23`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-24`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-25`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-26`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-27`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-28`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-29`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-30`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-31`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-32`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-33`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-34`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-35`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-36`, IV-01, IV-02
- State: `verified`
- Evidence: admitted commit `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`; `python3 tools/concurrent_test_run.py` -> `Ran 3145 tests in 309.7s across 56 modules (0 failed)`, exit 0, five coverage floors exit 0; `python3 references/finding_guard.py check --root . --base HEAD` exit 0; 21 of 21 managed revert probes `match` with 21 restorations verified
- Next: `/impl-guide docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md medium` in-package
