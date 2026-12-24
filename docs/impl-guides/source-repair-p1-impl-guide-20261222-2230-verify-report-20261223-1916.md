# Implementation Verification Report

**Delivery round:** 3 of 5
**Source:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-impl-report-20261223-1848.md`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md`

## Verification moment
- **Date:** 2026-12-23 19:16:00 CET
- **Branch:** claude/p1-unblock-and-repair-rules-20261222
- **Commit:** `2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda` — docs: report the source-repair P1 repair round 3 [IMPL-13]
- **Impl guide:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md`
- **Implementation report:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-impl-report-20261223-1848.md`
- **Goal doc:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-goal.md`
- **First guide:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261222-2140.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md`
- **Attempted cards:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13`
- **Source reports:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.13.12
- **Reasoning tier applied:** Independent verification at standard/promoted, final authority, `claude-opus-5-6` at `high`. The attempted card was implemented at standard/default by `claude-sonnet-5-6` at `high`, per the implementation report.
- **Protected admission:** `resolved_model=claude-opus-5-6`; `resolved_effort=high`; `expected_base=2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda`; `no_history_run_id=aa664d8cfd1abc6e0`; `execution_owner=verifier:srp1-verify-r3-1798048473`; `verdict_owner=verdict:srp1-verify-r3-1798048473`
- **Round evidence collection:** `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p1-unblock-and-repair-rules/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p1-unblock-and-repair-rules --guide docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md --wave 3 --admitted-head 2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/capture-integration-final.json --integration-only --cards IMPL-13` with the integration path and repair pairs of the launch envelope exited 0 at `2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda` (launch step `02-collect`). I ran `round_evidence.py admitted-state` for IMPL-13 over the two collections of the envelope and my own native record. It exited 0 and derived three complete, clean writers: the card's writer, the wave integration and the final report writer. `protected_runtime_record.py` produced the record below from it, and its `--validate` accepted it.
- **Routing receipt:** Source set OP-01 to OP-12 of `docs/audits/operator-findings-20261222-2140-source-repair-p1.md`, all carded, OP-10 closed by an operator decision; attempted subset IMPL-13. Route `independent verification`, authority `final`, capability protected-dispatch-request-v2, rung standard/promoted. Expected and started HEAD `2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda`. Workspace: the dedicated clean read-only checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/verify-target`, with drafts, logs and disposable clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/verifier`. Execution owner `verifier:srp1-verify-r3-1798048473`, verdict owner `verdict:srp1-verify-r3-1798048473`. The payload's byte count and SHA-256 and the protocol digest matched before I read them. My launch receipt and the writers' terminal receipts predate every read, but I derived the admission record only after a first reading of the card, the implementation report and the previous verification; every measurement came after it. I read from the pinned checkout, whose three originals have the digests of the source tuple: the implementation report, the cards IMPL-7 and IMPL-13 with the guide's shared sections, and the source's coverage, evidence and findings. I did not read the eleven other cards again. For the replay record I opened the coordinator's `DELIVERY-STATUS.md`, which also says how the coordinator means to proceed after a third `partial`; that has no part in the verdict. No fallback or escalation.
- **Cost vector:** One protected launch, zero child agents. Token use and spend unavailable. No whole-tree run of my own: both gates are reused. 2 managed probe batches, 15 probes, 20 command actions, 273 s, after two dry runs of the same mutations in a disposable clone. Twelve source readings, one script of round 2 repeated, and three new measurements for IMPL-13. prompt/context bytes: 37298 B, with 251778 B of originals beside it.
- **Managed-probe capacity evidence:** max_live_owners=2, max_managed_bytes=1000000000, min_free_bytes=100000000. Estimate 126324736 to 126332928 B allocated, by git ls-tree blob sizes rounded to 4096 B plus directory and Git overhead and one lease-owned external temp directory. Observed managed allocation 0 B before, 125587456 to 125595648 B at allocation, 0 B in the final audit. Live owners 0 → 1 → 0, one batch at a time. No capacity refusal; both batches exited 0. Results are `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/verifier/probe-batch-*.json`.
- **Managed-probe owner closeout:** batch-7 `{"clean":true,"lease_absent":true,"owner":"verifier:srp1-verify-r3-1798048473","path":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/f3aab6620908916ddc955baaa92e98500a57d5c3c720b923b70961dd035f608b/verifier-d74445cd5cbf2e713afe133a9eb5f7b9","path_absent":true,"proof_error":null,"registration_absent":true,"resource_path":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/f3aab6620908916ddc955baaa92e98500a57d5c3c720b923b70961dd035f608b/verifier-d74445cd5cbf2e713afe133a9eb5f7b9-tmp","resource_path_absent":true}`; batch-13 `{"clean":true,"lease_absent":true,"owner":"verifier:srp1-verify-r3-1798048473","path":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/f3aab6620908916ddc955baaa92e98500a57d5c3c720b923b70961dd035f608b/verifier-d74445cd5cbf2e713afe133a9eb5f7b9","path_absent":true,"proof_error":null,"registration_absent":true,"resource_path":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/f3aab6620908916ddc955baaa92e98500a57d5c3c720b923b70961dd035f608b/verifier-d74445cd5cbf2e713afe133a9eb5f7b9-tmp","resource_path_absent":true}`
- **Source-integrity evidence:** The probe source was a fresh clone of `2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda` at `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/verifier/probe-repo`, holding only my untracked specs. I snapshotted it and the verify-target checkout before the first batch and after the last: status, tracked and untracked bytes, index, local configuration, refs, worktree list and Git administration were identical (`integ-a.txt`, `integ-b.txt`). The verify-target checkout is clean at `2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda`.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p1-unblock-and-repair-rules/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/verifier/probe-repo --assert-clean --json` exited 0 and returned `{"allocated_byte_method":"st_blocks*512 when the filesystem exposes st_blocks","allocated_bytes":0,"common_directories":[],"duplicate_owners":[],"filesystem_caveat":"allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and hardlinks can make them differ from physical reclaim","logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"managed_root":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/f3aab6620908916ddc955baaa92e98500a57d5c3c720b923b70961dd035f608b","private_object_stores":[],"registry_path_divergence":[],"repository":"sha256:f3aab6620908916ddc955baaa92e98500a57d5c3c720b923b70961dd035f608b","rows":[],"schema_version":1,"source_common_dir":"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/verifier/probe-repo/.git","timestamp":"2026-12-23T18:11:40.575468+00:00","unique_common_directory_count":0,"violations":[]}`

