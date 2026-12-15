# Implementation Verification Report

**Delivery round:** 2 of 5
**Source:** `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040-impl-report-20261215-1011.md`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-verify-report-20261215-0927.md`

## Verification moment

- **Date:** 2026-12-15 10:35:49 CET
- **Branch:** claude/b15-gate-command-writer-report-and-headroom-20261214
- **Commit:** `63910d3c0f7fb6a0c86db712e04d5de136db3ec2` — docs: record B-15 implementation stage
- **Impl guide:** `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md`
- **Implementation report:** `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040-impl-report-20261215-1011.md`
- **Goal doc:** `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040-goal.md`
- **First guide:** `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261215-0010.md`
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/b15-gate-command-writer-report-and-headroom-verify-report-20261215-0927.md`
- **Attempted cards:** `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-2`
- **Source reports:** `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md`
- **Reviewer:** Codex (impl-verify skill)
- **Toolkit version:** 16.12.90
- **Reasoning tier applied:** Independent verification standard/promoted at gpt-6.3-astra high. Required tier standard. Agent 1 implemented at standard/default with gpt-6.2-sol low per `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b15-r2-w1/tier-resolution.json`. The Goal profile remains default.
- **Protected admission:** `resolved_model=gpt-6.3-astra`; `resolved_effort=high`; `expected_base=63910d3c0f7fb6a0c86db712e04d5de136db3ec2`; `no_history_run_id=01a27908-51ff-74f1-ba9b-b6e23ec9b213`; `execution_owner=01a27908-51ff-74f1-ba9b-b6e23ec9b213`; `verdict_owner=01a27908-51ff-74f1-ba9b-b6e23ec9b213`
- **Round evidence collection:** `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b15-r2-w1/close-round-1-run-2.json` step 03 recorded in-process collect with empty argv, exit 0 and two writers at `ee4acbe677013c938dfa254cec3479a3c2c43945`. No separate collect command was logged. The publication capture added the third owner. `python3 tools/round_evidence.py admitted-state --probe --root /Users/botmateusz/workspaces/claude/claude-skills-b15 --guide docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md --cards IMPL-1,IMPL-2 --collected /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b15-r2-w1/b15-verify/collection.json --head 63910d3c0f7fb6a0c86db712e04d5de136db3ec2` exited 0. Preflight ready. All three native rows are complete and clean.
- **Routing receipt:** OP-01 and OP-02 open on entry. Independent verification via `python3 tools/codex_thread.py --task-class verification`, Codex fresh-app-server-stdio, final authority, protected read-only isolated workspace. Expected base and started HEAD `63910d3c0f7fb6a0c86db712e04d5de136db3ec2`. Execution and verdict owner `01a27908-51ff-74f1-ba9b-b6e23ec9b213`. No fallback, escalation or delegation. The protocol digest matched. I read all four complete originals in bound order after admission and verified each length and SHA-256.
- **Cost vector:** prompt/context bytes: 42751 B in the launch, plus 209306 B of bound originals. About 429 s from admission to the verification moment. One launch, three joined writers, two gate reads, five fresh readings and one serial probe batch with 21 command actions. Runtime tokens and spend unavailable. Publication time and full coordination cost unmeasured.
- **Managed-probe capacity evidence:** One owner maximum, 1000000000 managed bytes maximum, 100000000 free bytes minimum. Git blob sizes rounded to 4096 B plus directories, administration and generated spec gave 120602624 B estimated. Observed allocated 0 → 119869440 B, logical 0 → 112044623 B, free 303964651520 → 303842521088 B, live owners 0 → 1. No refusal or overlays. `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-w5d23a89/managed-probes-4.json` SHA-256 `5507d6d8c5e8367e19ee5b9982ec0a731df7d05a170af77783e60cc662389ef4`.
- **Managed-probe owner closeout:** `{"owner":"verifier:00dade2e2806ca775fc888d399b8a02d","path":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-185203d2d075d05a269ff17fb121e422","lease_absent":true,"registration_absent":true,"path_absent":true,"resource_path":null,"resource_path_absent":true,"proof_error":null,"clean":true}`
- **Source-integrity evidence:** Clean tracked and untracked status at both boundaries. Protected readings confirmed unchanged tracked bytes. Before and after hashes matched for staged entries `dc70b89c83a3378b91058318c4b263609e2012f9321e0d8c7daa1bae122d66b7`, worktree index `0aa4f6e26130aa7a000429909fc50c98d248e96ad9e196a10f62eb715f71ddf6`, refs `7ae19444767901599eba09517d6e7c9d023e6068de03f1d9c505bd5c9cd6d4a0`, shared config `887f7fd51780548827a8ceedf7b1cb573f08d6369f7f5e78718d59d015eea131`, registry, common index, HEAD files, packed refs, gitdir and commondir. Local overrides absent.
- **Final post-join global audit:** Broker audit for `python3 /Users/botmateusz/workspaces/claude/claude-skills-b15/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills-b15 --assert-clean --json` returned `{"schema_version":1,"repository":"sha256:e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e","source_common_dir":"/Users/botmateusz/workspaces/claude/claude-skills/.git","managed_root":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e","timestamp":"2026-12-15T09:34:32.294025+00:00","rows":[],"managed_registered_count":0,"managed_path_count":0,"logical_bytes":0,"allocated_bytes":0,"allocated_byte_method":"st_blocks*512 when the filesystem exposes st_blocks","filesystem_caveat":"allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and hardlinks can make them differ from physical reclaim","unique_common_directory_count":0,"common_directories":[],"private_object_stores":[],"duplicate_owners":[],"registry_path_divergence":[],"violations":[]}`.

## Protected independent admission

