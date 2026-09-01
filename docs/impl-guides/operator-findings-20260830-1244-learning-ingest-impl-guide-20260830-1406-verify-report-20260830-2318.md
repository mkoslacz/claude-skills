# Implementation Verification Report

**Delivery round:** 1 of 4
**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-impl-report-20260830-2034.md`, `none`

## Verification moment
- **Date:** 2026-08-30 23:18:46
- **Branch:** wip/20260830-2116-learning-ingest
- **Commit:** 488a85c9e39c9ce11eb9f50bd532970129139294 — wip: continue learning ingest delivery [handover]
- **Impl guide:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-impl-report-20260830-2034.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md`
- **Parent cycle:** none
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-03`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-04`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-05`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-06`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-07`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-08`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-09`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-10`
- **Source reports:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 12.0.1
- **Reasoning tier applied:** verifier final rung `independent verification` / `final`, start profile `default`, model `claude-opus-5`, effort `xhigh`; the implementation report's final implementing rung was GPT-5.6-sol at effort high (standard cards GPT-5.6-terra at medium). The verifier rung is at least as strong and is never `economy`.
- **Protected admission:** `accepted_model` = `claude-opus-5`, `accepted_effort` = `xhigh`, `no_history_run_id` = `a1c2d5c4157169a86`, `expected_base` = `488a85c9e39c9ce11eb9f50bd532970129139294`, `execution_owner` = `execution:a1c2d5c4157169a86`, `verdict_owner` = `verdict:a1c2d5c4157169a86`
- **Routing receipt:** source `docs/audits/operator-findings-20260830-1244-learning-ingest.md`; open set OP-01..OP-18 at emission; route protected fresh sub-agent via `Workflow(script) -> agent(prompt, {model, effort})`; authority independent verifier; capability code-owned preflight `status: ready` for `workflow-agent`, control run of plain `Agent(subagent_type, prompt, model)` returned `pre-admission-blocked-v1` / `missing_admission_coordinate: accepted_effort`; expected base `488a85c9e39c9ce11eb9f50bd532970129139294`; started HEAD `488a85c9e39c9ce11eb9f50bd532970129139294`; workspace: separate linked worktree, no commit between the writer's terminal event and admission; execution owner `execution:a1c2d5c4157169a86`; verdict owner `verdict:a1c2d5c4157169a86`; no fallback or escalation.
- **Cost vector:** runtime token and money dimensions are `unavailable` — this runtime exposes no token or spend API to the verifier, so neither dimension is emitted rather than guessed. Local wall clock: verification span 2026-08-30T19:43:13.790Z → 2026-08-30T21:18:46Z ≈ 95 min. Coordination: managed-probe owner allocations 3, probe specs executed 11, probe groups measured 11, quality-gate block executions 3 (Python) + 6 (Node steps), zero handoffs, zero retries of the verifier itself. Prompt/context bytes: worker-protocol prefix digest `sha256:8a36796370c3429b8dd7d9bc906cb8d09e2e23d943023d40a71186bfa2065d5c`; guide 67,336 B, implementation report 52,895 B, goal doc 12,600 B, source report 42,715 B read in full.
- **Managed-probe capacity evidence:** limits `--max-live-owners 1`, `--max-managed-bytes 2000000000`, `--min-free-bytes 2000000000`. Conservative estimate 25,088,000 allocated bytes / 22,182,788 logical bytes; method `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; expands=False; 0 CRLF paths; 0 $Id$ paths; 0 working-tree-encoding paths; 0 declared checkout filters neutralized; sparse checkout enabled=False; 0 submodule entries`. Observed free bytes before 28,396,580,864 → after 28,371,775,488; managed allocated 0 → 24,555,520 during the batch and 0 after closeout. Live-owner concurrency: 1 throughout; `live_owners_before: []` on each allocation. Result: admitted on all three allocations, `refusal_reason: null`, no refusal.
- **Managed-probe owner closeout:** `verifier:impl-verify-20260830-2244` — `{"clean": true, "lease_absent": true, "owner": "verifier:impl-verify-20260830-2244", "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-fd6a01104d89de296dac455a1708fdc1", "path_absent": true, "proof_error": null, "registration_absent": true}`
- **Source-integrity evidence:** before probes — HEAD `488a85c9e39c9ce11eb9f50bd532970129139294`, `git status --porcelain` empty, tracked-list 86,776 B, untracked-list 0 B, index-list 142,876 B, local config 481 B, 82 refs (`md5 713388fedcf14b91ecdcae565fea0e06`), 6 worktrees, 0 `impl-save/*` tags, 0 stash entries. After probes and after removing this verifier's own untracked `probe-specs/` scratch directory — HEAD unchanged, `git status --porcelain` empty, tracked-list 86,776 B, untracked-list 0 B, index-list 142,876 B; no Git administration was modified, no commit, stash, checkout, branch or reset ran in the probe route.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --assert-clean --json` → exit 0, `{"allocated_bytes":0,"logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"duplicate_owners":[],"private_object_stores":[],"registry_path_divergence":[],"rows":[],"violations":[]}`

## Protected independent admission