## Protected independent admission

```json
{"admission_started_at":"2026-12-23T17:56:23.728Z","admitted_writer_rows":[{"final_head":"2c3e70fb3370d8d4ff784ca1d4312da59e1a41ff","joined_at":"2026-12-23T17:22:27.698936+00:00","owner":"acd67056071c7290d","terminal_receipt":{"actual_changed_paths":["tests/test_wave_driver_2.py","tools/wave_driver.py"],"cards":["IMPL-13"],"collector_status":"normal","expected_base":"50e3a7e6690498a1b912a38d0e602fee33def3a8","final_head":"2c3e70fb3370d8d4ff784ca1d4312da59e1a41ff","owner":"acd67056071c7290d","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda","joined_at":"2026-12-23T17:54:33.944683+00:00","owner":"orchestrator:integration-final-2cd8bdf2469d","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-impl-report-20261223-1848.md"],"cards":[],"collector_status":"normal","expected_base":"b63f2db15b85c3bf1a5648218ee69a6a4505a351","final_head":"2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda","owner":"orchestrator:integration-final-2cd8bdf2469d","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"b63f2db15b85c3bf1a5648218ee69a6a4505a351","joined_at":"2026-12-23T17:23:38.775485+00:00","owner":"orchestrator:integration-w3-b63f2db15b85","terminal_receipt":{"actual_changed_paths":["tests/test_codex_wave.py","tests/test_wave_driver_2.py","tools/codex_wave.py","tools/wave_driver.py"],"cards":[],"collector_status":"normal","expected_base":"50e3a7e6690498a1b912a38d0e602fee33def3a8","final_head":"b63f2db15b85c3bf1a5648218ee69a6a4505a351","owner":"orchestrator:integration-w3-b63f2db15b85","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-6","admitted_writer_owners":["acd67056071c7290d","orchestrator:integration-final-2cd8bdf2469d","orchestrator:integration-w3-b63f2db15b85"],"execution_owner":"verifier:srp1-verify-r3-1798048473","expected_base":"2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda","issued_at":"2026-12-23T17:56:23.728Z","no_history_run_id":"aa664d8cfd1abc6e0","verdict_owner":"verdict:srp1-verify-r3-1798048473"},"dispatch_payload_binding":{"envelope_sha256":"c5e224e9bd31d32c8617845c0f9f5d3d84c3fcfab7f274cace0da68f95b2a98e","expected_base":"2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda","instruction_sha256":"3e41a752faaeaff87ed6569867c8637d4844eae20116d44f26d2cc4c3e855bed","native_message":"opaque","payload_bytes":37298,"payload_encoding":"plaintext-utf8","payload_sha256":"87933641e12b021936dbaa6e6bff214b13ae198c76e50baa77c9c31dd9644293","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":120520,"path":"docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md","sha256":"d92556f63e190b2125d6d17387219fa3616e1ed6961ed6ee27cadb97fa21d0c6"},{"bytes":54916,"path":"docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-impl-report-20261223-1848.md","sha256":"77f5f024188be9fd237c0d35565d7ff4b3c7fb506f87f0930775c020ca9b5910"},{"bytes":76342,"path":"docs/audits/operator-findings-20261222-2140-source-repair-p1.md","sha256":"e97a0d4a94b26f2558df893352b81a5caa45fa79aa2d69a4c2804ec75f74e90a"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p1-unblock-and-repair-rules"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-6"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 7700/7700; reused from `b63f2db15b85c3bf1a5648218ee69a6a4505a351` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/gate-environment.json` SHA-256 `4bc7cde5ac90fb3d2b38b8b0c94c0b5fa17f8831842a1def415ae8f5f41ea10c` per gate-reuse |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/close-round/quality-gates.sh` exit 0; stages 11/11; reused from `b63f2db15b85c3bf1a5648218ee69a6a4505a351` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/gate-environment.json` SHA-256 `4bc7cde5ac90fb3d2b38b8b0c94c0b5fa17f8831842a1def415ae8f5f41ea10c` per gate-reuse |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda`; it emitted no finding beyond the dirty card |

`round_evidence.py gate-reuse` exited 0 for both gates at `2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda`: only the receipted implementation report changed after the measured commit, and the re-probed executables, interpreters and environment equal the record. I read both logs. The full log has 18629 B, SHA-256 `deeecf6c1377c5b9d6358f6bf76dc263077920ebf88fd59bcced1671559c79b6`, 747.2 s of runner time over 197 modules; the quality log has 8376 B, SHA-256 `5787eb817a6884c1bf893013abf7a696edba525c0882cc1a381785ecec49f402`, and ends `QUALITY GATES OK`. Both digests equal the committed records. The five published floors read 94%, 89%, 88%, 88%, 98% (floors 91, 83, 83, 85, 95). `finding_guard.py check` printed `finding guard: ok (2205 findings, 1974 cards, 83 open)`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 13 |
| ✅ Implemented | 11 (85%), ten of them by an earlier verdict |
| ⚠️ Partial | 1 (8%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 1 — IMPL-8, whose finding the operator rejected |
| Total DoD points | 74, without the seven of IMPL-8 |
| DoD points met | 73 (99%) |
| Tests required | 4 named scenarios on the two walked cards |
| Tests existing | 4 (100%) |
| Tests passing | all, in the reused whole-tree run |
| Falsifiability samples recorded | 2 of 2 walked cards |
| Branch coverage (changed files) | file totals: `tools/codex_wave.py` 88%, `tools/wave_driver.py` 90% |
| Mutation score (changed files) | N/A — no configured mutation tool; 15 of 15 verifier probes matched |
| New findings (holistic audit) | 0 |

## Completion score: 96%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-1` | not checked | not re-measured: no file in its declared Scope changed since `0cd9a189`; verified in `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md` |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-2` | not checked | not re-measured: no file in its declared Scope changed since `0cd9a189`; verified in `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md` |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-3` | not checked | not re-measured: no file in its declared Scope changed since `0cd9a189`; verified in `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md` |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-4` | not checked | not re-measured: no file in its declared Scope changed since `0cd9a189`; verified in `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md` |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-5` | not checked | not re-measured: no file in its declared Scope changed since `0cd9a189`; verified in `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1444.md` |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-6` | not checked | not re-measured: no file in its declared Scope changed since `0cd9a189`; verified in `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1444.md` |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-7` | verified | OP-09 reading prints the declared class for both gates and, for undeclared commands, the class `G-473` decided; five probes match; only its two texts changed |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-8` | not checked | not re-measured: not attempted, last measured `partial`; the operator rejected its finding `OP-10` (`G-478`) |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-9` | not checked | not re-measured: no file in its declared Scope changed since `0cd9a189`; verified in `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md` |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-10` | not checked | not re-measured: no file in its declared Scope changed since `0cd9a189`; verified in `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1444.md` |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-11` | not checked | not re-measured: no file in its declared Scope changed since `0cd9a189`; verified in `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md` |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-12` | not checked | not re-measured: no file in its declared Scope changed since `0cd9a189`; verified in `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1444.md` |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` | partial | OP-09 reading at target as `G-473` narrows it, ten probes match, and `close-round` is repaired; a Codex close of a later wave reads the declaration at the guide's commit, so `heavy` declared before the round ran as `light1` or `medium2` |

