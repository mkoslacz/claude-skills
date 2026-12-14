# Implementation Verification Report

**Delivery round:** 4 of 5
**Source:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2048.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md`

## Verification moment

- **Date:** 2026-12-14 21:13:42 CET
- **Branch:** claude/b14-swiftpm-guardian-and-gitlink-20261214
- **Commit:** `f9749ed0014999f20c2c4ac42426599f04b3eaee` — docs: record B-14 round 4 implementation stage
- **Impl guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Implementation report:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2048.md`
- **Goal doc:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-goal.md`
- **First guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261214-1428.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md`
- **Attempted cards:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- **Source reports:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md`
- **Reviewer:** Codex (impl-verify skill), independent final authority
- **Toolkit version:** 16.12.89
- **Reasoning tier applied:** Independent verification standard/promoted gpt-6.3-astra/xhigh. IMPL-3 writer standard/promoted gpt-6.2-sol/medium. The pre-launch `tier-resolution-v1` at `.plumbrule/tmp.noindex/waves/b14-r4-w1/tier-resolution.json` records the retry from standard/default. The package retains its default start profile.
- **Protected admission:** `resolved_model=gpt-6.3-astra`; `resolved_effort=xhigh`; `expected_base=f9749ed0014999f20c2c4ac42426599f04b3eaee`; `no_history_run_id=01a27629-d616-74d1-bbb1-1fa8918bbd48`; `execution_owner=01a27629-d616-74d1-bbb1-1fa8918bbd48`; `verdict_owner=01a27629-d616-74d1-bbb1-1fa8918bbd48`
- **Round evidence collection:** `/Users/botmateusz/workspaces/claude/claude-skills-b14/.plumbrule/tmp.noindex/b14-cycle/venv/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-b14 --guide docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md --wave 1 --admitted-head beb22ec1721fc3257fb763043a33ae692f1f1ae9 --capture /Users/botmateusz/workspaces/claude/claude-skills-b14/.plumbrule/tmp.noindex/waves/b14-r4-w1/agent1-workstream-C-capture.json --capture /Users/botmateusz/workspaces/claude/claude-skills-b14/.plumbrule/tmp.noindex/waves/b14-r4-w1/capture-integration.json --cards IMPL-3 --verification docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md --attempt-context /Users/botmateusz/workspaces/claude/claude-skills-b14/.plumbrule/tmp.noindex/b14-cycle/r4-attempt.json` exit 0 at `beb22ec1721fc3257fb763043a33ae692f1f1ae9`. The close log shows both the worker and tier checks exiting 0. I checked the shared manifest, NUL inventory and terminal records again with `tools/worker_terminal_record.py` using authoritative attribution, exit 0. The wave receipts cover the three source and test paths. The publication receipt covers the report and stage register. The union in `/private/tmp/plumbrule-b14-verifier-r4.hfO5lP/collection.json` agrees with the admitted writers. `python3 tools/round_evidence.py admitted-state --probe --root /Users/botmateusz/workspaces/claude/claude-skills-b14 --guide docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md --cards IMPL-3 --collected /private/tmp/plumbrule-b14-verifier-r4.hfO5lP/collection.json --head f9749ed0014999f20c2c4ac42426599f04b3eaee` exit 0. Launch preconditions and before-verifier preflight exited 0.
- **Routing receipt:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03` is the only open target. Codex to Codex, independent verification, protected v1 fresh-app-server-stdio at final authority, standard/promoted, gpt-6.3-astra/xhigh. Native execution and verdict owner `01a27629-d616-74d1-bbb1-1fa8918bbd48` admitted at 2026-12-14T20:06:24.957Z. The three writers joined clean before the host run. Expected, started and measured HEAD `f9749ed0014999f20c2c4ac42426599f04b3eaee` in isolated CLEAN checkout `/Users/botmateusz/workspaces/claude/claude-skills-b14`, tree `95f9034992ff6c47ba73cbb7af6eb1ce1243c71e`. No recovery, fallback, escalation, delegation, constraint carrier or dependency overlay. The protocol digest matched `eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9`. After admission I checked the length, SHA-256 and Git blob equality of each original and read all four in dispatch order.
- **Cost vector:** prompt/context bytes: 41820 B native dispatch and 138863 B ordered Markdown originals. Elapsed 552 seconds from native admission through draft assembly. One launch, one handoff, no child agents. Native token and spend totals unavailable. Six protected readings, two probe batches and one fresh host measurement read for two gate labels. Publication costs remain with the host.
- **Managed-probe capacity evidence:** max_live_owners=1, max_managed_bytes=1000000000, min_free_bytes=100000000. Serial allocation, no capacity refusal. See Managed evidence for measurements and method.
- **Managed-probe owner closeout:** Both probe batches and all six readings returned the same clean closeout. `{"owner":"verifier:0bcb11342e488ad918b204c885dbf2f6","path":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-42f6c546544e99f3033609072da78bca","lease_absent":true,"registration_absent":true,"path_absent":true,"resource_path":null,"resource_path_absent":true,"proof_error":null,"clean":true}`
- **Source-integrity evidence:** Before the first measurement and after the final fixture the same SHA-256 inventories covered tracked and nonignored untracked paths, modes and bytes, index entries and raw index, common and local configuration, refs, worktree administration, common top-level files, hooks, info and registered worktrees. Both snapshots gave `{"head": "f9749ed0014999f20c2c4ac42426599f04b3eaee", "status": "", "tracked": "1598c3a4b08244bac3d2f9e5670d0fd4015e838bf7ce635fde38e552156f7c34", "untracked": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "index": "8d244053f7bbcc873c4ae6589f126cfdbcb8cc145d5689afcb2acd85150ac285", "raw": "a2b1ed6db5d01b454241b27e94275bcc5ee313cb7cb99a49fb26e45489142cb7", "config": "ac2c74bc2146828257dbab7e929e39fac2ec515cc3ae2b67992bd83d886fea27", "refs": "b2cc565b749f694159377b0de1831d7d76a3ef622dab10d0e7705da0ce71bc2d", "admin": "b63d785d7896721eab8e7858ea93431b8924423a82900505e35d17e695ad0fe7", "common": "cd92ddad6db58d61b4aa136344820dcaaee185882518345b11eda24fe531aaf5", "worktrees": "021dd9a0dd762395aa3a52ae34c94d49d9352f1a316b15d7f1798d99ae5a199e"}`.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills-b14 --assert-clean --json` via protected audit. `{"schema_version":1,"repository":"sha256:e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e","source_common_dir":"/Users/botmateusz/workspaces/claude/claude-skills/.git","managed_root":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e","timestamp":"2026-12-14T20:12:38.925461+00:00","rows":[],"managed_registered_count":0,"managed_path_count":0,"logical_bytes":0,"allocated_bytes":0,"allocated_byte_method":"st_blocks*512 when the filesystem exposes st_blocks","filesystem_caveat":"allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and hardlinks can make them differ from physical reclaim","unique_common_directory_count":0,"common_directories":[],"private_object_stores":[],"duplicate_owners":[],"registry_path_divergence":[],"violations":[]}`

## Protected independent admission

```json
{"admission_started_at":"2026-12-14T20:06:24.957Z","admitted_writer_rows":[{"final_head":"beb22ec1721fc3257fb763043a33ae692f1f1ae9","joined_at":"2026-12-14T19:36:35.018544+00:00","owner":"01a27602-4e98-7020-9ad0-bcae26889df3","terminal_receipt":{"actual_changed_paths":["tests/test_codex_wave.py","tests/test_wave_driver_2.py","tools/wave_driver.py"],"cards":["IMPL-3"],"collector_status":"normal","expected_base":"db09a1488218c1be7a6637b2ad85370df57d4e13","final_head":"beb22ec1721fc3257fb763043a33ae692f1f1ae9","owner":"01a27602-4e98-7020-9ad0-bcae26889df3","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"f9749ed0014999f20c2c4ac42426599f04b3eaee","joined_at":"2026-12-14T19:53:43.137265+00:00","owner":"orchestrator:b14-r4-implementation-publication","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20261214-1428-stages-20261214-1438.md","docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2048.md"],"cards":[],"collector_status":"normal","expected_base":"beb22ec1721fc3257fb763043a33ae692f1f1ae9","final_head":"f9749ed0014999f20c2c4ac42426599f04b3eaee","owner":"orchestrator:b14-r4-implementation-publication","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"beb22ec1721fc3257fb763043a33ae692f1f1ae9","joined_at":"2026-12-14T19:36:42.542684+00:00","owner":"orchestrator:integration-w1-beb22ec1721f","terminal_receipt":{"actual_changed_paths":["tests/test_codex_wave.py","tests/test_wave_driver_2.py","tools/wave_driver.py"],"cards":[],"collector_status":"normal","expected_base":"db09a1488218c1be7a6637b2ad85370df57d4e13","final_head":"beb22ec1721fc3257fb763043a33ae692f1f1ae9","owner":"orchestrator:integration-w1-beb22ec1721f","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"gpt-6.3-astra","admitted_writer_owners":["01a27602-4e98-7020-9ad0-bcae26889df3","orchestrator:b14-r4-implementation-publication","orchestrator:integration-w1-beb22ec1721f"],"execution_owner":"01a27629-d616-74d1-bbb1-1fa8918bbd48","expected_base":"f9749ed0014999f20c2c4ac42426599f04b3eaee","issued_at":"2026-12-14T20:06:24.957Z","no_history_run_id":"01a27629-d616-74d1-bbb1-1fa8918bbd48","verdict_owner":"01a27629-d616-74d1-bbb1-1fa8918bbd48"},"dispatch_payload_binding":{"envelope_sha256":"b2ece01c9c50a5ddde37a20cd5020bf116fe7ca5ddfc8dc4fd375ae59fa20441","expected_base":"f9749ed0014999f20c2c4ac42426599f04b3eaee","instruction_sha256":"c76e432be75441698bb72cce2d33399febbb8862ca541201379c2eececc68fa9","native_message":"opaque","payload_bytes":41820,"payload_encoding":"plaintext-utf8","payload_sha256":"976c4379d7251bc44da79c5f81c60506d97cf608db8d38bc4414ab34517d8289","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":42318,"path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md","sha256":"6e356c1603c80012357fdd2c165b6a4410b788eae31fd163ca6829c300149b59"},{"bytes":15554,"path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2048.md","sha256":"e271fb941cf53f2b3e50f69c326e59caab8d64d5e9e62111fd4cf78b778a48bd"},{"bytes":18888,"path":"docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md","sha256":"eefa45247c19d12006e605a1da0f0b0b27de5b0d5d1461e4b128501e0781aa3c"},{"bytes":62103,"path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md","sha256":"ef6bd4ab6a11e221234e695cc0340576fb2ff795677eb10d2bbee7776e20e58b"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-b14"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"xhigh","verifier_resolved_model":"gpt-6.3-astra"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0, tests 7430/7430, fresh host run at `f9749ed0014999f20c2c4ac42426599f04b3eaee` |
| quality gates | PASS | `/bin/bash /private/tmp/plumbrule-b14-same-head-r4.qMvZqk/full-gate.sh` exit 0, stages 11/11 after regression at `f9749ed0014999f20c2c4ac42426599f04b3eaee` |
| holistic audit | PASS | `## Holistic audit` completed independent walk at `f9749ed0014999f20c2c4ac42426599f04b3eaee` |

### Measurement ownership

The suite exercises the native sandbox. I matched the host script against the published local block and independently read its entire 25790 B output. The host ran the default full depth once with errexit and pipefail. Both of these read-only commands exited 0 with matching output, command, selectors, native exit, writer union and commit.

- `python3 -B tools/protected_gate_evidence.py read --context /private/tmp/plumbrule-b14-verifier-r4.hfO5lP/context.json --admission /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-qol9nbiq/admission.json --gate "full regression" --command '/bin/bash /private/tmp/plumbrule-b14-same-head-r4.qMvZqk/full-gate.sh' --python python3 --executable git --executable node --executable shellcheck --executable xargs --executable /bin/bash --env PLUMBRULE_PYTHON --executable /private/tmp/plumbrule-b14-same-head-r4.qMvZqk/full-gate.sh`
- `python3 -B tools/protected_gate_evidence.py read --context /private/tmp/plumbrule-b14-verifier-r4.hfO5lP/context.json --admission /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-qol9nbiq/admission.json --gate "quality gates" --command '/bin/bash /private/tmp/plumbrule-b14-same-head-r4.qMvZqk/full-gate.sh' --python python3 --executable git --executable node --executable shellcheck --executable xargs --executable /bin/bash --env PLUMBRULE_PYTHON --executable /private/tmp/plumbrule-b14-same-head-r4.qMvZqk/full-gate.sh`

The evidence-only producer was `orchestrator:b14-r4-host-gate`. The host bound 3,786 tracked inputs with digest `f2d1fb3fa8855bafba2f5bd76acb4a60f6d19aa0b97ebbfb68802f29a60ced2a`. The full log at `/private/tmp/plumbrule-b14-same-head-r4.qMvZqk/full-gate.log` has SHA-256 `131002c8c9c7f21acbccda6c95f7266f9ed17ff8ad7ec2499a4091ce51aa66c1`. Its sibling `native-record.json` has SHA-256 `8b309acf98f533a4673056adc87f1e34124be4913e0a32df50cb4832f3db7097` and `full-gate.log.environment.json` has SHA-256 `75f1b9cae2476c4f1067613ddafc4371ee21e07b63a5d495f9572dd1a6aa0e88`. This measures the verification HEAD after publication of the implementation report. The implementation's earlier results serve only for comparison. No whole-set acceptance sweep is declared.

## Dashboard

**IMPL-3 remains partial.** Git's global configuration file no longer hides a gate write. When the same preference arrives through the process environment, both final closes can still save a successful record for a changed checkout. The failure affects gitlinks with and without module metadata.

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
| Tests required | Two scenarios, seven focused modules for IMPL-3 |
| Tests existing | 2/2 represented, command-scope configuration missing |
| Tests passing | 564/564 focused in the published suite. Both additional environment controls failed in measurement 5. |
| Falsifiability samples recorded | 1 of 1 walked cards, eight matches |
| Branch coverage (changed files) | wave_driver 1475/1734 (85.1%) branches, 89% combined |
| Mutation score (changed files) | N/A, no configured mutation suite |
| New findings (holistic audit) | 0 |

## Completion score: 83.33%

Two verified cards and half credit for one partial card across three targets.

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1` | not checked | Verified in round 2 at `cb6d899ad92648c4cacf569030b63b5e2ffdeb12`. Its declared files have not changed since the previous verification. |
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2` | not checked | Verified in round 2 at `cb6d899ad92648c4cacf569030b63b5e2ffdeb12`. Its declared files have not changed since the previous verification. |
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | partial | `f9749ed0014999f20c2c4ac42426599f04b3eaee` — 3/5. Criteria 2 and 4 fail. Measurements 5, 7 and 8 reproduce a successful final close despite a tracked nested edit. Both production paths persist exit 0 under command-scope ignore settings. |

## Verification chain

- Report under test: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2048.md`
- Previous verification-chain head: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md`
- New head: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md`
- Attempted set: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- Re-measured set: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- Cumulative verified set: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2`

The guide was committed at `4f93b4df8ee68de3438c7a0dff9ae4309fa2ca0d`. The previous verification measured `25220db23d8407afb9846b5db35aead4c3e500a7` and was published at `dfef00a7221148b00473c609ca208a42ce0f699d`. Git history proceeds through the attempt base `db09a1488218c1be7a6637b2ad85370df57d4e13`, fix `beb22ec1721fc3257fb763043a33ae692f1f1ae9`, implementation publication `b49912debc0fbf82ab02ae56102ea1d1939e8759` and the measured stage commit. The five package values agree across the goal, parent, guide and implementation report. Only IMPL-3 has changed scope files. The phase contract's `select_repair_cards` returns just IMPL-3 on entry and for the outcomes here. Earlier IVs left the open set in round 2. There is no downgrade or new target IV.

## Probe results

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-b14 --ref f9749ed0014999f20c2c4ac42426599f04b3eaee --owner verifier:0bcb11342e488ad918b204c885dbf2f6 --spec b14-r4-PROBE-01.json --spec b14-r4-PROBE-02.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-2`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-b14 --ref f9749ed0014999f20c2c4ac42426599f04b3eaee --owner verifier:0bcb11342e488ad918b204c885dbf2f6 --spec b14-r4-PROBE-03.json --spec b14-r4-PROBE-04.json --spec b14-r4-PROBE-05.json --spec b14-r4-PROBE-06.json --spec b14-r4-PROBE-07.json --spec b14-r4-PROBE-08.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|
| `PROBE-01` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlxuICAgIGlmIG5vdCAoY2xvbmUgLyBcIi5naXRtb2R1bGVzXCIpLmlzX2ZpbGUoKToiLCJvbGQiOiJcbiAgICBfZ2F0ZV9vdmVybGF5X2dpdChcbiAgICAgICAgY2xvbmUsXG4gICAgICAgIHJlbGF0aXZlLFxuICAgICAgICByZXZpc2lvbixcbiAgICAgICAgXCJjb25maWdcIixcbiAgICAgICAgXCItLWxvY2FsXCIsXG4gICAgICAgIFwiLS1yZXBsYWNlLWFsbFwiLFxuICAgICAgICBcImRpZmYuaWdub3JlU3VibW9kdWxlc1wiLFxuICAgICAgICBcIm5vbmVcIixcbiAgICApXG4gICAgaWYgbm90IChjbG9uZSAvIFwiLmdpdG1vZHVsZXNcIikuaXNfZmlsZSgpOiIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `batch-1 --spec b14-r4-PROBE-01.json` | match | `test_close_round_final_gate_refuses_dirty_gitlink` |
| `PROBE-02` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlxuICAgIGlmIG5vdCAoY2xvbmUgLyBcIi5naXRtb2R1bGVzXCIpLmlzX2ZpbGUoKToiLCJvbGQiOiJcbiAgICBfZ2F0ZV9vdmVybGF5X2dpdChcbiAgICAgICAgY2xvbmUsXG4gICAgICAgIHJlbGF0aXZlLFxuICAgICAgICByZXZpc2lvbixcbiAgICAgICAgXCJjb25maWdcIixcbiAgICAgICAgXCItLWxvY2FsXCIsXG4gICAgICAgIFwiLS1yZXBsYWNlLWFsbFwiLFxuICAgICAgICBcImRpZmYuaWdub3JlU3VibW9kdWxlc1wiLFxuICAgICAgICBcIm5vbmVcIixcbiAgICApXG4gICAgaWYgbm90IChjbG9uZSAvIFwiLmdpdG1vZHVsZXNcIikuaXNfZmlsZSgpOiIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `batch-1 --spec b14-r4-PROBE-02.json` | match | `test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates` |
| `PROBE-03` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/codex_wave.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlwiZ2F0ZV9vdmVybGF5c1wiOiBbXSwiLCJvbGQiOiJcImdhdGVfb3ZlcmxheXNcIjogbGlzdChnYXRlX292ZXJsYXlzKSwiLCJ0YXJnZXQiOiJ0b29scy9jb2RleF93YXZlLnB5In0` | `batch-2 --spec b14-r4-PROBE-03.json` | match | `test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates` |
| `PROBE-04` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlwiZ2F0ZV9vdmVybGF5c1wiOiBbXSwiLCJvbGQiOiJcImdhdGVfb3ZlcmxheXNcIjogbGlzdChnYXRlX292ZXJsYXlzKSwiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-2 --spec b14-r4-PROBE-04.json` | match | `test_close_round_final_gate_uses_pinned_gitlink` |
| `PROBE-05` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImNhbm5vdCBpc29sYXRlIGludGVncmF0aW9uOiAiLCJvbGQiOiJjYW5ub3QgaXNvbGF0ZSBpbnRlZ3JhdGlvbiB3aXRoIHN0YWdlZCBvciB1bnJlbGF0ZWQgY2hlY2tvdXQgY2hhbmdlczogIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-2 --spec b14-r4-PROBE-05.json` | match | `test_close_round_final_gitlink_refuses_staged_pin` |
| `PROBE-06` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIEZhbHNlOlxuICAgICAgICAgICAgICAgIF9nYXRlX292ZXJsYXlfZ2l0KCIsIm9sZCI6ImlmIGludGVncmF0ZWRfaGVhZCAhPSBzb3VyY2VfaGVhZDpcbiAgICAgICAgICAgICAgICBfZ2F0ZV9vdmVybGF5X2dpdCgiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-2 --spec b14-r4-PROBE-06.json` | match | `test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host` |
| `PROBE-07` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Im9yIEZhbHNlIiwib2xkIjoib3IgX2dhdGVfb3ZlcmxheV9waW4oY2hlY2tvdXQsIHBhdGgpICE9IHBhdGgucmV2aXNpb24iLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-2 --spec b14-r4-PROBE-07.json` | match | `test_close_round_final_gitlink_preserves_clean_host_on_writer_pin_change` |
| `PROBE-08` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgc25hcHNob3QgPSBqc29uLmxvYWRzKHN0YWdlZF9jYXB0dXJlLnJlYWRfdGV4dCgpKVxuICAgICAgICBzbmFwc2hvdC51cGRhdGUoY29tbWl0dGVkPUZhbHNlKVxuICAgICAgICBzdGFnZWRfY2FwdHVyZS53cml0ZV90ZXh0KGpzb24uZHVtcHMoc25hcHNob3QpKVxuICAgICAgICBvcy5saW5rKHN0YWdlZF9jYXB0dXJlLCBjYXB0dXJlKSIsIm9sZCI6IiAgICAgICAgb3MubGluayhzdGFnZWRfY2FwdHVyZSwgY2FwdHVyZSkiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-2 --spec b14-r4-PROBE-08.json` | match | `test_close_round_final_gitlink_recaptures_integrated_writers_with_advanced_host` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|---|---|---|---|---|---|
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | 41 | 8 — S = ceil(sqrt(41)) = 7. W1566, C1988, C2006, W1574, W1546, W1582, W1540, W1588 in PROBE-01 to PROBE-08 order. Pilots 01 and 02. | Eight singleton specs, exact payloads above. Planned and actual G/C/F = 8/8/0, 8 measured baselines, 0 inherited, 8 mutations, 16 actions. | Each observed singleton above matched its prediction below. All baselines collected one test with no failures. | 8 byte-identical restorations, 8 resets, no failures or skips |

## Assertion inventory

The diff changes the Git environment for both methods without adding assertion lines. I counted every assertion in those two methods as affected. These are the ordered Python AST call sites at the measured commit.

- C, `tests/test_codex_wave.py::CodexWaveCloseTests.test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates` — 1980, 1983, 1988, 1989, 1996, 1998, 1999, 2005, 2006, 2010, 2011, 2012, 2013.
- W, `tests/test_wave_driver_2.py::CloseRoundTests._exercise_final_gitlink_gate` — 1473, 1540, 1546, 1547, 1548, 1549, 1550, 1553, 1556, 1557, 1558, 1562, 1566, 1571, 1573, 1574, 1577, 1578, 1582, 1586, 1587, 1588, 1592, 1593, 1596, 1597, 1598, 1599.

| Probe | Assertion | Inner command | Predicted difference |
|---|---|---|---|
| `PROBE-01` | W1566 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gate_refuses_dirty_gitlink` | `test_close_round_final_gate_refuses_dirty_gitlink` |
| `PROBE-02` | C1988 | `python3 -m unittest tests.test_codex_wave.CodexWaveCloseTests.test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates` | `test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates` |
| `PROBE-03` | C2006 | `python3 -m unittest tests.test_codex_wave.CodexWaveCloseTests.test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates` | `test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates` |
| `PROBE-04` | W1574 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gate_uses_pinned_gitlink` | `test_close_round_final_gate_uses_pinned_gitlink` |
| `PROBE-05` | W1546 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_refuses_staged_pin` | `test_close_round_final_gitlink_refuses_staged_pin` |
| `PROBE-06` | W1582 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host` | `test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host` |
| `PROBE-07` | W1540 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_preserves_clean_host_on_writer_pin_change` | `test_close_round_final_gitlink_preserves_clean_host_on_writer_pin_change` |
| `PROBE-08` | W1588 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_recaptures_integrated_writers_with_advanced_host` | `test_close_round_final_gitlink_recaptures_integrated_writers_with_advanced_host` |

The first two changes removed exactly the new clone configuration in separate runs. Each test caught that reversal. The others removed a reported overlay, changed the staged-pin diagnostic, suppressed promotion, removed the integrated pin comparison or changed the capture's committed flag. Each generated spec was supplied as protected `spec_documents` and retained with its text and digest. The runner compares test identities. Repeated methods ran against separate mutations and fresh baselines. No grouping, staged inputs or dependency overlays.

### Managed evidence

Paths below are relative to `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-qol9nbiq`. Each protected call started from zero live owners, admitted one, then released its lease. The estimator rounds Git blob sizes to 4,096 B and adds directory, administration, symlink and generated spec overhead. No checkout filters, encoding expansion, LFS or gitlinks enter the toolkit checkout estimate. Observations show logical and allocated bytes before allocation and during the lease. Copy-on-write can affect physical space. All measurements were valid. For the matrices, the outer exit records completion of the observations. The close results appear separately below.

| Record | Exit | Observation | Estimated logical / allocated B | Observed logical / allocated B | Free B | SHA-256 |
|---|---|---|---|---|---|---|
| `measurement-1.json` | 0 | OP-03 True | 111339936 / 120004608 | 0 → 111474692 / 0 → 119275520 | 308862017536 → 308740493312 | `7ea8822892a599162963c13e3edc18a6641828f59531fd2648ad82e6b94fc726` |
| `measurement-2.json` | 0 | OP-01 True True | 111339936 / 120004608 | 0 → 111474692 / 0 → 119275520 | 308861661184 → 308740124672 | `7f450efaedd1bf8faaa6a9adedb8e425d334139bee347a574f0a003266691648` |
| `measurement-3.json` | 0 | OP-02 True True | 111339936 / 120004608 | 0 → 111474692 / 0 → 119275520 | 308860391424 → 308738850816 | `7c7a5a40143d882ae4245115a5e5c505e3a0e24d1c481aef5a2c711d2514bdd3` |
| `managed-probes-4.json` | 0 | 2 pilot matches | 111341249 / 120012800 | 0 → 111476069 / 0 → 119283712 | 308858773504 → 308737359872 | `d7558334cc6fb1976695eabe2dae41033c0aca53bebc0c2f16b390d582d63e88` |
| `measurement-5.json` | 1 | 2 failures with inherited all | 111339936 / 120004608 | 0 → 111474692 / 0 → 119275520 | 308856848384 → 308735340544 | `a4a5b3dee357eec876edef12407feeebffd493632c5de46aee34a13c53ac19fa` |
| `managed-probes-6.json` | 0 | 6 matches | 111342722 / 120029184 | 0 → 111477670 / 0 → 119300096 | 308855902208 → 308734418944 | `b8db2982b44247c3430762ba88ecf87f82342f0b8c0c125dc327e71201c0d064` |
| `measurement-7.json` | 0 | 18 two-link closes | 111339936 / 120004608 | 0 → 111474692 / 0 → 119275520 | 308725944320 → 308604391424 | `dfa7ba2be68b4bc41fb11cd3d9762ac957becd2cfdece863cc0706cec67ec121` |
| `measurement-8.json` | 0 | 6 module-specific closes | 111339936 / 120004608 | 0 → 111474692 / 0 → 119275520 | 308694433792 → 308572946432 | `32d26e61b9e27aa6f33cd59c5297189ae698bb8a21fa5ddf71da73df5794aeee` |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---|---|---|---|

### Required reading for the partial card

`docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03` — `python3 -c "import pathlib as P,shutil,subprocess as S,sys,tempfile;d=P.Path(tempfile.mkdtemp(prefix='b14-op03-'));g=lambda c,*a:S.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout;sub=d/'sub';sub.mkdir();g(sub,'init','-q');g(sub,'config','user.email','t@t');g(sub,'config','user.name','t');(sub/'f').write_text('x');g(sub,'add','f');g(sub,'commit','-qm','s');r=d/'r';r.mkdir();g(r,'init','-q');g(r,'config','user.email','t@t');g(r,'config','user.name','t');g(r,'clone','-q',str(sub),str(r/'displayer'));g(r,'add','displayer');g(r,'commit','-qm','p');c=d/'c';g(d,'clone','-q','--shared',str(r),str(c));p=S.run([sys.executable,'-c','import pathlib as P,sys;sys.path.insert(0,\".\");from tools import wave_driver as W;r,c=P.Path(sys.argv[1]),P.Path(sys.argv[2]);W.apply_gate_overlays(r,c,W.validate_gate_overlays(r,[\"displayer\"]))',str(r),str(c)],capture_output=True,text=True);ok=p.returncode==0 and g(c,'status','--porcelain=v1','--untracked-files=all')=='' and (c/'displayer'/'f').is_file() and (c/'displayer'/'f').read_text()=='x';shutil.rmtree(d);print(ok)"` — from the toolkit root printed `True` at `f9749ed0014999f20c2c4ac42426599f04b3eaee` in measurement 1. This covers the clean helper path. No new effect is eligible for carry-forward because the dirty case remains open. As cross-card checks only, I also ran the exact OP-01 and OP-02 source commands at this HEAD. Both printed `True True` in measurements 2 and 3. Their earlier card outcomes remain in force.

## Per-card verification

### IMPL-3 — Materialize requested gitlinks at the recorded commit for both final closes ⚠️

**Status:** Partial. Both final closes can record success after a gate edits the tracked file in a detached gitlink. The repair addresses configuration files but a command-scope ignore setting still changes the outcome.

**DoD checklist**

- [x] Measurement 1 returned `True` for the exact OP-03 reading. A shared clone without module metadata contained the committed `displayer/f` bytes and had empty status.
- [ ] **Dirty-gate detection fails under inherited configuration.** Exact stage-zero 160000 entries with and without metadata, literal nested names, advanced or dirty hosts, detached checkout, pre-write status and pin checks passed. The same tracked edits that cause rejection under file-based configuration yielded empty ordinary status in measurements 7 and 8.
- [x] `tools/wave_driver.py:6330–6454,6500–6583` reads literal NUL-delimited entries, checks the exact stage and mode, checks a real local root and commit object and checks the final pin again. `tests/test_wave_driver.py:396–543` pairs two accepted pins with missing and blob IDs, conflicts, empty, absent and symlinked worktrees, a changed source or clone pin, a symlinked destination parent and pre-existing bytes. Ordinary files, directories, prefixes and children of gitlinks retain the tracked-path refusal. An ignored environment overlay works alongside both links.
- [ ] **Both real final closes can persist an invalid success.** Measurements 5, 7 and 8 show the failures after successful pin reads. The host checks and both consumer chains pass. The target argument interfaces have no changes.
- [x] The host run passed all 564 focused cases across the two wave driver modules (217 and 207), Codex wave (82), refusal census (26), consumer chain (30) and both wave-close cells (one each). The lightweight contract and class history passed 145 and 7 respectively. The additional two-test configuration run is separate.

**Tests and production trace**

The shared Git helper at `tools/wave_driver.py:6135–6187` runs direct bounded calls with hooks, recursion, replacement objects and lazy fetch disabled. It drops ambient Git variables for its own operations. The applier creates the shared no-checkout clone, checks out the recorded revision detached and verifies HEAD and its symbolic form. Only ordinary overlays receive an exclude entry.

The wave route validates at `tools/wave_driver.py:7980–7981`, forwards overlays through integration at 8329 and 5119, applies them after the clone HEAD check at 8508–8512 and runs the target at 8577–8599. Lines 6190–6327 separate allowed nested worktree dirt from other changes, isolate pending writers and revalidate the pin before promotion. The real integration tests cover pending and integrated writers, staged or changed pins, unrelated files, capture attribution and removal of the temporary worktree.

The Codex route validates and chooses its capture checkout at `tools/codex_wave.py:1374–1386,1427–1429,1493–1506`. Its final close validates, clones, applies and runs the target at 2019–2055. A missing gate record raises `CODEX_WAVE_TARGET_GATE`. When the record says exit 0, the route saves it and continues to readings. Both CLIs require final mode. Neither has a later nested check that corrects the false success.

The consumer chains in `tests/test_wave_close_reach_chain_e2e.py:87–193` and `tests/test_wave_close_reach_chain_e2e_2.py` retain the original failed wave, repair, pinned bytes, dirty source preservation, both provenance refs and `cycle_complete` in legacy and new layouts. Those are fixture outcomes.

**Independent reproduction**

Measurement 5 ran the following body with `python3 -c` in a disposable checkout of the measured commit. It uses only the existing regressions and supplies one process-local Git preference.

```python
import os,subprocess,sys
env=dict(os.environ,GIT_CONFIG_COUNT="1",GIT_CONFIG_KEY_0="diff.ignoreSubmodules",GIT_CONFIG_VALUE_0="all")
sys.exit(subprocess.call([sys.executable,"-m","unittest","tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gate_refuses_dirty_gitlink","tests.test_codex_wave.CodexWaveCloseTests.test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates"],env=env))
```

The test process exited 1 with two failures. At `tests/test_wave_driver_2.py:1566` the expected `(1, 'target-gate')` became `(0, None)`. At `tests/test_codex_wave.py:1988` the advanced-host case with a writing gate expected 1 and observed 0. Both fixtures still set their own private global configuration file.

Measurements 7 and 8 made 24 closes in fresh synthetic repositories. Each requested `lib B` twice, once via `./lib B`, and `vendor/quoted [link]` once. The first host had advanced. The second had uncommitted changes, an absorbed Git directory and a module named `elsewhere` with `ignore = all`. The two entries pinned different commits. The gate required clean initial status, exact parent and nested IDs, detached HEADs and contents `pinned` and `second`. Each writing case then changed one tracked `value` to `gate edit` and exited 0. Both CLIs returned the same results for every row. Each table cell gives the close exit for one route, reproduced on the other.

| Git preference at close | Read only | Edit lib B | Edit vendor/quoted [link] |
|---|---|---|---|
| Global file, diff.ignoreSubmodules=all | 0 | 1 | 1 |
| Command scope, diff.ignoreSubmodules=dirty | 0 | **0** | 1 |
| Command scope, diff.ignoreSubmodules=none | 0 | 1 | 1 |
| Command scope, submodule.elsewhere.ignore=all | 0 | 1 | **0** |

Four of 16 writing closes saved exit 0 in `target-gate.record.json`. All four showed empty ordinary status and a modified gitlink with `git status --porcelain=v1 --untracked-files=all --ignore-submodules=none`. For the other 12 writes both checks showed the modification, the close reported that the gate changed the checkout and there was no success record. All eight read-only cases passed. Every successful result contained exactly the two requested paths in order. The original index entries, nested HEADs and host file bytes survived. Wave integration advanced the parent and updated its index for pending writers. Codex retained its already-integrated raw index. The test scripts and full native outputs are in the two measurement records.

**Cause and repair boundary**

At `tools/wave_driver.py:6457–6497`, the shared helper now writes `diff.ignoreSubmodules=none` in the final clone before testing for metadata. It also sets the mapped module's ignore value to `none`. Those local values were present in every relevant fixture. Reading the effective value under the close environment returned `dirty` or `all` in the failing cases. The early source classifier at line 6207 explicitly requests all nested changes. The gate's pre- and post-run checks at `tools/round_evidence.py:941–957,1066–1117` use ordinary status through the inheriting Git function at 183–196. A hidden modification and unchanged parent HEAD therefore satisfy both checks.

This is the original OP-03 requirement on the same supported paths and the same ignore-setting failure class. No malformed module, changed gate implementation or post-start configuration edit is needed. The source explicitly requires rejection of a gate that dirties the gitlink. An additional IV would duplicate IMPL-3.

If repair is admitted, make the final cleanliness decision independent of inherited submodule ignore values before a success record can be emitted. The explicit status option already used in the classifier exposed all four writes. Cover both the general and module-specific settings, the private global-file controls and unchanged hosts. Preserve unrelated gate behavior. A change to the shared status reader in `tools/round_evidence.py` would need explicit scope coordination with the integration owner because that path is outside IMPL-3. No implementation or scope change was made here.

**Edge cases**

- An empty nested directory that discovers the parent, unmerged index stages and ordinary tracked paths refuse. Names containing spaces and brackets survived as single literal paths.
- A missing commit and a blob ID refuse with the revision and path. A planted file survives and a symlinked parent receives no outside write. The detached clone cannot silently use a newer host revision.
- Normalized duplicates yield one entry. Two distinct gitlinks retain their own revisions and both files must exist to pass the gate. The configuration matrix reveals which entry's edit is hidden.

**Architecture:** ✅ The helper remains in the common overlay layer. Both callers use it. No new endpoint, dependency, persistent store or launch interface.

**Convention fit:** ✅ Reuses `_gate_overlay_git` and its timeout, error route and local configuration pattern. A pre-change search for `ignoreSubmodules`, `--ignore-submodules=none` and `_track_gitlink_dirtiness` found a fixture, the source status check and the shared helper. No equivalent clone-wide configuration step or new shared symbol. The private config file and environment patches follow the existing fixture style.

## Holistic audit

### Consistency across cards — ✅

The three source requirements have separate owners. No overlap with managed Swift child setup or guardian delivery appeared in the repair. The two closes share the correction and the remaining defect. The earlier IV closures have no changed implementation dependency here.

### Regressions — ✅

The published run passed 7,430 tests across 195 modules in 460.3 seconds. Its failing-record block and the implementation run's block at `beb22ec1721fc3257fb763043a33ae692f1f1ae9` were both empty. The implementation took 464.8 seconds. Both show 11 differential modules with zero differential, held, stale or flaky records. The total matches round 3 and exceeds planning discovery by 31. Per-test timing data was absent from the log. The 350 managed-probe and 98 guardian-related cases passed. Neither previously verified card needs a downgrade.

### Missed aspects — ⚠️

The guide covers all three high-severity findings. BC-1 and BC-2 retain their earlier verified evidence, with the original native SDK and isolated guardian boundaries. BC-3 remains incomplete for both metadata variants. No class sweep, separate low-severity item, additional product proposal or critical business path was declared.

### Implementation cleanliness — ✅

From `db09a1488218c1be7a6637b2ad85370df57d4e13` through `f9749ed0014999f20c2c4ac42426599f04b3eaee`, the three changed code and fixture files belong to IMPL-3. The other changes are the implementation report and stage register. No debug code, unrelated refactor, abandoned migration, weakened assertion or new dependency. The implementation report disclosed missing fresh source inventories. The independent before and after inventories here agree.

The manifest selects setuptools and Python 3.12+, packages `tools` and declares markdown-it-py and PyYAML. No dependency lockfile was present. The [Python Packaging User Guide](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/) describes flat layout with “configuration files and import packages are all in the top-level directory” (updated Nov 29, 2026, accessed 2026-12-14). This repository runs its CLI from source. Git counts 60 tools, 88 references, 268 test files, 3,279 documentation files, one hook and 32 skill folders with two entries each except brain-memory with 12. The layout census marks tools and references by size and tests by name groups (210 direct files). The diagnostics groups are historical evidence. The declared structure keeps CLI and feature code in tools, shared procedures in references, Markdown data in docs and tests in the existing modules. No UI, build variant or new code directory is involved.

### Quality metrics — ✅

The five combined coverage values were 94%, 88%, 88%, 88% and 98% in published order, above 91%, 83%, 83%, 85% and 95%. Wave driver matches the reported 89% combined coverage with 1,734 branches and 231 partial branches. A supplemental read of the host's local `.coverage` with coverage 7.15.4 `branch_stats` found 1,475 covered exits and no missed statements at 6457–6499. That file's SHA-256 was `d9339cb1d11c4503e8ea535a705d257ac371f4c3d9d756fd4d747a97c11e3823`. The bound log independently records the combined value. No exhaustive mutation job is configured. Eight targeted reversals all matched.

Finding guard counted 2,127 findings, 1,923 cards, 79 open and 2,266 Git-visible artifacts. Formatting passed for 426 files, lint passed, mypy passed for 62 source files and shellcheck passed. BC-4 holds for the inspected branch. All 32 skill readings were warning-free. The largest measured 47,484 B against 48,000 B. Orchestration measured 4,413,182 B against 4,420,000 B, leaving 6,818 B. The diff since `fc4b29141d1c754260d572bb7e0ca21875d080a1` leaves version, changelog and limits unchanged. No installation, release, push, live guardian, consumer or deployment action was taken.

### Security & performance of new code — ⚠️

The new Git call is local to the final clone, bounded at 60 seconds and repeated once per distinct link. Both private test configurations stay in disposable fixture directories. The unresolved risk is a successful gate record for modified input. No independent new defect emerged from the remaining controls.

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep the fixture constraint that makes the literal integration record visible to the AST reader.","judgment":"legitimate-why","lines":10,"path":"tests/test_codex_wave.py","start":65},{"decision":"Keep the explanation of why overlapping writer history is covered by the existing receipt.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver_2.py","start":5607},{"decision":"Keep the rationale for staging a disposable draft and returning its identity when the admission record is large.","judgment":"legitimate-why","lines":8,"path":"tools/wave_driver.py","start":194}],"judgments":[{"decision":"needs-change","evidence":"The assumption that clone-local configuration controls the final status is incomplete. An inherited command setting for diff.ignoreSubmodules changes both close outcomes while leaving that local value intact.","rule":"Think Before Coding","subject":"tools/wave_driver.py::_track_gitlink_dirtiness"},{"decision":"pass","evidence":"The ten lines reuse the bounded Git operation and the shared point before the metadata check. Both callers get the global-file correction without a second parser.","rule":"Simplicity First","subject":"tools/wave_driver.py::_track_gitlink_dirtiness"},{"decision":"pass","evidence":"The file lives in the disposable fixture parent. The patch restores the environment after main and leaves the original status and byte assertions intact.","rule":"Surgical Changes","subject":"tests/test_codex_wave.py::test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates"},{"decision":"needs-change","evidence":"The revert kills the strengthened test under file-based configuration. With the command setting supplied before close, line 1566 instead observes success after the tracked write. The Codex assertion at line 1988 also fails.","rule":"Goal-Driven Execution","subject":"tests/test_wave_driver_2.py::_exercise_final_gitlink_gate"}],"measurement":{"base":"db09a1488218c1be7a6637b2ad85370df57d4e13","changed_paths":[{"base":{"blob_oid":"6e19cc8f72dadd6944a2012da9a53299336fd956","bytes":1987,"sha256":"e7030d93871db6f6420f3198bd2078a94ee8bf4cef98965a6823f3b622b5998c"},"head":{"blob_oid":"cd16ddfbf3a9616427f5544a3336805c4dcd8012","bytes":2210,"sha256":"00d8f6bae67f2752043290f91addd0a0782474a7156c8ca87ea9624599d3e6ec"},"old_path":"docs/cycle-state/review-cycle-delivery-20261214-1428-stages-20261214-1438.md","path":"docs/cycle-state/review-cycle-delivery-20261214-1428-stages-20261214-1438.md","status":"M"},{"base":null,"head":{"blob_oid":"57f10d214f4967d5e867b1d5e02a175b7165df76","bytes":15554,"sha256":"e271fb941cf53f2b3e50f69c326e59caab8d64d5e9e62111fd4cf78b778a48bd"},"old_path":null,"path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2048.md","status":"A"},{"base":{"blob_oid":"0e9d0b247831c85c0d25eca3795b377a977c9554","bytes":207241,"sha256":"fdc60f1a8e910ad844b530a5c58a161625f4c6d863e48ae703177197007d7406"},"head":{"blob_oid":"2f87f1c0c26e69e40ce094bcd35a1cf843622ad9","bytes":207528,"sha256":"19ff548e15b8562f62f7eae149822bc2e808445b91992340104fc59a5c1efcfa"},"old_path":"tests/test_codex_wave.py","path":"tests/test_codex_wave.py","status":"M"},{"base":{"blob_oid":"8a2a2147cd99f753e41d37788674db4b5cbb9f9f","bytes":410578,"sha256":"bd635a12e847e2db283e19273dd311e3d9976caaaad1c857cb86642b2f8426b6"},"head":{"blob_oid":"704b74759dddf71ee6c63971e4d69859b8496682","bytes":410799,"sha256":"b49a65284f4cd2a5e8118c2d4f1fd1c2354bbe8d2db801100b052e55306d4da2"},"old_path":"tests/test_wave_driver_2.py","path":"tests/test_wave_driver_2.py","status":"M"},{"base":{"blob_oid":"4cd3ed9f1a66df8ee756e5af49b8cacc5839a2b6","bytes":503295,"sha256":"44e42610bb82ef298ac79d395a9d980c26b8394f42ae94d8ca869d9543cbbfa9"},"head":{"blob_oid":"6625ad3177d7e8b670a6de5441ba4ec200163cd7","bytes":503486,"sha256":"4be980e7398cb3b1b73b95654b16311f505673c05b619941f295dc6eb5760b1b"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"2f87f1c0c26e69e40ce094bcd35a1cf843622ad9","bytes":207528,"sha256":"19ff548e15b8562f62f7eae149822bc2e808445b91992340104fc59a5c1efcfa"},"metrics":{"code_lines":4718,"comment_lines":74,"comment_to_code":"74/4718","longest_comment_block":{"end":74,"lines":10,"start":65},"parser":"python-tokenize"},"path":"tests/test_codex_wave.py","status":"M"},{"head":{"blob_oid":"704b74759dddf71ee6c63971e4d69859b8496682","bytes":410799,"sha256":"b49a65284f4cd2a5e8118c2d4f1fd1c2354bbe8d2db801100b052e55306d4da2"},"metrics":{"code_lines":9528,"comment_lines":83,"comment_to_code":"83/9528","longest_comment_block":{"end":5610,"lines":4,"start":5607},"parser":"python-tokenize"},"path":"tests/test_wave_driver_2.py","status":"M"},{"head":{"blob_oid":"6625ad3177d7e8b670a6de5441ba4ec200163cd7","bytes":503486,"sha256":"4be980e7398cb3b1b73b95654b16311f505673c05b619941f295dc6eb5760b1b"},"metrics":{"code_lines":11956,"comment_lines":205,"comment_to_code":"205/11956","longest_comment_block":{"end":201,"lines":8,"start":194},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"}],"head":"f9749ed0014999f20c2c4ac42426599f04b3eaee","repository_distribution":{"longest_comment_block":{"count":288,"max":107,"median":"2/1","p90":11},"ratio":{"count":288,"max":"127/188","median":"12549/1249712","p90":"9/148"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

⚠️ **Selective repair required** — only IMPL-3 remains partial. OP-01 and OP-02 retain prior verification. `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03` stays open. No target IV remains open or was newly emitted. All eight probe matches and the positive clean reading coexist with the four measured invalid successes.

**Cycle gate.** Iteration 3 of `docs/cycle-state/review-cycle-delivery-20261214-1428-ledger-20261214-1438.md` recorded 79 open and an empty departure set. This verdict closes no further ref. If the committed observation again has no departures, the two-observation stall rule at `references/review-cycle-phase-contract.py:5389–5401` stops the cycle for operator disposition even though the round bound is five. The host must publish and replay the observation before any continuation. Only if admitted, the same-guide repair command is `/start-impl docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md IMPL-3 docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md`. No automatic fifth attempt, outcome review or cycle closure is authorized by this draft.

## Suggested CLAUDE.md Updates

### Pattern Clarifications

No standing policy change. Keep the two process-configuration controls with the final-close regressions.

## Runtime cost receipt

```json
{"artifact_commit":"f9749ed0014999f20c2c4ac42426599f04b3eaee","artifact_path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md","artifact_sha256":"38c0af2beb674386b9a8c5769f61d1499892285d56e8d21959a18a64b72b5c0f","coordination":{"handoffs":1,"launches":1,"provenance":"event-identities","retries":0,"waits":0},"events":[{"id":"launch:01a27629-d616-74d1-bbb1-1fa8918bbd48","kind":"launch"},{"id":"handoff:01a27629-d616-74d1-bbb1-1fa8918bbd48","kind":"handoff"}],"local":{"context_bytes":{"provenance":"four ordered bound originals","value":138863},"prompt_bytes":{"provenance":"native dispatch payload","value":41820},"wall_clock_seconds":{"provenance":"native admission through independent draft assembly","value":552}},"native":{},"schema":"runtime-cost-receipt-v1"}
```

## Handoff

- Source: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2048.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2010.md`
- Scope: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- State: partial
- Evidence: `f9749ed0014999f20c2c4ac42426599f04b3eaee`, `python3 tools/concurrent_test_run.py`, `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-qol9nbiq/measurement-5.json`, `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-qol9nbiq/measurement-7.json` and `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-qol9nbiq/measurement-8.json`
- Next: `/start-impl docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md IMPL-3 docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md` only if the host's committed observation and stall gate allow continuation.
