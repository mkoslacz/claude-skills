# Implementation Verification Report

**Delivery round:** 3 of 5
**Source:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-1939.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-1847.md`

## Verification moment

- **Date:** 2026-12-14 20:10:22 CET
- **Branch:** claude/b14-swiftpm-guardian-and-gitlink-20261214
- **Commit:** `25220db23d8407afb9846b5db35aead4c3e500a7` — docs: record B-14 round 3 implementation stage
- **Impl guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Implementation report:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-1939.md`
- **Goal doc:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-goal.md`
- **First guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261214-1428.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-1847.md`
- **Attempted cards:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- **Source reports:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md`
- **Reviewer:** Codex (impl-verify skill), independent final authority
- **Toolkit version:** 16.12.89
- **Reasoning tier applied:** Independent verification standard/promoted gpt-6.3-astra/xhigh. IMPL-3 writer standard/promoted gpt-6.2-sol/medium per the report and pre-launch `tier-resolution-v1` in `.plumbrule/tmp.noindex/waves/b14-r3-w1/tier-resolution.json`. The package profile remains default.
- **Protected admission:** `resolved_model=gpt-6.3-astra`; `resolved_effort=xhigh`; `expected_base=25220db23d8407afb9846b5db35aead4c3e500a7`; `no_history_run_id=01a275ec-10da-7eb0-a340-8a3bacf399e0`; `execution_owner=01a275ec-10da-7eb0-a340-8a3bacf399e0`; `verdict_owner=01a275ec-10da-7eb0-a340-8a3bacf399e0`
- **Round evidence collection:** `/Users/botmateusz/workspaces/claude/claude-skills-b14/.plumbrule/tmp.noindex/b14-cycle/venv/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-b14 --guide docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md --wave 1 --admitted-head 9a99dec97d8633e1a98b6aef723b105f2ddc5e50 --capture /Users/botmateusz/workspaces/claude/claude-skills-b14/.plumbrule/tmp.noindex/waves/b14-r3-w1/agent1-workstream-C-capture.json --capture /Users/botmateusz/workspaces/claude/claude-skills-b14/.plumbrule/tmp.noindex/waves/b14-r3-w1/capture-integration.json --cards IMPL-3 --integration-path tests/test_wave_driver_2.py --integration-path tools/wave_driver.py --integration-repair 'tests/test_wave_driver_2.py=Integration commit 9a99dec97d8633e1a98b6aef723b105f2ddc5e50 protects the parent pin from a pending writer even when the admitted nested worktree starts clean, as reproduced by the independent diff review' --integration-repair 'tools/wave_driver.py=Integration commit 9a99dec97d8633e1a98b6aef723b105f2ddc5e50 protects the parent pin from a pending writer even when the admitted nested worktree starts clean, as reproduced by the independent diff review' --verification docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-1847.md --attempt-context /Users/botmateusz/workspaces/claude/claude-skills-b14/.plumbrule/tmp.noindex/b14-cycle/r3-attempt.json` exit 0 at `9a99dec97d8633e1a98b6aef723b105f2ddc5e50`. The wave's `worker_terminal_record.py` shared authoritative-attribution check and tier check exited 0. I checked the manifest, NUL inventory and two terminal records again at the admitted head, exit 0. The merged wave and report publication collections supplied three clean receipts in `/private/tmp/plumbrule-b14-verifier-r3.FpL1Ds/collection.json`. Each matched its admitted owner. `python3 tools/round_evidence.py admitted-state --probe --root /Users/botmateusz/workspaces/claude/claude-skills-b14 --guide docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md --cards IMPL-3 --collected /private/tmp/plumbrule-b14-verifier-r3.FpL1Ds/collection.json --head 25220db23d8407afb9846b5db35aead4c3e500a7` exited 0. Launch preconditions and before-verifier preflight exited 0.
- **Routing receipt:** The only open source obligation is `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03`. Codex → Codex independent verification, protected v1 fresh-app-server-stdio, final authority, required and applied standard/promoted, gpt-6.3-astra/xhigh. Execution and verdict owner `01a275ec-10da-7eb0-a340-8a3bacf399e0`. Isolated CLEAN at `/Users/botmateusz/workspaces/claude/claude-skills-b14` with Git directory `/Users/botmateusz/workspaces/claude/claude-skills/.git/worktrees/claude-skills-b14`. Expected, started, recovered and measured HEAD `25220db23d8407afb9846b5db35aead4c3e500a7`. HEAD and index tree `8c3fa6006c6fcaeb1dfb0712faf03bdba4d753e5`. No staged, modified or untracked paths, recovery, escalation, fallback, carrier, overlays or delegated work. The native payload bound the ordered original inputs. After admission I read the four originals in full in order and checked their sizes and digests. The canonical protocol matched SHA-256 `eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9`.
- **Cost vector:** prompt/context bytes: 42046 B native payload, 173361 B bound Markdown originals. Wall clock 771 seconds from admission to corrected draft assembly. One launch and one handoff. No child agents. Runtime tokens and spend unavailable. Five protected readings and three serial probe batches. One host run serves two independent gate readings.
- **Managed-probe capacity evidence:** max_live_owners=1, max_managed_bytes=1000000000, min_free_bytes=100000000. No refusals, one owner at a time. Estimates, observations and hashes appear in Managed evidence.
- **Managed-probe owner closeout:** All three batches independently returned `{"owner":"verifier:2a3547c45908b97075d867937e72d4d6","path":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-8b7d6f56bc717c9a5588a4860d60a80c","lease_absent":true,"registration_absent":true,"path_absent":true,"resource_path":null,"resource_path_absent":true,"proof_error":null,"clean":true}`.
- **Source-integrity evidence:** Equal before the first measurement and after the last probe. SHA-256 inventories include tracked and nonignored untracked bytes and modes, staged entries, raw index, repository and worktree configuration, refs, worktree administration, common top-level files, hooks, info and worktree listing. Both snapshots `{"head": "25220db23d8407afb9846b5db35aead4c3e500a7", "status": "", "tracked": "892d161ec367c9d6840fe8c4d365b950128501cf825f5d5414643416fe728c48", "untracked": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "index": "eca883f5b070869cdf2f6d23fbee8deb2f26060896095115e204ca222fc59147", "raw": "33479bed3c8787f682a5e7d2e898d827a5d4e6136afa05adec7a35d44b94c4e9", "config": "e0928a0f9a02ead9ff92c243113fdd2781475288c4aaf0974828cbe95528e27b", "refs": "d9d85a16694db9c7fd2520f1d9d131ff9681515fc886a537c350b270f1561613", "admin": "f92bbb085a96c64916ac05260ed89257dc365efad90d4f8e45d874f310d4125c", "common": "14a66eb0e8cf27129bf3e09ba363871eaf1809d99363194d81ac69b5397e1c7e", "worktrees": "66415836a858684a95a517a5b2d597d3131cd2b59c42be0bcdc3c8584f2523e4"}`.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills-b14 --assert-clean --json` via protected audit, clean. `{"schema_version":1,"repository":"sha256:e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e","source_common_dir":"/Users/botmateusz/workspaces/claude/claude-skills/.git","managed_root":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e","timestamp":"2026-12-14T19:07:18.573339+00:00","rows":[],"managed_registered_count":0,"managed_path_count":0,"logical_bytes":0,"allocated_bytes":0,"allocated_byte_method":"st_blocks*512 when the filesystem exposes st_blocks","filesystem_caveat":"allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and hardlinks can make them differ from physical reclaim","unique_common_directory_count":0,"common_directories":[],"private_object_stores":[],"duplicate_owners":[],"registry_path_divergence":[],"violations":[]}`

## Protected independent admission

```json
{"admission_started_at":"2026-12-14T18:58:56.572Z","admitted_writer_rows":[{"final_head":"28833cd4a69a6b4146a1f490731488d0e0ef47c5","joined_at":"2026-12-14T18:08:40.286080+00:00","owner":"01a275af-bb25-7490-af5f-b8661a7bcab4","terminal_receipt":{"actual_changed_paths":["tests/refusal_routes_wave_driver.py","tests/test_refusal_route_census.py","tests/test_wave_close_reach_chain_e2e.py","tests/test_wave_driver_2.py","tools/codex_wave.py","tools/wave_driver.py"],"cards":["IMPL-3"],"collector_status":"normal","expected_base":"51c7e9e872d9021087918e91df4d198fa36f9256","final_head":"28833cd4a69a6b4146a1f490731488d0e0ef47c5","owner":"01a275af-bb25-7490-af5f-b8661a7bcab4","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"25220db23d8407afb9846b5db35aead4c3e500a7","joined_at":"2026-12-14T18:44:51.177191+00:00","owner":"orchestrator:b14-r3-implementation-publication","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20261214-1428-stages-20261214-1438.md","docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-1939.md"],"cards":[],"collector_status":"normal","expected_base":"9a99dec97d8633e1a98b6aef723b105f2ddc5e50","final_head":"25220db23d8407afb9846b5db35aead4c3e500a7","owner":"orchestrator:b14-r3-implementation-publication","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"9a99dec97d8633e1a98b6aef723b105f2ddc5e50","joined_at":"2026-12-14T18:22:59.637328+00:00","owner":"orchestrator:integration-w1-9a99dec97d86","terminal_receipt":{"actual_changed_paths":["tests/refusal_routes_wave_driver.py","tests/test_refusal_route_census.py","tests/test_wave_close_reach_chain_e2e.py","tests/test_wave_driver_2.py","tools/codex_wave.py","tools/wave_driver.py"],"cards":[],"collector_status":"normal","expected_base":"51c7e9e872d9021087918e91df4d198fa36f9256","final_head":"9a99dec97d8633e1a98b6aef723b105f2ddc5e50","owner":"orchestrator:integration-w1-9a99dec97d86","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"gpt-6.3-astra","admitted_writer_owners":["01a275af-bb25-7490-af5f-b8661a7bcab4","orchestrator:b14-r3-implementation-publication","orchestrator:integration-w1-9a99dec97d86"],"execution_owner":"01a275ec-10da-7eb0-a340-8a3bacf399e0","expected_base":"25220db23d8407afb9846b5db35aead4c3e500a7","issued_at":"2026-12-14T18:58:56.572Z","no_history_run_id":"01a275ec-10da-7eb0-a340-8a3bacf399e0","verdict_owner":"01a275ec-10da-7eb0-a340-8a3bacf399e0"},"dispatch_payload_binding":{"envelope_sha256":"aa3fb82c57f1553c8a68dddb3b13126f55cb41dd9616eb57aa3b04f4e483248a","expected_base":"25220db23d8407afb9846b5db35aead4c3e500a7","instruction_sha256":"17078005676ea1c512330160a4731551126af2f4816cbce42d56deb97ec28b55","native_message":"opaque","payload_bytes":42046,"payload_encoding":"plaintext-utf8","payload_sha256":"809d78705c1ad12ad7ba3cac9de9f2633db43a7c1db530ab4ff61f53219c7f34","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":42318,"path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md","sha256":"6e356c1603c80012357fdd2c165b6a4410b788eae31fd163ca6829c300149b59"},{"bytes":19482,"path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-1939.md","sha256":"1911b0a84bec583ddd7fffca50589f1a6fc3aae404f71b7d3f389d03befd6686"},{"bytes":18888,"path":"docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md","sha256":"eefa45247c19d12006e605a1da0f0b0b27de5b0d5d1461e4b128501e0781aa3c"},{"bytes":92673,"path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-1847.md","sha256":"57695f1467ba5b343f5abe098b5df787fd7fc2fc2d44f2f25c40970d234afef6"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-b14"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"xhigh","verifier_resolved_model":"gpt-6.3-astra"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0, tests 7430/7430, `25220db23d8407afb9846b5db35aead4c3e500a7` |
| quality gates | PASS | `/bin/bash /private/tmp/plumbrule-b14-same-head-r3.TN0Yeq/full-gate.sh` exit 0, stages 11/11, `25220db23d8407afb9846b5db35aead4c3e500a7` |
| holistic audit | PASS | `## Holistic audit` completed independent walk at `25220db23d8407afb9846b5db35aead4c3e500a7` |

### Measurement ownership

The fresh host gate measured the exact verification commit after all three writers joined. The suite exercises the native sandbox. I checked the host script against the published local block, read the complete 25,790 B log and verified the command, tracked inputs, selectors, ownership and chronology through both independent readers. The script runs the full-depth regression followed by the eleven quality stages under errexit and pipefail. The producer `orchestrator:b14-r3-host-gate` supplied mechanical evidence only. No earlier implementation result supplies a verdict. The guide declares no acceptance sweep.

- `python3 -B tools/protected_gate_evidence.py read --context /private/tmp/plumbrule-b14-verifier-r3.FpL1Ds/context.json --admission /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-7g4qxlwl/admission.json --gate "full regression" --command '/bin/bash /private/tmp/plumbrule-b14-same-head-r3.TN0Yeq/full-gate.sh' --python python3 --executable git --executable node --executable shellcheck --executable xargs --executable /bin/bash --env PLUMBRULE_PYTHON --executable /private/tmp/plumbrule-b14-same-head-r3.TN0Yeq/full-gate.sh` exit 0.
- `python3 -B tools/protected_gate_evidence.py read --context /private/tmp/plumbrule-b14-verifier-r3.FpL1Ds/context.json --admission /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-7g4qxlwl/admission.json --gate "quality gates" --command '/bin/bash /private/tmp/plumbrule-b14-same-head-r3.TN0Yeq/full-gate.sh' --python python3 --executable git --executable node --executable shellcheck --executable xargs --executable /bin/bash --env PLUMBRULE_PYTHON --executable /private/tmp/plumbrule-b14-same-head-r3.TN0Yeq/full-gate.sh` exit 0.

Both readers returned the same full log at `/private/tmp/plumbrule-b14-same-head-r3.TN0Yeq/full-gate.log`, SHA-256 `3f33dfd9c42a54bcda75ac90f6cdd53bd568f6c2c601de940bbe92cd947e7842`. Beside it, `native-record.json` SHA-256 `91d1fea91dc50ca2d095a8622c25a664a69e4def1bc1380118dd4d5d130812ac` and `full-gate.log.environment.json` SHA-256 `03abd257f9096c07c1ca8ab5b4f30d55ae147bce3646f305b7b413a65214b7bf` bind the run. The 3,783 tracked inputs had digest `da4fdd5ca4a406a96c0d691cb224dc695d01c3ace0be044c031d27ef1106cc58`.

## Dashboard

**Repair IMPL-3 only.** The integration fix now reaches the target gate with dirty or advanced nested hosts. Both final closes can still accept an exit-zero gate that edits a pinned file. A private Git configuration that ignores submodule changes reproduced the false pass in both existing regression tests. This is a failure of the original dirty-gate requirement.

| Metric | Value |
|---|---|
| Total cards | 3, one re-measured |
| ✅ Implemented | 2 (66.67%) carried forward |
| ⚠️ Partial | 1 (33.33%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 16 cumulative, 5 walked |
| DoD points met | 14/16 cumulative (87.5%), 3/5 walked |
| Tests required | 2 scenarios and 7 focused modules in the attempted card |
| Tests existing | 2/2 represented, dirty-gate configuration coverage incomplete |
| Tests passing | 564/564 focused and 7430/7430 overall in the published run. Separate private-config control 0/2. |
| Falsifiability samples recorded | 1 of 1 walked cards, 10 singleton probes |
| Branch coverage (changed files) | Combined statements and branches 88–89%, branch-only N/A |
| Mutation score (changed files) | N/A, targeted probes only |
| New findings (holistic audit) | 0 |

## Completion score: 83.33%

Two earlier verified cards plus half credit for the partial card, divided by three.

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1` | not checked | Verified in round 2 at `cb6d899ad92648c4cacf569030b63b5e2ffdeb12`. No declared scope path changed. |
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2` | not checked | Verified in round 2 at `cb6d899ad92648c4cacf569030b63b5e2ffdeb12`. No declared scope path changed. |
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | partial | `25220db23d8407afb9846b5db35aead4c3e500a7` — 3/5. Criteria 2 and 4 fail under `diff.ignoreSubmodules=all` or `dirty`. Measurements 5–7 show both closes accepting changed bytes. The two existing negative tests fail at `tests/test_wave_driver_2.py:1561` and `tests/test_codex_wave.py:1982`. |

## Verification chain

- Report under test: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-1939.md`
- Previous verification-chain head: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-1847.md`
- New head: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md`
- Attempted set: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- Re-measured set: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- Cumulative verified set: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2`

The guide was committed at `4f93b4df8ee68de3438c7a0dff9ae4309fa2ca0d`. Git ancestry links the prior verification publication `02f08fb39b27bef91ccb784329cc6256de6bbee2` through the attempt base `51c7e9e872d9021087918e91df4d198fa36f9256`, writer and integration commits, implementation publication `08f64d82aa8f0eacd39a16413881faebd59f596b` and stage HEAD. The goal, guide, parent and report agree on the five package values. The diff since the prior measured commit touches only IMPL-3 among the declared scopes. The phase contract's `select_repair_cards` selects IMPL-3 both on entry and after this walk. No target IV remains open from the previous head. This pass introduces no independent IV or downgrade.

## Probe results

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-b14 --ref 25220db23d8407afb9846b5db35aead4c3e500a7 --owner verifier:2a3547c45908b97075d867937e72d4d6 --spec b14-r3-PROBE-01.json --spec b14-r3-PROBE-02.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-2`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-b14 --ref 25220db23d8407afb9846b5db35aead4c3e500a7 --owner verifier:2a3547c45908b97075d867937e72d4d6 --spec b14-r3-PROBE-03.json --spec b14-r3-PROBE-04.json --spec b14-r3-PROBE-05.json --spec b14-r3-PROBE-06.json --spec b14-r3-PROBE-07.json --spec b14-r3-PROBE-08.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-3`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-b14 --ref 25220db23d8407afb9846b5db35aead4c3e500a7 --owner verifier:2a3547c45908b97075d867937e72d4d6 --spec b14-r3-PROBE-09.json --spec b14-r3-PROBE-10.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|
| `PROBE-01` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImdhdGVfb3ZlcmxheXM9KCksXG4gICAgICAgICAgICAgICAgICAgICksXG4gICAgICAgICAgICAgICAgICAgIHRvb2xraXQ9dG9vbGtpdCwiLCJvbGQiOiJnYXRlX292ZXJsYXlzPWdhdGVfb3ZlcmxheXMsXG4gICAgICAgICAgICAgICAgICAgICksXG4gICAgICAgICAgICAgICAgICAgIHRvb2xraXQ9dG9vbGtpdCwiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-1 --spec b14-r3-PROBE-01.json` | match | `test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host` |
| `PROBE-02` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Im9yIEZhbHNlIiwib2xkIjoib3IgX2dhdGVfb3ZlcmxheV9waW4oY2hlY2tvdXQsIHBhdGgpICE9IHBhdGgucmV2aXNpb24iLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-1 --spec b14-r3-PROBE-02.json` | match | `test_close_round_final_gitlink_preserves_clean_host_on_writer_pin_change` |
| `PROBE-03` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImNhbm5vdCBpc29sYXRlIGludGVncmF0aW9uOiAiLCJvbGQiOiJjYW5ub3QgaXNvbGF0ZSBpbnRlZ3JhdGlvbiB3aXRoIHN0YWdlZCBvciB1bnJlbGF0ZWQgY2hlY2tvdXQgY2hhbmdlczogIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-2 --spec b14-r3-PROBE-03.json` | match | `test_close_round_final_gitlink_refuses_staged_pin` |
| `PROBE-04` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Imlzb2xhdGVkID0gbGlzdChhcmd2KVxuICAgICAgICBpc29sYXRlZFtpc29sYXRlZC5pbmRleChcIi0td2F2ZVwiKSArIDFdID0gXCIyXCJcbiAgICAgICAgaXNvbGF0ZWRbaXNvbGF0ZWQuaW5kZXgoXCItLXJvb3RcIikiLCJvbGQiOiJpc29sYXRlZCA9IGxpc3QoYXJndilcbiAgICAgICAgaXNvbGF0ZWRbaXNvbGF0ZWQuaW5kZXgoXCItLXJvb3RcIikiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-2 --spec b14-r3-PROBE-04.json` | match | `test_close_round_final_gitlink_recaptures_integrated_writers_with_advanced_host` |
| `PROBE-05` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlwiY2hlY2tvdXRcIixcbiAgICAgICAgICAgICAgICBcIi0tZGV0YWNoXCIsXG4gICAgICAgICAgICAgICAgXCItLW5vLXJlY3Vyc2Utc3VibW9kdWxlc1wiLFxuICAgICAgICAgICAgICAgIFwiSEVBRFwiLCIsIm9sZCI6IlwiY2hlY2tvdXRcIixcbiAgICAgICAgICAgICAgICBcIi0tZGV0YWNoXCIsXG4gICAgICAgICAgICAgICAgXCItLW5vLXJlY3Vyc2Utc3VibW9kdWxlc1wiLFxuICAgICAgICAgICAgICAgIHJldmlzaW9uLCIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `batch-2 --spec b14-r3-PROBE-05.json` | match | `test_close_round_final_gate_refuses_dirty_gitlink` |
| `PROBE-06` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImVsaWYgZW50cnkgYW5kIG5vdCBlbnRyeS5zdGFydHN3aXRoKGJcIj8_IFwiKTpcbiAgICAgICAgICAgIG90aGVyX2NoYW5nZXMuYXBwZW5kKG9zLmZzZGVjb2RlKGVudHJ5WzM6XSkpIiwib2xkIjoiZWxpZiBlbnRyeTpcbiAgICAgICAgICAgIG90aGVyX2NoYW5nZXMuYXBwZW5kKG9zLmZzZGVjb2RlKGVudHJ5WzM6XSkpIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-2 --spec b14-r3-PROBE-06.json` | match | `test_close_round_final_gitlink_refuses_unrelated_dirt` |
| `PROBE-07` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlwiZ2F0ZV9vdmVybGF5c1wiOiBbXSwiLCJvbGQiOiJcImdhdGVfb3ZlcmxheXNcIjogbGlzdChnYXRlX292ZXJsYXlzKSwiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-2 --spec b14-r3-PROBE-07.json` | match | `test_close_round_final_gate_uses_pinned_gitlink` |
| `PROBE-08` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIEZhbHNlOlxuICAgICAgICAgICAgICAgIF9nYXRlX292ZXJsYXlfZ2l0KCIsIm9sZCI6ImlmIGludGVncmF0ZWRfaGVhZCAhPSBzb3VyY2VfaGVhZDpcbiAgICAgICAgICAgICAgICBfZ2F0ZV9vdmVybGF5X2dpdCgiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-2 --spec b14-r3-PROBE-08.json` | match | `test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host` |
| `PROBE-09` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgc25hcHNob3QgPSBqc29uLmxvYWRzKHN0YWdlZF9jYXB0dXJlLnJlYWRfdGV4dCgpKVxuICAgICAgICBzbmFwc2hvdC51cGRhdGUocHJvZHVjZWRfZW50cmllcz17fSlcbiAgICAgICAgc3RhZ2VkX2NhcHR1cmUud3JpdGVfdGV4dChqc29uLmR1bXBzKHNuYXBzaG90KSlcbiAgICAgICAgb3MubGluayhzdGFnZWRfY2FwdHVyZSwgY2FwdHVyZSkiLCJvbGQiOiIgICAgICAgIG9zLmxpbmsoc3RhZ2VkX2NhcHR1cmUsIGNhcHR1cmUpIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-3 --spec b14-r3-PROBE-09.json` | match | `test_close_round_final_gate_uses_pinned_gitlink` |
| `PROBE-10` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgc25hcHNob3QgPSBqc29uLmxvYWRzKHN0YWdlZF9jYXB0dXJlLnJlYWRfdGV4dCgpKVxuICAgICAgICBzbmFwc2hvdC51cGRhdGUoY29tbWl0dGVkPUZhbHNlKVxuICAgICAgICBzdGFnZWRfY2FwdHVyZS53cml0ZV90ZXh0KGpzb24uZHVtcHMoc25hcHNob3QpKVxuICAgICAgICBvcy5saW5rKHN0YWdlZF9jYXB0dXJlLCBjYXB0dXJlKSIsIm9sZCI6IiAgICAgICAgb3MubGluayhzdGFnZWRfY2FwdHVyZSwgY2FwdHVyZSkiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-3 --spec b14-r3-PROBE-10.json` | match | `test_close_round_final_gate_refuses_dirty_gitlink` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|---|---|---|---|---|---|
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | 24 | 10 — S = ceil(sqrt(24)) = 5. Changed checks 02, 03, 04, 06, 08, 09, 10 and adjacent controls 01, 05, 07. Ordered identities below. Pilots 01–02. | PROBE-01 through PROBE-10 use the exact replacements above. Singletons, G/C/F = 10/10/0. Planned and actual 10 command groups, 10 measured baselines, 0 inherited, 10 mutations, 20 actions. | Each observed singleton in Probe results equals its prediction below. All baseline failure sets empty, one collected test before and after each change. | 10 byte-identical restorations, 10 spec resets, zero failures or skips |

## Assertion inventory

At `25220db23d8407afb9846b5db35aead4c3e500a7` I intersected assertion call line ranges with added lines from `git diff -U0 51c7e9e872d9021087918e91df4d198fa36f9256 HEAD -- tests`. The 24 new or edited assertion sites in source order are as follows.

- `tests/test_wave_close_reach_chain_e2e.py::WaveCloseReachCell.exercise_wave_close_reach` — 152.
- `tests/test_wave_driver_2.py::CloseRoundTests._exercise_final_gitlink_gate` — 1473, 1535, 1541, 1542, 1543, 1544, 1545, 1548, 1551, 1552, 1553, 1572, 1573, 1577, 1581, 1582, 1583, 1587, 1588, 1591, 1592, 1593, 1594.

Counting all assertions in the changed methods adds wave driver 1557, 1561, 1566, 1568, 1569, reach chain 87, 88, 92, 93, 94, 95, 96, 111, 112, 113, 148, 150, 151, 170, 182, 186, 193 and the refusal census 1297, 1298. That broader denominator is 48, with a minimum of 7. The census loop covers both new function names. The sample below identifies the helper assertion by its calling test and line. The runner reports test-level differences. An earlier failure can stop a test before its final assertion.

| Probe | Helper assertion line | Exact inner command | Predicted difference |
|---|---|---|---|
| `PROBE-01` | 1557 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host` | `test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host` |
| `PROBE-02` | 1535 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_preserves_clean_host_on_writer_pin_change` | `test_close_round_final_gitlink_preserves_clean_host_on_writer_pin_change` |
| `PROBE-03` | 1541 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_refuses_staged_pin` | `test_close_round_final_gitlink_refuses_staged_pin` |
| `PROBE-04` | 1581 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_recaptures_integrated_writers_with_advanced_host` | `test_close_round_final_gitlink_recaptures_integrated_writers_with_advanced_host` |
| `PROBE-05` | 1557 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gate_refuses_dirty_gitlink` | `test_close_round_final_gate_refuses_dirty_gitlink` |
| `PROBE-06` | 1535 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_refuses_unrelated_dirt` | `test_close_round_final_gitlink_refuses_unrelated_dirt` |
| `PROBE-07` | 1569 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gate_uses_pinned_gitlink` | `test_close_round_final_gate_uses_pinned_gitlink` |
| `PROBE-08` | 1577 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host` | `test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host` |
| `PROBE-09` | 1587 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gate_uses_pinned_gitlink` | `test_close_round_final_gate_uses_pinned_gitlink` |
| `PROBE-10` | 1583 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gate_refuses_dirty_gitlink` | `test_close_round_final_gate_refuses_dirty_gitlink` |

Each protected `spec_documents` entry contains a single independent probe. No staged input, dependency overlay or grouped plan. Repeated methods ran against separate mutations with a fresh baseline. The first pair checked forwarding of overlays and rejection of an integrated pin change. The remaining probes covered refusal detail, wave attribution, exact checkout, unrelated dirt, overlay reporting, promotion, produced entries and the committed flag.

### Managed evidence

All files below are relative to `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-7g4qxlwl`. The protected host retained commands, generated spec text and hashes, native output, capacity and closeout. The owner count was 0 → 1 → 0 for each allocation. The estimate uses Git tree sizes rounded to 4096 B with directory, symlink, administration and spec overhead. No checkout filters, encoding expansion, LFS or submodules in the toolkit tree. Observed sizes are before allocation and while allocated, prior to cleanup. Block allocation can differ from reclaimable space. All protected measurements were valid, including the negative control. Their exits belong to the outer commands.

| Record | Exit | Observation | Estimated logical / allocated B | Observed logical / allocated B | Free B | SHA-256 |
|---|---|---|---|---|---|---|
| `measurement-1.json` | 0 | OP-03 printed `True` | 111252860 / 119914496 | 0 → 111387520 / 0 → 119185408 | 310049820672 → 309929025536 | `91e19bdeedbab449efeb05a5900466012057d12671b847a7780ff9e7f3b710c1` |
| `managed-probes-2.json` | 0 | 2 matches | 111253838 / 119922688 | 0 → 111388562 / 0 → 119193600 | 310054789120 → 309933559808 | `3af8d233493f8020f3cff863706647b3894b451edb919458fee957933a4aa43c` |
| `managed-probes-3.json` | 0 | 6 matches | 111255805 / 119939072 | 0 → 111390657 / 0 → 119209984 | 310041780224 → 309920096256 | `60b2bfa6820e201523787d437503b888c55aa3c433daeea43ffa83055855c7fe` |
| `measurement-4.json` | 0 | Two pins, ordinary settings, six CLI cases | 111252860 / 119914496 | 0 → 111387520 / 0 → 119185408 | 310035877888 → 309914259456 | `cd982e5541fb663deca62bf820372cf86dfb37a77226393a8d1e9dfdbd8e0532` |
| `measurement-5.json` | 0 | Two pins under `all`, six CLI cases | 111252860 / 119914496 | 0 → 111387520 / 0 → 119185408 | 309985591296 → 309869391872 | `5a1c42e84376628ddb43eda62cc0ea175318cf13c9fe6f21acdf6acaf777cd4d` |
| `measurement-6.json` | 0 | One pin without metadata, eight CLI cases | 111252860 / 119914496 | 0 → 111387520 / 0 → 119185408 | 309987770368 → 309859991552 | `3f1ba493a9c46d2806e0622aa2341300bfe3cc7dfe8d3794fcaf44a1f50b3287` |
| `measurement-7.json` | 1 | Two existing tests, both failed under `all` | 111252860 / 119914496 | 0 → 111387520 / 0 → 119185408 | 309992132608 → 309874569216 | `0bc30dfa680616078ebc97f826fd107d6d1528f3760c5cf0257d8dbb6377da43` |
| `managed-probes-8.json` | 0 | 2 matches | 111253990 / 119922688 | 0 → 111388714 / 0 → 119193600 | 309771407360 → 309649817600 | `8e9a194ab174004ea8fb6fd5c4eaa858304d367d3b71b998a1a91ad42fae88df` |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---|---|---|---|

### Required reading for the partial card

`docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03` — `python3 -c "import pathlib as P,shutil,subprocess as S,sys,tempfile;d=P.Path(tempfile.mkdtemp(prefix='b14-op03-'));g=lambda c,*a:S.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout;sub=d/'sub';sub.mkdir();g(sub,'init','-q');g(sub,'config','user.email','t@t');g(sub,'config','user.name','t');(sub/'f').write_text('x');g(sub,'add','f');g(sub,'commit','-qm','s');r=d/'r';r.mkdir();g(r,'init','-q');g(r,'config','user.email','t@t');g(r,'config','user.name','t');g(r,'clone','-q',str(sub),str(r/'displayer'));g(r,'add','displayer');g(r,'commit','-qm','p');c=d/'c';g(d,'clone','-q','--shared',str(r),str(c));p=S.run([sys.executable,'-c','import pathlib as P,sys;sys.path.insert(0,\".\");from tools import wave_driver as W;r,c=P.Path(sys.argv[1]),P.Path(sys.argv[2]);W.apply_gate_overlays(r,c,W.validate_gate_overlays(r,[\"displayer\"]))',str(r),str(c)],capture_output=True,text=True);ok=p.returncode==0 and g(c,'status','--porcelain=v1','--untracked-files=all')=='' and (c/'displayer'/'f').is_file() and (c/'displayer'/'f').read_text()=='x';shutil.rmtree(d);print(ok)"` — from the toolkit root printed `True` at `25220db23d8407afb9846b5db35aead4c3e500a7`, measurement 1. This helper checks pinned bytes and a clean clone before any gate write. The wider effect stays open. No new effect row is eligible for carry-forward.

## Per-card verification

### IMPL-3 — Materialize requested gitlinks at the recorded commit for both final closes ⚠️

**Status:** Partial. Both production paths now measure the recorded revision even when the nested host differs. Both can still report success after an exit-zero gate changes that revision's tracked file in the final clone.

**DoD checklist:**

- [x] OP-03 returned `True` on local repositories without module metadata. The parent status was empty and `displayer/f` contained `x` (measurement 1).
- [ ] **Dirty-gate detection is incomplete.** Stage-zero mode 160000, nested literal names, detached checkout, exact contents, advanced and dirty hosts and a clean start all passed. A write to an unmapped gitlink can be hidden from the final status reader under either tested ignore setting (measurements 5 and 6).
- [x] `tools/wave_driver.py:6330–6454,6490–6573` reads literal NUL-delimited entries, requires a single exact stage-zero gitlink, validates the nested root and commit type and rechecks both pins. `tests/test_wave_driver.py:396–543` pairs successes with missing and blob IDs, conflicts, missing, empty and symlinked roots, changed entries, planted bytes and a symlinked parent. Ordinary files, directories, prefixes and children retain the tracked-path refusal. The ignored environment symlink works alongside two links.
- [ ] **Both CLIs can accept the dirty clone.** Their normal cases pass, and the earlier pre-integration refusal is fixed. The same write under `diff.ignoreSubmodules=all` produced exit 0 from both closes. Both artifact layouts reached `cycle_complete` in the published tests, including the dirty source, repaired earlier wave, pinned byte and host preservation checks at `tests/test_wave_close_reach_chain_e2e.py:87–193` and its new-layout subclass. The launch-target interfaces are unchanged.
- [x] The full run passed all 564 focused tests. Counts were 217 wave driver, 207 wave driver 2, 82 Codex wave, 26 refusal route census, 30 consumer chain and one each in both wave-close reach modules. The lightweight and class-history modules also passed. The separate configuration test below changes the environment of the two relevant tests.

**Tests and production trace**

The unit checks cover both metadata cases and a literal nested name. `_gate_overlay_git` at `tools/wave_driver.py:6135–6187` uses bounded direct Git commands, disables hooks, replacement objects, recursion and lazy fetch, and permits file transport for the local clone. The applier creates a shared no-checkout clone and checks out and validates the detached object. It adds exclusions only for ordinary overlays.

For the wave driver, `close_round` passes the validated links through the real integration invocation (`tools/wave_driver.py:7970,8310–8321,5089–5134`). The helper at lines 6190–6327 separates exact unstaged link changes from all other rows. It takes the committed capture on a detached worktree, checks source and integrated pins, verifies the source state before fast-forward and removes the temporary checkout. Tests now replace the stub with the real `round_close.py` and use the real target gate. Pending writers advance the parent by the two intended commits. Already-integrated writers keep the parent HEAD and raw index. Both leave the nested HEAD, status, contents and recorded pin alone. The fixture checks the integration owner, observed head, committed clean capture, both attributed files and worktree removal. Staged pins, unrelated files and writer pin changes with clean or advanced hosts refuse before promotion, capture publication or target execution.

For Codex, `tools/codex_wave.py:1374–1385,1427–1429,1493–1506,2019–2055,2134–2187` uses the same status classifier. It takes the committed capture in a clean clone when required and applies the links in the final clone. Its integration tests check the source index bytes and nested state after success and rejection. Both CLIs require final mode for overlays and retain the current target command grammar.

**Independent reproduction**

Measurement 4 used a dirty `vendor/quoted [link]` with a real absorbed Git directory and a module entry specifying `ignore = all`. The advanced `lib B` had no entry. I requested the first link twice using equivalent spellings. Both CLIs returned exactly two paths and the gate saw the two distinct recorded revisions and contents `pinned` and `second`. The target checked empty status and detached HEADs before writing. Both clean gates passed and each of the four individual writes was rejected. Nested state and both index entries were preserved. The wave fixture integrated its pending `src/a.py` change, so the parent index as a whole changed with the commit. The already-integrated Codex fixture retained its raw index.

Measurement 5 added one private Git setting, `diff.ignoreSubmodules=all`. A write to the mapped link still failed on both routes. A write to `lib B` passed on both. An explicit `git status --porcelain --ignore-submodules=none` showed that file's enclosing gitlink as modified.

Measurement 6 removed module metadata entirely and requested just `vendor/quoted [link]`. Both CLIs showed the following results. Every writing case began with the recorded bytes, then wrote `gate edit` and exited 0. The source retained its own `dirty` contents.

| Private Git setting | Gate action | Ordinary status after gate | Forced status | Wave close exit | Codex close exit |
|---|---|---|---|---|---|
| all | read | clean | clean | 0 | 0 |
| all | write | clean | modified | 0 | 0 |
| dirty | write | clean | modified | 0 | 0 |
| none | write | modified | modified | 1 | 1 |

Measurement 7 reproduced this with the existing tests alone in a managed checkout. Run this Python body with `python3 -c` from the repository root in an isolated reading.

```python
import os,sys,subprocess,tempfile,pathlib
with tempfile.TemporaryDirectory() as d:
    cfg=pathlib.Path(d).resolve()/"fixture.gitconfig"
    cfg.write_text("[diff]\n ignoreSubmodules = all\n")
    sys.exit(subprocess.call([sys.executable,"-m","unittest","tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gate_refuses_dirty_gitlink","tests.test_codex_wave.CodexWaveCloseTests.test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates"],env={**os.environ,"GIT_CONFIG_GLOBAL":str(cfg)}))
```

The test process exited 1 with two failures. The wave assertion at `tests/test_wave_driver_2.py:1561` expected `(1, 'target-gate')` and saw `(0, None)`. The Codex assertion at `tests/test_codex_wave.py:1982` expected 1 and saw 0 for an advanced host and a writing gate. No operator Git setting changed.

**Cause and repair boundary**

`tools/wave_driver.py:6457–6487` sets a clone-local visibility override only for matching module metadata. For an unmapped gitlink it sets nothing. The early classifier forces `--ignore-submodules=none` on the source, but the final gate uses ordinary status in `tools/round_evidence.py:941–957,1066–1117`. When the latter inherits the ignore preference it sees empty status and unchanged parent HEAD, so the changed bytes receive a successful gate record. The original source explicitly requires this write to fail with or without metadata. Neither a new unsupported shape nor a previously verified card is involved.

Keep the repair in the shared final-clone path. Ensure the final reader sees every requested gitlink even without a matching module entry. A clone-local `diff.ignoreSubmodules=none` alongside the existing per-module override is a candidate for the measured preference. The command-local equivalent exposed all four hidden edits in measurement 6. Check actual before/after status and both CLI exits using private configuration. Preserve ordinary overlays, isolation and the current refusal routes. Changes to `tools/round_evidence.py` would require scope coordination.

**Edge cases**

- An empty directory discovering the parent, unresolved stages and ordinary tracked paths refuse. Names containing spaces and brackets survived integration and checkout as exact paths.
- A missing revision or a non-commit refuses with the named path and revision. A different parent or clone pin, a symlink and pre-existing destination bytes prevent population. The tests verify no outside file appears.
- Repeating a link yields one item. Two independent links keep separate revisions. The gate reads the expected files and checks their contents, so an empty directory cannot pass. The remaining gap is visibility of edits after that read.

**Architecture:** ✅ The new helper and detached integration live in the existing wave orchestration layer. Codex reuses the shared classifier. No HTTP endpoint, new storage, dependency or launch interface was added.

**Convention fit:** ✅ I searched the pre-repair tools and references for `gitlink`, `--ignore-submodules=none`, `integrate`, `detached` and worktree helpers. `gate_gitlink_dirt` moves the previous Codex predicate to the common gate path. `_integrate_with_gate_gitlinks` and `_integrate_in_detached_checkout` reuse the existing Git, error, route, integration and capture mechanisms. The existing Codex clone reads an already committed result and cannot promote pending writer commits. The refusal maps cover both new sites. The new tests reuse the existing close helper and chain cell.

## Holistic audit

### Consistency across cards — ✅

The original guide, root findings and unchanged package identify three separate capabilities. The repair touched the final close, its tests and refusal inventory. It retained the managed child and guardian boundaries. Both close paths agree on pins and refusal of unrelated changes, and share the remaining visibility problem. The earlier IV resolutions remain undisturbed. No new independent obligation emerged.

### Regressions — ✅

At `25220db23d8407afb9846b5db35aead4c3e500a7` the full published run passed 7,430 tests across 195 modules in 515.2 seconds. It had an empty failing-record set, as did the implementation run at `9a99dec97d8633e1a98b6aef723b105f2ddc5e50` in 512.0 seconds. The 11-module differential lane reported zero differential, held, stale or flaky entries. The total is six above round 2 and 31 above the guide's discovery-only 7,399. The log gives module times without individual test durations. The unchanged cards' focused modules passed, including 350 probe and 98 guardian-related tests. Their declared paths did not change. No prior verified card requires downgrade.

### Missed aspects — ⚠️

All three high-severity source rows have cards. BC-1 and BC-2 retain round 2's evidence, including its native Swift cache limitation and fixture-only guardian boundary. BC-3 remains incomplete because a gate can modify the measured checkout and still pass. The current guide already covers that failure. No source class sweep or critical business path was declared. No other criterion failed in the additional checks.

### Implementation cleanliness — ✅

The Git-backed review covers `51c7e9e872d9021087918e91df4d198fa36f9256` through `25220db23d8407afb9846b5db35aead4c3e500a7`. All six source and test changes fall in the card's declared scope. The other two paths are the implementation report and stage register. No debug instrumentation, unrelated refactor, dependency change, migration or release action appeared. The implementation report disclosed missing fresh workspace inventories. This verification records its own clean snapshots and audit.

The sole project manifest declares Python 3.12+, setuptools, markdown-it-py and PyYAML. There is no dependency lockfile or configured exhaustive mutation job. The [Python Packaging User Guide](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/) describes flat layout with “configuration files and import packages are all in the top-level directory” (last updated 2026-11-29, accessed 2026-12-14). The project explicitly packages `tools` and runs scripts from source. The tracked census found 60 tools, 88 references and 268 test files. The layout census flagged tools and references by size and tests by name groups (210 direct files). This change adds no file or directory. Existing CLI and feature code stays in tools, shared procedures in references, Markdown data in docs and tests in the existing fixture modules. No UI layer or build variant is involved.

### Quality metrics — ✅

The five combined coverage readings were 94% for finding guard, 88% for tools, 88% for scratch workspace, 88% for the phase contract and 98% for the learning guard. All passed their published floors. `tools/wave_driver.py` measured 89% with 1,734 branches and 231 partial branches. `tools/codex_wave.py` measured 88% with 256 branches and 52 partial branches. These agree with the implementation report. No branch-only percentage or exhaustive mutation score was produced. The ten targeted probes all matched.

Finding guard reported 2,127 findings, 1,923 cards, 79 open and 2,264 Git-visible artifacts. The full block passed Ruff formatting (426 files), lint, mypy (62 files) and shellcheck. BC-4 holds for the inspected branch. All 32 skill readings were free of warnings. The largest was 47,484 B against 48,000 B. Orchestration was 4,412,991 B against 4,420,000 B, leaving 7,009 B. The delta since `fc4b29141d1c754260d572bb7e0ca21875d080a1` leaves the limits, version and changelog untouched. No installation, consumer edit, live guardian action or deployment was performed.

### Security & performance of new code — ⚠️

The shared helper separates index changes from worktree-only changes using exact path bytes. Git operations use a 60-second timeout in the overlay helper. A detached integration adds one temporary worktree for the wave and a recheck per pin. The pinned checkout remains local and hooks-disabled. The tested host bytes remained intact and the temporary checkout was removed. The material risk is incorrect gate evidence when ambient Git settings hide a changed file.

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

## Diff review evidence

```json
{"comment_decisions":[{"decision":"No comment block in the recovery map.","judgment":"legitimate-why","lines":0,"path":"tests/refusal_routes_wave_driver.py","start":null},{"decision":"Keep the explanation for prioritizing sites reached by consumers.","judgment":"legitimate-why","lines":2,"path":"tests/test_refusal_route_census.py","start":825},{"decision":"No comment block in this chain cell.","judgment":"legitimate-why","lines":0,"path":"tests/test_wave_close_reach_chain_e2e.py","start":null},{"decision":"Keep the rationale distinguishing covered history from an uncovered gap between receipts.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver_2.py","start":5602},{"decision":"Keep the reason for checking the captured index before the verbatim commit.","judgment":"legitimate-why","lines":5,"path":"tools/codex_wave.py","start":1288},{"decision":"Keep the publication preflight and large-report transport rationale. Keep the new two-line explanation at 6248 of why integration must run against a clean index before promotion.","judgment":"legitimate-why","lines":8,"path":"tools/wave_driver.py","start":194}],"judgments":[{"decision":"pass","evidence":"The pending writer can change the recorded entry even on a clean host. The detached index is checked against the admitted pin before the source fast-forward. Removing that check reddened the clean-host control.","rule":"Think Before Coding","subject":"tools/wave_driver.py::_integrate_in_detached_checkout"},{"decision":"pass","evidence":"Both entry points now share gate_gitlink_dirt. Codex retains its existing conditional capture clone and wave_driver still uses the real integration delegate.","rule":"Simplicity First","subject":"tools/codex_wave.py::_integration_checkout_needs_clone"},{"decision":"pass","evidence":"The branch is confined to typed overlay values. Plain integrations retain their existing argv and working directory. All six source and test paths are authorized by IMPL-3.","rule":"Surgical Changes","subject":"tools/wave_driver.py::_integrate_with_gate_gitlinks"},{"decision":"needs-change","evidence":"Removing the integration stub exposes the previous refusal. The gate-write assertion at line 1561 still fails under a private diff.ignoreSubmodules=all configuration, as does the Codex control. Both closes accept the changed clone.","rule":"Goal-Driven Execution","subject":"tests/test_wave_driver_2.py::_exercise_final_gitlink_gate"}],"measurement":{"base":"51c7e9e872d9021087918e91df4d198fa36f9256","changed_paths":[{"base":{"blob_oid":"690db84b04b3f71715afdb34274665899a5377f0","bytes":1433,"sha256":"a811823740015300555ef0885fec822b4f283adf23be9652d8bb0fa98b1fb631"},"head":{"blob_oid":"582c838c83314520a03865f74296e50f681702ef","bytes":1656,"sha256":"077c42daeca6c195d9b62d84f933d150a00a7f0f758f2c0e12ebcff45104e345"},"old_path":"docs/cycle-state/review-cycle-delivery-20261214-1428-stages-20261214-1438.md","path":"docs/cycle-state/review-cycle-delivery-20261214-1428-stages-20261214-1438.md","status":"M"},{"base":null,"head":{"blob_oid":"54c595ae040485a8c6cc6571cb77ea1ab6df8a9a","bytes":19482,"sha256":"1911b0a84bec583ddd7fffca50589f1a6fc3aae404f71b7d3f389d03befd6686"},"old_path":null,"path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-1939.md","status":"A"},{"base":{"blob_oid":"7e20f39e9ff5f742efb6789af8143ea0e2077f4c","bytes":3783,"sha256":"d1911b085e91de39b8b4cdd1386b122a8c46c9c617869a1ac28d006dd4a709db"},"head":{"blob_oid":"ddc352d0937c49423ea7e0367ac30d8f009ec966","bytes":4100,"sha256":"a55ee3450fc5d751f316dda1be31ae6f3335ec7af8a6fb17b6cf9785f01263aa"},"old_path":"tests/refusal_routes_wave_driver.py","path":"tests/refusal_routes_wave_driver.py","status":"M"},{"base":{"blob_oid":"2c0de4b670e1cadd1310aa6b17b8f813c1b1dcf1","bytes":50344,"sha256":"9e4cf09c0a5f56fae9ef43cc646f42e3db5d98f27f4bebfd1a8ddf5d5352720c"},"head":{"blob_oid":"43c444a9298ddab6c058bb47a29204ac5c749596","bytes":50436,"sha256":"51993a3cf9547cd5f8ed45375a3d466a973407b1f24745c76d1f80aa93f9903e"},"old_path":"tests/test_refusal_route_census.py","path":"tests/test_refusal_route_census.py","status":"M"},{"base":{"blob_oid":"c79b5ce28a4141ec75c1fedb34fa28eaae6bde4e","bytes":7477,"sha256":"1bea01605d80438d70acf1d81b001172a0318f984f0b4a279ae4acf9c7a4df3b"},"head":{"blob_oid":"6bdd15afb2c4f6dc87b8da4bfcad8cd926718ab1","bytes":7769,"sha256":"0b75acf35d6bb91ccc1feb33ecfbec6396750d49815ec767fce1bddf84a35581"},"old_path":"tests/test_wave_close_reach_chain_e2e.py","path":"tests/test_wave_close_reach_chain_e2e.py","status":"M"},{"base":{"blob_oid":"6a5e315a76071aa7b8bf0521fdf3e73b9beaa6dd","bytes":405269,"sha256":"f91ff0e503367481fbb844f7d4b049d7ea2e3e43bfb40d0f4b839b226976a941"},"head":{"blob_oid":"8a2a2147cd99f753e41d37788674db4b5cbb9f9f","bytes":410578,"sha256":"bd635a12e847e2db283e19273dd311e3d9976caaaad1c857cb86642b2f8426b6"},"old_path":"tests/test_wave_driver_2.py","path":"tests/test_wave_driver_2.py","status":"M"},{"base":{"blob_oid":"b158f8dec6c25f0c1189ab5d22fbf0d3b3fa830f","bytes":82513,"sha256":"ecf68935801cb1494e41c71062616e5beeb759eae0dd04599d620f06b1567809"},"head":{"blob_oid":"4ca10314be2555c4699462495f249e93b7e630d0","bytes":82070,"sha256":"0efb1eb0c1f8033236a97ad8d1b07b7bc5c94690e7779bd1250a7f56792bd3ce"},"old_path":"tools/codex_wave.py","path":"tools/codex_wave.py","status":"M"},{"base":{"blob_oid":"629c49b0b9755ca0deb7cc105e6b52b46a8c4c61","bytes":497897,"sha256":"1ab8d1756c6d9c00728a1dfb936477b282f487ac653f69e0c9156396a0f05842"},"head":{"blob_oid":"4cd3ed9f1a66df8ee756e5af49b8cacc5839a2b6","bytes":503295,"sha256":"44e42610bb82ef298ac79d395a9d980c26b8394f42ae94d8ca869d9543cbbfa9"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"ddc352d0937c49423ea7e0367ac30d8f009ec966","bytes":4100,"sha256":"a55ee3450fc5d751f316dda1be31ae6f3335ec7af8a6fb17b6cf9785f01263aa"},"metrics":{"code_lines":99,"comment_lines":0,"comment_to_code":"0/99","longest_comment_block":{"end":null,"lines":0,"start":null},"parser":"python-tokenize"},"path":"tests/refusal_routes_wave_driver.py","status":"M"},{"head":{"blob_oid":"43c444a9298ddab6c058bb47a29204ac5c749596","bytes":50436,"sha256":"51993a3cf9547cd5f8ed45375a3d466a973407b1f24745c76d1f80aa93f9903e"},"metrics":{"code_lines":1204,"comment_lines":11,"comment_to_code":"11/1204","longest_comment_block":{"end":826,"lines":2,"start":825},"parser":"python-tokenize"},"path":"tests/test_refusal_route_census.py","status":"M"},{"head":{"blob_oid":"6bdd15afb2c4f6dc87b8da4bfcad8cd926718ab1","bytes":7769,"sha256":"0b75acf35d6bb91ccc1feb33ecfbec6396750d49815ec767fce1bddf84a35581"},"metrics":{"code_lines":191,"comment_lines":0,"comment_to_code":"0/191","longest_comment_block":{"end":null,"lines":0,"start":null},"parser":"python-tokenize"},"path":"tests/test_wave_close_reach_chain_e2e.py","status":"M"},{"head":{"blob_oid":"8a2a2147cd99f753e41d37788674db4b5cbb9f9f","bytes":410578,"sha256":"bd635a12e847e2db283e19273dd311e3d9976caaaad1c857cb86642b2f8426b6"},"metrics":{"code_lines":9523,"comment_lines":83,"comment_to_code":"83/9523","longest_comment_block":{"end":5605,"lines":4,"start":5602},"parser":"python-tokenize"},"path":"tests/test_wave_driver_2.py","status":"M"},{"head":{"blob_oid":"4ca10314be2555c4699462495f249e93b7e630d0","bytes":82070,"sha256":"0efb1eb0c1f8033236a97ad8d1b07b7bc5c94690e7779bd1250a7f56792bd3ce"},"metrics":{"code_lines":2111,"comment_lines":21,"comment_to_code":"21/2111","longest_comment_block":{"end":1292,"lines":5,"start":1288},"parser":"python-tokenize"},"path":"tools/codex_wave.py","status":"M"},{"head":{"blob_oid":"4cd3ed9f1a66df8ee756e5af49b8cacc5839a2b6","bytes":503295,"sha256":"44e42610bb82ef298ac79d395a9d980c26b8394f42ae94d8ca869d9543cbbfa9"},"metrics":{"code_lines":11946,"comment_lines":205,"comment_to_code":"205/11946","longest_comment_block":{"end":201,"lines":8,"start":194},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"}],"head":"25220db23d8407afb9846b5db35aead4c3e500a7","repository_distribution":{"longest_comment_block":{"count":288,"max":107,"median":"2/1","p90":11},"ratio":{"count":288,"max":"127/188","median":"12549/1249712","p90":"9/148"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

⚠️ **Selective repair required** — the exact repair set is `IMPL-3` on `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`. After publication run `/start-impl docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md IMPL-3 docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md`.

All ten independent probes matched. The prior writer-integration defect is fixed. The uncovered dirty-gate case keeps `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03` open. OP-01 and OP-02 retain prior verification. No target IV is open or newly emitted. Outcome review and cycle closure remain pending. The initial staged dry run rejected the assertion inventory as a second table in Falsifiability samples. I gave the inventory its own section and rebound the corrected draft. The first dry run is retained in `measurement-10.json` SHA-256 `33ffa736cf336044713fcf1624f2f9db649293f609d5734bd7165df0b7a9e5e3`. The host owns the separate staged publication gate and commit.

## Suggested CLAUDE.md Updates

### Pattern Clarifications

No standing policy change. Keep the private Git configuration regression in the two final-close tests.

## Runtime cost receipt

```json
{"artifact_commit":"25220db23d8407afb9846b5db35aead4c3e500a7","artifact_path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md","artifact_sha256":"5b0f7cd06c1eeda22255130b8e8aa62c7e10f7c1f1f9aad709b296c8402b63a1","coordination":{"handoffs":1,"launches":1,"provenance":"event-identities","retries":0,"waits":0},"events":[{"id":"launch:01a275ec-10da-7eb0-a340-8a3bacf399e0","kind":"launch"},{"id":"handoff:01a275ec-10da-7eb0-a340-8a3bacf399e0","kind":"handoff"}],"local":{"context_bytes":{"provenance":"four bound Markdown originals only","value":173361},"prompt_bytes":{"provenance":"native dispatch payload","value":42046},"wall_clock_seconds":{"provenance":"native admission to corrected draft assembly","value":771}},"native":{},"schema":"runtime-cost-receipt-v1"}
```

## Handoff

- Source: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-1939.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-1847.md`
- Scope: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- State: partial
- Evidence: `25220db23d8407afb9846b5db35aead4c3e500a7`, `python3 tools/concurrent_test_run.py`, `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-7g4qxlwl/measurement-7.json` and `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-7g4qxlwl/measurement-6.json`
- Next: `/start-impl docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md IMPL-3 docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md`