## Verification chain

- Report under test: `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-impl-report-20261223-1848.md`
- Previous verification-chain head: `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md`
- New head: `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1916.md`
- Attempted set: `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13`
- Re-measured set: `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-7`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13`
- Cumulative verified set: `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-1`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-2`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-3`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-4`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-5`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-6`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-7`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-9`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-10`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-11`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-12`

---

## Probe results

Probe batch `batch-7`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p1-unblock-and-repair-rules/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/verifier/probe-repo --ref 2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda --owner verifier:srp1-verify-r3-1798048473 --spec .srp1-verify/batch-7.json --capability external-temporary-storage --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-13`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p1-unblock-and-repair-rules/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/verifier/probe-repo --ref 2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda --owner verifier:srp1-verify-r3-1798048473 --spec .srp1-verify/batch-13.json --capability external-temporary-storage --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-7` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Iihub3QgaXNpbnN0YW5jZShsaW1pdCwgaW50KSBvciBsaW1pdCA8PSAwKSIsIm9sZCI6Iih0eXBlKGxpbWl0KSBpcyBub3QgaW50IG9yIGxpbWl0IDw9IDApIiwidGFyZ2V0IjoidG9vbHMvcm91bmRfZXZpZGVuY2UucHkifQ` | `batch-7 --spec .srp1-verify/batch-7.json` | match | `test_the_declaration_reader_returns_the_gate_or_names_the_bad_field` |
| `PROBE-02` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-7` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgZGVjbGFyZWQgPSBpbnRlZ3JhdGlvbl9nYXRlKHJvb3QpIiwib2xkIjoiICAgICAgICBkZWNsYXJlZCA9IGludGVncmF0aW9uX2dhdGUocm9vdCwgY29tbWl0KSIsInRhcmdldCI6InRvb2xzL3JvdW5kX2V2aWRlbmNlLnB5In0` | `batch-7 --spec .srp1-verify/batch-7.json` | match | `test_only_a_commit_declares_and_declared_at_selects_an_ancestor` |
| `PROBE-03` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-7` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIHBhc3NcbiAgICAgICAgZXhjZXB0IFJvdW5kRXZpZGVuY2VFcnJvciBhcyBlcnJvcjpcbiAgICAgICAgICAgIHJhaXNlIFJvdW5kRXZpZGVuY2VFcnJvcihcbiAgICAgICAgICAgICAgICBmXCItLWRlY2xhcmVkLWF0Iiwib2xkIjoiICAgICAgICAgICAgZ2l0KHJvb3QsIFwibWVyZ2UtYmFzZVwiLCBcIi0taXMtYW5jZXN0b3JcIiwgY29tbWl0LCBcIkhFQURcIilcbiAgICAgICAgZXhjZXB0IFJvdW5kRXZpZGVuY2VFcnJvciBhcyBlcnJvcjpcbiAgICAgICAgICAgIHJhaXNlIFJvdW5kRXZpZGVuY2VFcnJvcihcbiAgICAgICAgICAgICAgICBmXCItLWRlY2xhcmVkLWF0IiwidGFyZ2V0IjoidG9vbHMvcm91bmRfZXZpZGVuY2UucHkifQ` | `batch-7 --spec .srp1-verify/batch-7.json` | match | `test_only_a_commit_declares_and_declared_at_selects_an_ancestor` |
| `PROBE-04` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-7` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBkZWNsYXJlZCBpcyBOb25lOiIsIm9sZCI6IiAgICBpZiBkZWNsYXJlZCBpcyBOb25lIG9yIGRlY2xhcmVkLmFyZ3YgIT0gdHVwbGUoY29tbWFuZCk6IiwidGFyZ2V0IjoidG9vbHMvcm91bmRfZXZpZGVuY2UucHkifQ` | `batch-7 --spec .srp1-verify/batch-7.json` | match | `test_class_and_limit_come_from_the_declaration_or_the_classifier_and_none` |
| `PROBE-05` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-7` | `tools/lifecycle_gate_dispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InJ1biIsIm9sZCI6InJ1biwgbG9ja19jbGFzcz1nYXRlLmxvY2tfY2xhc3MiLCJ0YXJnZXQiOiJ0b29scy9saWZlY3ljbGVfZ2F0ZV9kaXNwYXRjaC5weSJ9` | `batch-7 --spec .srp1-verify/batch-7.json` | match | `test_a_declared_light_gate_reads_its_one_slot_from_inside_itself`, `test_class_and_limit_come_from_the_declaration_or_the_classifier_and_none` |
| `PROBE-06` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgYmFzZXMgPSBbc3RyKGxhdW5jaFtcImJhc2VcIl0pIGZvciBfcnVuLCBsYXVuY2gsIF9wYXRoIGluIHByaW9yXVxuICAgICAgICBnYXRlX2Jhc2UgPSBfZ2l0KHJvb3QsIFwibWVyZ2UtYmFzZVwiLCBcIi0tb2N0b3B1c1wiLCAqYmFzZXMsICpydW5fYmFzZXMudmFsdWVzKCkpXG4iLCJvbGQiOiIgICAgICAgIGdhdGVfYmFzZSA9IHJvdW5kX2Jhc2UoXG4gICAgICAgICAgICByb290LCByZWNvcmRzX3Jvb3QsIGRlY2xhcmVkLCBydW5fYmFzZXMudmFsdWVzKCksIGlucHV0cy5jb2xsZWN0aW9uc1xuICAgICAgICApXG4iLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-13 --spec .srp1-verify/batch-13.json` | match | `test_a_declared_gate_is_read_before_the_round_s_first_wave` |
| `PROBE-07` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGlmIFRydWU6XG4gICAgICAgICAgICAgICAgcmVjb3JkZWQuYXBwZW5kIiwib2xkIjoiICAgICAgICAgICAgaWYgYXR0ZW1wdF9pZGVudGl0eS5zYW1lX2Rpc3BhdGNoKG90aGVyLCBkZWNsYXJlZCk6XG4gICAgICAgICAgICAgICAgcmVjb3JkZWQuYXBwZW5kIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-13 --spec .srp1-verify/batch-13.json` | match | `test_a_declared_gate_is_read_before_the_round_s_first_wave` |
| `PROBE-08` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBmb3IgbGF1bmNoIGluIHJlY29yZHNfcm9vdC5nbG9iKGZcIiove0xBVU5DSF9JTlBVVF9OQU1FfVwiKTpcbiAgICAgICAgdHJ5OlxuICAgICAgICAgICAgb3RoZXIgPSBqc29uLmxvYWRzKGxhdW5jaC5yZWFkX3RleHQoZW5jb2Rpbmc9XCJ1dGYtOFwiKSlcbiAgICAgICAgICAgIGlmIGF0dGVtcHQiLCJvbGQiOiIgICAgZm9yIGxhdW5jaCBpbiBbKnJlY29yZHNfcm9vdC5nbG9iKGZcIiove0xBVU5DSF9JTlBVVF9OQU1FfVwiKSwgKmJlc2lkZV06XG4gICAgICAgIHRyeTpcbiAgICAgICAgICAgIG90aGVyID0ganNvbi5sb2FkcyhsYXVuY2gucmVhZF90ZXh0KGVuY29kaW5nPVwidXRmLThcIikpXG4gICAgICAgICAgICBpZiBhdHRlbXB0IiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-13 --spec .srp1-verify/batch-13.json` | match | `test_a_declared_gate_is_read_before_the_round_s_first_wave` |
| `PROBE-09` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBkZWNsYXJlZF9nYXRlOlxuICAgICAgICBnYXRlX2Jhc2UiLCJvbGQiOiIgICAgaWYgaW5wdXRzLnRhcmdldF9nYXRlIG9yIGRlY2xhcmVkX2dhdGU6XG4gICAgICAgIGdhdGVfYmFzZSIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `batch-13 --spec .srp1-verify/batch-13.json` | match | `test_a_declared_gate_is_read_before_the_round_s_first_wave`, `test_a_declared_gate_typed_takes_the_class_of_the_round_s_base` |
| `PROBE-10` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgZ2F0ZSA9IGRlY2xhcmVkX2dhdGUiLCJvbGQiOiIgICAgICAgIGdhdGUgPSByZXF1aXJlX2dhdGVfY29tbWFuZF9mb3Jfcm9vdChyb290LCBOb25lLCBzdHIoZ2F0ZV9iYXNlKSkgb3IgKCkiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-13 --spec .srp1-verify/batch-13.json` | match | `test_a_declared_gate_absent_at_base_is_refused_once_the_run_is_read`, `test_a_declared_gate_is_the_one_of_the_round_s_base`, `test_a_declared_gate_malformed_at_base_is_refused_by_name` |
| `PROBE-11` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgRmFsc2U6Iiwib2xkIjoiICAgICAgICBpZiBkaXNwYXRjaC5wcm9qZWN0X2V4ZWN1dGlvbl9jb25zZW50KCkgaXMgTm9uZToiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-13 --spec .srp1-verify/batch-13.json` | match | `test_a_declared_gate_needs_the_opt_in_and_names_a_spelling_that_works` |
| `PROBE-12` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` | `tools/codex_wave.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGNvbnRpbnVlXG4iLCJvbGQiOiIgICAgICAgICAgICBpZiBqb3VybmFsW1wiZ3VpZGVcIl0gPT0gc3RyKGd1aWRlKTpcbiAgICAgICAgICAgICAgICBiYXNlcy5hcHBlbmQoc3RyKGpvdXJuYWxbXCJiYXNlXCJdKSlcbiAgICAgICAgICAgICAgICBjb250aW51ZVxuIiwidGFyZ2V0IjoidG9vbHMvY29kZXhfd2F2ZS5weSJ9` | `batch-13 --spec .srp1-verify/batch-13.json` | match | `test_a_final_close_reads_the_gate_declared_before_its_round` |
| `PROBE-13` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` | `tools/codex_wave.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiAgICAgICAgYmFzZXMgKz0gYWRkZWQuc3BsaXQoKVstMTpdXG4iLCJ0YXJnZXQiOiJ0b29scy9jb2RleF93YXZlLnB5In0` | `batch-13 --spec .srp1-verify/batch-13.json` | match | `test_a_final_close_reads_the_gate_declared_before_its_round` |
| `PROBE-14` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` | `tools/codex_wave.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIHBhc3NcbiIsIm9sZCI6IiAgICAgICAgICAgIGlmIGNhcmRzIGFuZCBub3QgcGxhbm5lZCAmIHNldChjYXJkcyk6XG4gICAgICAgICAgICAgICAgY29udGludWVcbiIsInRhcmdldCI6InRvb2xzL2NvZGV4X3dhdmUucHkifQ` | `batch-13 --spec .srp1-verify/batch-13.json` | match | `test_a_final_close_reads_the_gate_declared_before_its_round` |
| `PROBE-15` | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` | `tools/codex_wave.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICBiYXNlPU5vbmUsXG4gICAgICAgICAgICApXG4gICAgICAgIGlmIGFyZ3Mub3V0cHV0IGlzIG5vdCBOb25lOiIsIm9sZCI6IiAgICAgICAgICAgICAgICBiYXNlPWFyZ3MuYmFzZSxcbiAgICAgICAgICAgIClcbiAgICAgICAgaWYgYXJncy5vdXRwdXQgaXMgbm90IE5vbmU6IiwidGFyZ2V0IjoidG9vbHMvY29kZXhfd2F2ZS5weSJ9` | `batch-13 --spec .srp1-verify/batch-13.json` | match | `test_close_cli_runs_no_phase_for_a_bare_operator_and_passes_an_sh_wrapper` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-7` | 21 | 5 — S=ceil(sqrt(21))=5. Ordered identities are the assertion lines at `2cd8bdf2` that this card added or changed in its rounds: `tests/test_foreign_repo_gate.py` 2105, 2146, 2183, 2184; `tests/test_round_evidence.py` 9176, 9187, 9189, 9192, 9194, 9196, 9213, 9215, 9217, 9218, 9227, 9229, 9233, 9234, 9236, 9243, 9244. Sampled, in probe order: 9213, 9234, 9243, 2146, 2184. | `PROBE-01` admits a boolean limit; `PROBE-02` ignores `--declared-at`; `PROBE-03` admits a commit that is no ancestor; `PROBE-04` applies the declaration to any command; `PROBE-05` drops the class from the staged gate. Payloads in `## Probe results`. | `PROBE-01`: `test_the_declaration_reader_returns_the_gate_or_names_the_bad_field`; `PROBE-02`: `test_only_a_commit_declares_and_declared_at_selects_an_ancestor`; `PROBE-03`: `test_only_a_commit_declares_and_declared_at_selects_an_ancestor`; `PROBE-04`: `test_class_and_limit_come_from_the_declaration_or_the_classifier_and_none`; `PROBE-05`: `test_a_declared_light_gate_reads_its_one_slot_from_inside_itself`, `test_class_and_limit_come_from_the_declaration_or_the_classifier_and_none`. | byte-identical, 5 of 5 verified |
| `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` | 38 | 8 — S=ceil(sqrt(38))=7. Ordered identities are the assertion lines at `2cd8bdf2` that this card added or changed in its rounds: `tests/test_wave_driver_2.py` 1469, 1472, 1473, 1476, 1477, 1486, 1488, 1517, 1520, 1522, 1539, 1540, 1548, 1550, 1551, 1561, 1562, 1563, 1564, 1565, 1569, 1574, 1576, 1586, 1587, 1588, 1589, 1596, 1597, 1598, 1599, 1605, 1606, 1607, 1636; `tests/test_runtime_execution_contract.py` 9607; `tests/test_codex_wave.py` 1826, 1914. Sampled, in probe order: 1520, 1517, 1540, 1488, 1469, 1561, 1914, 1826. | `PROBE-06` puts round 2's base back, taken from the runs chosen for collections; `PROBE-07` takes the base of any launch input, another attempt and guide included; `PROBE-08` ignores the run beside a `--collection`; `PROBE-09` gives a typed command no base; `PROBE-10` takes HEAD's declaration; `PROBE-11` drops the opt-in; `PROBE-12` reads neither an earlier wave's base nor the guide's commit when a journal exists; `PROBE-13` drops the guide's commit for a wave without a journal; `PROBE-14` counts an earlier wave that is not in the repair; `PROBE-15` drops the base at the Codex command line. Payloads in `## Probe results`. | `PROBE-06`: `test_a_declared_gate_is_read_before_the_round_s_first_wave`; `PROBE-07`: `test_a_declared_gate_is_read_before_the_round_s_first_wave`; `PROBE-08`: `test_a_declared_gate_is_read_before_the_round_s_first_wave`; `PROBE-09`: `test_a_declared_gate_is_read_before_the_round_s_first_wave`, `test_a_declared_gate_typed_takes_the_class_of_the_round_s_base`; `PROBE-10`: `test_a_declared_gate_absent_at_base_is_refused_once_the_run_is_read`, `test_a_declared_gate_is_the_one_of_the_round_s_base`, `test_a_declared_gate_malformed_at_base_is_refused_by_name`; `PROBE-11`: `test_a_declared_gate_needs_the_opt_in_and_names_a_spelling_that_works`; `PROBE-12`: `test_a_final_close_reads_the_gate_declared_before_its_round`; `PROBE-13`: `test_a_final_close_reads_the_gate_declared_before_its_round`; `PROBE-14`: `test_a_final_close_reads_the_gate_declared_before_its_round`; `PROBE-15`: `test_close_cli_runs_no_phase_for_a_bare_operator_and_passes_an_sh_wrapper`. | byte-identical, 10 of 10 verified |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|