```json
{"admission_started_at":"2026-12-15T09:28:39.712Z","admitted_writer_rows":[{"final_head":"af66c4f33c84a15d4eeea058377816018f73d77e","joined_at":"2026-12-15T08:47:01.607355+00:00","owner":"01a278db-3609-7381-a0e0-1306326634fc","terminal_receipt":{"actual_changed_paths":["tests/test_codex_wave.py","tests/test_wave_driver.py","tests/test_wave_driver_2.py","tools/wave_driver.py"],"cards":["IMPL-1","IMPL-2"],"collector_status":"normal","expected_base":"0532d4ceedd616c3fc967f7e307481bc00a4a748","final_head":"af66c4f33c84a15d4eeea058377816018f73d77e","owner":"01a278db-3609-7381-a0e0-1306326634fc","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"63910d3c0f7fb6a0c86db712e04d5de136db3ec2","joined_at":"2026-12-15T09:16:04.436611+00:00","owner":"orchestrator:b15-implementation-publication","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20261215-0010-stages-20261215-0047.md","docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040-impl-report-20261215-1011.md"],"cards":[],"collector_status":"normal","expected_base":"ee4acbe677013c938dfa254cec3479a3c2c43945","final_head":"63910d3c0f7fb6a0c86db712e04d5de136db3ec2","owner":"orchestrator:b15-implementation-publication","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"ee4acbe677013c938dfa254cec3479a3c2c43945","joined_at":"2026-12-15T08:59:45.019283+00:00","owner":"orchestrator:integration-w1-ee4acbe67701","terminal_receipt":{"actual_changed_paths":["tests/test_codex_wave.py","tests/test_wave_driver.py","tests/test_wave_driver_2.py","tools/wave_driver.py"],"cards":[],"collector_status":"normal","expected_base":"0532d4ceedd616c3fc967f7e307481bc00a4a748","final_head":"ee4acbe677013c938dfa254cec3479a3c2c43945","owner":"orchestrator:integration-w1-ee4acbe67701","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"gpt-6.3-astra","admitted_writer_owners":["01a278db-3609-7381-a0e0-1306326634fc","orchestrator:b15-implementation-publication","orchestrator:integration-w1-ee4acbe67701"],"execution_owner":"01a27908-51ff-74f1-ba9b-b6e23ec9b213","expected_base":"63910d3c0f7fb6a0c86db712e04d5de136db3ec2","issued_at":"2026-12-15T09:28:39.712Z","no_history_run_id":"01a27908-51ff-74f1-ba9b-b6e23ec9b213","verdict_owner":"01a27908-51ff-74f1-ba9b-b6e23ec9b213"},"dispatch_payload_binding":{"envelope_sha256":"16eee37a5f2e0113dfca159126e27e944332773a5fd5c238f90b6bf716ceab36","expected_base":"63910d3c0f7fb6a0c86db712e04d5de136db3ec2","instruction_sha256":"b141a67ace9e1c6c0ca450c8b3c2e3481d8d380cc8bdf7d966f717eb34a13d72","native_message":"opaque","payload_bytes":42751,"payload_encoding":"plaintext-utf8","payload_sha256":"f53ef1513d98ed1885f6d45a336cae2ac9a2dbd6d17601a9a2e96dd51d768619","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":45753,"path":"docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md","sha256":"186c7622b4af16270172defcfad6a6f4b3f919532c4f1c90ba27611c9c840aee"},{"bytes":32660,"path":"docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040-impl-report-20261215-1011.md","sha256":"28a2e76f53a8fcf0d7dd0437e1d370bda413d07c6bacfae508cec6e9ceb322c3"},{"bytes":107088,"path":"docs/impl-guides/b15-gate-command-writer-report-and-headroom-verify-report-20261215-0927.md","sha256":"7e6df18050c898dae7b838dbcbef3b85566915b748aa47c4a9c39f49a9501dd8"},{"bytes":23805,"path":"docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md","sha256":"5bf27bdd34fc38842d3475d5158bb5b425363d686b5e57e6fef0742140d33fd0"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-b15"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"gpt-6.3-astra"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `/bin/bash /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b15-r2-w1/b15-full-gate.sh` exit 0, tests 7451/7451 across 195 modules, default full depth at `63910d3c0f7fb6a0c86db712e04d5de136db3ec2`. |
| quality gates | PASS | `/bin/bash /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b15-r2-w1/b15-full-gate.sh` exit 0, stages 11/11 after regression at `63910d3c0f7fb6a0c86db712e04d5de136db3ec2`. |
| holistic audit | PASS | Independent walk completed at `63910d3c0f7fb6a0c86db712e04d5de136db3ec2` in `## Holistic audit`. |

I compared the script to the published CLAUDE.md block. The suite exercises the native sandbox. I read the fresh host run on the committed report and stage HEAD through both gate labels. Both readers exited 0 with identical complete logs, `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b15-r2-w1/b15-same-head/full-gate.log` (25790 B, SHA-256 `e4e9bc0cc16ac3538261051c023c3f5f13c7b1f016b7c69f96b5ca098e6ed95d`). The evidence-only producer was `orchestrator:b15-host-gate`. The command below uses the developer Git executable and Homebrew Python. The second read substituted `--gate 'quality gates'`.

```text
PATH=/Library/Developer/CommandLineTools/usr/bin:$PATH /opt/homebrew/bin/python3 -B tools/protected_gate_evidence.py read --context /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b15-r2-w1/b15-verify/context.json --admission /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-w5d23a89/admission.json --gate 'full regression' --command '/bin/bash /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b15-r2-w1/b15-full-gate.sh' --python python3 --executable git --executable node --executable shellcheck --executable xargs --executable /bin/bash --env PLUMBRULE_PYTHON --executable /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b15-r2-w1/b15-full-gate.sh
```

## Dashboard

| Metric | Value |
|---|---|
| Total cards | 5 cumulative, 3 walked here |
| Implemented | 5 (100%) |
| Partial | 0 |
| Not implemented | 0 |
| Differently than plan | 0 |
| No longer needed | 0 |
| Total DoD points | 20 cumulative, 12 walked here |
| DoD points met | 20 (100%), including 12/12 fresh |
| Tests required | 10 scenario bullets, 6 in scope this pass |
| Tests existing | 10/10 including the prescribed documentary substitutes |
| Tests passing | 7451 / 7451 |
| Falsifiability samples recorded | 3 of 3 walked cards |
| Branch coverage (changed files) | wave_driver 89% combined with statements, standalone branch rate unavailable |
| Mutation score (changed files) | N/A, 15 targeted controls matched |
| New findings (holistic audit) | 0 |