```json
{"admission_started_at":"2026-08-30T19:43:13.790Z","admitted_writer_rows":[{"final_head":"488a85c9e39c9ce11eb9f50bd532970129139294","joined_at":"2026-08-30T19:28:40.928Z","owner":"writer:01a052b3-b858-73e3-b8b3-2593e464e479","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["writer:01a052b3-b858-73e3-b8b3-2593e464e479"],"execution_owner":"execution:a1c2d5c4157169a86","expected_base":"488a85c9e39c9ce11eb9f50bd532970129139294","issued_at":"2026-08-30T19:43:13.790Z","no_history_run_id":"a1c2d5c4157169a86","verdict_owner":"verdict:a1c2d5c4157169a86"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

Every field above was read from native records, not asserted: `accepted_model` from the assistant records' `message.model`, `accepted_effort` from their top-level `effort`, `no_history_run_id` and both owner identities from this agent's `agentId`, `issued_at`/`admission_started_at` from the first record's `timestamp`, and the writer row from the Codex rollout's final `task_complete` event. The record validates through the production consumer: `python3 tools/protected_runtime_record.py --validate <record>` printed `valid` and exited 0.

The code-owned producer path was attempted first, as `IMPL-01` item 6 requires, and refused twice. Both refusals are recorded as `IV-01` below.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 10 |
| ✅ Implemented | 7 (70%) |
| ⚠️ Partial | 3 (30%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 50 |
| DoD points met | 46 (92%) |
| Tests required | 20 |
| Tests existing | 20 (100%) |
| Tests passing | 1837 / 1838 |
| Falsifiability samples recorded | 10 of 10 walked cards |
| Branch coverage (changed files) | finding_guard 92%, tools/* 83%, scratch_workspace 83%, phase-contract 85%, learning_report_guard 98% — all floors met |
| Mutation score (changed files) | N/A — no mutation tooling configured |
| New findings (holistic audit) | 2 |

## Completion score: 85%

Calculate: (7 * 1.0 + 3 * 0.5) / (10 - 0) * 100 = 85%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-01` | partial | 38ca6bde; `tests.test_protected_runtime_record` 5 tests pass and PROBE-01 reddens `test_native_changes_and_caller_receipts_are_rejected`, but the producer refuses both real native records this delivery targets (`IV-01`) |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-02` | partial | 38ca6bde; `tests.test_guide_me_contract` 5 tests pass and PROBE-02 reddens the renderer contract, but `OP-03`'s own reading `short_code_field` is still `0`, its value at emission |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-03` | verified | 58ec026f + 6677db2c; `tests.test_worker_terminal_record` 13 tests pass, `finding_guard` names all three set differences, PROBE-03 reddens `test_unowned_untracked_deletion_and_rename_endpoint_block` |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-04` | verified | bd649f88; `tests.test_memory_curate_terminal_gate` 6 tests pass, PROBE-04B reddens `test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker` |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-05` | verified | 9acb986c; `tests.test_brain_memory_contract` 21 tests pass including a real `doctor.sh` run in an isolated home with a recording SSH stub, PROBE-05 reddens `test_remote_profile_renders_strict_ssh_for_both_clients` |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-06` | verified | 9acb986c; `validate-constraints` measured positive and fail-closed four ways, PROBE-06 reddens `test_missing_or_untracked_constraint_carrier_is_one_explicit_gate` |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-07` | partial | f4c15f92; `tests.test_lifecycle_gate_dispatch` 24 tests pass and PROBE-07 reddens the ownership split, but no test plants lookalike `tools/`/`references/` executables in a foreign target, so DoD bullet 3 and the card's integration scenario are unmeasured |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-08` | verified | 58ec026f; `tests.test_session_learnings_invocation_contract` 6 tests pass, `OP-15` reads six lenses, PROBE-08 reddens `test_source_reading_exposes_sixth_lens_and_heading` |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-09` | verified | 58ec026f; `tests.test_outcome_review_achieved_contract` 6 tests pass, `OP-16` reads three true booleans, PROBE-09 reddens `test_source_reading_reports_both_legal_no_finding_shapes` |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-10` | verified | da1e251a; `tests.test_durable_projection` 7 tests pass, PROBE-10 reddens `test_manual_cost_vector_is_refused` |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-impl-report-20260830-2034.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`
- Attempted set: all ten `#IMPL-01` .. `#IMPL-10` refs of the guide named above
- Re-measured set: all ten — first pass, so no card abstains and no `not checked` row exists
- Cumulative verified set: `#IMPL-03`, `#IMPL-04`, `#IMPL-05`, `#IMPL-06`, `#IMPL-08`, `#IMPL-09`, `#IMPL-10`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-01` | `tools/protected_runtime_record.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBGYWxzZTpcbiIsIm9sZCI6IiAgICBpZiBcImRpcmVjdF9sYXVuY2hfcmVjZWlwdFwiIGluIGFkbWl0dGVkX3N0YXRlIG9yIFwicmVjb3JkXCIgaW4gYWRtaXR0ZWRfc3RhdGU6XG4iLCJ0YXJnZXQiOiJ0b29scy9wcm90ZWN0ZWRfcnVudGltZV9yZWNvcmQucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 488a85c9e39c9ce11eb9f50bd532970129139294 --owner verifier:impl-verify-20260830-2244 --spec probe-specs/probe-01.json --spec probe-specs/probe-02.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_native_changes_and_caller_receipts_are_rejected` |
| `PROBE-02` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-02` | `guide-me/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlJhdGlvbmFsZTogdGhlIGV2aWRlbmNlLWJhc2VkIGNvc3QvYmVuZWZpdCByZWFzb24sIGluY2x1ZGluZyBhbnkgdW5jZXJ0YWludHlcbiIsIm9sZCI6IlJlY29tbWVuZGF0aW9uIHJlYXNvbjogdGhlIGV2aWRlbmNlLWJhc2VkIGNvc3QvYmVuZWZpdCByZWFzb24sIGluY2x1ZGluZyBhbnkgdW5jZXJ0YWludHlcbiIsInRhcmdldCI6Imd1aWRlLW1lL1NLSUxMLm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 488a85c9e39c9ce11eb9f50bd532970129139294 --owner verifier:impl-verify-20260830-2244 --spec probe-specs/probe-01.json --spec probe-specs/probe-02.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_renderer_contract_requires_eli5_and_recommendation_reason` |
| `PROBE-03` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-03` | `tools/worker_terminal_record.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgb3V0c2lkZSA9IFtdXG4iLCJvbGQiOiIgICAgICAgIG91dHNpZGUgPSBzb3J0ZWQocGF0aHMgLSBzZXQob3duZXJzaGlwW293bmVyXVtcIm93bmVkX3BhdGhzXCJdKSlcbiIsInRhcmdldCI6InRvb2xzL3dvcmtlcl90ZXJtaW5hbF9yZWNvcmQucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 488a85c9e39c9ce11eb9f50bd532970129139294 --owner verifier:impl-verify-20260830-2244 --spec probe-specs/probe-03.json --spec probe-specs/probe-04.json --spec probe-specs/probe-05.json --spec probe-specs/probe-06.json --spec probe-specs/probe-07.json --spec probe-specs/probe-08.json --spec probe-specs/probe-09.json --spec probe-specs/probe-10.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_unowned_untracked_deletion_and_rename_endpoint_block` |
| `PROBE-04` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-04` | `memory-curate/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlRlcm1pbmFsIGRpc3Bvc2l0aW9uOiBjb21wbGV0ZVxuIiwib2xkIjoiVGVybWluYWwgZGlzcG9zaXRpb246IEJMT0NLRUQg4oCUIHVucmVzb2x2ZWQgb3BlcmF0b3IgZ2F0ZVxuIiwidGFyZ2V0IjoibWVtb3J5LWN1cmF0ZS9TS0lMTC5tZCJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 488a85c9e39c9ce11eb9f50bd532970129139294 --owner verifier:impl-verify-20260830-2244 --spec probe-specs/probe-03.json --spec probe-specs/probe-04.json --spec probe-specs/probe-05.json --spec probe-specs/probe-06.json --spec probe-specs/probe-07.json --spec probe-specs/probe-08.json --spec probe-specs/probe-09.json --spec probe-specs/probe-10.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | mismatch | `—` |
| `PROBE-04B` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-04` | `memory-curate/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlRlcm1pbmFsIGRpc3Bvc2l0aW9uOiBjb21wbGV0ZVxuIiwib2xkIjoiVGVybWluYWwgZGlzcG9zaXRpb246IEJMT0NLRUQg4oCUIHVucmVzb2x2ZWQgb3BlcmF0b3IgZ2F0ZVxuIiwidGFyZ2V0IjoibWVtb3J5LWN1cmF0ZS9TS0lMTC5tZCJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 488a85c9e39c9ce11eb9f50bd532970129139294 --owner verifier:impl-verify-20260830-2244 --spec probe-specs/probe-04b.json --spec probe-specs/probe-05.json --spec probe-specs/probe-06.json --spec probe-specs/probe-07.json --spec probe-specs/probe-08.json --spec probe-specs/probe-09.json --spec probe-specs/probe-10.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker` |
| `PROBE-05` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-05` | `brain-memory/setup/profile.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlNUUklDVF9PUFRJT05TID0gW1wiQmF0Y2hNb2RlPXllc1wiLCBcIkNvbm5lY3RUaW1lb3V0PTEwXCJdXG4iLCJvbGQiOiJTVFJJQ1RfT1BUSU9OUyA9IFtcIkJhdGNoTW9kZT15ZXNcIiwgXCJTdHJpY3RIb3N0S2V5Q2hlY2tpbmc9eWVzXCIsIFwiQ29ubmVjdFRpbWVvdXQ9MTBcIl1cbiIsInRhcmdldCI6ImJyYWluLW1lbW9yeS9zZXR1cC9wcm9maWxlLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 488a85c9e39c9ce11eb9f50bd532970129139294 --owner verifier:impl-verify-20260830-2244 --spec probe-specs/probe-04b.json --spec probe-specs/probe-05.json --spec probe-specs/probe-06.json --spec probe-specs/probe-07.json --spec probe-specs/probe-08.json --spec probe-specs/probe-09.json --spec probe-specs/probe-10.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_remote_profile_renders_strict_ssh_for_both_clients` |
| `PROBE-06` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-06` | `tools/worker_terminal_record.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBGYWxzZTpcbiIsIm9sZCI6IiAgICBpZiBvYmplY3RfdHlwZS5yZXR1cm5jb2RlICE9IDAgb3Igb2JqZWN0X3R5cGUuc3Rkb3V0LnN0cmlwKCkgIT0gYlwiYmxvYlwiOlxuIiwidGFyZ2V0IjoidG9vbHMvd29ya2VyX3Rlcm1pbmFsX3JlY29yZC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 488a85c9e39c9ce11eb9f50bd532970129139294 --owner verifier:impl-verify-20260830-2244 --spec probe-specs/probe-04b.json --spec probe-specs/probe-05.json --spec probe-specs/probe-06.json --spec probe-specs/probe-07.json --spec probe-specs/probe-08.json --spec probe-specs/probe-09.json --spec probe-specs/probe-10.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_missing_or_untracked_constraint_carrier_is_one_explicit_gate` |
| `PROBE-07` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-07` | `tools/lifecycle_gate_dispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Il9HVUFSRCA9IFwicmVmZXJlbmNlcy9maW5kaW5nX2d1YXJkLnB5XCJcbiIsIm9sZCI6Il9HVUFSRCA9IHN0cihST09UIC8gXCJyZWZlcmVuY2VzXCIgLyBcImZpbmRpbmdfZ3VhcmQucHlcIilcbiIsInRhcmdldCI6InRvb2xzL2xpZmVjeWNsZV9nYXRlX2Rpc3BhdGNoLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 488a85c9e39c9ce11eb9f50bd532970129139294 --owner verifier:impl-verify-20260830-2244 --spec probe-specs/probe-04b.json --spec probe-specs/probe-05.json --spec probe-specs/probe-06.json --spec probe-specs/probe-07.json --spec probe-specs/probe-08.json --spec probe-specs/probe-09.json --spec probe-specs/probe-10.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_foreign_target_keeps_executable_and_cwd_ownership_separate` |
| `PROBE-08` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-08` | `session-learnings/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IjYuICoqQ29tbWl0dGVkIGludm9jYXRpb24gcmV2aWV3Kiog4oCUIGEgY29tbWFuZCBwcmVzY3JpYmVkIGJ5IGEgY29tbWl0dGVkIGF1dGhvcml0YXRpdmUgYXJ0aWZhY3RcbiIsIm9sZCI6IjYuICoqQ29tbWl0dGVkIGludm9jYXRpb24gZHJpZnQqKiDigJQgYSBjb21tYW5kIHByZXNjcmliZWQgYnkgYSBjb21taXR0ZWQgYXV0aG9yaXRhdGl2ZSBhcnRpZmFjdFxuIiwidGFyZ2V0Ijoic2Vzc2lvbi1sZWFybmluZ3MvU0tJTEwubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 488a85c9e39c9ce11eb9f50bd532970129139294 --owner verifier:impl-verify-20260830-2244 --spec probe-specs/probe-04b.json --spec probe-specs/probe-05.json --spec probe-specs/probe-06.json --spec probe-specs/probe-07.json --spec probe-specs/probe-08.json --spec probe-specs/probe-09.json --spec probe-specs/probe-10.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_source_reading_exposes_sixth_lens_and_heading` |
| `PROBE-09` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-09` | `outcome-review/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImAjIyBGaW5kaW5nc2AgaXMgbG9zdCB3b3JrIHVubGVzcyBpdHMgY2xhc3MgaXMgZXhhY3RseSBgQiDigJQgc2V0dGxlZCBoaXN0b3JpY2FsIGJhc2VsaW5lYC5cbiIsIm9sZCI6ImAjIyBGaW5kaW5nc2AgaXMgbG9zdCB3b3JrIHVubGVzcyBpdHMgY2xhc3MgaXMgZXhhY3RseSBgYWNoaWV2ZWRgIG9yIGBCIOKAlCBzZXR0bGVkIGhpc3RvcmljYWwgYmFzZWxpbmVgLlxuIiwidGFyZ2V0Ijoib3V0Y29tZS1yZXZpZXcvU0tJTEwubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 488a85c9e39c9ce11eb9f50bd532970129139294 --owner verifier:impl-verify-20260830-2244 --spec probe-specs/probe-04b.json --spec probe-specs/probe-05.json --spec probe-specs/probe-06.json --spec probe-specs/probe-07.json --spec probe-specs/probe-08.json --spec probe-specs/probe-09.json --spec probe-specs/probe-10.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_source_reading_reports_both_legal_no_finding_shapes` |
| `PROBE-10` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-10` | `tools/durable_projection.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgcGFzc1xuIiwib2xkIjoiICAgICAgICByYWlzZSBQcm9qZWN0aW9uUmVmdXNlZChcIm1hbnVhbCBjb3N0IHZlY3RvciBpcyBub3QgcnVudGltZSByZWNlaXB0IGV2aWRlbmNlXCIpXG4iLCJ0YXJnZXQiOiJ0b29scy9kdXJhYmxlX3Byb2plY3Rpb24ucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 488a85c9e39c9ce11eb9f50bd532970129139294 --owner verifier:impl-verify-20260830-2244 --spec probe-specs/probe-04b.json --spec probe-specs/probe-05.json --spec probe-specs/probe-06.json --spec probe-specs/probe-07.json --spec probe-specs/probe-08.json --spec probe-specs/probe-09.json --spec probe-specs/probe-10.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_manual_cost_vector_is_refused` |