No row. `OP-09` is the only finding of the walked cards, and one of its two cards is `partial`. I ran all twelve source readings verbatim at `2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda` as a regression check; the values are in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/verifier/readings.json`.

---

## Per-card verification

### IMPL-7 — one reader of the repository's gate declaration serves `gate-run` and the staged gate ✅

**Status:** Unchanged in code. Walked again because `97e92431` changed two files of its Scope, `CLAUDE.md` and `references/full-measurements.md`.

**DoD checklist:**
- [x] OP-09 reading — both gates read `light1` where the file declares it. `another argv`, `three keys` and `undeclared` read `medium2`, the class that `G-473` in `docs/audits/operator-decisions-20261223-1055-undeclared-gate-class.md` decided for them.
- [x] Invariant test — `PROBE-04`, `PROBE-05`.
- [x] Bad fields are refused by name — `PROBE-01`.
- [x] Only a commit declares, and `--declared-at` reads the older commit — `PROBE-02`; a commit that is no ancestor is refused — `PROBE-03`.
- [x] The wrapper's `--lock-class` and the protected measurement's class are unchanged.
- [x] One reader — a search of `tools/` and `references/` finds `integration_gate` and its callers, and no second parser.
- [x] Module pass — the eight named modules are `ok` in the run of record.

The new text follows `G-478`: the example no longer has `limit_seconds`, and the key is called accepted but not supported. The code still applies a declared limit, and several sentences of `references/full-measurements.md` still say so. That is a leftover for the deletion the decision plans, not a finding.

**Tests:**
- Unit: ✅ `test_the_declaration_reader_returns_the_gate_or_names_the_bad_field`
- Integration: ✅ `test_a_declared_light_gate_reads_its_one_slot_from_inside_itself`

**Edge cases:**
- ✅ One more argument — undeclared.
- ✅ The record keeps its keys.
- ✅ `light` in a pool of one slot runs.

**Architecture:** ✅ The reader stands beside the other committed gate file's reader.

**Convention fit:** ✅ No new symbol of this card in this round.

### IMPL-13 — `close-round` runs the declared command with its class and limit ⚠️

**Status:** `close-round` is repaired. The Codex final close no longer takes the class from wave 1's change, but with the launcher's own directory layout it now reads the declaration at the guide's commit, not at the start of the round.

**DoD checklist:**
- [x] OP-09 reading — `close-round` no longer asks; the other values as under IMPL-7.
- [ ] Invariant test — **MISSING** for a Codex close: "the gate step of a close is the one the repository had declared before the round began". A declaration committed after the guide and before the round is ignored.
- [x] Without the opt-in — stops before any step, and the spelling it names works (`PROBE-11`). The test now clears the right second name; it passes with both opt-ins set in the shell.
- [x] A gate ended at its limit fails the step, which names `HOST_GATE_LIMIT:`. `G-478` rejects the limit; its code and this test stay for now.
- [x] This toolkit's own close runs its implicit gate; the run of record is one.
- [x] `references/runtime-execution.md` 86,352 B as at the start of the wave, and `context_budget_rerecord.py check` reports 0 files changed.
- [x] `tools/wave_driver.py` grew by 904 B over this wave's base; `skill_payload_budget.py` exits 0. The three rounds together added 2,280 B by the implementation report's count.
- [x] Module pass — the six named modules, `tests.test_implementation_authorship` and `tests.test_codex_wave` are `ok` in the run of record.

**What is closed.** Both shapes of round 2:

- `close-round` finds the round's base with one and with two runs of wave 1, declared and typed, with a run that never closed, and with a run beside a `--collection` kept elsewhere. Another attempt's run and another guide's run are left out. `PROBE-06` puts round 2's base back and `PROBE-07` admits any run; both redden the new test.
- The round 2 script `codex_base.py` now reads `heavy6` for a close that passes wave 2's base, where it read `light1`.

**The uncovered case.** `_round_base` in `tools/codex_wave.py` looks for wave 1's close journal under wave 2's `--records`. It is never there after an ordinary launch. `codex_wave.py` gives each wave its own directory (`codex-wave-{wave}-…/records`) and refuses one that is already in use: preparing wave 2 in wave 1's directory ends in `FileExistsError` on `model-list.json` (`/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/verifier/shared_records.py`). So a Codex close of a later wave always falls back to the commit that added the guide.

`/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/verifier/codex_round.py` runs the real `_close_final` and `gate-run` for wave 2 in an isolated pool of 6 slots. The gate reads its slots from inside itself. Wave 1's journal lies in wave 1's own directory, as the launcher leaves it.

| History | Declared before the round | Round 2 code `0cd9a189` | This result `2cd8bdf2` |
|---|---|---|---|
| wave 1 changes `heavy` to `light` | `heavy` | `light1` | `heavy6` |
| `light` with the guide, `heavy` before the round | `heavy` | `heavy6` | **`light1`** |
| `heavy` added after the guide, before the round | `heavy` | `heavy6` | **`medium2`** |
| `light` added after the guide, before the round | `light` | `light1` | **`medium2`** |
| a repair of both waves; round 1 added `heavy` | `heavy` | `heavy6` | **`medium2`** |

In the last four rows no wave of the round touches the declaration. The repair broke them: the round 2 code read them right. With both waves in one directory all rows are right, but the launcher refuses that layout. The gate step ends with 0 and says nothing.

The last row is the ordinary one. A first round that adds the declaration is what the refusal text asks for ("or declare one in …"), and every later Codex repair that spans two waves then ignores it. For a repair, even this repository's other derivation of a round's base (`tools/round_evidence.py`, the unadmitted capture) starts at the last verification report, not at the guide.

What it costs: the gate's own result stays true. A gate declared `heavy` shares the host, or a `light` one holds one slot more than it needs. I found no Codex close journal among this repository's retained waves, and source E-13 found no consumer that commits a declaration, so I have not seen it in real use.

Why this is `partial` and not a note: it is the defect that round 2 returned, in the same function, and the implementation report names it as a known limit. The report also counts the Codex close among the closes this requirement covers. No operator decision narrows that.

**For the repair:**
1. In `tools/codex_wave.py`, take an earlier wave's base from that wave's own records directory. The close has to be told where it is, for example by a repeatable option. Where an earlier wave's base stays unknown, refuse and name that option; do not guess an older commit.
2. In `test_a_final_close_reads_the_gate_declared_before_its_round`, give each wave its own directory. The rows `no journal of wave 1` and `another guide's journal` expect the guide's commit although the fixture's round begins later, so they pin the wrong result.
3. Let one row change the declaration between the guide and the round, and one be a repair of two waves.