## Completion score: 100%

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1` | verified | `63910d3c0f7fb6a0c86db712e04d5de136db3ec2` — both entry points exercise 57 pairs. Measurement 6 checked 34 refusals and eight real outputs. |
| `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-2` | verified | `63910d3c0f7fb6a0c86db712e04d5de136db3ec2` — measurement 5 refused the earlier snapshot despite completion during parsing. Retry retained the later bytes exactly. |
| `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-3` | not checked | Neither declared file changed since d53c7da9. Prior verified result stands. |
| `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-4` | not checked | Neither declared file changed since d53c7da9. Prior verified result stands. |
| `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-5` | verified | `63910d3c0f7fb6a0c86db712e04d5de136db3ec2` — tools/wave_driver.py changed within scope. Measurement 3, normalized code comparison and three rendering mutations confirm the budget and preservation. |

## Verification chain

- Report under test: `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040-impl-report-20261215-1011.md`
- Previous verification-chain head: `docs/impl-guides/b15-gate-command-writer-report-and-headroom-verify-report-20261215-0927.md`
- New head: `docs/impl-guides/b15-gate-command-writer-report-and-headroom-verify-report-20261215-1035.md`
- Attempted set: `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-2`
- Re-measured set: `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-2`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-5`
- Cumulative verified set: `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-2`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-3`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-4`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-5`

The guide at 4b61b3e0 precedes the prior verification at 02d11963 and the repair report at 4db602a4 in Git. The repair report and stage are descendants of ee4acbe6. Its publication subject says round 1, but the committed report names round 2 and the correct predecessor. Only the two partial cards were attempted. The IMPL-5 scope includes all of `tools/`.

## Probe results

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-b15/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-b15 --ref 63910d3c0f7fb6a0c86db712e04d5de136db3ec2 --owner verifier:00dade2e2806ca775fc888d399b8a02d --spec tests/b15-round-two-verification.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

The broker supplied the 7090 B spec through `spec_documents`. Its complete text is under `generated_specs` in managed-probes-4.json, SHA-256 `1580ece54bc661a9c193f81404dd3acf2963335c259b1bc62c7d9fa53ae9704d` for the spec. The singleton runner exited 0.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|
| `PROBE-01` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1` | `tools/codex_wave.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IkNPREVYX1dBVkVfR0FURV9FUlJPUjogLS1nYXRlLWNvbW1hbmQiLCJvbGQiOiJDT0RFWF9XQVZFX0dBVEVfQ09NTUFORDogLS1nYXRlLWNvbW1hbmQiLCJ0YXJnZXQiOiJ0b29scy9jb2RleF93YXZlLnB5In0` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_close_cli_runs_no_phase_for_a_bare_operator_and_passes_an_sh_wrapper` |
| `PROBE-02` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1` | `tools/codex_wave.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InJlYWNoZXMgdGhlIHByb2dyYW0gYXMgYSBsaXRlcmFsIGFyZ3VtZW50Iiwib2xkIjoicmVhY2hlcyB7YXJndlswXSFyfSBhcyBhIGxpdGVyYWwgYXJndW1lbnQiLCJ0YXJnZXQiOiJ0b29scy9jb2RleF93YXZlLnB5In0` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_close_cli_runs_no_phase_for_a_bare_operator_and_passes_an_sh_wrapper` |
| `PROBE-03` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1` | `tools/codex_wave.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InRhcmdldF9nYXRlPXRhcmdldF9nYXRlWzoxXSxcbiAgICAgICAgICAgICAgICBnYXRlX292ZXJsYXlzPWdhdGVfb3ZlcmxheXMsIiwib2xkIjoidGFyZ2V0X2dhdGU9dGFyZ2V0X2dhdGUsXG4gICAgICAgICAgICAgICAgZ2F0ZV9vdmVybGF5cz1nYXRlX292ZXJsYXlzLCIsInRhcmdldCI6InRvb2xzL2NvZGV4X3dhdmUucHkifQ` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_close_cli_runs_no_phase_for_a_bare_operator_and_passes_an_sh_wrapper` |
| `PROBE-04` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IldBVkVfRFJJVkVSX09QRVJBVE9SOiAtLWdhdGUtY29tbWFuZCIsIm9sZCI6IldBVkVfRFJJVkVSX0dBVEVfQ09NTUFORDogLS1nYXRlLWNvbW1hbmQiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_close_round_cli_routes_paired_gate_argv_before_provisioning` |
| `PROBE-05` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InJlYWNoZXMgdGhlIHByb2dyYW0gYXMgYSBsaXRlcmFsIGFyZ3VtZW50Iiwib2xkIjoicmVhY2hlcyB7YXJndlswXSFyfSBhcyBhIGxpdGVyYWwgYXJndW1lbnQiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_close_round_cli_routes_paired_gate_argv_before_provisioning` |
| `PROBE-06` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InRhcmdldF9nYXRlPXR1cGxlKGdldGF0dHIoYXJncywgXCJnYXRlX2NvbW1hbmRcIiwgTm9uZSkgb3IgKCkpWzoxXSwiLCJvbGQiOiJ0YXJnZXRfZ2F0ZT10dXBsZShnZXRhdHRyKGFyZ3MsIFwiZ2F0ZV9jb21tYW5kXCIsIE5vbmUpIG9yICgpKSwiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_close_round_cli_routes_paired_gate_argv_before_provisioning` |
| `PROBE-07` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InJldHVybiB7XCJva1wiOiAxLCBcImJsb2NrZWRcIjogTk9fV1JJVEVSX0NPTU1JVF9FWElUfS5nZXQocmVzdWx0W1wic3RhdHVzXCJdLCAxKSIsIm9sZCI6InJldHVybiB7XCJva1wiOiAwLCBcImJsb2NrZWRcIjogTk9fV1JJVEVSX0NPTU1JVF9FWElUfS5nZXQocmVzdWx0W1wic3RhdHVzXCJdLCAxKSIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_close_round_cli_routes_paired_gate_argv_before_provisioning` |
| `PROBE-08` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-2` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Il9qc29ubF9yb3dzKGNob3NlblswXSkiLCJvbGQiOiJfanNvbmxfcm93cyhjaG9zZW5bMF0sIHNuYXBzaG90PWNob3NlblsxXSkiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_retain_validates_the_snapshot_even_when_the_source_finishes_reading` |
| `PROBE-09` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-2` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIHRhcmdldC53cml0ZV9ieXRlcyhyYXcucnN0cmlwKCkpXG4gICAgICAgIGlmIChcbiAgICAgICAgICAgIHRhcmdldCBub3QgaW4gb3ZlcndyaXRlX3RhcmdldHMiLCJvbGQiOiIgICAgICAgICAgICB0YXJnZXQud3JpdGVfYnl0ZXMocmF3KVxuICAgICAgICBpZiAoXG4gICAgICAgICAgICB0YXJnZXQgbm90IGluIG92ZXJ3cml0ZV90YXJnZXRzIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_retain_validates_the_snapshot_even_when_the_source_finishes_reading` |
| `PROBE-10` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-2` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InByb2JsZW0gPSBcIm1pc3Npbmcgc3RhdGVcIiIsIm9sZCI6InByb2JsZW0gPSBcIm1pc3NpbmcgdGVybWluYWwgc3RhdGVcIiIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_retain_refuses_a_native_reply_that_is_no_workstream_report` |
| `PROBE-11` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-2` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Ii0td29ya2Zsb3ctZGlyIDx3b3JrZmxvdz4iLCJvbGQiOiItLXdvcmtmbG93LWRpciA8dGhlIFdvcmtmbG93IGRpcmVjdG9yeSBhZnRlciB0aGUgd3JpdGVyIHJldHVybmVkIGl0cyB3b3Jrc3RyZWFtIHJlcG9ydD4iLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_retain_refuses_a_native_reply_that_is_no_workstream_report` |
| `PROBE-12` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-2` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IldBVkVfRFJJVkVSX1dSSVRFUl9SRVBPUlQ6IHdyaXRlciByZXR1cm5lZCIsIm9sZCI6IldBVkVfRFJJVkVSX1dSSVRFUl9SRVBPUlQ6IHthZ2VudH0gcmV0dXJuZWQiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_close_round_refuses_an_early_bail_native_writer_until_it_reports` |
| `PROBE-13` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-5` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Ik5FWFRfUFJFUEFSRSA9IF9kcml2ZXIoXG4gICAgXCJwcmVwYXJlXCIsIFwiPGd1aWRlPlwiLCBcIjx3YXZlPlwiLCBcIjxiYXNlPlwiLCBcIi0tcnVuLWlkIDxpZD5cIiIsIm9sZCI6Ik5FWFRfUFJFUEFSRSA9IF9kcml2ZXIoXG4gICAgXCJwcmVwYXJlXCIsIFwiPGd1aWRlPlwiLCBcIjx3YXZlPlwiLCBcIjxiYXNlPlwiLCBcIi0tcnVuLWlkIDxuZXcgcnVuIGlkPlwiIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_a_merged_refusal_and_every_route_constant_render_the_base_strings` |
| `PROBE-14` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-5` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlwiLS1vcmNoZXN0cmF0b3ItcnVudGltZSBhbnRpZ3Jhdml0eSAtLWFneS1tb2RlbHMgPGZpbGU-XCIsIiwib2xkIjoiXCItLW9yY2hlc3RyYXRvci1ydW50aW1lIGFudGlncmF2aXR5IC0tYWd5LW1vZGVscyA8c2F2ZWQgYWd5IG1vZGVscyBsaXN0aW5nPlwiLCIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_a_merged_refusal_and_every_route_constant_render_the_base_strings` |
| `PROBE-15` | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-5` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlwiLS1maW5hbCAtLXNraXAgcmVhZGluZ3M9V0hZXCIiLCJvbGQiOiJcIi0tZmluYWwgLS1za2lwIHJlYWRpbmdzPVJFQVNPTlwiIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-1 --spec tests/b15-round-two-verification.json` | match | `test_a_merged_refusal_and_every_route_constant_render_the_base_strings` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|---|---|---|---|---|---|
| `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1` | 48 | 7 — T2@1813, T2@1814, T2@1825, T11@6058, T11@6059, T11@6069, T11@6064 | PROBE-01, PROBE-02, PROBE-03, PROBE-04, PROBE-05, PROBE-06, PROBE-07 respectively, exact changes above | `test_close_cli_runs_no_phase_for_a_bare_operator_and_passes_an_sh_wrapper`, `test_close_cli_runs_no_phase_for_a_bare_operator_and_passes_an_sh_wrapper`, `test_close_cli_runs_no_phase_for_a_bare_operator_and_passes_an_sh_wrapper`, `test_close_round_cli_routes_paired_gate_argv_before_provisioning`, `test_close_round_cli_routes_paired_gate_argv_before_provisioning`, `test_close_round_cli_routes_paired_gate_argv_before_provisioning`, `test_close_round_cli_routes_paired_gate_argv_before_provisioning` | byte-identical |
| `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-2` | 20 | 5 — T3@3584, T3@3593, T4@3625, T4@3632, T10@1372 | PROBE-08, PROBE-09, PROBE-10, PROBE-11, PROBE-12 respectively, exact changes above | `test_retain_validates_the_snapshot_even_when_the_source_finishes_reading`, `test_retain_validates_the_snapshot_even_when_the_source_finishes_reading`, `test_retain_refuses_a_native_reply_that_is_no_workstream_report`, `test_retain_refuses_a_native_reply_that_is_no_workstream_report`, `test_close_round_refuses_an_early_bail_native_writer_until_it_reports` | byte-identical |
| `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-5` | 5 | 3 — T16@633, T16@634, T16@639 | PROBE-13, PROBE-14, PROBE-15 respectively, exact changes above | `test_a_merged_refusal_and_every_route_constant_render_the_base_strings`, `test_a_merged_refusal_and_every_route_constant_render_the_base_strings`, `test_a_merged_refusal_and_every_route_constant_render_the_base_strings` | byte-identical |

I counted the current B-15 assertion sites against the original base, including exception expectations and mock checks. This includes the earlier assertions on the three walked cards. An input table exercises each assertion repeatedly. Each site counts once. S = ceil(sqrt(A)). The ordered identities below use method and source line. The selected sites map in table order to the individual probes.

- T1 IMPL-1 `tests.test_codex_wave.CodexWaveCloseTests.test_final_close_refuses_each_bare_shell_operator_and_admits_its_sh_wrapper` at 1756, 1760, 1765, 1771
- T2 IMPL-1 `tests.test_codex_wave.CodexWaveCloseTests.test_close_cli_runs_no_phase_for_a_bare_operator_and_passes_an_sh_wrapper` at 1810, 1812, 1813, 1814, 1817, 1818, 1820, 1823, 1824, 1825
- T3 IMPL-2 `tests.test_wave_driver.NativeRecordRetentionTests.test_retain_validates_the_snapshot_even_when_the_source_finishes_reading` at 3584, 3590, 3591, 3593
- T4 IMPL-2 `tests.test_wave_driver.NativeRecordRetentionTests.test_retain_refuses_a_native_reply_that_is_no_workstream_report` at 3622, 3625, 3632, 3638, 3643
- T5 IMPL-2 `tests.test_wave_driver.NativeRecordRetentionTests.test_retain_admits_a_blocked_report_and_a_writer_declaring_no_cards` at 3655, 3666
- T6 IMPL-1 `tests.test_wave_driver_2.CloseRoundTests.test_close_round_refuses_a_bare_operator_gate_before_anything_is_provisioned` at 1251, 1252, 1255, 1260, 1261, 1262
- T7 IMPL-1 `tests.test_wave_driver_2.CloseRoundTests.test_a_refused_gate_creates_no_waves_root_and_names_its_token_and_program` at 1279, 1280, 1281
- T8 IMPL-1 `tests.test_wave_driver_2.CloseRoundTests.test_close_round_refuses_a_bare_operator_gate_for_an_in_process_caller` at 1286, 1295, 1296
- T9 IMPL-1 `tests.test_wave_driver_2.CloseRoundTests.test_an_sh_wrapped_chain_reaches_the_target_gate_as_one_script_operand` at 1315, 1317, 1320
- T10 IMPL-2 `tests.test_wave_driver_2.CloseRoundTests.test_close_round_refuses_an_early_bail_native_writer_until_it_reports` at 1367, 1372, 1373, 1384, 1385, 1386, 1389, 1392, 1396
- T11 IMPL-1 `tests.test_wave_driver_2.GateCommandShapeTests.test_close_round_cli_routes_paired_gate_argv_before_provisioning` at 6057, 6058, 6059, 6060, 6061, 6064, 6067, 6068, 6069
- T12 IMPL-1 `tests.test_wave_driver_2.GateCommandShapeTests.test_every_bare_operator_in_a_plain_argv_is_refused_beside_its_neighbour` at 6076, 6077, 6086, 6094
- T13 IMPL-1 `tests.test_wave_driver_2.GateCommandShapeTests.test_an_explicit_shell_admits_its_script_and_refuses_an_operator_before_c` at 6104, 6106, 6111, 6114
- T14 IMPL-1 `tests.test_wave_driver_2.GateCommandShapeTests.test_a_shell_with_no_script_operand_reads_the_whole_argv` at 6126
- T15 IMPL-1 `tests.test_wave_driver_2.GateCommandShapeTests.test_out_of_scope_shapes_are_admitted_unchanged` at 6140
- T16 IMPL-5 `tests.test_skill_payload_budget.RefusalRenderingTests.test_a_merged_refusal_and_every_route_constant_render_the_base_strings` at 633, 634, 639, 647, 649

Each singleton predicted its selected method alone. Commands were `python3 -m unittest` followed by the full identity for C1 through C6 respectively, T2, T11, T3, T4, T10 and T16. Probes 01 and 02 were compile-safe message controls. The plan and result both had 6 measured baselines (01, 04, 08, 10, 12, 13), 9 inherited after verified restoration on identical command and target, 15 mutations and 21 total command actions. Actual G = 15, C = 6, F = 0. Every observed difference equaled the prediction. One spec reset, zero reset failures, 15 verified restores, zero skipped.

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---|---|---|---|
| `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-01` | `python3 -c "import subprocess as S,sys;p1=S.run([sys.executable,'tools/wave_driver.py','close-round','1','r','--final','--gate-command','node gen.js && npm test'],capture_output=True,text=True);p2=S.run([sys.executable,'-c','import sys;sys.path.insert(0,\".\");from tools import codex_wave as C;C.close_steps(integration=True,final=True,target_gate=[\"node\",\"gen.js\",\"&&\",\"npm\",\"test\"])'],capture_output=True,text=True);p3=S.run([sys.executable,'-c','import sys;sys.path.insert(0,\".\");from tools import codex_wave as C;C.close_steps(integration=True,final=True,target_gate=[\"sh\",\"-c\",\"node gen.js && npm test\"])'],capture_output=True,text=True);parts=p1.stderr.strip().split(':',2);print(p1.returncode!=0 and len(parts)>1 and parts[1].strip()=='WAVE_DRIVER_GATE_COMMAND',p2.returncode!=0 and p3.returncode==0)"` — from the toolkit root | `True True` | `63910d3c0f7fb6a0c86db712e04d5de136db3ec2` |
| `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-02` | `python3 -c "import ast,pathlib as P;tree=ast.parse(P.Path('tools/wave_driver.py').read_text(encoding='utf-8'));fns={n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and any(isinstance(c,ast.Call) and isinstance(c.func,ast.Attribute) and c.func.attr=='_executor_report_lines' for c in ast.walk(n))};tokens={w for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str) for w in n.value.replace(':',' ').split()};print(bool(fns-{'_worker_failures'}),{'WAVE_DRIVER_WRITER_REPORT'}.issubset(tokens))"` — from the toolkit root | `True True` | `63910d3c0f7fb6a0c86db712e04d5de136db3ec2` |
| `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-05` | `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import skill_payload_budget as B;n=B.measure_orchestration_code(P.Path('.'));print(B.ORCHESTRATION_CODE_CAP_BYTES==4420000,n<=4380000)"` — from the toolkit root | `True True` | `63910d3c0f7fb6a0c86db712e04d5de136db3ec2` |