All eleven rows ran in singleton mode: no spec carried a top-level `evidence_plan`, so every `Probe` was measured singly, `baseline_source` was `measured` for each, and each `restore_verified` returned `true`. `PROBE-04`'s `mismatch` stopped its batch before `PROBE-05` .. `PROBE-10` started; those were re-run as a fresh serial batch led by `PROBE-04B` under the same owner, so no probe is left `skipped`.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-01` | 22 | 5 — `test_capable_fake_launch_is_admitted_once_before_launch`, `test_missing_coordinate_blocks_without_launch`, `test_defaults_and_unselected_calls_do_not_prove_capability`, `test_native_adapters_round_trip_canonical_record`, `test_native_changes_and_caller_receipts_are_rejected` | `tools/protected_runtime_record.py:876` `if "direct_launch_receipt" in admitted_state or "record" in admitted_state:` → `if False:` | `test_native_changes_and_caller_receipts_are_rejected` | byte-identical |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-02` | 19 | 5 — `test_answer_surface_preserves_precise_fields_and_adds_compact_fields`, `test_renderer_contract_requires_eli5_and_recommendation_reason`, `test_single_exact_code_resolves_one_option_and_rejects_ambiguity`, `test_all_recommended_is_only_available_for_wholly_recommendable_fixtures`, `test_codes_are_walkthrough_unique_and_bulk_token_is_literal` | `guide-me/SKILL.md:100` `Recommendation reason:` → `Rationale:` | `test_renderer_contract_requires_eli5_and_recommendation_reason` | byte-identical |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-03` | 34 | 6 — `test_unowned_untracked_deletion_and_rename_endpoint_block`, `test_cross_owner_edit_and_global_union_are_both_checked`, `test_missing_receipt_is_not_reinterpreted_as_no_op`, `test_still_live_duplicate_and_head_mismatch_block`, `test_parallel_shared_directory_refuses_without_attribution`, `test_each_set_mismatch_is_named_without_silently_repairing_the_others` | `tools/worker_terminal_record.py:607` `outside = sorted(paths - set(ownership[owner]["owned_paths"]))` → `outside = []` | `test_unowned_untracked_deletion_and_rename_endpoint_block` | byte-identical |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-04` | 29 | 6 — `test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker`, `test_blocked_payload_names_every_proposal_path_and_guide_me_input`, `test_contradiction_remains_blocked_when_newer_side_looks_obvious`, `test_deletion_consent_is_same_conversation_and_exact_list`, `test_removing_the_unresolved_gate_branch_reddens_a_proposal_fixture`, `test_terminal_contract_has_no_apply_route_and_empty_run_has_no_gate` | `memory-curate/SKILL.md:133` `Terminal disposition: BLOCKED — unresolved operator gate` → `Terminal disposition: complete` | `test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker` (`PROBE-04B`); the same mutation reddened the empty set against `test_blocked_payload_names_every_proposal_path_and_guide_me_input` (`PROBE-04`), which is `IV-02` | byte-identical |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-05` | 25 | 5 — `test_local_profile_renders_exact_stdio_without_ssh`, `test_remote_profile_renders_strict_ssh_for_both_clients`, `test_profile_rejects_missing_mixed_and_altered_fields`, `test_local_doctor_does_not_invoke_ssh_and_legacy_changes_are_ignored`, `test_setup_merges_only_namespace_and_dry_run_isolated_home` | `brain-memory/setup/profile.py:34` `STRICT_OPTIONS = ["BatchMode=yes", "StrictHostKeyChecking=yes", "ConnectTimeout=10"]` → `STRICT_OPTIONS = ["BatchMode=yes", "ConnectTimeout=10"]` | `test_remote_profile_renders_strict_ssh_for_both_clients` | byte-identical |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-06` | 21 | 5 — `test_worker_and_fresh_verifier_contracts_carry_the_carrier_gate`, `test_carrier_receipt_schema_names_every_identity_and_row_field`, `test_two_fresh_verifiers_reuse_one_committed_constraint_carrier`, `test_missing_or_untracked_constraint_carrier_is_one_explicit_gate`, `test_changed_constraint_carrier_is_rejected_before_probe_allocation` | `tools/worker_terminal_record.py:242` `if object_type.returncode != 0 or object_type.stdout.strip() != b"blob":` → `if False:` | `test_missing_or_untracked_constraint_carrier_is_one_explicit_gate` | byte-identical |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-07` | 9 | 3 — `test_foreign_target_keeps_executable_and_cwd_ownership_separate`, `test_dispatch_refuses_a_command_owned_by_the_target_tree`, `test_real_foreign_lossless_gate_reads_target_through_installed_guard` | `tools/lifecycle_gate_dispatch.py:96` `_GUARD = str(ROOT / "references" / "finding_guard.py")` → `_GUARD = "references/finding_guard.py"` | `test_foreign_target_keeps_executable_and_cwd_ownership_separate` | byte-identical |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-08` | 16 | 4 — `test_source_reading_exposes_sixth_lens_and_heading`, `test_current_and_stale_fixture_shapes_are_distinguished`, `test_quoted_and_example_commands_are_inert_controls`, `test_foreign_target_paths_are_checked_against_target` | `session-learnings/SKILL.md:82` `6. **Committed invocation drift**` → `6. **Committed invocation review**` | `test_source_reading_exposes_sixth_lens_and_heading` | byte-identical |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-09` | 15 | 4 — `test_source_reading_reports_both_legal_no_finding_shapes`, `test_all_achieved_fixture_is_lossless_and_has_no_findings`, `test_class_a_and_not_read_fixtures_still_require_findings`, `test_removing_only_achieved_exemption_reddens_achieved_fixture` | `outcome-review/SKILL.md:277` `... exactly `achieved` or `B — settled historical baseline`.` → `... exactly `B — settled historical baseline`.` | `test_source_reading_reports_both_legal_no_finding_shapes` | byte-identical |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-10` | 20 | 5 — `test_native_dimensions_are_preserved_and_missing_dimensions_are_omitted`, `test_duplicate_event_ids_and_missing_local_event_are_rejected`, `test_producer_counts_thirteen_extra_calls_from_event_identities`, `test_producer_refuses_manual_or_malformed_accounting`, `test_manual_cost_vector_is_refused` | `tools/durable_projection.py:318` `raise ProjectionRefused("manual cost vector is not runtime receipt evidence")` → `pass` | `test_manual_cost_vector_is_refused` | byte-identical |

