# Implementation Verification Report

**Delivery round:** 5 of 6
**Source:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2230.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md`

## Verification moment

- **Date:** 2026-12-14 22:56:51 CET
- **Branch:** claude/b14-swiftpm-guardian-and-gitlink-20261214
- **Commit:** `a86e3956fcb3fe49678877feece58c2bd0c87969` — docs: record B-14 round 5 implementation stage
- **Impl guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Implementation report:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2230.md`
- **Goal doc:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-goal.md`
- **First guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261214-1428.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md`
- **Attempted cards:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- **Source reports:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md`
- **Reviewer:** Codex (impl-verify skill), independent verification with final authority
- **Toolkit version:** 16.12.89
- **Reasoning tier applied:** IMPL-3 writer standard/promoted gpt-6.2-sol/medium per `.plumbrule/tmp.noindex/waves/b14-r5-w1/tier-resolution.json`. Independent verifier standard/promoted gpt-6.3-astra/high per D1-A in `docs/audits/operator-decisions-20261214-2140-b14-resume.md`. This applies to the retry. The package retains its default start profile.
- **Protected admission:** `resolved_model=gpt-6.3-astra`; `resolved_effort=high`; `expected_base=a86e3956fcb3fe49678877feece58c2bd0c87969`; `no_history_run_id=01a27686-ffdb-7761-916a-9f3764654303`; `execution_owner=01a27686-ffdb-7761-916a-9f3764654303`; `verdict_owner=01a27686-ffdb-7761-916a-9f3764654303`
- **Round evidence collection:** `/Users/botmateusz/workspaces/claude/claude-skills-b14/.plumbrule/tmp.noindex/b14-cycle/venv/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-b14 --guide docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md --wave 1 --admitted-head f444b62dc5ca2371c1054274c85a7ed7560fe525 --capture /Users/botmateusz/workspaces/claude/claude-skills-b14/.plumbrule/tmp.noindex/waves/b14-r5-w1/agent1-workstream-C-capture.json --capture /Users/botmateusz/workspaces/claude/claude-skills-b14/.plumbrule/tmp.noindex/waves/b14-r5-w1/capture-integration.json --cards IMPL-3 --integration-path tools/round_evidence.py --integration-path tests/test_wave_driver_2.py --integration-repair 'tools/round_evidence.py=Make cleanliness of explicitly materialized final-gate gitlinks independent of inherited Git ignore settings; integration owner under D1-A.' --integration-repair 'tests/test_wave_driver_2.py=Use exact per-gate argument comparison after the behavioural assertion census refused the membership form. Preserve both gate argument assertions.' --verification docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md --attempt-context /Users/botmateusz/workspaces/claude/claude-skills-b14/.plumbrule/tmp.noindex/b14-cycle/r5-attempt.json` exit 0 at `f444b62dc5ca2371c1054274c85a7ed7560fe525` per `.plumbrule/tmp.noindex/waves/b14-r5-w1/close-round/02-close.out`. All seven steps passed. I reran `tools/worker_terminal_record.py` against the wave manifest, terminal records and NUL inventory with shared authoritative attribution at base `a0d8aebf85806bcadf2204661571d8aa8addcd33`. Exit 0 returned the five-path writer and six-path integration receipts. The two publication paths complete the union in `/private/tmp/plumbrule-b14-verifier-r5.rv1Zsb/collection.json`. The admitted-state probe, launch preconditions and before-verifier preflight exited 0 at `a86e3956fcb3fe49678877feece58c2bd0c87969`.
- **Routing receipt:** Only `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03` was open in the package. Codex to Codex via `python3 tools/codex_thread.py --task-class verification`, protected v1 fresh-app-server-stdio. Preflight ready. Required and applied tier standard, promoted profile. Native execution and verdict owner `01a27686-ffdb-7761-916a-9f3764654303` admitted at 2026-12-14T21:48:10.060Z after three clean terminal writers. Expected, started and measured HEAD `a86e3956fcb3fe49678877feece58c2bd0c87969` in isolated CLEAN checkout `/Users/botmateusz/workspaces/claude/claude-skills-b14`. Git directory `/Users/botmateusz/workspaces/claude/claude-skills/.git/worktrees/claude-skills-b14`. HEAD and index agree on tree `e22e6eeaa906a56171e0dbe6628968be385dde68`. No staged, unstaged or untracked changes, recovery, escalation, fallback, delegation, constraint carrier or dependency overlay. Protocol SHA-256 `eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9` matched. After admission I verified byte counts, digests and Git blob equality, then read all four complete originals in order.
- **Cost vector:** prompt/context bytes: 41944 B dispatch and 137564 B of bound Markdown. One launch, one handoff, six protected readings, two probe batches, two labels read from one fresh host measurement. 520 seconds from admission to draft assembly. Native tokens and spend unavailable. Publication excluded.
- **Managed-probe capacity evidence:** max_live_owners=1, max_managed_bytes=1000000000, min_free_bytes=100000000. Serial 0 → 1 → 0 throughout. The managed evidence table gives estimates and observations for each allocation. No capacity refusals.
- **Managed-probe owner closeout:** All eight calls returned the same clean owner closeout. `{"owner":"verifier:4a177d52d25394f98683453ecb183972","path":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-a0c344f678d1aaa2ab3d645d28ee3cb6","lease_absent":true,"registration_absent":true,"path_absent":true,"resource_path":null,"resource_path_absent":true,"proof_error":null,"clean":true}`
- **Source-integrity evidence:** SHA-256 snapshots before the first reading and after the last control matched. They cover tracked and nonignored untracked paths, modes and bytes, staged entries and raw index, common and worktree configuration, refs, worktree administration, common top-level files, hooks, info and registered worktrees. Both gave `{"head": "a86e3956fcb3fe49678877feece58c2bd0c87969", "status": "", "tracked": "11940a1ec19ec7407ff59c34bc430737f90012a9324e7717726002cb919e6149", "untracked": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "index": "7a59dcf024839a0a5c5b6f879b79107814b7f056217a25da3eefc61f8c1f4b4c", "raw": "74200a715cc7c0f3b27332bce56145cfdd50e65f672e278a20f01552192fdb77", "config": "ac2c74bc2146828257dbab7e929e39fac2ec515cc3ae2b67992bd83d886fea27", "refs": "2819f6a438c94f2df24bdf7c258cafe92a05f04e5d5cb4415ce20472c683c374", "admin": "3b69d08b9c2feac7f9c1707570c8e3919d147d84f50fc48cd514989a127a0a6d", "common": "cd92ddad6db58d61b4aa136344820dcaaee185882518345b11eda24fe531aaf5", "worktrees": "99d870c8bd47b4a080182ec29e92f38c27f3306b9959d38212631b9ec27be405"}`.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills-b14 --assert-clean --json` via protected audit. `{"schema_version":1,"repository":"sha256:e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e","source_common_dir":"/Users/botmateusz/workspaces/claude/claude-skills/.git","managed_root":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e","timestamp":"2026-12-14T21:53:42.845751+00:00","rows":[],"managed_registered_count":0,"managed_path_count":0,"logical_bytes":0,"allocated_bytes":0,"allocated_byte_method":"st_blocks*512 when the filesystem exposes st_blocks","filesystem_caveat":"allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and hardlinks can make them differ from physical reclaim","unique_common_directory_count":0,"common_directories":[],"private_object_stores":[],"duplicate_owners":[],"registry_path_divergence":[],"violations":[]}`

## Protected independent admission

```json
{"admission_started_at":"2026-12-14T21:48:10.060Z","admitted_writer_rows":[{"final_head":"78ec03b9d0e055d46d5605ecf0235dda7e902736","joined_at":"2026-12-14T20:58:57.386765+00:00","owner":"01a2764e-286c-7e73-bff7-0a06131cf3d9","terminal_receipt":{"actual_changed_paths":["tests/test_codex_wave.py","tests/test_wave_driver.py","tests/test_wave_driver_2.py","tools/codex_wave.py","tools/wave_driver.py"],"cards":["IMPL-3"],"collector_status":"normal","expected_base":"a0d8aebf85806bcadf2204661571d8aa8addcd33","final_head":"78ec03b9d0e055d46d5605ecf0235dda7e902736","owner":"01a2764e-286c-7e73-bff7-0a06131cf3d9","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"a86e3956fcb3fe49678877feece58c2bd0c87969","joined_at":"2026-12-14T21:35:37.372697+00:00","owner":"orchestrator:b14-r5-implementation-publication","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20261214-1428-stages-20261214-1438.md","docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2230.md"],"cards":[],"collector_status":"normal","expected_base":"f444b62dc5ca2371c1054274c85a7ed7560fe525","final_head":"a86e3956fcb3fe49678877feece58c2bd0c87969","owner":"orchestrator:b14-r5-implementation-publication","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"f444b62dc5ca2371c1054274c85a7ed7560fe525","joined_at":"2026-12-14T21:18:14.597123+00:00","owner":"orchestrator:integration-w1-f444b62dc5ca","terminal_receipt":{"actual_changed_paths":["tests/test_codex_wave.py","tests/test_wave_driver.py","tests/test_wave_driver_2.py","tools/codex_wave.py","tools/round_evidence.py","tools/wave_driver.py"],"cards":[],"collector_status":"normal","expected_base":"a0d8aebf85806bcadf2204661571d8aa8addcd33","final_head":"f444b62dc5ca2371c1054274c85a7ed7560fe525","owner":"orchestrator:integration-w1-f444b62dc5ca","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"gpt-6.3-astra","admitted_writer_owners":["01a2764e-286c-7e73-bff7-0a06131cf3d9","orchestrator:b14-r5-implementation-publication","orchestrator:integration-w1-f444b62dc5ca"],"execution_owner":"01a27686-ffdb-7761-916a-9f3764654303","expected_base":"a86e3956fcb3fe49678877feece58c2bd0c87969","issued_at":"2026-12-14T21:48:10.060Z","no_history_run_id":"01a27686-ffdb-7761-916a-9f3764654303","verdict_owner":"01a27686-ffdb-7761-916a-9f3764654303"},"dispatch_payload_binding":{"envelope_sha256":"e49c11f80e1295f87ceba5864750402107f44a494319072075ec08cc0ef99b07","expected_base":"a86e3956fcb3fe49678877feece58c2bd0c87969","instruction_sha256":"7b467919f64399c8834dcd85491436cd0e0d87287a4945d938c5b921d2e3e56f","native_message":"opaque","payload_bytes":41944,"payload_encoding":"plaintext-utf8","payload_sha256":"1cceb474f754127170569d069e2ff466929a8ec3390f91fe723e742055f6edac","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":42318,"path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md","sha256":"6e356c1603c80012357fdd2c165b6a4410b788eae31fd163ca6829c300149b59"},{"bytes":20386,"path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2230.md","sha256":"af79f00343e06403f458d17c415aaa7d82ab5dc9c29e520660f5248a5f51834e"},{"bytes":18888,"path":"docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md","sha256":"eefa45247c19d12006e605a1da0f0b0b27de5b0d5d1461e4b128501e0781aa3c"},{"bytes":55972,"path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md","sha256":"97e968302fafd6cf98ca2a2fcab07cc968448198a41d43527c7dcdd4a3d0952e"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-b14"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"gpt-6.3-astra"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0, tests 7434/7434, fresh host measurement at `a86e3956fcb3fe49678877feece58c2bd0c87969` |
| quality gates | PASS | `/bin/bash /private/tmp/plumbrule-b14-same-head-r5.TmjBxm/full-gate.sh` exit 0, stages 11/11 after regression at `a86e3956fcb3fe49678877feece58c2bd0c87969` |
| holistic audit | PASS | `## Holistic audit` completed independent walk at `a86e3956fcb3fe49678877feece58c2bd0c87969` |

### Measurement ownership

The suite exercises the native sandbox. I checked the script against the published local block and read the complete 25,790 B log. The script uses full default depth, errexit and pipefail. Both independent reads returned exit 0 with identical output and native exit 0.

- `python3 -B tools/protected_gate_evidence.py read --context /private/tmp/plumbrule-b14-verifier-r5.rv1Zsb/context.json --admission /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-zk44pahw/admission.json --gate "full regression" --command '/bin/bash /private/tmp/plumbrule-b14-same-head-r5.TmjBxm/full-gate.sh' --python python3 --executable git --executable node --executable shellcheck --executable xargs --executable /bin/bash --env PLUMBRULE_PYTHON --executable /private/tmp/plumbrule-b14-same-head-r5.TmjBxm/full-gate.sh`
- `python3 -B tools/protected_gate_evidence.py read --context /private/tmp/plumbrule-b14-verifier-r5.rv1Zsb/context.json --admission /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-zk44pahw/admission.json --gate "quality gates" --command '/bin/bash /private/tmp/plumbrule-b14-same-head-r5.TmjBxm/full-gate.sh' --python python3 --executable git --executable node --executable shellcheck --executable xargs --executable /bin/bash --env PLUMBRULE_PYTHON --executable /private/tmp/plumbrule-b14-same-head-r5.TmjBxm/full-gate.sh`

The evidence-only producer `orchestrator:b14-r5-host-gate` measured 3,791 tracked inputs, SHA-256 `8e6c969ac2bd7134c443e959029de64b410b13191761c07dcbf27238869c2b59`. The host bound `/private/tmp/plumbrule-b14-same-head-r5.TmjBxm/full-gate.log` SHA-256 `01e5b9e4557046ff4c2aff0bee3537a31ab35c94c59dbb165d98cb5726d5b11c`, sibling `native-record.json` SHA-256 `32b63b852b729d7fb4e08fef0d920c275e5e71c07b6d536df3170d1b515e3092` and `full-gate.log.environment.json` SHA-256 `55b1dea7d2423850cdf1e6d70059ece0f6cef65bd602a4a692865c5f5a97eadf` after the implementation publication. The implementation report gives prose for its earlier run. I used that run only for comparison. The guide declares no acceptance sweep.

## Dashboard

**IMPL-3 passes.** Both final closes accepted the clean two-link checkout. They rejected all four exit-zero gate writes that ordinary Git status hid. No dirty run left a success record.

| Metric | Value |
|---|---|
| Total cards | 3, one re-measured |
| ✅ Implemented | 3 (100%), including two prior verified outcomes |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 16 cumulative, 5 walked |
| DoD points met | 16/16 cumulative (100%), 5/5 walked |
| Tests required | Two IMPL-3 scenarios in seven focused modules |
| Tests existing | 2/2 (100%) |
| Tests passing | 568/568 focused in the published suite |
| Falsifiability samples recorded | 1 of 1 walked cards, nine matches |
| Branch coverage (changed files) | 2930/3452 exits (84.9%) across three production files |
| Mutation score (changed files) | N/A, no configured mutation suite |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Three verified cards out of three. Outcome review remains separate.

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1` | not checked | Verified in round 2 at `cb6d899ad92648c4cacf569030b63b5e2ffdeb12`. No declared scope path changed since the preceding verification. |
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2` | not checked | Verified in round 2 at `cb6d899ad92648c4cacf569030b63b5e2ffdeb12`. No declared scope path changed since the preceding verification. |
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | verified | `a86e3956fcb3fe49678877feece58c2bd0c87969` — 5/5. OP-03 printed True. Protected measurement 7 exercised both final closes under simultaneous ignore settings. Measurement 8 confirmed pre-run refusal and literal selection. All 568 focused tests and nine independent reversals passed. |

## Verification chain

- Report under test: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2230.md`
- Previous verification-chain head: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md`
- New head: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2256.md`
- Attempted set: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- Re-measured set: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- Cumulative verified set: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`

Guide commit `4f93b4df8ee68de3438c7a0dff9ae4309fa2ca0d` precedes the previous verification at `f9749ed0014999f20c2c4ac42426599f04b3eaee`, published at `ebbb24ad3cbb1ad7f4863f568ae8f10c01e503ca`. D1-A at `fb88bda9c765f7e6720570affa04f7fd39cc12cd` permitted this one resumption and the shared status reader. The effective round bound is six and the stall window is three. The package identity agrees across guide, goal, parent and implementation report. The reserved base `a0d8aebf85806bcadf2204661571d8aa8addcd33` precedes writer `78ec03b9d0e055d46d5605ecf0235dda7e902736`, integration `f444b62dc5ca2371c1054274c85a7ed7560fe525`, report `7a2f8c0c26674fcaa1318c9e3b86db48e7c04bea` and the measured stage commit. The diff since the previous measurement touches no IMPL-1 or IMPL-2 scope file. The phase contract's `select_repair_cards` returned IMPL-3 on entry and the empty set with this outcome. No prior IV remains open.

## Probe results

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-b14 --ref a86e3956fcb3fe49678877feece58c2bd0c87969 --owner verifier:4a177d52d25394f98683453ecb183972 --spec b14-r5-PROBE-01.json --spec b14-r5-PROBE-02.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-2`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-b14/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-b14 --ref a86e3956fcb3fe49678877feece58c2bd0c87969 --owner verifier:4a177d52d25394f98683453ecb183972 --spec b14-r5-PROBE-03.json --spec b14-r5-PROBE-04.json --spec b14-r5-PROBE-05.json --spec b14-r5-PROBE-06.json --spec b14-r5-PROBE-07.json --spec b14-r5-PROBE-08.json --spec b14-r5-PROBE-09.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|
| `PROBE-01` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImFmdGVyID0gX2NsZWFuX2hlYWQocm9vdCkiLCJvbGQiOiJhZnRlciA9IF9jbGVhbl9oZWFkKHJvb3QsIGdpdGxpbmtzKSIsInRhcmdldCI6InRvb2xzL3JvdW5kX2V2aWRlbmNlLnB5In0` | `batch-1 --spec b14-r5-PROBE-01.json` | match | `test_close_round_final_gitlink_refuses_dirty_gate_with_inherited_count` |
| `PROBE-02` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/codex_wave.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IndhdmVfZHJpdmVyLnRhcmdldF9nYXRlX2FyZ3VtZW50cyhjbG9uZSwgbG9nLCB0YXJnZXRfZ2F0ZSkiLCJvbGQiOiJ3YXZlX2RyaXZlci50YXJnZXRfZ2F0ZV9hcmd1bWVudHMoY2xvbmUsIGxvZywgdGFyZ2V0X2dhdGUsIGdhdGVfb3ZlcmxheXMpIiwidGFyZ2V0IjoidG9vbHMvY29kZXhfd2F2ZS5weSJ9` | `batch-1 --spec b14-r5-PROBE-02.json` | match | `test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates` |
| `PROBE-03` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiooKSwiLCJvbGQiOiIqZ2F0ZV9naXRsaW5rX2NoZWNrX2FyZ3VtZW50cyhnYXRlX292ZXJsYXlzKSwiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-2 --spec b14-r5-PROBE-03.json` | match | `test_close_round_final_runs_the_official_gates_in_a_clean_clone_and_writes_the_readings` |
| `PROBE-04` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImNoZWNrb3V0IGNoYW5nZWQgKGV4aXQge3JldHVybmNvZGV9KSIsIm9sZCI6InRoZSBnYXRlIChleGl0IHtyZXR1cm5jb2RlfSkgY2hhbmdlZCB0aGUgY2hlY2tvdXQiLCJ0YXJnZXQiOiJ0b29scy9yb3VuZF9ldmlkZW5jZS5weSJ9` | `batch-2 --spec b14-r5-PROBE-04.json` | match | `test_close_round_final_gitlink_refuses_dirty_gate_with_inherited_parameters` |
| `PROBE-05` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIEZhbHNlOlxuICAgICAgICAgICAgY29udGludWUiLCJvbGQiOiJpZiByZWxhdGl2ZSBpbiBhZG1pdHRlZDpcbiAgICAgICAgICAgIGNvbnRpbnVlIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-2 --spec b14-r5-PROBE-05.json` | match | `test_exact_pins_with_optional_gitmodules_and_literal_nested_names` |
| `PROBE-06` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlwiZ2F0ZV9vdmVybGF5c1wiOiBbXSwiLCJvbGQiOiJcImdhdGVfb3ZlcmxheXNcIjogbGlzdChnYXRlX292ZXJsYXlzKSwiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-2 --spec b14-r5-PROBE-06.json` | match | `test_close_round_final_gitlink_accepts_clean_gate_with_inherited_count` |
| `PROBE-07` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImNhbm5vdCBpc29sYXRlIGludGVncmF0aW9uOiAiLCJvbGQiOiJjYW5ub3QgaXNvbGF0ZSBpbnRlZ3JhdGlvbiB3aXRoIHN0YWdlZCBvciB1bnJlbGF0ZWQgY2hlY2tvdXQgY2hhbmdlczogIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-2 --spec b14-r5-PROBE-07.json` | match | `test_close_round_final_gitlink_refuses_staged_pin` |
| `PROBE-08` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIEZhbHNlOlxuICAgICAgICAgICAgICAgIF9nYXRlX292ZXJsYXlfZ2l0KCIsIm9sZCI6ImlmIGludGVncmF0ZWRfaGVhZCAhPSBzb3VyY2VfaGVhZDpcbiAgICAgICAgICAgICAgICBfZ2F0ZV9vdmVybGF5X2dpdCgiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-2 --spec b14-r5-PROBE-08.json` | match | `test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host` |
| `PROBE-09` | `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgZGF0YSA9IGpzb24ubG9hZHMoc3RhZ2VkX2NhcHR1cmUucmVhZF90ZXh0KCkpXG4gICAgICAgIGRhdGFbXCJjb21taXR0ZWRcIl0gPSBGYWxzZVxuICAgICAgICBzdGFnZWRfY2FwdHVyZS53cml0ZV90ZXh0KGpzb24uZHVtcHMoZGF0YSkpXG4gICAgICAgIG9zLmxpbmsoc3RhZ2VkX2NhcHR1cmUsIGNhcHR1cmUpIiwib2xkIjoiICAgICAgICBvcy5saW5rKHN0YWdlZF9jYXB0dXJlLCBjYXB0dXJlKSIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `batch-2 --spec b14-r5-PROBE-09.json` | match | `test_close_round_final_gitlink_accepts_clean_gate_with_inherited_parameters` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|---|---|---|---|---|---|
| `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3` | 72 | 9 — S = ceil(sqrt(72)) = 9. Ordered singleton members W1588, C2005, W1092, W1593, U449, W1597, W1568, W1605, W1611. Pilots 01 and 02. | PROBE-01 through PROBE-09 above, one exact product mutation each. Planned and actual G/C/F = 9/9/0, 9 measured baselines, 0 inherited, 9 mutations, 18 actions. | Each observed singleton above matched the corresponding prediction below. All baselines collected one test with an empty failure set. | 9 byte-identical restorations, 9 resets, no failures or skips |

## Assertion inventory

I counted each assertion site once across the methods whose inputs or setup changed, including the shared script's five checks. This includes existing assertions reached by the new cases. The following lists are in file and line order.

- C, `tests/test_codex_wave.py`, final-close method (14) — 1997, 2000, 2005, 2006, 2007, 2014, 2016, 2017, 2023, 2024, 2028, 2029, 2030, 2031.
- U, `tests/test_wave_driver.py`, gate script and exact-pins test (5 + 9) — 398, 400, 401, 402, 405, 449, 456, 457, 458, 461, 462, 463, 467, 473.
- W, `tests/test_wave_driver_2.py`, official gates, delegate switch and shared final-close helper (15 + 1 + 28) — 1061, 1062, 1063, 1074, 1081, 1092, 1093, 1095, 1103, 1107, 1118, 1123, 1124, 1125, 1126, 1480, 1562, 1568, 1569, 1570, 1571, 1572, 1575, 1578, 1579, 1580, 1584, 1588, 1593, 1594, 1596, 1597, 1600, 1601, 1605, 1609, 1610, 1611, 1615, 1616, 1619, 1620, 1621, 1622.

| Probe | Assertion | Inner command | Predicted difference |
|---|---|---|---|
| `PROBE-01` | W1588 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_refuses_dirty_gate_with_inherited_count` | `test_close_round_final_gitlink_refuses_dirty_gate_with_inherited_count` |
| `PROBE-02` | C2005 | `python3 -m unittest tests.test_codex_wave.CodexWaveCloseTests.test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates` | `test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates` |
| `PROBE-03` | W1092 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_runs_the_official_gates_in_a_clean_clone_and_writes_the_readings` | `test_close_round_final_runs_the_official_gates_in_a_clean_clone_and_writes_the_readings` |
| `PROBE-04` | W1593 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_refuses_dirty_gate_with_inherited_parameters` | `test_close_round_final_gitlink_refuses_dirty_gate_with_inherited_parameters` |
| `PROBE-05` | U449 | `python3 -m unittest tests.test_wave_driver.GitlinkGateOverlayTests.test_exact_pins_with_optional_gitmodules_and_literal_nested_names` | `test_exact_pins_with_optional_gitmodules_and_literal_nested_names` |
| `PROBE-06` | W1597 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_accepts_clean_gate_with_inherited_count` | `test_close_round_final_gitlink_accepts_clean_gate_with_inherited_count` |
| `PROBE-07` | W1568 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_refuses_staged_pin` | `test_close_round_final_gitlink_refuses_staged_pin` |
| `PROBE-08` | W1605 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host` | `test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host` |
| `PROBE-09` | W1611 | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_gitlink_accepts_clean_gate_with_inherited_parameters` | `test_close_round_final_gitlink_accepts_clean_gate_with_inherited_parameters` |

I supplied new `spec_documents` through the protected helper. Each native record contains the exact generated bytes and SHA-256. No staged input, grouping or inherited baseline. The pilots removed selection from the post-run check and the Codex caller. Subsequent mutations dropped built-in propagation, changed the dirty-run diagnostic, disabled deduplication, removed result paths, changed staged-pin reporting, skipped integration promotion and marked a capture uncommitted. Each mutation was measured in isolation.

### Managed evidence

Paths are relative to `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-zk44pahw`. All readings used `python3 -c` in a disposable checkout at the verification commit. The native records retain full argv and results. The broker validated each reading and reported no source change. The estimator rounds blobs to 4,096 B and adds directories, symlink entries and targets, Git administration and generated specs. No checkout filters, encoding expansion, LFS or gitlinks affect this toolkit estimate. Allocation figures are diagnostic on copy-on-write storage.

| Record | Exit | Observation | Estimated logical / allocated B | Observed logical / allocated B | Free B | SHA-256 |
|---|---|---|---|---|---|---|
| `measurement-1.json` | 0 | OP-03 True | 111442223 / 120111104 | 0 → 111577139 / 0 → 119382016 | 308077568000 → 307955675136 | `d35088e8fc4d6e1088ad19765a32a2160fed31857415126c76fbdccd9cd3dd79` |
| `measurement-2.json` | 0 | OP-01 True True | 111442223 / 120111104 | 0 → 111577139 / 0 → 119382016 | 308075937792 → 307954720768 | `d26b0c10e27016c2da71d1bccf480917baf4803566ea78497515ca35873f9711` |
| `measurement-3.json` | 0 | OP-02 True True | 111442223 / 120111104 | 0 → 111577139 / 0 → 119382016 | 308075274240 → 307953041408 | `e3bc6ff219232e67de7c10867686adc080651c8e255fdfdf84402d17786d03c9` |
| `managed-probes-4.json` | 0 | 2 pilot matches | 111443153 / 120119296 | 0 → 111578133 / 0 → 119390208 | 308065234944 → 307943653376 | `a1841755ed349fd284c5254e7d0701b47ddcb825c078df223adf25341ece11c4` |
| `managed-probes-5.json` | 0 | 7 matches | 111445533 / 120139776 | 0 → 111580673 / 0 → 119410688 | 308054253568 → 307932545024 | `ff6fd4c167e3664ec6e7d169e8d5b38e10b185cecb1cff1d57bee275df59a102` |
| `measurement-6.json` | 1 | fixture quoting error | 111442223 / 120111104 | 0 → 111577139 / 0 → 119382016 | 308052766720 → 307931115520 | `3e4efd7f13d77693ed7dbaaf10ac54f6b33ea727054b68ebad03154014aba3d7` |
| `measurement-7.json` | 0 | 6 two-link closes | 111442223 / 120111104 | 0 → 111577139 / 0 → 119382016 | 308050313216 → 307928571904 | `31fe59933d786bd3c7a39f64592fa60ae6b54baa96ca66dc73cebaf6c4b73568` |
| `measurement-8.json` | 0 | scope and pre-run controls | 111442223 / 120111104 | 0 → 111577139 / 0 → 119382016 | 308049854464 → 307928186880 | `e384e710415105b1b57742737d034b0309eaa3eab8eaec0cfa7e7aaeb039369c` |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---|---|---|---|
| `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03` | `python3 -c "import pathlib as P,shutil,subprocess as S,sys,tempfile;d=P.Path(tempfile.mkdtemp(prefix='b14-op03-'));g=lambda c,*a:S.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout;sub=d/'sub';sub.mkdir();g(sub,'init','-q');g(sub,'config','user.email','t@t');g(sub,'config','user.name','t');(sub/'f').write_text('x');g(sub,'add','f');g(sub,'commit','-qm','s');r=d/'r';r.mkdir();g(r,'init','-q');g(r,'config','user.email','t@t');g(r,'config','user.name','t');g(r,'clone','-q',str(sub),str(r/'displayer'));g(r,'add','displayer');g(r,'commit','-qm','p');c=d/'c';g(d,'clone','-q','--shared',str(r),str(c));p=S.run([sys.executable,'-c','import pathlib as P,sys;sys.path.insert(0,\".\");from tools import wave_driver as W;r,c=P.Path(sys.argv[1]),P.Path(sys.argv[2]);W.apply_gate_overlays(r,c,W.validate_gate_overlays(r,[\"displayer\"]))',str(r),str(c)],capture_output=True,text=True);ok=p.returncode==0 and g(c,'status','--porcelain=v1','--untracked-files=all')=='' and (c/'displayer'/'f').is_file() and (c/'displayer'/'f').read_text()=='x';shutil.rmtree(d);print(ok)"` — from the toolkit root | `True` | `a86e3956fcb3fe49678877feece58c2bd0c87969` |

Measurements 2 and 3 repeated the OP-01 and OP-02 commands for the common-head regression check. Both printed `True True`. Their unchanged cards retain the original independent outcomes.

## Per-card verification

### IMPL-3 — Materialize requested gitlinks at the recorded commit for both final closes ✅

**Status:** Verified. Both routes measured the recorded commit despite newer or edited host bytes, then refused changes obscured by inherited Git configuration.

**DoD checklist**

- [x] The original OP-03 reading printed `True` in measurement 1. The clean shared clone contained the expected file without module metadata.
- [x] Exact stage-zero 160000 entries with and without metadata worked together. In measurement 7 each gate asserted clean initial status, file contents, recorded parent pins and detached nested HEADs before writing. Both callers rejected edits to either link despite the gate's exit 0.
- [x] `tools/wave_driver.py:6339–6463,6509–6596` classifies literal, NUL-separated index entries, checks a real local root and commit object, and compares the clone pin again. `tests/test_wave_driver.py:428–571` exercises both accepted shapes alongside an ignored environment, rejects unmerged stages, missing and blob IDs, ordinary tracked files and directories, prefixes, a child of a gitlink and unsafe source or destination paths. The original tracked-path refusal and named gitlink recovery survive.
- [x] Both final CLIs handled clean and writing gates while preserving the original index bytes, nested file contents and HEADs in the six integrated-host trials. The two consumer chains reached `cycle_complete` in the published suite. Neither launch target interface changed.
- [x] The seven focused modules passed in the full run. Wave driver contributed 217 and 211 tests, Codex wave 82, refusal census 26, consumer chain 30 and both layout cells one each. Lightweight contract (145) and class history (7) passed too.

**Tests and production trace**

The validator at `tools/wave_driver.py:6408` retains a typed pin through normalization. The applier rechecks it, creates a shared no-checkout clone and checks out the recorded revision detached. It verifies both the exact object ID and symbolic form. Only ordinary overlays receive a symlink and exclude rule. The local Git helper disables hooks, replacement objects, recursion and lazy fetch, with a 60-second timeout. The source classifier at 6199 separates nested worktree dirt from other changes. The integration step checks both pins again before promoting pending commits.

Wave close validates at 7989, forwards through 8338 and 5119, applies after the clone HEAD check at 8517 and supplies the selected paths to the full and quality gates at 8543 or to the target gate at 8589–8597. The test at `tests/test_wave_driver_2.py:1056–1126` observes both built-in argument lists through the stub gate and checks actual pinned file bytes. The target tests instead invoke the real gate runner. On failure it produces no evidence record to persist. The wave stops at the failed step.

Codex validates before integration, checks whether capture needs a clone and passes the overlays to final close at `tools/codex_wave.py:1374–1386,1427–1429,2136–2184`. Its `_close_final` checks the paths again, clones, applies and calls the same target builder at 2019–2035. A missing record raises `CODEX_WAVE_TARGET_GATE` before record publication and readings. A valid clean result proceeds to readings. Each test used a fresh final directory. Neither route queues a retry.

The extra arguments occur before the command separator. `tools/round_evidence.py:941–967,1076,1125,7742,7955` retains ordinary status, then checks all selected literal paths together with `--ignore-submodules=none` if ordinary status was clean. Both checks precede record emission. Omitting the paths after execution reproduced the count-transport regression in probe 01. Omitting them at the Codex caller reddened probe 02.

The two `wave-close-reach` cells at `tests/test_consumer_chain_e2e.py:464,477` retain the older provenance and OP-03. `tests/test_wave_close_reach_chain_e2e.py` and its `_2.py` counterpart check the failed earlier wave, repair, pinned read, preserved dirty host bytes, verification, outcome and terminal transition. These are fixture completions.

**Independent controls**

Measurement 7 used the existing disposable CLI fixtures with two distinct pins in each repository. The wave fixture substituted the real round-close and target evidence programs for its stubs. The Codex fixture called the CLI main function. I requested `gitlink with spaces` twice, once with a leading `./`, and `vendor/quoted [link]` once. The first nested host had advanced. The second had uncommitted changes and a module named `elsewhere` with `ignore = all`. Each command inherited all three settings together.

- `GIT_CONFIG_GLOBAL` pointed at a private file setting `diff.ignoreSubmodules=all`.
- `GIT_CONFIG_COUNT=1` supplied `diff.ignoreSubmodules=dirty`.
- `GIT_CONFIG_PARAMETERS` supplied `submodule.elsewhere.ignore=all`.

| Gate action | Ordinary status | Explicit status | Wave exit | Codex exit | Success record |
|---|---|---|---|---|---|
| Read both pins | empty | empty | 0 | 0 | both, exit 0 |
| Edit first tracked value | empty | M gitlink with spaces | 1 | 1 | neither |
| Edit second tracked value | empty | M vendor/quoted [link] | 1 | 1 | neither |

The two clean responses contained exactly the two paths in order. All four refusals reported that the gate exited 0 and changed the checkout. The tests at `tests/test_codex_wave.py:1930–2034` and `tests/test_wave_driver_2.py:1484–1660` also exercise the three transports separately. The initial independent fixture in measurement 6 compared a quoted porcelain path to a bare string. Its assertion stopped the gate with exit 1. I corrected the fixture to read NUL-delimited paths, then ran the full matrix in measurement 7. Only the corrected matrix supports the exit-zero conclusion.

Measurement 8 paired the literal bracketed path with `vendor/quoted l`. With only the latter dirty and hidden, the first path alone stayed clean. Selecting both caused a pre-run refusal identifying the latter before a log or record existed. An unrelated untracked file still caused rejection with and without selected links. The ignored environment and duplicate spelling added no check argument.

**Edge cases**

- An empty nested directory discovering its parent, an absent worktree, a symlink and a conflicted index refuse. Spaces and brackets remain literal.
- Missing and non-commit objects fail with the required revision and path. A changed pin fails before checkout. Planted bytes survive and a destination symlink cannot redirect a write.
- Duplicate paths materialize once. The two distinct pins must each supply the expected file. Earlier pending-writer, staged-pin, changed-pin and unrelated-dirt controls still pass. The pending case legitimately advances the parent while preserving the link entry.

**Architecture:** ✅ The overlay layer classifies pins, both callers forward them and the evidence producer owns the clean decision. D1-A covers the extra production file. The repeatable CLI option defaults to no extra checks. No service endpoint, dependency, persistent store or new module was added.

**Convention fit:** ✅ At the attempt base, `git grep` over tools and tests for `gate_gitlink_check_arguments`, `--check-gitlink`, `stage_gitlink_module`, `gitlink_gate_config` and `_use_real_round_close` → none for each. `--ignore-submodules=none` → existing source classifier at wave_driver:6207, which separates source changes across the entire tree. The new builder reuses GateGitlink and the gate reuses git(), RoundEvidenceError and the existing status path. Fixture helpers centralize module setup, temporary configuration and the delegate switch. Names describe their roles, literals are CLI syntax or test inputs, and the optional path list preserves existing callers.

## Holistic audit

### Consistency across cards — ✅

The change sits at the final gate boundary. No overlap with managed Swift child setup or guardian delivery. Both closes share one argument builder and status reader. The original three high-severity requirements have guide coverage. No downgrade or open carried IV.

### Regressions — ✅

The full host run completed 7,434 tests across 195 modules in 444.6 seconds. The implementation log at `f444b62dc5ca2371c1054274c85a7ed7560fe525` recorded the same total in 476.0 seconds. Both failing-record sets are empty. Both differential lanes report 11 modules with zero differential, held, stale or flaky records. The total rose by four since round 4 and by 35 since planning discovery at `fc4b29141d1c754260d572bb7e0ca21875d080a1`. The latter was a discovery count. The log provides module durations only. The 350 Swift/probe-related and 98 guardian-related cases passed. No separate whole-set acceptance command was declared.

### Missed aspects — ✅

BC-1 and BC-2 retain earlier verification and fresh structural readings. The isolated fixture boundaries remain in force. No live SDK or guardian claim follows. BC-3 passed the independent matrix and negative controls. BC-4 passed the local scope and budget checks. No skipped source item, separate product proposal, critical path or declared class sweep. Business outcome review remains with its independent owner.

### Implementation cleanliness — ✅

The diff from `a0d8aebf85806bcadf2204661571d8aa8addcd33` contains three production and three test files, the implementation report and stage register. No debug residue, unrelated migration, new dependency or weakened assertion. The integration repair replaced a membership check with exact argument lists. The absence of fresh implementation-side source inventories is disclosed in that report. This verifier measured its own before and after inventories.

The [Python Packaging User Guide](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/) describes flat layout with “configuration files and import packages are all in the top-level directory” (updated Nov 29, 2026, accessed 2026-12-14). The project runs its CLI from source. Its setuptools manifest packages tools under Python 3.12+, with markdown-it-py and PyYAML. No dependency lockfile was present. Git lists 60 tools, 88 references, 268 test files, 3,284 documentation files, one hook and 32 skill folders with two entries each except brain-memory with 12. The layout census flags tools and references by size and tests by name groups (210 direct files). The three diagnostics directories hold historical evidence. The declared structure keeps CLI and feature code in tools, shared procedures in references, Markdown data in docs and tests in the existing modules. No UI, build variant or new directory is involved.

### Quality metrics — ✅

The five combined coverage results in published order were 94%, 88%, 88%, 88% and 98%, above floors of 91%, 83%, 83%, 85% and 95%. Combined results for wave_driver, round_evidence and codex_wave agree with the implementation report at 89%, 88% and 88%. A supplementary read of the host's local `.coverage` with coverage 7.15.4 branch_stats gave 1,475/1,734, 1,253/1,462 and 202/256 covered exits respectively. The file SHA-256 was `d6371fe74263c8bd904aa46675a45f6e14e9d94ee732a7b7caeefa65cea1804a`. The bound host log independently supplies the combined values. There is no configured exhaustive mutation job. All nine targeted reversals matched.

Finding guard reported 2,127 findings, 1,923 cards, 79 open and 2,270 Git-visible artifacts at the measured commit. Formatting passed on 426 files, lint and shellcheck passed and mypy passed on 62 files. All 32 skill readings were warning-free. The largest measured 47,484 B against 48,000 B. Orchestration measured 4,414,199 B against 4,420,000 B, leaving 5,801 B. The delta since planning leaves skills, version, changelog and budget tool unchanged. No installation, merge to main, release, tag, push, consumer change or deployment occurred in this verification.

### Security & performance of new code — ✅

Only the validated gitlinks produce extra options. The status reader treats paths literally after the path separator. The target argv stays separate. At most one extra Git process per clean check covers the selected list, with no added retry loop. Existing gate process bounds still apply. The private configuration and nested repositories lived in disposable fixtures.

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep the explanation of why the fixture needs literal strings at the report write sites.","judgment":"legitimate-why","lines":10,"path":"tests/test_codex_wave.py","start":65},{"decision":"Keep the two plan readers visible so fixture edits still support the real declaration.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver.py","start":117},{"decision":"Keep the example distinguishing covered history from the gap after the last receipt.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver_2.py","start":5658},{"decision":"Keep the link between captured index bytes and the checked commit route.","judgment":"legitimate-why","lines":5,"path":"tools/codex_wave.py","start":1288},{"decision":"Keep the rationale for retaining even unused declarations and omitting the key when absent.","judgment":"legitimate-why","lines":6,"path":"tools/round_evidence.py","start":6115},{"decision":"Keep the rationale for checking a staged draft in scratch and handing back its digest.","judgment":"legitimate-why","lines":8,"path":"tools/wave_driver.py","start":194}],"judgments":[{"decision":"pass","evidence":"Ordinary Git status returned no rows after four nested writes in measurement 7. Querying the selected gitlinks explicitly exposed the exact changed path each time.","rule":"Think Before Coding","subject":"tools/round_evidence.py::_clean_head"},{"decision":"pass","evidence":"One list comprehension uses the existing GateGitlink classification for all three command builders. No path is classified again from argv text.","rule":"Simplicity First","subject":"tools/wave_driver.py::gate_gitlink_check_arguments"},{"decision":"pass","evidence":"The change forwards validated overlays to the common argument builder. Record parsing and the target command remain intact. Probe 02 detects the missing argument.","rule":"Surgical Changes","subject":"tools/codex_wave.py::_close_final"},{"decision":"pass","evidence":"The count and parameters cases check that a zero exit still causes refusal without a saved success. Probe 01 removes the post-run selection and reddens the count case.","rule":"Goal-Driven Execution","subject":"tests/test_wave_driver_2.py::_exercise_final_gitlink_gate"}],"measurement":{"base":"a0d8aebf85806bcadf2204661571d8aa8addcd33","changed_paths":[{"base":{"blob_oid":"9a13584aa0f59fb60243b3d63d607288896fe65b","bytes":2541,"sha256":"99f6fd638da31044d31de6334c4150b6a7b97f693c8feea88ff457918fa5ae67"},"head":{"blob_oid":"1eeafc316ba920a7dc5fc7b46dae03064fc23206","bytes":2764,"sha256":"1c97b98cea3bc181662c50fa85ee0e9a8e9ba765643f26899110366846aa01a5"},"old_path":"docs/cycle-state/review-cycle-delivery-20261214-1428-stages-20261214-1438.md","path":"docs/cycle-state/review-cycle-delivery-20261214-1428-stages-20261214-1438.md","status":"M"},{"base":null,"head":{"blob_oid":"84f94bd93b80136bb6f0740f02b69246c02f2062","bytes":20386,"sha256":"af79f00343e06403f458d17c415aaa7d82ab5dc9c29e520660f5248a5f51834e"},"old_path":null,"path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2230.md","status":"A"},{"base":{"blob_oid":"2f87f1c0c26e69e40ce094bcd35a1cf843622ad9","bytes":207528,"sha256":"19ff548e15b8562f62f7eae149822bc2e808445b91992340104fc59a5c1efcfa"},"head":{"blob_oid":"d05cac400c2f383854c6cde0239e8bbea848ce4a","bytes":208292,"sha256":"7c614ea195756aa7c5a9e9f560e8b4891860c1c411c10ab2f1bd6df7bd81748b"},"old_path":"tests/test_codex_wave.py","path":"tests/test_codex_wave.py","status":"M"},{"base":{"blob_oid":"00a409a1342a1dc0591a71e89a543aa51b92a2ed","bytes":337337,"sha256":"2935da561c40572ec8f34f35ed1384f680550bbe216360944c4fd35fce8dc3b7"},"head":{"blob_oid":"d7e3b275f7c67f87500807184291745452690b21","bytes":338170,"sha256":"27021e4c07ea0fade3bc82cc77241992d1b806e74b320168cd2f6c16f0eea8da"},"old_path":"tests/test_wave_driver.py","path":"tests/test_wave_driver.py","status":"M"},{"base":{"blob_oid":"704b74759dddf71ee6c63971e4d69859b8496682","bytes":410799,"sha256":"b49a65284f4cd2a5e8118c2d4f1fd1c2354bbe8d2db801100b052e55306d4da2"},"head":{"blob_oid":"36e583fff3c8b3c684705c485e5d801192f0a283","bytes":412719,"sha256":"9d4539b37755c45cafc8d1d6ebdeaadd243e0abfdd70c95ec0586b426b640c6f"},"old_path":"tests/test_wave_driver_2.py","path":"tests/test_wave_driver_2.py","status":"M"},{"base":{"blob_oid":"4ca10314be2555c4699462495f249e93b7e630d0","bytes":82070,"sha256":"0efb1eb0c1f8033236a97ad8d1b07b7bc5c94690e7779bd1250a7f56792bd3ce"},"head":{"blob_oid":"b1ac32d3ecbbb268ad47253d216e00c0f80d65cd","bytes":82107,"sha256":"30fabc3a10673006f8a459288f6e26db4d3b5fc01b72e19a318bf2caeea3c1fe"},"old_path":"tools/codex_wave.py","path":"tools/codex_wave.py","status":"M"},{"base":{"blob_oid":"af211b4212fd770c6d581577b44391a24b4e498c","bytes":328204,"sha256":"d8eff5749586ccf5a4891b75891d8766bbadb00f910a1ae522a369bf044dedac"},"head":{"blob_oid":"26bbe04c59bdfb81da4a4eac36ffd25541f3a7e8","bytes":328776,"sha256":"c9899230127b100d89ec696834f7005104fd6456d141791c52c4d58a27ce34c4"},"old_path":"tools/round_evidence.py","path":"tools/round_evidence.py","status":"M"},{"base":{"blob_oid":"6625ad3177d7e8b670a6de5441ba4ec200163cd7","bytes":503486,"sha256":"4be980e7398cb3b1b73b95654b16311f505673c05b619941f295dc6eb5760b1b"},"head":{"blob_oid":"714e31768dad5c7b3e847f43107d9438e04a8e8a","bytes":503894,"sha256":"564c7fb8392e56adc9bce4f3c94c93fc386e5d22c1bbf9a0e9a7a44eb5c6cf82"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"d05cac400c2f383854c6cde0239e8bbea848ce4a","bytes":208292,"sha256":"7c614ea195756aa7c5a9e9f560e8b4891860c1c411c10ab2f1bd6df7bd81748b"},"metrics":{"code_lines":4736,"comment_lines":74,"comment_to_code":"74/4736","longest_comment_block":{"end":74,"lines":10,"start":65},"parser":"python-tokenize"},"path":"tests/test_codex_wave.py","status":"M"},{"head":{"blob_oid":"d7e3b275f7c67f87500807184291745452690b21","bytes":338170,"sha256":"27021e4c07ea0fade3bc82cc77241992d1b806e74b320168cd2f6c16f0eea8da"},"metrics":{"code_lines":7659,"comment_lines":94,"comment_to_code":"94/7659","longest_comment_block":{"end":120,"lines":4,"start":117},"parser":"python-tokenize"},"path":"tests/test_wave_driver.py","status":"M"},{"head":{"blob_oid":"36e583fff3c8b3c684705c485e5d801192f0a283","bytes":412719,"sha256":"9d4539b37755c45cafc8d1d6ebdeaadd243e0abfdd70c95ec0586b426b640c6f"},"metrics":{"code_lines":9574,"comment_lines":83,"comment_to_code":"83/9574","longest_comment_block":{"end":5661,"lines":4,"start":5658},"parser":"python-tokenize"},"path":"tests/test_wave_driver_2.py","status":"M"},{"head":{"blob_oid":"b1ac32d3ecbbb268ad47253d216e00c0f80d65cd","bytes":82107,"sha256":"30fabc3a10673006f8a459288f6e26db4d3b5fc01b72e19a318bf2caeea3c1fe"},"metrics":{"code_lines":2113,"comment_lines":21,"comment_to_code":"21/2113","longest_comment_block":{"end":1292,"lines":5,"start":1288},"parser":"python-tokenize"},"path":"tools/codex_wave.py","status":"M"},{"head":{"blob_oid":"26bbe04c59bdfb81da4a4eac36ffd25541f3a7e8","bytes":328776,"sha256":"c9899230127b100d89ec696834f7005104fd6456d141791c52c4d58a27ce34c4"},"metrics":{"code_lines":7472,"comment_lines":167,"comment_to_code":"167/7472","longest_comment_block":{"end":6120,"lines":6,"start":6115},"parser":"python-tokenize"},"path":"tools/round_evidence.py","status":"M"},{"head":{"blob_oid":"714e31768dad5c7b3e847f43107d9438e04a8e8a","bytes":503894,"sha256":"564c7fb8392e56adc9bce4f3c94c93fc386e5d22c1bbf9a0e9a7a44eb5c6cf82"},"metrics":{"code_lines":11967,"comment_lines":205,"comment_to_code":"205/11967","longest_comment_block":{"end":201,"lines":8,"start":194},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"}],"head":"a86e3956fcb3fe49678877feece58c2bd0c87969","repository_distribution":{"longest_comment_block":{"count":288,"max":107,"median":"2/1","p90":11},"ratio":{"count":288,"max":"127/188","median":"12555/1250896","p90":"9/148"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

✅ **Implementation complete** — all three cards are cumulatively verified. The original OP-03 reading reached its target and both final closes rejected hidden edits. Nine mutation checks matched. All three global checks passed. There is no new target IV or repair set.

At the measured commit `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03` is the sole remaining package finding among 79 global open refs. On successful publication the expected change is one departure, no additions, zero target refs and 78 global open refs. The host must derive the actual observation and replay it. The single source still awaits fresh outcome review at the published chain head. This draft grants no cycle completion or release.

## Suggested CLAUDE.md Updates

### Pattern Clarifications

No standing change recommended. The tests now demonstrate how a clean ordinary status can coexist with a changed selected link.

## Runtime cost receipt

```json
{"artifact_commit":"a86e3956fcb3fe49678877feece58c2bd0c87969","artifact_path":"docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2256.md","artifact_sha256":"a3ac1148549631083eff703816583c0e5f24e5287414b1e04148a19693fd941b","coordination":{"handoffs":1,"launches":1,"provenance":"event-identities","retries":0,"waits":0},"events":[{"id":"launch:01a27686-ffdb-7761-916a-9f3764654303","kind":"launch"},{"id":"handoff:01a27686-ffdb-7761-916a-9f3764654303","kind":"handoff"}],"local":{"context_bytes":{"provenance":"four ordered bound Markdown originals","value":137564},"prompt_bytes":{"provenance":"native dispatch payload","value":41944},"wall_clock_seconds":{"provenance":"native admission through independent draft assembly","value":520}},"native":{},"schema":"runtime-cost-receipt-v1"}
```

## Handoff

- Source: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-impl-report-20261214-2230.md`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-verify-report-20261214-2113.md`
- Scope: `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-1`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-2`, `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md#IMPL-3`
- State: verified
- Evidence: `a86e3956fcb3fe49678877feece58c2bd0c87969`, `python3 tools/concurrent_test_run.py`, `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-zk44pahw/measurement-7.json` and `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/scratch/protected-verifier-zk44pahw/measurement-8.json`
- Next: none