### Independent measurement evidence

All files are under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-w5d23a89/`. Each protected reading returned valid evidence at the measured HEAD with clean closeout and unchanged source. Exit codes in this table belong to the reading commands. Individual refusal exits appear below.

| File | Subject | Exit | SHA-256 |
|---|---|---|---|
| `measurement-1.json` | OP-01 | 0 | `212ac182ad9528deca3fda531e302b917860104e2a81bd8331c5c072efedf71e` |
| `measurement-2.json` | OP-02 | 0 | `10856980d4452fe490aa9bec3efb7604ba46e8ee88b9571a8be94f3d1b2bb92e` |
| `measurement-3.json` | OP-05 | 0 | `aebef82f008ae617df3a4ca37773118a3d27656638dc95ceeae21e5fcc1beb96` |
| `measurement-5.json` | Native writer closes and append timing | 0 | `9885d1a8b718e4cfa5d2c8e5e69dd621d99a67e5de2ca5fa5c6ff861d58ad2c1` |
| `measurement-6.json` | CLI refusals and gate output | 0 | `411c3c92f10825cd750aa45d8e7a686dec7d5be583ccba0e33a36096e6012a9b` |

## Per-card verification

### IMPL-1 — Gate command validation ✅

**Status:** Both parsers now have paired regression coverage for every declared shape.

**DoD checklist:**
- [x] Measurement 1 printed `True True` for OP-01.
- [x] `tests/test_wave_driver.py:652–696` supplies 15 bare versus glued operators, 36 combinations of nine explicit shell prefixes and four option forms, and six ordinary or out-of-scope examples paired with a bare operator. T2 checks the Codex remainder. T11 joins argv for the actual wave parser. Both check refused and admitted paths, including exact forwarded arguments. Truncating the forwarded argv independently failed each test.
- [x] `tools/wave_driver.py:7701–7746,7785,12368` checks before provisioning and on in-process entry. `tools/codex_wave.py:1938–1946,2094–2106` checks after stripping the optional separator and before any phase. The code names the first token and program, ends with an explicit sh recovery and preserves direct argv execution. The live refusal is registered at `tests/refusal_routes_wave_driver.py:63`.
- [x] The full run passed both driver modules, Codex wave, refusal census and all twelve named corpus modules.

**Tests:** The helper table and both CLI tables passed. In measurement 6 I passed each of the 15 operators between node and npm, plus env-node and bash with redirection before -c. Both parsers exited 2 with the correct code and shell route, leaving an empty root and no Codex phase calls. In separate close fixtures, sh, bash with pipefail and zsh each printed both lines in order. Echo alone printed one line. The fixture adapters executed the actual forwarded commands in the clone and stubbed evidence plumbing. No consumer build was run.

**Edge cases:** The absent-option branches still select the implicit toolkit gate, refuse a foreign root or require a Codex final gate. A quoted fragment inside a larger argument remains data. A standalone element equal to an operator follows OP-01 after quote removal. Glued tokens, interpreter strings, assignments inside ordinary argv, script content and trailing positional arguments retain their declared behavior. In particular an operator after the explicit script can be positional data. The guide excludes that case from further validation.

**Architecture:** ✅ The shared validator stays pure. Each adapter owns its error and the tests share only inputs.
**Convention fit:** ✅ `gate_cli_pairs` → no existing paired input supplier for both parsers. `validate_gate_command` → one implementation reused by both. Existing helpers supply CLI invocation, close fixtures and refusal checks.

### IMPL-2 — Native writer transcript consistency ✅

**Status:** The driver checks the bytes it retains even when the source finishes during the first read.

**DoD checklist:**
- [x] Measurement 2 printed `True True` for OP-02. The behavioral test below distinguishes approval of the wrong snapshot from correct wiring.
- [x] `tools/wave_driver.py:3309–3357` normalizes launch cards and requires the completed reply, every status and the terminal result from `tools/workflow_codex.py:578–641`. The grammar, generic completeness check and blocked recovery are unchanged. T5 covers the zero-card exemption. The live refusal is registered at `tests/refusal_routes_wave_driver.py:59`.
- [x] The read at lines 3501–3502 binds prompt selection and completeness to raw bytes. Lines 3833–3845 parse the selected bytes including a kept record. Validation precedes the write loop at 4019–4035. The native caller at 8005 propagates refusal before a commit or capture. Probe 08 restored the path reread and failed T3. Probe 09 changed the retained bytes and failed its retry comparison.
- [x] Both wave modules, route tests, refusal census, with-run chain and corpus readers passed. The fixture path normalization preserves all refusal and byte checks.

**Tests:** Measurement 5 exercised eleven close calls with the fixture commit step enabled. The first writer ended with early prose. Immediately after its first row parse I appended a complete reply at the same path. The current close exited 1 in retain with WAVE_DRIVER_WRITER_REPORT. HEAD stayed fixed with zero records, zero captures and no collection. A retry without manual record edits closed ok and retained the appended bytes exactly. Missing terminal, missing status, malformed status, conflicting statuses and an invalid header all refused with the same absence of side effects. Complete and header-only reports with the latter repeating OK both closed ok. The fixture used two writers, so each refusal also checked the untouched peer.

**Edge cases:** Trailing attachments did not replace the last assistant text. With FAILED and a reported read denial on src/a.py the blocked path returned 3 and preserved the path without logical redispatch. FAILED and blocked with edited work and no denial preserved the existing exit 0 and queued IMPL-1 for redispatch. Both retained the supplied report bytes. Generic, launcher and direct routes keep their role-specific decisions. No claim is made that every blocked terminal forces the whole wave to exit 3.

**Architecture:** ✅ The JSONL reader decodes either the captured bytes or an ordinary path. The selected reply still uses one report parser.
**Convention fit:** ✅ `_jsonl_rows` → existing reader extended. `finish_after_read` → no prior timing fixture for this race. `_require_writer_report` → existing admission site reused. The additional validation parse uses memory and does not reopen the selected path.

### IMPL-5 — Orchestration headroom after repair ✅

**Status:** The additional 329 B leave 43518 B under the fixed cap and 3518 B below the delivery target.

**DoD checklist:**
- [x] Measurement 3 printed `True True`. The published budget measured 4376482 B versus 4414199 B at e2d2159c, a net reduction of 37717 B after both features.
- [x] I compared all 40 changed production Python ASTs from e2d2159c to HEAD. After omitting docstrings, joining literal separator continuations and inlining the three new routes at 26, 3 and 2 uses, 38 files matched exactly. The CLI differences cover the two features, parser help and the shared-mode separator join in close. Direct comparison confirmed the same space and semicolon there. T16 checks the base refusal and all three rendered routes.
- [x] The cap remains `4_420_000`. The source segment for `tools/evidence_retention.py::work_root` matched byte for byte. The original tests and floors remain. All 32 skill rows were OK, largest 47484 B, zero warnings.
- [x] Format, lint, mypy, route census, payload budget, attempt identity and the published gates passed. Probes 13–15 each broke T16 by changing one route.

**Tests:** The rendering assertions and integrated budget both passed. The only production delta since the earlier verification is the snapshot repair in wave_driver. No new test of the cap itself was needed to observe the new byte count.

**Edge cases:** DRIVER still precedes route construction. The cleanup leaves historical seed lookup intact. Three consolidated routes and 31 uses suffice for the target. The original intermediate item deltas cannot be separated from the squashed first-wave commit. The net and post-repair figures are directly measurable.

**Architecture:** ✅ No new package, helper layer, budget exemption or persistence.
**Convention fit:** ✅ `NEXT_PREPARE, NEXT_PREPARE_AGY, NEXT_CLOSE_SKIP_READINGS` → existing driver and next-step conventions. `RefusalRenderingTests` → existing tests reused for this pass.

## Holistic audit

### Consistency across cards

One parser validates argv for both close paths. The report check runs before native retention and remains independent of gate selection. The repair changed neither reservation guidance nor calibrated routing. Both limits still hold with the snapshot changes included. No duplicated report grammar or shared-state mechanism appeared.

### Regressions

The published suite ran in 452.9 s. Counts went from 7434 at e2d2159c to 7449 in round one and 7451 now across 195 modules. The new paired wave test and append test account for the last two. The failing set is empty. The interrupted-waiter and FIFO timeouts and the protected-measurement serialization failure in tests.test_host_gate_lock are absent. The baseline held a different lock, so this comparison attributes no fix to these cards. The 11-module differential lane reported zero differences, holds, stale items or flakes. Acceptance sweep is none.

### Missed aspects

All five OPs have guide coverage. The prior head contains no target IVs. The lifecycle gate at the measured HEAD counted 80 open refs, including OP-01 and OP-02 in this package. The proposed verification closes those two upon acceptance, with no change to the 78 unrelated refs. The implementation report's Card walk contains two implementation summaries and no measured probe results. I used the independent measurements and runner records above for verification. Neither attempted card declares a mandatory writer probe.

### Implementation cleanliness

Six paths changed since 0532d4ce including the publication pair. The product change is confined to the existing driver. The other three code paths are tests. The Codex loop retains status, code, no-phase and exact-argv assertions and adds call counts and token checks. No abandoned code, migrations, new dependencies or lowered floors. The B-15 delta leaves skills, version.txt and CHANGELOG.md unchanged. I made no installation, release, upload, branch, commit or source change. Local inspection does not certify external release history.

The [Setuptools 84.2.1 layout guide](https://setuptools.pypa.io/en/latest/userguide/package_discovery.html#flat-layout), accessed 2026-12-15, describes flat layout as “The package folder(s) are placed directly under the project root”. pyproject.toml explicitly selects tools. The layout census lists tools (60 direct files), references (88) and tests (210 direct, 268 total). The diagnostics groups are historical evidence. The repository declares these roles. Existing CLI modules own presentation and record handling, references hold shared procedures, and fixtures stay with tests. No new role directory, UI layer or build variant. The naming and layer import scans returned empty lists.

### Quality metrics

Combined statement and branch coverage was 94% for finding_guard, 88% for tools, 88% for scratch_workspace, 88% for the phase contract and 98% for learning_report_guard against floors of 91%, 83%, 83%, 85% and 95%. The changed driver had 1758 branches, 232 partial and 89% combined coverage, the same combined percentage as round one. The gate does not produce standalone branch percentages for tests. No configured mutation score. Ruff reported 426 formatted files and mypy checked 62 source files.

### Security & performance of new code

Rejected commands start no gate and admitted argv gains no implicit shell. The finite token scan is linear. The native path parses the selected bytes again for validation but saves filesystem reads and keeps the existing bounded retry decisions. No new external service, query, privilege or endpoint.

## Findings (sorted by severity)

No new target IVs and no downgrade.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep the explanation of why the classifier and AST reading require literal fixture text.","judgment":"legitimate-why","lines":10,"path":"tests/test_codex_wave.py","start":65},{"decision":"Keep the dependency on both guide readers visible to fixture maintainers.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver.py","start":117},{"decision":"Keep the distinction between an admitted commit range and a real gap.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver_2.py","start":5820},{"decision":"Keep the reasons for the separate staging rehearsal and path-only handoff.","judgment":"legitimate-why","lines":8,"path":"tools/wave_driver.py","start":210}],"judgments":[{"decision":"pass","evidence":"The launch match and final status both read the selected bytes. An append changes the next close only.","rule":"Think Before Coding","subject":"tools/wave_driver.py retain_workflow_records"},{"decision":"pass","evidence":"The optional byte argument retains the path reader for journals and shares one decoder and row filter.","rule":"Simplicity First","subject":"tools/wave_driver.py _jsonl_rows"},{"decision":"pass","evidence":"Resolving only the fixture source makes the timing hook reliable through Darwin aliases without changing production path handling.","rule":"Surgical Changes","subject":"tests/test_wave_driver.py finish_after_read"},{"decision":"pass","evidence":"Mutating each final argv handoff failed its own parser test even with the validator intact.","rule":"Goal-Driven Execution","subject":"tests/test_wave_driver_2.py and tests/test_codex_wave.py paired gate tests"}],"measurement":{"base":"0532d4ceedd616c3fc967f7e307481bc00a4a748","changed_paths":[{"base":{"blob_oid":"6b584c7234482b5df44c1b6e154714f34d4f4176","bytes":920,"sha256":"382de14fed8fa420179eb38c3082ea998e641fc518ddb8643c6b96c37c8d1fab"},"head":{"blob_oid":"4b882190f0f2f974f94d7a26aff472f1463f7041","bytes":1165,"sha256":"c6c99f9c7bd1be510336d4be7a768d53aa8337623b69263bb996efaeaee75b97"},"old_path":"docs/cycle-state/review-cycle-delivery-20261215-0010-stages-20261215-0047.md","path":"docs/cycle-state/review-cycle-delivery-20261215-0010-stages-20261215-0047.md","status":"M"},{"base":null,"head":{"blob_oid":"2adc4612e038b11d6af42603ad448f8a974ab776","bytes":32660,"sha256":"28a2e76f53a8fcf0d7dd0437e1d370bda413d07c6bacfae508cec6e9ceb322c3"},"old_path":null,"path":"docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040-impl-report-20261215-1011.md","status":"A"},{"base":{"blob_oid":"bf421c8e85696eaf83ce91b5a8028357d879cd6e","bytes":211680,"sha256":"e1de5d5ff08f04c80d5bc87d0c9c440eaca56b40438e022f07d31bd0e3d8b0ad"},"head":{"blob_oid":"0723d00864f93defc18ee9587a806e0363a121da","bytes":211692,"sha256":"15fe930d0952e373cde417f796e3820f83a67f558cc301df29a9affbe4207d97"},"old_path":"tests/test_codex_wave.py","path":"tests/test_codex_wave.py","status":"M"},{"base":{"blob_oid":"5f178d7455ae693cf46cd4292532be3e531bbd15","bytes":343127,"sha256":"8919aeaf6c4ccbe642339396e0b23310ad8cf3880eb31a0d86e568087e94a65d"},"head":{"blob_oid":"19c125a7ba536f1e2f3316253b815aabbe7f3a38","bytes":346342,"sha256":"89bd93b268bb2bf1632e094fa5fd4e7ce542e6e1350990f15e810360f5bba193"},"old_path":"tests/test_wave_driver.py","path":"tests/test_wave_driver.py","status":"M"},{"base":{"blob_oid":"269a7def4b0b909ae5d6ec60a60b1b7919128ffe","bytes":422738,"sha256":"45c6c2866b4410f6b85fe43f6f4fc11a68d6636b2e7eec3aa5c62eb24a2f2d61"},"head":{"blob_oid":"1aa79a89a1b1e97dd13f24790d0f1a65bb4c7776","bytes":424179,"sha256":"cd68a8d229c2c2ec0f3c783ae5b3ca8a6c3137cf99d965c1f613d4091a4cce80"},"old_path":"tests/test_wave_driver_2.py","path":"tests/test_wave_driver_2.py","status":"M"},{"base":{"blob_oid":"db18387a982f52606a4c411fbcd2478b7ea36c55","bytes":498474,"sha256":"e96cf8ebde079e2d1ce2c0ac1c72df35ae045211a55a0af24bc05d5b900da8aa"},"head":{"blob_oid":"48e148da19c95d4f7c43414c65d6bbe060eca022","bytes":498803,"sha256":"3f81cfc799c9d41c60acdecc00bd90354aac13306e483a79cf95c591fff69af6"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"0723d00864f93defc18ee9587a806e0363a121da","bytes":211692,"sha256":"15fe930d0952e373cde417f796e3820f83a67f558cc301df29a9affbe4207d97"},"metrics":{"code_lines":4816,"comment_lines":74,"comment_to_code":"74/4816","longest_comment_block":{"end":74,"lines":10,"start":65},"parser":"python-tokenize"},"path":"tests/test_codex_wave.py","status":"M"},{"head":{"blob_oid":"19c125a7ba536f1e2f3316253b815aabbe7f3a38","bytes":346342,"sha256":"89bd93b268bb2bf1632e094fa5fd4e7ce542e6e1350990f15e810360f5bba193"},"metrics":{"code_lines":7849,"comment_lines":95,"comment_to_code":"95/7849","longest_comment_block":{"end":120,"lines":4,"start":117},"parser":"python-tokenize"},"path":"tests/test_wave_driver.py","status":"M"},{"head":{"blob_oid":"1aa79a89a1b1e97dd13f24790d0f1a65bb4c7776","bytes":424179,"sha256":"cd68a8d229c2c2ec0f3c783ae5b3ca8a6c3137cf99d965c1f613d4091a4cce80"},"metrics":{"code_lines":9838,"comment_lines":83,"comment_to_code":"83/9838","longest_comment_block":{"end":5823,"lines":4,"start":5820},"parser":"python-tokenize"},"path":"tests/test_wave_driver_2.py","status":"M"},{"head":{"blob_oid":"48e148da19c95d4f7c43414c65d6bbe060eca022","bytes":498803,"sha256":"3f81cfc799c9d41c60acdecc00bd90354aac13306e483a79cf95c591fff69af6"},"metrics":{"code_lines":11663,"comment_lines":207,"comment_to_code":"207/11663","longest_comment_block":{"end":217,"lines":8,"start":210},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"}],"head":"63910d3c0f7fb6a0c86db712e04d5de136db3ec2","repository_distribution":{"longest_comment_block":{"count":288,"max":107,"median":"2/1","p90":11},"ratio":{"count":288,"max":"127/188","median":"12501/1240240","p90":"3/49"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

**Implementation complete.** The phase contract's `select_repair_cards` returned IMPL-1 and IMPL-2 for the previous outcomes and the empty set for the cumulative verified outcomes. All 15 sampled mutations matched. Both repaired behaviors and post-repair headroom have fresh independent evidence. After host publication the cycle can proceed to its separate outcome review. This report does not attest production delivery or terminal cycle success.

## Suggested CLAUDE.md Updates

None. The existing guide and report reader define both repaired contracts.

## Handoff
- Source: `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040-impl-report-20261215-1011.md`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-verify-report-20261215-0927.md`
- Scope: `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-1`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-2`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-3`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-4`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md#IMPL-5`
- State: `verified`
- Evidence: `63910d3c0f7fb6a0c86db712e04d5de136db3ec2`, `python3 tools/concurrent_test_run.py` 7451/7451, successful snapshot refusal and byte-exact retry in measurement 5, both CLI boundaries in measurement 6, 43518 B cap headroom.
- Next: `none`