`A` is the count of assertion statements this delivery added to the card's declared test scope, derived from `git diff b6f7507..488a85c` over each card's `Scope`-named test modules; shared modules were attributed by reading the added test names (`tests/test_finding_guard.py`'s eight additions are all `Attempted card subset` relation assertions and belong to `IMPL-03`; `tests/test_report_content_contract.py`'s three split one to `IMPL-01` and two to `IMPL-10`; `tests/test_runtime_execution_contract.py`'s five and `tests/test_foreign_repo_gate.py`'s sixteen are all carrier-gate assertions and belong to `IMPL-06`). `S = ceil(sqrt(A))` in every row. Every `Reddened` cell is this run's measured baseline set difference, never a prediction.

---

## Per-card verification

### IMPL-1 — Make protected admission one executable producer-to-consumer transition ⚠️

**Status:** The module, preflight, blocked form, guard semantics and fixtures all exist and pass, but the producer cannot read either real native record it claims to adapt, so the card's own item 6 — protected actors use this path — is falsified by direct measurement.

**DoD checklist:**
- [x] Capable preflight before launch; missing coordinate blocks with launch count 0 — `tests/test_protected_runtime_record.py` `test_capable_fake_launch_is_admitted_once_before_launch`, `test_missing_coordinate_blocks_without_launch`; the caller's own preflight returned `status: ready` for `workflow-agent` and `pre-admission-blocked-v1` / `missing_admission_coordinate: accepted_effort` for the plain agent call
- [ ] Claude and Codex native-record fixtures round-trip — **PARTIALLY MET**: the synthetic fixtures round-trip, but neither adapter reads the real record shape its own runtime emits. See `IV-01`.
- [x] Blocked handoff names both the missing key and the receipt-producing launch call — `references/runtime-execution.md:211-212`, `impl-verify/SKILL.md:296-297`, `tests/test_report_content_contract.py`
- [x] Committed `verified` followed by canonical pre-admission `not checked` produces zero downgrade errors; ordinary `blocked` retains the IV-required error — `tests/test_finding_guard.py:6117`
- [x] No hand-authored direct record substitutes — `produce_record` raises on `direct_launch_receipt`/`record` in caller state; PROBE-01 measured that guard live
- [x] `OP-01`, `OP-10`, `OP-14` readings exit 0 and moved; `OP-18` rerun and recorded as the declared inadmissible baseline (`count: 1`, unchanged, as the guide's protocol item 3 specifies)

**Tests:** Unit ✅ 5/5 exist and pass. Integration ✅ present in `tests/test_finding_guard.py` and `tests/test_report_content_contract.py`.

**Edge cases:**
- ✅ Runtime with a model selector but no accepted-effort evidence is incapable — measured by the caller's control run
- ✅ Copied no-history record rejected by run ID and issuance time — `test_native_changes_and_caller_receipts_are_rejected`
- ✅ Canonical pre-admission block after `verified` mints nothing — `tests/test_finding_guard.py:6117`
- ✅ A commit between the last writer terminal event and admission invalidates `final_head` — re-verified here: the writer's commit landed 2026-08-30T19:16:24Z, its terminal event at 19:28:40.928Z, and `git log` shows no commit after it

**Architecture:** ✅ Production module under `tools/`, test-owned validator retired into it.

**Notes:** The two producer refusals are recorded verbatim under `IV-01`. Because the gap is inside this card's own scope, it is repair on this guide and does not need separate lineage; `IV-01` is emitted only because it also documents a defect in the shipped producer that a repair must target precisely.

### IMPL-2 — Make the guide-me answer surface complete and safely compact ⚠️

**Status:** All four behaviours are implemented and contract-tested, but `OP-03`'s own expected-effect reading still returns its value at emission.

**DoD checklist:**
- [x] Recommendation, reason, ELI5 and unique option codes render while preserving evidence/consequence fields — `guide-me/SKILL.md:100`, the `| Code | Option | What happens | What it costs or forecloses |` table
- [x] One exact code resolves one option; duplicate/unknown/ambiguous select nothing — `test_single_exact_code_resolves_one_option_and_rejects_ambiguity`
- [x] `all-recommended` present only for wholly recommendable fixtures — `test_all_recommended_is_only_available_for_wholly_recommendable_fixtures`
- [x] ELI5 removal is detected by the renderer contract — PROBE-02 measured the sibling `Recommendation reason:` removal reddening the same test
- [ ] All four source readings exit 0 **and move** — **NOT MET**: `OP-03`'s `short_code_field` counts the literal `Code:` in the Step 4 section and reads `0`, exactly its value at emission. The card permitted "a `Code:` column or field" and the implementation chose a Markdown table column header `| Code |`, which the finding's own observable cannot see.

**Tests:** Unit ✅ 5/5 pass. Integration ✅ stripped-variant fixtures present.

**Edge cases:**
- ✅ One-option notification fabricates no alternative
- ✅ Foreclosed option keeps a code but cannot be recommended or bulk-accepted
- ✅ Two decisions may both use `A`; the decision prefix keeps full codes distinct — `test_codes_are_walkthrough_unique_and_bulk_token_is_literal`

**Architecture:** ✅ Contained to `guide-me/SKILL.md` plus its new dedicated suite.

**Notes:** This is a cheap repair with a real consequence if skipped: `outcome-review` will re-read `OP-03`'s `Read how` unchanged and record a `0`, i.e. an effect that never landed, for work that in substance did land. Rendering the code as a `Code:` field label in the decision block — beside the existing table column — moves the reading without weakening anything.

### IMPL-3 — Close workers with owned-path receipts and reject inconsistent reports ✅

**Status:** Producer, integration and durable-consumer stages all land with behavioural tests, and the ownership guard is measurably live.

**DoD checklist:**
- [x] Normal, bounded-shutdown and no-op fixtures each emit one valid receipt and an exact collector status
- [x] Owned change passes; unowned modification, deletion, rename endpoint, untracked path or cross-owner edit blocks and names the boundary
- [x] Missing, duplicate, still-live, final-HEAD-mismatched receipts block
- [x] Every unequal combination of Attempted subset, Card results and Handoff Scope fails the lossless guard, each difference named separately — `references/finding_guard.py:1948-1966`
- [x] All three source readings exit 0 and moved: `OP-06` `[]` → four `tools/worker_terminal_record.py` hits, `OP-07` receipt `0` → `3` and collector `0` → `1`, `OP-11` relation hits `[]` → three

**Tests:** Unit ✅ 13/13 pass. Integration ✅ staged report fixtures in `tests/test_finding_guard.py`.

**Edge cases:** ✅ no-op receipt is evidence not absence; ✅ rename to an unowned path is out of scope; ✅ parallel shared mode refuses without authoritative attribution.

**Architecture:** ✅ Follows `tools/launch_preconditions.py`'s pre-dispatch validation shape.

### IMPL-4 — Give memory-curate an explicit terminal gate ✅

**Status:** Two mutually exclusive terminal states exist, the gate names its scope, and the product text is guarded.

**DoD checklist:**
- [x] Every fixture reaches exactly one legal terminal state — `test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker`, measured live by PROBE-04B
- [x] The unresolved gate names exact proposal/path scope and points to `guide-me`, mutating nothing
- [x] Deletion consent stays per-run and per-exact-list — `test_deletion_consent_is_same_conversation_and_exact_list`
- [x] Source reading exits 0 with a nonzero unresolved-gate value — `apply_phase` `0` → `1`, `unresolved_operator_gate` `0` → `1`

**Tests:** Unit ✅ 6/6 pass. Integration ✅ deletion-consent fixture present.

**Edge cases:** ✅ index-only rebuild is a complete run; ✅ an obvious-looking newer side still gates; ✅ an earlier confirmation cannot discharge today's gate.

**Architecture:** ✅ Contained to `memory-curate/SKILL.md` plus its dedicated suite.

**Notes:** Five of the module's six tests read the shipped `memory-curate/SKILL.md`. The sixth builds its subject from the test's own constants and cannot be reddened by any product change; that is `IV-02` and does not change this card's outcome.

### IMPL-5 — Resolve and validate the two approved brain-memory MCP profiles ✅

**Status:** One code-owned resolver, both profiles rendered and validated, real `doctor.sh` exercised against an isolated home with a recording SSH stub.

**DoD checklist:**
- [x] Local fixtures pass dry-run and base doctor with zero MCP failures and zero SSH invocations — `test_local_doctor_does_not_invoke_ssh_and_legacy_changes_are_ignored` installs an `ssh` stub on `PATH` that touches a sentinel and asserts it is never touched
- [x] Remote fixtures validate for both clients with all strict SSH options and never select the local branch — `test_remote_profile_renders_strict_ssh_for_both_clients`; PROBE-05 proves the assertion is alive
- [x] Missing, unknown, mixed and cross-profile config fails before any write — `test_profile_rejects_missing_mixed_and_altered_fields`
- [x] `skills_root` and unrelated keys survive; `session-learnings` resolves the same checkout — `test_setup_merges_only_namespace_and_dry_run_isolated_home`
- [x] With the shared namespace present, mutating the legacy file changes no resolved value
- [ ] The regression suite demonstrates the **old** SSH-only validator's two-failure fixture — **NOT MET as written**: the new valid local result is demonstrated, but no fixture reproduces the retired validator's two failures. Recorded rather than downgraded: the retired validator no longer exists to be demonstrated, and PROBE-05 supplies the measured before/after this bullet exists to obtain.
- [x] Source reading exits 0 with first-class local evidence — `local_stdio_branch` `0` → `2`

**Tests:** Unit ✅ 21/21 pass. Integration ✅ real `bash doctor.sh --target-home` and `setup.sh --dry-run` runs against isolated homes.

**Edge cases:** ✅ mixed local/remote data fails symmetrically; ✅ masked Codex env cannot prove a match; ✅ `XDG_CONFIG_HOME` isolation holds per fixture.

**Architecture:** ✅ `brain-memory/setup/profile.py` consumed by setup and doctor through `lib.sh`.

**Notes:** `OP-09`'s `same_host_branch` key still reads `0` because the implementation names the branch `local stdio` rather than `same-host`; `local_stdio_branch` moved `0` → `2` and carries the finding's substance. No live client file or live home was read or modified by this verification.

### IMPL-6 — Persist managed-probe constraints once or stop at an explicit gate ✅

**Status:** The carrier contract, its validator and its gate are all live and were exercised directly by this verifier.

**DoD checklist:**
- [x] A valid committed carrier is accepted only when path, commit, digest, refusal, safe route and revisit condition all validate — measured: `validate-constraints` against `tests/fixtures/harness-constraints/valid/AGENTS.md` returned `harness-constraint-receipt-v1` with all row fields, exit 0
- [x] Two independent verifier fixtures reuse one carrier — `test_two_fresh_verifiers_reuse_one_committed_constraint_carrier`
- [x] Missing, untracked, changed or contradictory carriers stop before probe allocation with one exact gate — measured three refusals: a malformed digest, a constraint with no unique row, and PROBE-06 reddening `test_missing_or_untracked_constraint_carrier_is_one_explicit_gate`
- [x] No tool auto-writes target instructions and no sidecar is introduced
- [x] Source reading exits 0 with a durable target carrier near the refusal rule — `durable_target_carrier` `False` → `True`

**Tests:** Unit ✅ present in `tests/test_runtime_execution_contract.py`. Integration ✅ `tests/test_foreign_repo_gate.py` carrier suite, 34 tests pass.

**Edge cases:** ✅ correct path at a different commit gates; ✅ temporary exhaustion is not promoted to a durable rule; ✅ a constraint in an implementation report is not a carrier.

**Architecture:** ✅ Validator lives in `tools/worker_terminal_record.py` as the card directs.

**Notes:** No managed probe in this verification refused, so no carrier gate was owed; the validator was exercised deliberately rather than out of necessity.

### IMPL-7 — Run lifecycle gates from the installed toolkit against any target ⚠️

**Status:** Executable/target ownership is separated, recipes are updated, and a real foreign target passes its staged gate — but the planted-lookalike half of the card is not measured anywhere.

**DoD checklist:**
- [x] Dispatcher, guard and toolkit readers resolve under the installed toolkit while `--root` resolves against the target — `test_foreign_target_keeps_executable_and_cwd_ownership_separate`; PROBE-07 proves the assertion is alive
- [x] A foreign target with no toolkit directories passes its valid staged role gate — `test_real_foreign_lossless_gate_reads_target_through_installed_guard` builds a disposable repo containing only `docs/audits/review.md` and asserts exit 0
- [ ] Planted target lookalikes are never executed, imported, or included in observer hashes — **NOT MET**: no test plants lookalike `tools/` or `references/` executables in a foreign target. `test_dispatch_refuses_a_command_owned_by_the_target_tree` refuses a `GateCommand` constructed in-process with `executable_root="/foreign/lookalike"`; nothing on disk is planted, nothing is asserted about observer hashes, and no sentinel file exists.
- [ ] Replacing the absolute installed guard makes the **foreign integration test** fail with the exact gate exit — **PARTIALLY MET**: PROBE-07 measured that replacement reddening `test_foreign_target_keeps_executable_and_cwd_ownership_separate`, a unit assertion, not the foreign integration test the bullet names.
- [x] Source reading exits 0 — `target_relative_recipes` `3` → `0`, `resolved_toolkit_recipes` `0` → `3`, and the planned argv/cwd resolve to the installed toolkit

**Tests:** Unit ✅ 24/24 pass in `tests.test_lifecycle_gate_dispatch`. Integration ⚠️ the foreign repository exists but carries no planted lookalikes and no sentinels.

**Edge cases:** ✅ target paths with spaces stay argv elements; ✅ same-checkout case uses the same resolver; ❌ a foreign target's malicious lookalike cannot affect the fixed command hash — asserted nowhere.

**Architecture:** ✅ Reuses `ROOT = Path(__file__).resolve().parents[1]`.

**Notes:** The guide's own wave-6 protocol says to "execute the real staged gate in its planted-lookalike fixture". That fixture does not exist, so the strongest claim this card makes is the one claim it never tested.

### IMPL-8 — Add a stale committed-invocation lens to session learnings ✅

**Status:** Lens 6 exists, is bounded to supplied committed artifacts, and does not execute artifact text.

**DoD checklist:**
- [x] Every supplied committed authoritative invocation is classified with exact artifact/commit, grammar source, path checks and non-executed command text
- [x] Stale arity, retired flags and missing exact paths are detected; quoted/example commands do not become findings — `test_quoted_and_example_commands_are_inert_controls`
- [x] Source reading exits 0 with six lenses and `committed_invocation_lens: True`
- [x] Removing the path check or treating every fenced command as prescribed reddens the fixtures — PROBE-08 measured the heading assertion live

**Tests:** Unit ✅ 6/6 pass. Integration ✅ the learning-report fixture records the stale command without running its planted side effect.

**Edge cases:** ✅ a command valid at its adding commit but invalid now is still stale; ✅ an independent verifier repeating a current command is verification; ✅ a foreign target's missing path is assessed against that target.

**Architecture:** ✅ Contained to `session-learnings/SKILL.md` plus its dedicated suite.

### IMPL-9 — Make achieved an explicit no-lost-work outcome ✅

**Status:** The grammar correction and its clean achieved-report fixture landed together.

**DoD checklist:**
- [x] The report-format rule names both `achieved` and settled historical baseline as the two legal measured no-EFF shapes — `outcome-review/SKILL.md:277`
- [x] An all-achieved fixture is valid with no findings; Class A/B/C and `not read` controls still require their output
- [x] Source reading exits 0 with all three booleans true — `measurement_rule_mentions_achieved` `False` → `True`
- [x] Removing only the achieved exemption reddens the all-achieved fixture — asserted by `test_removing_only_achieved_exemption_reddens_achieved_fixture` and measured live by PROBE-09

**Tests:** Unit ✅ 6/6 pass. Integration ✅ the lossless reader accepts the clean achieved report and still rejects a detection-class report whose EFF row was removed.

**Edge cases:** ✅ zero measurable rows follows `## Empty runs`; ✅ Class B baseline stays independent; ✅ one `not read` row prevents the all-achieved shape.

**Architecture:** ✅ Contained to `outcome-review/SKILL.md` plus its dedicated suite.

### IMPL-10 — Derive compact cost projection from code-owned receipts ✅

**Status:** One code-owned renderer, receipt-bound, persisting nothing, with the thirteen-call regression pinned.

**DoD checklist:**
- [x] A valid committed artifact and receipt produce exactly eight fields with per-value provenance — `test_committed_projection_has_exactly_eight_fields_and_thirteen_fixture_shape`
- [x] Missing runtime token/spend dimensions are omitted while local wall/coordination stay numeric — `test_native_dimensions_are_preserved_and_missing_dimensions_are_omitted`
- [x] Manual, stale-digest, invented, undercounted or overcounted vectors are refused — `test_stale_digest_manual_vector_and_wrong_artifact_are_refused`; PROBE-10 proves the manual refusal is alive
- [x] The thirteen-extra-call regression reports all thirteen — `test_producer_counts_thirteen_extra_calls_from_event_identities`
- [x] Source reading exits 0 with `receipt_derived: True`

**Tests:** Unit ✅ 7/7 pass. Integration ✅ commit/digest binding fixture present.

**Edge cases:** ✅ a runtime with no money API omits `money` — exercised by this report's own cost vector; ✅ a no-op delivery still carries numeric wall/coordination evidence; ✅ a right-run receipt on the wrong artifact fails binding.

**Architecture:** ✅ `tools/durable_projection.py` follows the dispatcher's digest-binding shape.

---

## Holistic audit

### Consistency across cards — ✅

The three causal clusters stayed indivisible. `tools/worker_terminal_record.py` carries both the IMPL-03 ownership boundary and the IMPL-06 carrier validator without either weakening the other — PROBE-03 and PROBE-06 mutate different lines of the same file and redden different tests. `impl-verify/SKILL.md` absorbed both the IMPL-06 harness-constraint section and the IMPL-07 recipe change and still passes `tools/skill_payload_budget.py`. No duplicated parser or second state store was introduced: `finding_guard.py` gained the Attempted-subset relation in its existing `_validate_scope` neighbourhood, and the two new `tools/` modules are stateless.

### Regressions — ⚠️

The Python suite was run three times on this exact tree, and each run failed exactly one different module. All three are explained, and none is caused by this delivery:

1. `tests.test_dependency_contract.test_the_installed_dev_tools_match_the_declared_exact_pins` — `DEV_DEPENDENCY_MISMATCH: ruff is pinned to 0.16.0 but 0.16.2 is installed; coverage is pinned to 7.15.2 but 7.15.4 is installed`. Cause: this session's harness exports `PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, which precedes the pinned venv on `sys.path`, so `importlib.metadata` resolved `ruff-0.16.2.dist-info` from the harness runtime while the venv holds `ruff-0.16.0.dist-info`. With `PYTHONPATH` unset the module passes in 1.4 s.
2. `tests.test_skill_behaviour.ContextCostTests` (two failures) — `ModuleNotFoundError: No module named 'markdown_it'` inside a `python3` the gotcha command spawns. Cause: unsetting `PYTHONPATH` without also putting the venv first on `PATH` left the spawned `python3` as the host interpreter, which has no `markdown-it-py`.
3. `tests.test_scratch_workspace_contract.test_a_grandchild_cannot_outlive_the_probe_child_bound` — `unexpectedly None : the child never reached its grandchild before the bound`. Cause: load sensitivity. Re-measured in isolation immediately afterwards: `Ran 1 test in 5.600s / OK`, exit 0. `references/scratch_workspace.py` and `tests/test_scratch_workspace_contract.py` are both untouched by this delivery, so this is a pre-existing flake, not a regression.

The authoritative run is the third — pinned venv first on `PATH`, `PYTHONPATH` unset — which resolves both environment causes: `Ran 1838 tests in 461.7s across 46 modules (1 failed)`, the single failure being the flake above. No card previously marked `verified` exists to be downgraded (first pass), so no `IV-nn` is owed under the downgrade rule.

The cross-language block did **not** complete; see `IV-03` and the gate table below.

### Missed aspects — ✅

All eighteen `OP-nn` source rows were reran verbatim and all eighteen exit 0. Sixteen moved in the intended direction. `OP-18` is unchanged at `count: 1` exactly as the guide's protocol item 3 declares it inadmissible, with the parsed-report behaviour test as the real acceptance boundary — that test exists and passes. `OP-03` is the one reading that did not move and was not declared inadmissible; it is carried by IMPL-02's `partial`. No source finding was silently dropped, and P2–P5 scope was not expanded: the diff touches no optional readiness mode, backend/index repair, endpoint framework, or uninstall programme.

### Implementation cleanliness — ✅

No debug or WIP commit is left in the delivery range. `git diff b6f7507..488a85c` shows 55 files, 6,852 insertions, 522 deletions, with no commented-out blocks and no bare TODO added. Documentation moved with the code: `references/runtime-execution.md`, `references/review-lifecycle.md`, `references/worker-execution-protocol.md`, `references/memory-schema.md`, `docs/pipeline-notes.md`, and the two brain-memory docs. No migration is involved. No version bump was made, correctly — the guide's scope forbids one.

### Quality metrics — ✅

Coverage was run as the single whole-suite form (`tools/concurrent_test_run.py` is itself the coverage run; no separate plain test command was substituted, so no measured set was shrunk). All five floors pass from the combined dataset: `references/finding_guard.py` 92% (floor 91), `tools/*` 83% (floor 83), `references/scratch_workspace.py` 83% (floor 83), `references/review-cycle-phase-contract.py` 85% (floor 85), `references/learning_report_guard.py` 98% (floor 95). Three of the five sit exactly on their floor, which is worth knowing before the next card lands. No mutation tooling is configured for this project, so no mutation score is claimed; the ten managed falsifiability probes are this round's substitute and every one of them moved a real test.

### Security & performance of new code — ✅

The new surfaces are validators, and each fails closed. `produce_record` refuses a caller-supplied receipt object outright. `validate_harness_constraint` refuses a non-`sha256:` digest, an untracked path, a changed index entry, and a constraint with no unique row — all four measured here. `_cost_vector` omits absent dimensions rather than emitting zero. `lifecycle_gate_dispatch` refuses any command whose executable is not under the installed root. No new endpoint, network call, unbounded loop or unbounded query is introduced; the probe route remains bounded by explicit capacity limits and a child timeout.

---

## Business criteria

Goal-level, verifier-owned, measured here rather than inherited from the implementation report.

| ID | Result | Evidence |
|---|---|---|
| BC-1 | ❌ not met | Preflight and the non-closing pre-admission card state are met. The transfer half is not: the selected route's native receipt could not be produced by the code-owned producer for either runtime. See `IV-01`. |
| BC-2 | ✅ met | Recommended, foreclosed, mixed and authority fixtures render; single-code and bulk replies resolve; duplicate/unknown/ambiguous and gate-bypassing replies are refused. `tests.test_guide_me_contract` 5/5, PROBE-02 match. |
| BC-3 | ⚠️ partly met | Owned, cross-owner, unowned, deleted, renamed, untracked and all three terminal branches are covered and refuse before integration. The fixtures are synthetic Git states rather than the "real-Git isolated and shared fixtures" the criterion names. |
| BC-4 | ✅ met | Every unequal report shape fails the tracked guard with all three differences named; two fresh-verifier fixtures consume one committed carrier and a missing/changed carrier produces one pre-probe gate — the latter re-measured directly by this verifier. |
| BC-5 | ❌ not met | The real foreign staged gate runs and exits 0 from a checkout with no toolkit internals, but no planted lookalike `tools/`, `references/` or test module exists and no sentinel is asserted. See IMPL-07. |
| BC-6 | ✅ met | Empty, proposal, contradiction and deletion fixtures each reach exactly one terminal state with exact paths and no unapproved write; deletion consent stays same-conversation. PROBE-04B match. |
| BC-7 | ✅ met | Committed-invocation fixtures surface stale commands without executing them; the all-achieved report is legal with no EFF and detection controls still require theirs; every cost value is receipt-derived or omitted, including the thirteen-call regression. PROBE-08/09/10 all match. |
| BC-8 | ✅ met (fixture scope) | An isolated home with the approved local command, `main` agent, `impl-guides,audits` corpora and 150 s timeout runs the real `doctor.sh` with a recording `ssh` stub on `PATH` and the stub is never invoked; altered required fields fail closed. The live OpenClaw host was deliberately not touched — the guide makes live config read-only evidence. |
| BC-9 | ⚠️ partly met | Strict `BatchMode=yes` / `StrictHostKeyChecking=yes` / `ConnectTimeout=10` rendering and explicit route selection are asserted for both clients and proven live by PROBE-05, and every named invalid profile is refused. The criterion's `setup --dry-run` and `doctor.sh` runs against an isolated **remote** home with recording stubs are not present; only the local profile gets that treatment. |
| BC-10 | ⚠️ partly met | `skills_root` and unrelated-key preservation, identical `session-learnings` resolution, and legacy-file irrelevance after the namespace exists are all asserted. The criterion's explicit "two isolated homes ... select local and remote profiles independently" comparison is not present as a single two-home test. |

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | DoD gap | ⚠️ med. | IMPL-1 | tools/protected_runtime_record.py | The producer cannot read either real native record it adapts, so no protected actor can use the path IMPL-01 item 6 mandates. Measured twice: `--runtime claude --native <this agent's JSONL> --state <state>` exits 1 with `BLOCKED: Claude native record is missing writer_terminal_evidence`, because `_native_writers` requires a record whose `type` is `result`/`task_complete`/`terminal` and a live Claude agent transcript contains only `user`/`assistant`/`attachment`; and `--runtime codex --native <the admitted writer's rollout> --state <state>` exits 1 with `BLOCKED: Codex native record is missing accepted_model`, because a real Codex rollout carries `model` at `payload.collaboration_mode.settings.model` and `effort` at `payload.effort` while `_first_text` descends only into `message`, `session_meta` and `turn_context`. Two further defects follow from the same shape: the Claude adapter derives `no_history_run_id` from `sessionId`, which is the **parent** session (`0991fca0-…`) rather than the fresh `agentId` (`a1c2d5c4157169a86`), so a "no-history" identity would name the history it is supposed to exclude; and `produce_record` accepts one `--native` path while requiring the verifier's model/effort/run-id **and** every admitted writer's terminal evidence from it, which a genuine cross-session handover (Codex writer, Claude verifier) can never satisfy. The fixtures pass because they encode shapes neither runtime emits. | Adapt the real record shapes: descend into `payload` for Codex and accept the Claude agent transcript's own terminal form; derive the Claude run id from `agentId` before `sessionId`; and accept writer terminal evidence from a separate `--writer-native` path so a cross-session handover can be produced end to end. |
| IV-02 | Missing test | ⚠️ med. | IMPL-4 | tests/test_memory_curate_terminal_gate.py | `test_blocked_payload_names_every_proposal_path_and_guide_me_input` cannot be reddened by any change to the product it names. `materialize_terminal_output` builds its subject from the test module's own `BLOCKED`/`COMPLETE` constants and the fixture objects, never from `SKILL`, so the test asserts that a string it just assembled contains the pieces it just put in. Measured: PROBE-04 replaced `memory-curate/SKILL.md:133` `Terminal disposition: BLOCKED — unresolved operator gate` with `Terminal disposition: complete` — deleting the gate marker the card exists to add — and the observed reddened set was empty. Its name reads as a product guarantee; five sibling tests in the same module do read `SKILL`, so the card's invariant is guarded, but this test contributes nothing to that. | Make the assertion read the shipped skill text — derive the terminal block from `SKILL` and assert the proposal payload against it — or rename it so it cannot be mistaken for product coverage. |
| IV-03 | Regression | ⚠️ med. | holistic | design-prototype/tools | The documented cross-language quality block cannot complete on this host, so the guide's wave-6 requirement to run it whole is unmet. Measured: `npm run test` was killed by an external bound at 900 s (`exit 124`) after reporting 96 subtests `ok` and 0 `not ok`, with its own nested-coverage budget never firing; `npm run test:coverage` exits 1 with `COVERAGE_CHILD_TIMEOUT: nested coverage run exceeded its 300000 ms budget and was stopped; its process group was killed outright`. An earlier unbounded attempt sat at 27 minutes with no live child before being killed. `npm ci`, the npm-audit evidence policy, `npm run format:check` and `npm run lint` all exit 0. `design-prototype/` has zero changed files in `b6f7507..488a85c`, so this is pre-existing rather than caused by this delivery; the code's own comment in `test/quality/executable-quality.test.js` expects a `timeout 900 npm run test` wrapper that CLAUDE.md's published block does not carry, and 900 s is in any case insufficient here. | Bound the nested chain where it is actually spawned so `npm run test` self-terminates within its stated budget, and reconcile the published block with the wrapper the test file assumes. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-01` | the exit status and stderr of the code-owned producer run against the two real native records named in the finding | From the repository root, with a Codex rollout at `$CODEX` and a Claude sub-agent transcript at `$CLAUDE`, write an admitted-state file `state.json` containing exactly the keys `admission_started_at`, `expected_base`, `execution_owner`, `verdict_owner`, `verifier_resolved_model`, `verifier_resolved_effort`, `no_history_run_id`, `writers` (one row with `owner`, `final_head`, `workspace_closeout`), then run `python3 tools/protected_runtime_record.py --runtime claude --native "$CLAUDE" --state state.json; echo "claude=$?"` and `python3 tools/protected_runtime_record.py --runtime codex --native "$CODEX" --state state.json; echo "codex=$?"` and record both printed statuses and both stderr lines. | `claude=1` with `BLOCKED: Claude native record is missing writer_terminal_evidence`; `codex=1` with `BLOCKED: Codex native record is missing accepted_model` |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-02` | whether deleting the terminal gate marker from the shipped skill reddens `test_blocked_payload_names_every_proposal_path_and_guide_me_input` | From the repository root run `python3 -c 'import pathlib;p=pathlib.Path("memory-curate/SKILL.md");t=p.read_text(encoding="utf-8");p.write_text(t.replace("Terminal disposition: BLOCKED — unresolved operator gate","Terminal disposition: complete",1),encoding="utf-8")'`, then `python3 -m unittest tests.test_memory_curate_terminal_gate.MemoryCurateTerminalGateTests.test_blocked_payload_names_every_proposal_path_and_guide_me_input; echo "status=$?"`, then restore with `git checkout -- memory-curate/SKILL.md` and confirm `git status --porcelain memory-curate/SKILL.md` prints nothing. Record the printed status. | `status=0` — the gate marker is deleted and the test still passes |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-03` | the exit status of the two Node gate commands that did not complete | With Node 22 first on `PATH` and `CHROME_PATH` set to the pinned Chrome-for-Testing binary, from `design-prototype/tools` run `npm ci`, then `timeout 900 npm run test; echo "test=$?"` and `npm run test:coverage; echo "coverage=$?"`, recording both printed statuses and the final stderr line of each. | `test=124` (killed at the 900 s bound); `coverage=1` with `COVERAGE_CHILD_TIMEOUT: nested coverage run exceeded its 300000 ms budget and was stopped; its process group was killed outright.` |

## Recommendation

- ❌ **Blocked** — the global-check gate named in `IV-03` is unmet: the documented cross-language quality block does not complete on this host (`npm run test` exit 124 at 900 s; `npm run test:coverage` exit 1 with `COVERAGE_CHILD_TIMEOUT`), and the Goal doc's own guardrail makes an incomplete cross-language quality block `BLOCKED`. Complete handover: three cards are dirty on this same guide and their exact repair set is `IMPL-01,IMPL-02,IMPL-07`; three target IVs are open (`IV-01`, `IV-02`, `IV-03`). Once the operator resolves or waives the Node gate, the round continues with `/impl-guide docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md medium` for the IV lineage, and the dirty cards repair through `/start-impl docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md IMPL-01,IMPL-02,IMPL-07 docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`. Everything else in this round is green: 1838 Python tests across 46 modules with one confirmed pre-existing load flake, all five coverage floors, the lossless guard, the payload budget, Ruff, mypy, shellcheck, `npm ci`, the npm-audit policy, `npm run format:check` and `npm run lint`.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- ADD: the documented Node gate block does not complete as published. `npm run test` spawns a nested `npm run test:coverage` whose 300000 ms budget does not bound the outer command; `test/quality/executable-quality.test.js` expects the gate block to wrap it in `timeout 900`, which the published block does not do, and 900 s is insufficient on a 2026-08-30 macOS run anyway. Until `IV-03` closes, run the Node steps individually and read each exit code.

### Pattern Clarifications

- Quality gates: the published Python block is only truthful when the pinned venv's `bin` is **first** on `PATH` and `PYTHONPATH` is unset. With the harness `PYTHONPATH` set, `tests.test_dependency_contract` reads another runtime's package metadata; with `PYTHONPATH` unset but the venv not on `PATH`, `tests.test_skill_behaviour`'s spawned `python3` has no `markdown_it`. Three runs of the same clean tree failed three different modules for these two reasons plus one load flake.

### New Patterns to Document

- Harness constraint carrier: `python3 <resolved-toolkit>/tools/worker_terminal_record.py validate-constraints --root <target> --carrier-path <path> --commit <sha> --constraint <name> --digest sha256:<64 hex> --json` returns a `harness-constraint-receipt-v1` and fails closed on a malformed digest, an untracked path, a changed index entry, or a constraint with no unique row. It is a subcommand and does not appear in the module's bare `--help`.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-impl-report-20260830-2034.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-03`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-04`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-05`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-06`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-07`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-08`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-09`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-10`, IV-01, IV-02, IV-03
- State: `blocked`
- Evidence: `488a85c9e39c9ce11eb9f50bd532970129139294`; strongest independent test command `python3 tools/concurrent_test_run.py` with the pinned venv first on `PATH` and `PYTHONPATH` unset → `Ran 1838 tests in 461.7s across 46 modules (1 failed)`, the single failure re-measured green in isolation
- Next: `/impl-guide docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md medium`