**Smaller things in `round_base`, low, no repair needed for this card:** a launch input whose base commit Git no longer has stops the close with `WAVE_DRIVER_GIT … Next: none`, and an abandoned run of the same attempt on another branch moves the base to the common ancestor (`/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/srp1-r3-w3/launch-verify/verifier/unknown_base.py`). Both need an unusual leftover run, and removing that run's directory clears them.

**Tests:**
- Unit: ✅ `test_a_declared_gate_argument_names_the_base_and_no_class`
- Integration: ✅ `close-round`, `test_a_declared_gate_is_read_before_the_round_s_first_wave`; ⚠️ Codex, `test_a_final_close_reads_the_gate_declared_before_its_round`, see above

**Edge cases:**
- ✅ A malformed declaration at the base — refused by name (`PROBE-10`).
- ✅ A non-final close of a `cross-module` wave uses the declared command: `test_a_declared_gate_runs_at_a_cross_module_non_final_close` passes.

**Architecture:** ✅ One owner, `wave_driver.round_base`, serves both closes.

**Convention fit:** ✅ `round_base`: `git grep "round_base"` at `50e3a7e6` → only a local variable in `tools/round_evidence.py`; `_round_base`: none.


---

## Holistic audit

### Consistency across cards — ⚠️

The gate declaration has one reader. The staged gate, the inline route and a plain `gate-run` read it at HEAD; both closes ask `round_base` for an older commit. `close-round` gets the start of the round, the Codex close gets the guide's commit (IMPL-13). `references/full-measurements.md` lists who reads the file at which commit and does not name the Codex close; the repair can add it.

### Regressions — ✅

7700 tests pass with no failing record; round 2 had 7698. This round added two test functions and removed none. It took one assertion out of `test_final_close_forwards_argv_runs_selected_readings_and_keeps_gate_evidence`, the one that pinned the wave's base. The guide declares no acceptance sweep. `references/worker-execution-protocol.md` has the digest of the launch.

I ran all twelve source readings. Eleven print their targets, and `OP-09` prints its target as `G-473` narrows it. No earlier `verified` card is downgraded: no code of theirs changed in this round.

### Missed aspects — ⚠️

`OP-09` keeps one uncovered case, under IMPL-13. `OP-10` is closed by the operator's rejection, `G-478` in `docs/audits/operator-decisions-20261223-1733-gate-limit-rejected.md`; so IMPL-8, last measured `partial`, needs no repair. Goal doc, parent plan, guide and implementation report agree on the Goal tuple.

The coordinator's consumer replay is complete. I compared its files for `v16.13.12` and for this result over 20 repositories. 29 values differ, all of them the proxy reading of nine committed reports in two repositories, which IMPL-6 explains. No `check`, `open`, `closed` or `resume` value differs. The release rehearsal was not repeated; its rule files did not change since round 2.

### Implementation cleanliness — ✅

No debug output, commented-out code or TODO in the diff. No commit of this round edits `version.txt` or `CHANGELOG.md`.

### Quality metrics — ✅

The five floors pass. File totals: `tools/codex_wave.py` 88%, `tools/wave_driver.py` 90%. No mutation tool is configured; the falsifiability samples stand in. Orchestration code reads 4,411,701 B of 4,420,000 B, so the repair has room.

### Security & performance of new code — ✅

`round_base` reads the launch inputs one level below the records root, once per close. Broken files are skipped. The declared command still runs only behind the opt-in.


---

## Findings (sorted by severity)

No new target `IV-nn` finding. The `partial` card is same-guide repair evidence. No earlier target IV is open on this guide.

## Expected effects

No new finding, so no new expected effect.

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"needs-change","evidence":"_round_base expects an earlier wave's close journal under this wave's --records. The Codex launcher gives each wave its own records directory and refuses one that is already used, so the journal is never there and the guide's adding commit is always read. That assumption is stated in the docstring but was not checked against the launcher; IMPL-13 is partial for it.","rule":"Think Before Coding","subject":"tools/codex_wave.py"},{"decision":"pass","evidence":"round_base is one function with one question, the oldest base of this attempt. close_round and the Codex close both call it, and no option, refusal or file was added.","rule":"Simplicity First","subject":"tools/wave_driver.py"},{"decision":"pass","evidence":"close_round changes its gate_base expression and the condition that collects earlier runs. _attempt_collections and _attempt_earlier_runs keep their text, and the choice of collections is unchanged.","rule":"Surgical Changes","subject":"tools/wave_driver.py"},{"decision":"needs-change","evidence":"The Codex test expects the guide's adding commit where wave 1 left no journal, although the fixture's round begins at a later commit. So it pins the result the card forbids. Its journal case puts two waves in one records directory, which the launcher refuses with FileExistsError.","rule":"Goal-Driven Execution","subject":"tests/test_codex_wave.py"}],"measurement":{"base":"0cd9a189ae733beb8b2bff3111963535e1b1f2e5","changed_paths":[{"base":{"blob_oid":"11d0978c26d1048ad5caad13ac2ff1d33e6a86c1","bytes":88762,"sha256":"0819553f998dcce382d5a4a2d99ad050ddc6c97d9769deb6b65d4b882b0c4c25"},"head":{"blob_oid":"5c397d99dbe0ea3bf918512597e009cf74bad381","bytes":88697,"sha256":"78160cfcb1d9e7a364779d075b4c1548faba6e100b57fe06b9eb2fea7385e865"},"old_path":"CLAUDE.md","path":"CLAUDE.md","status":"M"},{"base":null,"head":{"blob_oid":"87260cd00ef3c8c49bf818b2f38f7fba216c1549","bytes":2670,"sha256":"1494d4f2fbd494df7a060bdaa0c3fb2dd3134f6f8e1a6f1108ef2be39dcebffc"},"old_path":null,"path":"docs/audits/operator-decisions-20261223-1733-gate-limit-rejected.md","status":"A"},{"base":null,"head":{"blob_oid":"a60dc27f1c3c4db1ccf0494c8ad847efbb3ea2ef","bytes":7763,"sha256":"0c21a1838f98cf31388d1000aeb367a9649a7946af1648981d0a02c8f3299c92"},"old_path":null,"path":"docs/cycle-state/evidence/round-2/review-cycle-direct-change-20261222-2140-ledger-20261222-2249-open-refs-2.json","status":"A"},{"base":null,"head":{"blob_oid":"e69a60fc990096544dc2d77009a8b24215a12570","bytes":7691,"sha256":"6cbf697f5a38d8ad5e1ff2c4f8fdf81d1bf0492757b18b7b9cf8efda1908fdc6"},"old_path":null,"path":"docs/cycle-state/evidence/round-2/review-cycle-direct-change-20261222-2140-ledger-20261222-2249-open-refs-3.json","status":"A"},{"base":{"blob_oid":"76657751bec2f747e91d35fc96e207f04b0ba7f6","bytes":4471,"sha256":"b75bdf6156cb7ee0a61ae4fbeb6c676a23f4d845d90128d8f4f76bb3c43367d6"},"head":{"blob_oid":"4a3073e559d6a9becec5fa4a2ec1dcd2381865c8","bytes":5983,"sha256":"4c98aa6ffa11922edde033431ca27acc4976a08a626e3ba0e64849d5e56fb395"},"old_path":"docs/cycle-state/review-cycle-direct-change-20261222-2140-ledger-20261222-2249.md","path":"docs/cycle-state/review-cycle-direct-change-20261222-2140-ledger-20261222-2249.md","status":"M"},{"base":{"blob_oid":"7c3a2d609057b2bbb070a6f78368ed08bc1e9b2c","bytes":2705,"sha256":"15e4bf60f2d48de5a8ba1c59da6bb302221bbab45e520476a5f21be47d1e6f44"},"head":{"blob_oid":"73d93ebe670dfc1e3e4eb23aacf8ec9a21379d37","bytes":2967,"sha256":"fefa370d154077663c9ccbe7ee76cde0e6407e61b984fe2e23d535ff0faec96d"},"old_path":"docs/cycle-state/review-cycle-direct-change-20261222-2140-stages-20261222-2249.md","path":"docs/cycle-state/review-cycle-direct-change-20261222-2140-stages-20261222-2249.md","status":"M"},{"base":null,"head":{"blob_oid":"8b03370170c8715bbf2d74f4ccdc3c6802a41ffe","bytes":54916,"sha256":"77f5f024188be9fd237c0d35565d7ff4b3c7fb506f87f0930775c020ca9b5910"},"old_path":null,"path":"docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-impl-report-20261223-1848.md","status":"A"},{"base":null,"head":{"blob_oid":"917b470205b0762bed4ec8498db7b853e18c040c","bytes":125329,"sha256":"037139e51d1dba06fb97ee42987256a2724b4011f48a8f9bfc285195fcf7c481"},"old_path":null,"path":"docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md","status":"A"},{"base":{"blob_oid":"83027f88d11298eedf37cf4bf56e1eb4b1f04933","bytes":29870,"sha256":"81b3ee1f7e9d0c8bf3541667e501eb5f57af6055b0dc4df6e92058f9f535ddb2"},"head":{"blob_oid":"07a8ef7b612232646af73c5f1aa358895e7024a7","bytes":29312,"sha256":"8243db2544cdb7c3224ba34bdfdedc4565ac7da389c41fa8aeede9b475b9d09b"},"old_path":"references/full-measurements.md","path":"references/full-measurements.md","status":"M"},{"base":{"blob_oid":"6a4b7786ac1c7dadf20dad2b0d8114dcc58b183f","bytes":211886,"sha256":"4563619bfb4a9c4b853b13e4990178b6aa9f6b05655a63eeffcbb16b0eb1aa75"},"head":{"blob_oid":"89892f9dfbb62eff3ed7982ff78380a760a025de","bytes":213752,"sha256":"28de19a45a0fd053fdd5cb378e751d363996544143a651cb67ee6a4988df6f57"},"old_path":"tests/test_codex_wave.py","path":"tests/test_codex_wave.py","status":"M"},{"base":{"blob_oid":"5e2258e7c4af1fb45e00a5be6937b5b21ac3cc0a","bytes":442789,"sha256":"9a7e2916b23c31f13bda33eccbc7d7220ff7c43fafab0994eb0d376ae899a3b4"},"head":{"blob_oid":"aa06bd73d08ab2a31f96748c9c4f51873e89057f","bytes":446207,"sha256":"1916b974fb4bbc5bc6b4802db8e5923bf296303110475620eae99b698a9eb42d"},"old_path":"tests/test_wave_driver_2.py","path":"tests/test_wave_driver_2.py","status":"M"},{"base":{"blob_oid":"b669af729ceccfbec5b7f3d46e3621faea176d31","bytes":82566,"sha256":"c35069d532906edeb1d58fb55ef6a2137692af870f253f273cf026175d4f5c02"},"head":{"blob_oid":"4a03f67dee11ba356b8ca564ff06cc70c00dedb1","bytes":83801,"sha256":"64a082e2c5e3f743634808b0f582933473fe74439b1931fe58a73cbb79334f5b"},"old_path":"tools/codex_wave.py","path":"tools/codex_wave.py","status":"M"},{"base":{"blob_oid":"2916b831d9a2acd9a82ba33b2ed3cda962ffdf98","bytes":527902,"sha256":"c424f6191d22093001f8c861ae2eba81da9ebc6dd3c9ad4ffda1d8bcf348016e"},"head":{"blob_oid":"4ace22e52ab1f7032f2693023d2e9f0f095ab1fc","bytes":528806,"sha256":"c89bb023e7bddbec5727e700349d32db5da5226fa852575d2464b7e276b89de1"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"89892f9dfbb62eff3ed7982ff78380a760a025de","bytes":213752,"sha256":"28de19a45a0fd053fdd5cb378e751d363996544143a651cb67ee6a4988df6f57"},"metrics":{"code_lines":4855,"comment_lines":74,"comment_to_code":"74/4855","longest_comment_block":{"end":74,"lines":10,"start":65},"parser":"python-tokenize"},"path":"tests/test_codex_wave.py","status":"M"},{"head":{"blob_oid":"aa06bd73d08ab2a31f96748c9c4f51873e89057f","bytes":446207,"sha256":"1916b974fb4bbc5bc6b4802db8e5923bf296303110475620eae99b698a9eb42d"},"metrics":{"code_lines":10254,"comment_lines":94,"comment_to_code":"94/10254","longest_comment_block":{"end":6226,"lines":4,"start":6223},"parser":"python-tokenize"},"path":"tests/test_wave_driver_2.py","status":"M"},{"head":{"blob_oid":"4a03f67dee11ba356b8ca564ff06cc70c00dedb1","bytes":83801,"sha256":"64a082e2c5e3f743634808b0f582933473fe74439b1931fe58a73cbb79334f5b"},"metrics":{"code_lines":2127,"comment_lines":21,"comment_to_code":"21/2127","longest_comment_block":{"end":1272,"lines":5,"start":1268},"parser":"python-tokenize"},"path":"tools/codex_wave.py","status":"M"},{"head":{"blob_oid":"4ace22e52ab1f7032f2693023d2e9f0f095ab1fc","bytes":528806,"sha256":"c89bb023e7bddbec5727e700349d32db5da5226fa852575d2464b7e276b89de1"},"metrics":{"code_lines":12364,"comment_lines":228,"comment_to_code":"228/12364","longest_comment_block":{"end":228,"lines":8,"start":221},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"}],"head":"2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda","repository_distribution":{"longest_comment_block":{"count":291,"max":107,"median":"2/1","p90":10},"ratio":{"count":291,"max":"127/188","median":"3/289","p90":"78/1285"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

Probe results: 15 of 15 matched. Card outcomes: eleven cumulatively `verified`, IMPL-13 `partial`, IMPL-8 released by `G-478`. Open refs: `OP-09` stays carded by the repair set; no IV is open. Product effects: the source readings print their targets, `OP-09` as `G-473` narrows it. None of them reaches a Codex close, so the uncovered case lies outside them.

`close-round`, the route `OP-09` names, now meets the requirement in every shape I tried. What is left is the Codex final close of a round with two or more waves. The operator can also narrow the requirement to `close-round` with a decision; that would close this case without code, but the wrong class would stay.

- ⚠️ **Selective repair required** — exact repair set `IMPL-13` remains on `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md`. Run `/start-impl docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md IMPL-13 docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1916.md`.

## Suggested CLAUDE.md Updates

None. The paragraph on heavy gate blocks speaks only of `close-round`, and it is right for that route.

## Suggested Memory Updates

None. Cycle memory belongs to the coordinator.

## Handoff
- Source: `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-impl-report-20261223-1848.md`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md`
- Scope: `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-1`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-2`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-3`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-4`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-5`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-6`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-7`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-8`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-9`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-10`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-11`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-12`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13`
- State: `partial`
- Evidence: `2cd8bdf2469de94f2eb689ea0c21e7d4d25dafda` — `python3 tools/concurrent_test_run.py` passed 7700 tests and all 11 quality stages passed at `b63f2db15b85c3bf1a5648218ee69a6a4505a351`, reused; IMPL-13 has a measured counterexample in the Codex final close.
- Next: `/start-impl docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md IMPL-13 docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1916.md`
