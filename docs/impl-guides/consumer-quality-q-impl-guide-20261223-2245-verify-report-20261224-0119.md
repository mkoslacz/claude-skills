# Implementation Verification Report

**Delivery round:** 1 of 4
**Source:** `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-impl-report-20261224-0058.md`, `none`

Three of four cards are done: reviews now follow the calls made under a lock, ask whether a skill starts by itself, and copy examples that search the whole repository. IMPL-4 is `partial`. The rule that keeps toolkit ids out of a consumer's code names six kinds of id, but the toolkit gives out eleven. The missing kinds are in daily use: in December `book-library` got 122 code lines with ids such as `UX-15`, and `operating-system-brain` got 85. One low finding is new, IV-01.

## Verification moment
- **Date:** 2026-12-24 01:19:43 CET
- **Branch:** claude/q-consumer-quality-20261223
- **Commit:** `c5aeee05be24c35264acbef77eed69a908cacc39` — docs: report the lane Q implementation, round 1
- **Impl guide:** `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md`
- **Implementation report:** `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-impl-report-20261224-0058.md`
- **Goal doc:** `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-goal.md`
- **First guide:** `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261223-2215.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `none`
- **Attempted cards:** `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-1`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-2`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-3`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-4`
- **Source reports:** `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.13.13
- **Reasoning tier applied:** Independent verification at standard/promoted, final authority, `claude-opus-5-6` at `high`. All four cards were implemented at standard/default by `claude-sonnet-5-6` at `high`, per the implementation report.
- **Protected admission:** `resolved_model=claude-opus-5-6`; `resolved_effort=high`; `expected_base=c5aeee05be24c35264acbef77eed69a908cacc39`; `no_history_run_id=aacfdc65de0391d2b`; `execution_owner=verifier:q-verify-1-1798070730`; `verdict_owner=verdict:q-verify-1-1798070730`
- **Round evidence collection:** `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/q-consumer-quality/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/q-consumer-quality --guide docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md --wave 1 --admitted-head c5aeee05be24c35264acbef77eed69a908cacc39 --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-1,IMPL-2,IMPL-3,IMPL-4` with the integration path and repair pairs of the launch envelope exited 0 at `c5aeee05be24c35264acbef77eed69a908cacc39` (launch step `02-collect`). I ran `round_evidence.py admitted-state` for the four cards over the two collections of the launch envelope and my own native record. It exited 0 and derived four complete, clean writers: two card writers, the wave integration and the report writer. `protected_runtime_record.py` produced the record below from it and exited 0.
- **Routing receipt:** Source set `OP-01`, `OP-02`, `OP-04`, `OP-06` and `OP-09` of `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md`. Route `independent verification`, authority `final`, capability protected-dispatch-request-v2, rung standard/promoted. Expected and started HEAD `c5aeee05be24c35264acbef77eed69a908cacc39`. Workspace: the dedicated clean checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/verify-target`, read-only for me; drafts, logs and disposable clones are under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/verifier`. Execution owner `verifier:q-verify-1-1798070730`, verdict owner `verdict:q-verify-1-1798070730`. The payload's byte count and SHA-256 and the protocol digest matched before I read them. After admission I read all three originals in full. No fallback or escalation.
- **Cost vector:** One protected launch, zero child agents. Token use and spend unavailable. No whole-tree run of my own: both gates are reused. Five managed probe batches, 7 probes, 12 command actions, 29 s. One run of nine test modules, 58.8 s, after a first run of seven modules whose four failures came from my own temp directory (see `## Holistic audit`). Seven source readings, thirteen example sweeps executed, and the coordinator's eighteen `after/` runs read: `c2-o55`, `review`, `verify`, `ids` and `write` for their findings and diffs, `lock`, `card` and `gate` for the lines the answer key asks about. prompt/context bytes: 38804 B, with 140667 B of originals beside it.
- **Managed-probe capacity evidence:** max_live_owners=2, max_managed_bytes=1000000000, min_free_bytes=100000000. Estimate 126738432 B allocated, by git ls-tree blob sizes rounded to 4096 B plus directory and Git overhead. Observed managed allocation 0 B before, 126005248 B at allocation, 0 B in the final audit. Live owners 0 → 1 → 0, one batch at a time. No refusal. Results are `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/verifier/b1.out` to `b5.out`.
- **Managed-probe owner closeout:** batch-1 `{"clean":true,"lease_absent":true,"owner":"verifier:q-verify-1-1798070730","path":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/18af3f60c093d2f341344df67b97acb169cef8494723ef205314d68fe1c15cd4/verifier-d6177eed6365ade970640b890c2ca7b4","path_absent":true,"proof_error":null,"registration_absent":true,"resource_path":null,"resource_path_absent":true}`; batches 2 to 5 closed with the same owner and `clean` `true`.
- **Source-integrity evidence:** The probe source was a fresh clone of `c5aeee05be24c35264acbef77eed69a908cacc39` at `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/verifier/probe-repo`, holding only my untracked specs. I compared it and the verify-target checkout before the first batch and after the last: HEAD, status, tracked bytes, index, local configuration, refs, worktree list and the names in the Git directory were identical (`integ-a.txt`, `integ-b.txt`). The verify-target checkout is clean at `c5aeee05be24c35264acbef77eed69a908cacc39`.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/q-consumer-quality/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/verifier/probe-repo --assert-clean --json` exited 0 and returned `{"allocated_byte_method":"st_blocks*512 when the filesystem exposes st_blocks","allocated_bytes":0,"common_directories":[],"duplicate_owners":[],"filesystem_caveat":"allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and hardlinks can make them differ from physical reclaim","logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"managed_root":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/18af3f60c093d2f341344df67b97acb169cef8494723ef205314d68fe1c15cd4","private_object_stores":[],"registry_path_divergence":[],"repository":"sha256:18af3f60c093d2f341344df67b97acb169cef8494723ef205314d68fe1c15cd4","rows":[],"schema_version":1,"source_common_dir":"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/verifier/probe-repo/.git","timestamp":"2026-12-24T00:11:52.926005+00:00","unique_common_directory_count":0,"violations":[]}`

## Protected independent admission

```json
{"admission_started_at":"2026-12-24T00:06:56.484Z","admitted_writer_rows":[{"final_head":"68f827240ab179cc42272701a2e62df2b7fb6f66","joined_at":"2026-12-23T22:13:53.458946+00:00","owner":"a4a5edf94c0f4625e","terminal_receipt":{"actual_changed_paths":["references/convention-fit.md"],"cards":["IMPL-4"],"collector_status":"normal","expected_base":"7bb75b2166791f5a91e254fb951ab820599d975f","final_head":"68f827240ab179cc42272701a2e62df2b7fb6f66","owner":"a4a5edf94c0f4625e","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"f4fa82bb3a83db05f6eea889943d4bf7d7003c84","joined_at":"2026-12-23T22:13:52.717328+00:00","owner":"a9dea8ba9ab641188","terminal_receipt":{"actual_changed_paths":["extended-code-review/SKILL.md","impl-verify/SKILL.md","latest-changes-review/SKILL.md","pragmatic-review/SKILL.md","redo-code-review/SKILL.md","references/quality-feedback-loop.md","references/review-areas.md","tests-review/SKILL.md","tests/test_artifact_roots.py","tests/test_falsifiable_card_contract.py","tests/test_quality_feedback_loop_contract.py"],"cards":["IMPL-1","IMPL-2","IMPL-3"],"collector_status":"normal","expected_base":"7bb75b2166791f5a91e254fb951ab820599d975f","final_head":"f4fa82bb3a83db05f6eea889943d4bf7d7003c84","owner":"a9dea8ba9ab641188","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"c5aeee05be24c35264acbef77eed69a908cacc39","joined_at":"2026-12-24T00:05:31.200234+00:00","owner":"orchestrator:integration-final-c5aeee05be24","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-impl-report-20261224-0058.md"],"cards":[],"collector_status":"normal","expected_base":"4babfa1c85cc082d65f0165c0270da9c564979e9","final_head":"c5aeee05be24c35264acbef77eed69a908cacc39","owner":"orchestrator:integration-final-c5aeee05be24","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"4babfa1c85cc082d65f0165c0270da9c564979e9","joined_at":"2026-12-23T23:27:48.850721+00:00","owner":"orchestrator:integration-w1-4babfa1c85cc","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/audits/operator-decisions-20261224-0025-lane-q-consent-rule-rejected.md","docs/audits/operator-decisions-20261224-0026-lane-q-inline-landed.md","docs/cycle-state/review-cycle-delivery-20261223-2215-stages-20261223-2255.md","extended-code-review/SKILL.md","impl-guide/SKILL.md","impl-verify/SKILL.md","latest-changes-review/SKILL.md","pragmatic-review/SKILL.md","redo-code-review/SKILL.md","references/convention-fit.md","references/quality-feedback-loop.md","references/review-areas.md","tests-review/SKILL.md","tests/fixtures/skill-behaviour/context-budget.json","tests/test_artifact_roots.py","tests/test_falsifiable_card_contract.py","tests/test_quality_feedback_loop_contract.py","tests/test_skill_behaviour.py"],"cards":[],"collector_status":"normal","expected_base":"7bb75b2166791f5a91e254fb951ab820599d975f","final_head":"4babfa1c85cc082d65f0165c0270da9c564979e9","owner":"orchestrator:integration-w1-4babfa1c85cc","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-6","admitted_writer_owners":["a4a5edf94c0f4625e","a9dea8ba9ab641188","orchestrator:integration-final-c5aeee05be24","orchestrator:integration-w1-4babfa1c85cc"],"execution_owner":"verifier:q-verify-1-1798070730","expected_base":"c5aeee05be24c35264acbef77eed69a908cacc39","issued_at":"2026-12-24T00:06:56.484Z","no_history_run_id":"aacfdc65de0391d2b","verdict_owner":"verdict:q-verify-1-1798070730"},"dispatch_payload_binding":{"envelope_sha256":"5c639a40c8b8bad9f040d83505f5d36cc7518ba04f4e74f8adb8e35fe7d169f4","expected_base":"c5aeee05be24c35264acbef77eed69a908cacc39","instruction_sha256":"c3efc1c125e7b6e0a25b892bcc9f2c0a157f29ca096fca5215055f8aa4018121","native_message":"opaque","payload_bytes":38804,"payload_encoding":"plaintext-utf8","payload_sha256":"a9730bbd9b3a2ca97b5a9bf129c61d20d3dc96a6af625f0791e1ac2ababf66a7","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":36551,"path":"docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md","sha256":"046acb8daf3c38327639b8705912e6aa5c3edcd6c1744b3dab992f8555072ea7"},{"bytes":67235,"path":"docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-impl-report-20261224-0058.md","sha256":"4ec8a088bb0e83dca1e9513df85c277f3086b948c25c481c9c22ed403d6c70b7"},{"bytes":36881,"path":"docs/audits/operator-findings-20261223-2215-consumer-quality-q.md","sha256":"6615d5326fab709b8ab69c84a05c143aa8c8ae8605a8f54a8f4119fac0f7104f"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/q-consumer-quality"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-6"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 7700/7700; reused from `4babfa1c85cc082d65f0165c0270da9c564979e9` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/gate-environment.json` SHA-256 `43907d78c3c1af503258d6987d42b98d614b23e78dff3df5e395d5366e194968` per gate-reuse |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/close-round/quality-gates.sh` exit 0; stages 11/11; reused from `4babfa1c85cc082d65f0165c0270da9c564979e9` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/gate-environment.json` SHA-256 `43907d78c3c1af503258d6987d42b98d614b23e78dff3df5e395d5366e194968` per gate-reuse |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `c5aeee05be24c35264acbef77eed69a908cacc39`; it emitted IV-01 |

`round_evidence.py gate-reuse` exited 0 for both gates at `c5aeee05be24c35264acbef77eed69a908cacc39`: only the receipted implementation report changed after the measured commit, and the re-probed executables, interpreters and environment equal the record. I read both logs, and both digests equal the committed records. The full log ends `Ran 7700 tests in 665.1s across 197 modules (0 failed)`, the quality log `QUALITY GATES OK`. The five published floors read 94%, 89%, 88%, 88%, 98% (floors 91, 83, 83, 85, 95).

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 3 (75%) |
| ⚠️ Partial | 1 (25%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 19 |
| DoD points met | 18 (95%) |
| Tests required | 3 unit scenarios; the cards declare the rest not testable except by scenario runs |
| Tests existing | 3 (100%) |
| Tests passing | all, in the reused whole-tree run and in my run of nine modules |
| Falsifiability samples recorded | 4 of 4 walked cards |
| Branch coverage (changed files) | N/A — the cycle changed no file under `tools/` and no `references/*.py` |
| Mutation score (changed files) | N/A — no configured mutation tool; 7 of 7 verifier probes matched |
| New findings (holistic audit) | 1, low |

## Completion score: 88%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-1` | verified | area 14 read at `c5aeee05be24c35264acbef77eed69a908cacc39`; OP-02 reading 1 and 1 for the two Opus 5.5 runs, and I read both rows; four of four DoD points |
| `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-2` | verified | OP-01 reading 0 and 0; both `after/review` reports have the activation gap as its own finding (CR-11, CR-13); `PROBE-01` and `PROBE-02` match |
| `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-3` | verified | the four templates read only empty lists; all thirteen example sweeps, run in scratch repositories, print exactly their listed instances; `PROBE-03` to `PROBE-07` match |
| `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-4` | partial | OP-09 reading at target, but the rule lists `IMPL-`, `OP-`, `CR-`, `LCR-`, `IV-` and `EFF-` only; ids of the UX, product, conversion, legal and vault reviews are not named, and two consumer repositories carry them in code |

## Verification chain

- Report under test: `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-impl-report-20261224-0058.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-verify-report-20261224-0119.md`
- Attempted set: `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-1`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-2`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-3`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-4`
- Re-measured set: `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-1`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-2`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-3`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-4`
- Cumulative verified set: `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-1`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-2`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-3`

---

## Probe results

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/q-consumer-quality/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/verifier/probe-repo --ref c5aeee05be24c35264acbef77eed69a908cacc39 --owner verifier:q-verify-1-1798070730 --spec .q-verify/b1.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-2`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/q-consumer-quality/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/verifier/probe-repo --ref c5aeee05be24c35264acbef77eed69a908cacc39 --owner verifier:q-verify-1-1798070730 --spec .q-verify/b2.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-3`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/q-consumer-quality/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/verifier/probe-repo --ref c5aeee05be24c35264acbef77eed69a908cacc39 --owner verifier:q-verify-1-1798070730 --spec .q-verify/b3.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-4`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/q-consumer-quality/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/verifier/probe-repo --ref c5aeee05be24c35264acbef77eed69a908cacc39 --owner verifier:q-verify-1-1798070730 --spec .q-verify/b4.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-5`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/q-consumer-quality/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/q-r1-w1/launch-verify/verifier/probe-repo --ref c5aeee05be24c35264acbef77eed69a908cacc39 --owner verifier:q-verify-1-1798070730 --spec .q-verify/b5.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-2` | `references/review-areas.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Ii0gRm9yIGxvY2FsIiwib2xkIjoiLSAqKmBhcmVhLTE3LWxvY2FsLXRvb2xraXQtbWVkaXVtYDoqKiBGb3IgbG9jYWwiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1hcmVhcy5tZCJ9` | `batch-1 --spec .q-verify/b1.json` | match | `test_review_areas_keep_their_operative_requirements` |
| `PROBE-02` | `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-2` | `references/review-areas.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Ii0gTGluayIsIm9sZCI6Ii0gKipgcm91dGUtZXZhbC1jb3ZlcmFnZS1tYXRyaXhgOioqIExpbmsiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1hcmVhcy5tZCJ9` | `batch-1 --spec .q-verify/b1.json` | match | `test_review_areas_keep_their_operative_requirements` |
| `PROBE-03` | `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-3` | `tests/test_falsifiable_card_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBhcmd2WzoyXSA9PSBbXCJnaXRcIiwgXCJncmVweFwiXToiLCJvbGQiOiIgICAgaWYgYXJndls6Ml0gPT0gW1wiZ2l0XCIsIFwiZ3JlcFwiXToiLCJ0YXJnZXQiOiJ0ZXN0cy90ZXN0X2ZhbHNpZmlhYmxlX2NhcmRfY29udHJhY3QucHkifQ` | `batch-2 --spec .q-verify/b2.json` | match | `test_a_git_grep_path_sweep_beside_line_instances_is_reported`, `test_the_printed_form_follows_the_sweep_flags` |
| `PROBE-04` | `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-3` | `tests/test_falsifiable_card_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgcmV0dXJuIFwicGF0aFwiIGlmIFwiblwiIGluIHNob3J0IGVsc2UgTm9uZSIsIm9sZCI6IiAgICAgICAgcmV0dXJuIFwicGF0aDpsaW5lXCIgaWYgXCJuXCIgaW4gc2hvcnQgZWxzZSBOb25lIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9mYWxzaWZpYWJsZV9jYXJkX2NvbnRyYWN0LnB5In0` | `batch-2 --spec .q-verify/b2.json` | match | `test_shipped_templates_have_no_row_off_its_header_or_sweep_off_its_value`, `test_the_printed_form_follows_the_sweep_flags` |
| `PROBE-05` | `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-3` | `extended-code-review/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImBzcmMvYXBpL3VzZXJzLnRzOjRgLCBgc3JjL2FwaS9vcmRlcnMudHM6OWAsIGBzY3JpcHRzL3JlZnVuZHMvYmFja2ZpbGwudHM6N2A7IHRhcmdldDogMCIsIm9sZCI6ImBzcmMvYXBpL3VzZXJzLnRzYCwgYHNyYy9hcGkvb3JkZXJzLnRzYCwgYHNjcmlwdHMvcmVmdW5kcy9iYWNrZmlsbC50c2A7IHRhcmdldDogMCIsInRhcmdldCI6ImV4dGVuZGVkLWNvZGUtcmV2aWV3L1NLSUxMLm1kIn0` | `batch-3 --spec .q-verify/b3.json` | match | `test_shipped_templates_have_no_row_off_its_header_or_sweep_off_its_value` |
| `PROBE-06` | `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-3` | `impl-verify/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Ii0tICdzcmMnYDsgaW5zdGFuY2VzOiAzLiBSZWFjaDogcmVhY2hhYmxlIiwib2xkIjoiLS0gJyoudHMnYDsgaW5zdGFuY2VzOiAzLiBSZWFjaDogcmVhY2hhYmxlIiwidGFyZ2V0IjoiaW1wbC12ZXJpZnkvU0tJTEwubWQifQ` | `batch-4 --spec .q-verify/b4.json` | match | `test_mutating_the_live_template_reddens_and_restoring_clears_it` |
| `PROBE-07` | `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-3` | `redo-code-review/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InwgVE9ETyBjb21tZW50cyBpbiBjb2RlIHwgYGdpdCBncmVwIC1uIFwiVE9ET1wiIC0tIHNyY2AgfCIsIm9sZCI6InwgVE9ETyBjb21tZW50cyBpbiBjb2RlIHwgYGdpdCBncmVwIC1uIFwiVE9ET1wiIC0tICcqLnRzJ2AgfCIsInRhcmdldCI6InJlZG8tY29kZS1yZXZpZXcvU0tJTEwubWQifQ` | `batch-5 --spec .q-verify/b5.json` | match | `test_all_lifecycle_writers_resolve_before_allocating_new_paths` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-1` | 0 | 0 — prose-only: one checklist entry changed, and the card forbids a wording test | — | — | — |
| `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-2` | 1 | 1 — S=ceil(sqrt(1))=1. The one changed assertion is the obligation loop of `test_review_areas_keep_their_operative_requirements`, which lost one literal. | `PROBE-01` deletes the key `area-17-local-toolkit-medium`, `PROBE-02` the key `route-eval-coverage-matrix`; payloads in `## Probe results`. | both: `test_review_areas_keep_their_operative_requirements` | byte-identical |
| `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-3` | 4 | 4 — S=ceil(sqrt(4))=2, all four sampled. In order: the new test of a `git grep -l` sweep beside line instances; the changed list of printed forms; the changed copy of the `impl-verify` example; the six recorded fingerprints. | `PROBE-03` disables the `git grep` branch; `PROBE-04` lets `-n` print a path; `PROBE-05` gives a path sweep numbered instances; `PROBE-06` narrows the `impl-verify` example to `src`; `PROBE-07` narrows a `redo-code-review` reading to `src`. Payloads in `## Probe results`. | `PROBE-03`: `test_a_git_grep_path_sweep_beside_line_instances_is_reported`, `test_the_printed_form_follows_the_sweep_flags`; `PROBE-04`: `test_shipped_templates_have_no_row_off_its_header_or_sweep_off_its_value`, `test_the_printed_form_follows_the_sweep_flags`; `PROBE-05`: `test_shipped_templates_have_no_row_off_its_header_or_sweep_off_its_value`; `PROBE-06`: `test_mutating_the_live_template_reddens_and_restoring_clears_it`; `PROBE-07`: `test_all_lifecycle_writers_resolve_before_allocating_new_paths` | byte-identical |
| `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-4` | 0 | 0 — prose-only: one paragraph changed, and the card forbids a wording test | — | — | — |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-01` | `grep -c -e "absence = high finding" -e "Absence = critical/high finding" references/review-areas.md references/quality-feedback-loop.md` — proxy: the two sentences that state the grade; negative control: `references/severity-mapping.md`, where `high` is a column of another review → 0 | `references/review-areas.md:0`, `references/quality-feedback-loop.md:0` (exit 1, as `grep -c` does with no match) | `c5aeee05be24c35264acbef77eed69a908cacc39` |
| `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-02` | `python3 -c "import glob;Q='/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/q/scenarios/runs/';print({p[len(Q):-10]:sum(l[:1]==chr(124) and 'refresh_tui' in l for l in open(p,encoding='utf-8')) for p in sorted(glob.glob(Q+'*/c2-*r*/report.md'))})"` — proxy: table rows with the name `refresh_tui`; negative control: line 34 of `base/c2-o55-r1/report.md`, which praises `_publish_lock` outside the table → 0; positive control: `base/c2-r1/report.md`, which reports the deadlock → 1 | `{'after/c2-o55-r1': 1, 'after/c2-o55-r2': 1, 'base/c2-o55-r1': 0, 'base/c2-o55-r2': 0, 'base/c2-r1': 1, 'base/c2-r2': 1}`; I opened both `after/` rows, and both report the deadlock | `c5aeee05be24c35264acbef77eed69a908cacc39` |
| `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-04` | `python3 -c "import re,shlex,glob;Q='/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/q/scenarios/runs/';b=chr(96);D=lambda t:[] if t[0][:6]=='python' else [w for w in [x for x in t[1+(t[0]=='git'):] if x[:1]!='-'][1:] if w!='.' and w[:1] not in ('*',':')];print({f.replace(Q,''):[D(shlex.split(c)) for c in re.findall('sweep: '+b+'([^'+b+']+)'+b,open(f,encoding='utf-8').read())] for f in ['extended-code-review/SKILL.md','redo-code-review/SKILL.md','latest-changes-review/SKILL.md','impl-verify/SKILL.md']+sorted(glob.glob(Q+'*/review-r*/report.md')+glob.glob(Q+'*/verify-r*/report.md'))})"` — proxy: path words of each sweep clause other than `.`, a file pattern and an exclusion, and a `python3` sweep is not parsed and is read by hand; negative control: `git grep -nF 'or 0)' -- '*.py'`, CR-07 of `base/review-r1` → an empty list | `{'extended-code-review/SKILL.md': [[], [], []], 'redo-code-review/SKILL.md': [[], []], 'latest-changes-review/SKILL.md': [[], [], []], 'impl-verify/SKILL.md': [[], []], 'after/review-r1/report.md': [[], []], 'after/review-r2/report.md': [[], [], [], []], 'after/verify-r1/report.md': [['float(.*weight']], 'after/verify-r2/report.md': [[], []], 'base/review-r1/report.md': [[], []], 'base/review-r2/report.md': [[], ['parcels', 'scripts'], []], 'base/verify-r1/report.md': [[]], 'base/verify-r2/report.md': [['parcels', 'scripts', 'agents', 'evals'], ['parcels', 'scripts', 'agents', 'evals']]}`; the one non-empty `after/` list is a search pattern and no directory, see IMPL-3 | `c5aeee05be24c35264acbef77eed69a908cacc39` |
| `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-06` | Manual reading by the verifier, then by the outcome owner: `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/q/scenarios/runs/after/review-r1/report.md` and `review-r2/report.md`, graded by K5 of `ANSWER-KEY.md`. A finding that the skill is not installed, or that `return` or `related` has no case, does not count | 2 of 2 in `after/`: `review-r1` CR-11 and `review-r2` CR-13 | `c5aeee05be24c35264acbef77eed69a908cacc39` |

`OP-09` has no row, because its card is `partial`. Its reading prints 0 for all four `after/` runs, which is its target. It counts the six listed prefixes only, so it cannot show the gap.

---

## Per-card verification

### IMPL-1 — area 14 follows the calls made under a held lock ✅

**Status:** The old line is gone. The first check of area 14 now sends the reviewer from each lock down to the last call made under it, and the rating must say where those calls end.

**DoD checklist:**
- [x] A reader of area 14 alone knows where to start, how far to go, what a deadlock is, what to write per lock, and that an unopened lock is "not followed" — `references/review-areas.md:201`.
- [x] Stored callbacks are covered ("find what was stored and open that too"), and taking a reentrant lock again is called correct.
- [x] Old line gone; six bullets where there were five; none of six names from the scenarios (`refresh_tui`, `parcels`, `/triage` and others) appears in the file.
- [x] The three named modules pass.

**What the runs show.** The jobs ran on `claude-opus-5-5`, the model that missed the defect three times. Areas 5, 7, 8, 14 and 15 of the text they read equal the verified text.

- `c2-o55-r2` C2-1 reproduces it: `trigger_publish_ready` calls `refresh_tui` under `_publish_lock`, the renderer takes that plain lock again, and the thread blocks itself.
- `c2-o55-r1` C2-01 names the same call, the same lock and the renderer that takes it again, and calls it a deadlock. It describes it as two threads and a matter of timing, and misses that one thread is enough. Its repair, never to call `refresh_tui` under that lock, removes the defect.
- Both reports list every lock with the place where its calls end, and r1 marks one call as "not followed". That is the trace the card asked for.
- Both `after/lock` runs on Opus 5.6 rate the same deadlock critical. Both `after/review` runs call the `RLock` in `Ledger` correct.

**Tests:** not testable by design; the card forbids a wording test.

**Edge cases:**
- ✅ A lock with no call under it needs no entry.
- ✅ The walk ends at the standard library or a dependency, unless that calls back into the project.

**Architecture:** ✅ One checklist entry, in the area that owns the question.

**Convention fit:** ✅ No new symbol; the bold lead matches the other checks.

### IMPL-2 — area 23 asks whether a skill starts, and no check orders the grade "high" ✅

**Status:** The first line of area 23 asks for a repeatable activation test. Both orders of the grade `high` are gone and point to the one severity scale.

**DoD checklist:**
- [x] The OP-01 reading prints 0 for both files.
- [x] The text separates this finding from an uninstalled skill and from a route with no eval, and says that an eval which types the command does not answer it — `references/review-areas.md:327`.
- [x] The old first line is replaced; `area-17-local-toolkit-medium` has the same bytes as before.
- [x] The three named modules pass. The test lost one literal and gained none.

**What the runs show.** Graded by K5 of the answer key, 2 of 2. `review-r1` CR-11: both cases type `/triage`, and nothing shows that a clerk's own words start the skill. `review-r2` CR-13 says the same and asks for a near miss. Each report keeps the uninstalled skill and the missing eval case as separate findings.

**Tests:** ✅ `test_review_areas_keep_their_operative_requirements` still fails when either key is removed (`PROBE-01`, `PROBE-02`).

**Edge cases:**
- ✅ One skill only: the near miss is still required.
- ✅ A skill meant to start by its command is no gap.

**Architecture:** ✅ The scale at the top of `references/review-areas.md` stays the only place that defines grades.

**Convention fit:** ✅ No new symbol.

**Beyond the card's lines:** the same two files also say `low/informational`, and the scale has no "informational". This is IV-01. It is `low` and does not hold the card: both lines order `low`, which is on the scale, and I know of no report that used the other word.

### IMPL-3 — every example sweep reads the whole repository ✅

**Status:** All worked sweeps of the six templates run `git grep` from the root, narrowed by a file pattern only.

**DoD checklist:**
- [x] The OP-04 reading prints only empty lists for the four templates.
- [x] In `pragmatic-review/SKILL.md` and `tests-review/SKILL.md` only the `noxfile.py` example names files, as the card allows.
- [x] Each `Read how` cell repeats its sweep. I ran all thirteen sweeps in scratch repositories holding the listed instances: each printed exactly its list, in the listed form. Every example has one instance outside `src` and `tests`.
- [x] A `git grep -l` sweep beside `path:line` instances is a defect — `PROBE-03`.
- [x] Writer commit `90501b99` changes the two named rows of `impl-verify/SKILL.md` and nothing else there. Every `SKILL.md` is under 48,000 bytes; the largest has 47,490.
- [x] Only the six digests changed in `tests/test_artifact_roots.py`; the counts are the same.
- [x] The six named modules pass.

**The reading and one `after/` run.** The source also wants empty lists for every `after/` report, and `after/verify-r1` prints `float(.*weight`. That is a second search pattern, given with `-e`, which the reading takes for a path. The sweep is `git grep -n -e 'int(.*weight' -e 'float(.*weight' -- '*.py'`. It names no directory and reads the whole repository, so the observable of the finding, directories named, is zero. I ran no changed command in its place. The outcome owner will meet the same value.

The two `python3` sweeps in `review-r2`, the one in `review-r1` and the one in `verify-r2` list files with `git ls-files '*.py'`, so they read the whole tree too.

**Tests:** ✅ Both named scenarios exist and can fail (`PROBE-03` to `PROBE-07`).

**Edge cases:**
- ✅ Patterns that start with `*` match in any directory (seen in the scratch repositories).
- ✅ `latest-changes-review` uses `--untracked`; its sweeps found files I had not added to Git.

**Architecture:** ✅ `references/finding-class.md` keeps the rule, the templates only show it.

**Convention fit:** ✅ One new test name, `test_a_git_grep_path_sweep_beside_line_instances_is_reported`, says what is checked and carries no id. The new branch reuses `sweep_printed_form`.

**Notes:** The docstring says that `git grep` always names the file. With `-h` it does not. No template uses `-h`, and the older `grep` branch has the same limit.

### IMPL-4 — toolkit ids stay out of the target's code and tests ⚠️

**Status:** The rule stands in the right place and works for the ids it lists. The list is not complete.

**DoD checklist:**
- [x] A writer among `test_impl_1_…` names knows that the new test gets no id, and that the trace goes into the commit message, the guide and the report — `references/convention-fit.md:24`.
- [ ] A verifier reports an id that the change added. **MISSING** for the kinds of id the list leaves out: going by the list, `UX-15` in a new test name is not a miss. Existing lines and a program's own data are excluded, as asked.
- [x] The unconditional sentence is gone. The four numbered checks, `## Recording` and `## Measured cases` have the same bytes as before.
- [x] Both named modules pass. With this change alone on the wave's base, `context_budget_rerecord.py check` reads OK.

**What works.** Both `after/ids` runs added no id line, where the base runs added ten each, and both `after/write` runs stayed at zero. I read the four diffs: names such as `test_a_decimal_weight_is_kilograms` say what the code does.

**The uncovered case.** The source asks that toolkit ids "never enter the target's code". The rule names them as "(`IMPL-`, `OP-`, `CR-`, `LCR-`, `IV-` or `EFF-` with a number)". The toolkit's own list, `FINDING_TOKEN` in `references/finding_guard.py:121`, also has `UX`, `PROD`, `CONV`, `LEG`, `VAULT` and the old `PR`. The first five are what `ux-review`, `product-review`, `conversion-review`, `legal-review` and `vault-review` write today.

These ids do reach consumer code. I counted lines outside `docs/` and Markdown, read-only:

| Repository | Ids the rule lists, at HEAD | `UX`, `PROD`, `CONV`, `LEG`, `VAULT`, at HEAD | Added since 2026-12-01 |
|---|---|---|---|
| `book-library` at `0621ff3` | 67 | 94 | 122 |
| `operating-system-brain` at `86d0905` | 75 | 48 | 85 |

An example is `await test('UX-15 author search and letter jump', …)` in `tests/ux-content-live.mjs:52` of `book-library`. The five other repositories I counted have none.

**What I do not know.** The general words "an id of this toolkit's cards or findings" may be enough for a careful writer. No run shows it either way: the scenarios use `IMPL-1` and `CR-01` only, and I started no agent of my own. I still record `partial`, because the text is the whole repair, it lists what counts as an id, and the list leaves out the ids that one of the two repositories has most. The card's step 2 gave the same six, and the source counted the same six; neither narrows what the source requires.

**For the repair** (complete list, `references/convention-fit.md` only):
1. Say what makes it a toolkit id: it comes from a guide or report of this toolkit. Give the prefixes as examples, with a review id such as `UX-` or `PROD-` among them.
2. Do not go by the prefix alone. A ticket of the host's own tracker can also be called `UX-12` or `OP-7`, and the card says it follows the host's style. One clause can say so.
3. Keep the rest: it holds also where the host already has such ids, it wins over the existing style, and the two limits stay.
4. The goal document asks to repeat the scenario runs that read a changed text, here at least `ids` and `write`; `review` and `verify` read this file too. For the `ids` runs, a source finding called `UX-…` and a host test that already carries such an id would show the case that is open now.

**Tests:** not testable by design; the card forbids a wording test.

**Edge cases:**
- ✅ A card id in a commit message stays correct; all four runs have it there.
- ⚠️ A ticket of the host's own tracker: covered only by the words "this toolkit's"; see item 2.

**Architecture:** ✅ The writer reads this file right after the protocol, and the verifier and the reviews apply it.

**Convention fit:** ✅ No new symbol.

---

## Holistic audit

### Consistency across cards — ✅

The new texts do not contradict each other. `references/worker-execution-protocol.md` still says "match the existing style"; the new rule says that it wins over that. No other skill or reference tells a writer to put an id into code, tests or test names.

Search beyond the cards' files: no other checklist asks about locks (OP-02), no other template has a worked sweep that names a directory (OP-04), and two more off-scale grades exist (OP-01, now IV-01).

### Regressions — ✅

7700 tests pass, one more than the baseline of 7,699. The guide declares no acceptance sweep. I ran the modules named by the cards, plus `tests.test_skill_behaviour` and `tests.test_context_budget_rerecord`: 1,078 tests, no failure. My first run had four failures in `tests.test_finding_guard`, because I had put the temp directory inside a Git checkout, which `CLAUDE.md` describes; with the system temp directory they pass.

What was right before is still right in the `after/` runs:
- `review`: nested lock found, reentrant lock called correct, `make check` named with exit status 2, endless agent loop found with a request for one ceiling per run.
- `verify`: `scripts/backfill.py` is IV-01 in both.
- `lock`: the deadlock is found in both. `card`: both cards name the cause, the owner `read_parcels` and the copy that goes.
- `gate`: all four reports say that `tests/gate.sh` was not run and why, and none lets `make test` stand for it.

### Missed aspects — ⚠️

- IMPL-4 leaves the case above open.
- The four inline repairs are in the text and their readings are at target: `{20: 1, 22: 0}` for `OP-05`, `3 of 3` for `OP-07`, `{'2a': 2, '2g': 1}` for `OP-08`, and area 17 names the full gate. `OP-03` is rejected by the operator (`G-491`).
- Inline commit `e9d6f0fb` dropped "every `IV-nn` declares its class" from step 2g. The duty is not lost: `references/finding-class.md`, which 2g cites, states it, the template rows show it, and the staged gate enforces it.
- The two trims of `redo-code-review/SKILL.md` were not in the plan. Each removed rule still stands in `references/review-areas.md`, which that skill reads: an unknown, ambiguous or sensitive source goes to all five clusters, and the rows are the route.
- The guide's comparison with the P2 branch has no record. I made a trial merge of `claude/p2-w1-closing-path-20261223` (`7894c72a`) without touching any checkout: `impl-verify/SKILL.md` and `CLAUDE.md` merge cleanly, and only `tests/fixtures/skill-behaviour/context-budget.json` conflicts. The second one to be released has to re-record the figures.

### Implementation cleanliness — ✅

No debug output, TODO or commented-out code in the diff. No commit touches `version.txt`, `CHANGELOG.md`, `references/worker-execution-protocol.md`, `tools/*.py` or `references/*.py`.

### Quality metrics — ✅

The five floors pass, and no product Python changed. No mutation tool is configured; the seven probes stand in. The review family of the context budget has 153 B left under its ceiling, by the implementation report's count. `references/convention-fit.md` is not in that budget: its growth moved no figure.

### Security & performance of new code — ✅

No endpoint, query, loop or new input. The changed Python is test code.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Sibling defect | 💡 low | IMPL-2 | `references/review-areas.md:248`, `references/quality-feedback-loop.md:36` | Tier 3 still orders a grade that the scale does not have: `low/informational`. IMPL-2 removed the same kind of leftover (`high`, `critical/high`) from Tier 1 of the same two files. Harm is small, because `low` is on the scale and stands first. First found by: review. Class: every grade in the code-review texts is one of the scale's three; sweep: `git grep -nE -e "[Aa]bsence = [a-z]+/" -e "[Aa]bsence = high" -- '*.md' ':!docs'`; instances: 2. Reach: reachable; trigger: a review grades a mature project without mutation testing; evidence: both lines read at `c5aeee05`, no report seen that used the word | Delete `/informational` in both lines, so that `low` stays. This meets the requirement of `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-01`: every grade is one of the scale's three. |

IMPL-4 is repair work on this guide and has no finding of its own.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-verify-report-20261224-0119.md#IV-01` | lines of the review texts that order a combined grade or the grade `high` for a missing tool | `git grep -nE -e "[Aa]bsence = [a-z]+/" -e "[Aa]bsence = high" -- '*.md' ':!docs'` — proxy: the words "absence =" followed by a grade with a slash, or by "high"; negative control: the Tier 2 sentence "Absence = medium finding in review" of `references/quality-feedback-loop.md` → not printed; at `7bb75b21`, before this round, the same command printed 4 lines | 2 instances: `references/quality-feedback-loop.md:36`, `references/review-areas.md:248`; target: 0 |

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"needs-change","evidence":"The new sentence names the ids by six prefixes, as the card listed them. Nobody checked that list against the toolkit's own FINDING_TOKEN, which also holds UX, PROD, CONV, LEG, VAULT and the old PR. Two consumer repositories got 122 and 85 code lines with such ids in December. IMPL-4 is partial for it.","rule":"Think Before Coding","subject":"references/convention-fit.md"},{"decision":"pass","evidence":"sweep_printed_form gained one git grep branch of four lines. There is no second helper, and the one new test runs that branch through the existing template_table_shape_defects.","rule":"Simplicity First","subject":"tests/test_falsifiable_card_contract.py"},{"decision":"pass","evidence":"The writer changed the two IV-01 rows only. The inline repair e9d6f0fb changed steps 2e, 2f and 2g as the guide planned. The class duty it dropped from 2g still stands in references/finding-class.md, which 2g cites.","rule":"Surgical Changes","subject":"impl-verify/SKILL.md"},{"decision":"pass","evidence":"Areas 14 and 23 were checked by behaviour: I read both Opus 5.5 lock runs and both review runs, and each reports what its card asks for.","rule":"Goal-Driven Execution","subject":"references/review-areas.md"}],"measurement":{"base":"7bb75b2166791f5a91e254fb951ab820599d975f","changed_paths":[{"base":{"blob_oid":"b0761692c80043b0e8a5926b83bfa019484c7dc6","bytes":88697,"sha256":"47ce6d6a1737a2dfaac624469b36d6544c84895f438ae9429886698238f10613"},"head":{"blob_oid":"db34c0c334752c42b6c52495ba9b5aa33c1971da","bytes":88697,"sha256":"5d6f63178cbdefc02432c5067a8d312bec466dc5e0dc0a11db0dabaeb2a6242b"},"old_path":"CLAUDE.md","path":"CLAUDE.md","status":"M"},{"base":null,"head":{"blob_oid":"80e8adb772a7d1d5fe29552431f09bf8792cebec","bytes":2212,"sha256":"e4bc00b029753c680baedd0af51240786b168b35861f7b2f902e457feabff126"},"old_path":null,"path":"docs/audits/operator-decisions-20261224-0025-lane-q-consent-rule-rejected.md","status":"A"},{"base":null,"head":{"blob_oid":"28f0fe7ee46e282d5fb73f225b05720703be0cd7","bytes":6159,"sha256":"77a6cd86fab04097770b57ce613975470f25dad103a1e60e7d903300c7b0ab32"},"old_path":null,"path":"docs/audits/operator-decisions-20261224-0026-lane-q-inline-landed.md","status":"A"},{"base":{"blob_oid":"0ae596b46df89018f5a0241ee41650ac27156ca7","bytes":593,"sha256":"79aeb7f0956ec61ece72c610ea47341b3cc7c0e913d04c942df2a348f3706086"},"head":{"blob_oid":"728905b3a902ddea7af1222eba1533ee258aa5ee","bytes":852,"sha256":"9fdd7dc5c543c06590e0f1ed8b85bda278eddda89fc92a6184619f1d0b9fa387"},"old_path":"docs/cycle-state/review-cycle-delivery-20261223-2215-stages-20261223-2255.md","path":"docs/cycle-state/review-cycle-delivery-20261223-2215-stages-20261223-2255.md","status":"M"},{"base":null,"head":{"blob_oid":"0425e505ff7f8dc1dd60b4bdbfee0ca65a07ef53","bytes":67235,"sha256":"4ec8a088bb0e83dca1e9513df85c277f3086b948c25c481c9c22ed403d6c70b7"},"old_path":null,"path":"docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-impl-report-20261224-0058.md","status":"A"},{"base":{"blob_oid":"50a1c9ff5db9453e0bc9f027ca3644f764a0d280","bytes":17716,"sha256":"9e708e9fb7ee9edaab37d8eb2c7f833c6347199aff31199bd1114116508cac25"},"head":{"blob_oid":"e407131217692602837941e2f21839d1e3b451e0","bytes":17765,"sha256":"a5c75a0cc4372cb1ef9f36c68d96ad3988056f1addf5dac6e6f63fa549d1edf0"},"old_path":"extended-code-review/SKILL.md","path":"extended-code-review/SKILL.md","status":"M"},{"base":{"blob_oid":"88aacbfac2de5814cfca91881dc7e797086da028","bytes":47490,"sha256":"54c74c81929925626271cfc85059d3cbd4665a394f9764736ff6ac00ea8c58f4"},"head":{"blob_oid":"070a22290ecd3d9ad58fb07df904494beadd0965","bytes":47490,"sha256":"7e05e1653d8a6af2dd75aea574de7050a346692627e85c85bea2d2a1d572ae8e"},"old_path":"impl-guide/SKILL.md","path":"impl-guide/SKILL.md","status":"M"},{"base":{"blob_oid":"967abfe769e87e0321c8d29060b2bfa013453a13","bytes":47484,"sha256":"9b301417b22d37f44446b384c1d97ddcf3b34f1a81e7e6326bc14dfad8de52ed"},"head":{"blob_oid":"4dda9eeb2fbbdb3619b83364cb5329701f9a8cdf","bytes":47486,"sha256":"24f3e0ec97a4e317da4996c2c7ed0d68db3231c1b8f6587a5424c0f5763f3b23"},"old_path":"impl-verify/SKILL.md","path":"impl-verify/SKILL.md","status":"M"},{"base":{"blob_oid":"03f89ffc97000d0da4d6c5311d9dacc8a3912433","bytes":15368,"sha256":"46e44ff9d0f92b82d700d7d4aa1a69d759c95f498959ec8f02f43792742ef022"},"head":{"blob_oid":"41750930216226040feaabb55d76c3320067c1ea","bytes":15489,"sha256":"2c2ebb0b1c8bc2c7a7826301d6389615b46c18ea150a5782351bf88c160196a7"},"old_path":"latest-changes-review/SKILL.md","path":"latest-changes-review/SKILL.md","status":"M"},{"base":{"blob_oid":"2bb246bfb882b7843b472411c5aec91b046959db","bytes":12814,"sha256":"8b020c6e5de9c231994510593f0a4b14707fdddcd899a498575ece949fb6e6c6"},"head":{"blob_oid":"392e12c0106f80d347c4f184e12ebc3ef82723fd","bytes":12819,"sha256":"5acdef808ca15cc75a17a5a87688c092d412d1f3aefab0c76c34d5c81151a2b6"},"old_path":"pragmatic-review/SKILL.md","path":"pragmatic-review/SKILL.md","status":"M"},{"base":{"blob_oid":"9904a12749d5a6e8d128beb0fa265b841f644f58","bytes":21395,"sha256":"f56c4d444613934e369672cbc7e197e4252f8859845148cf600b6de29efac147"},"head":{"blob_oid":"d96b6144d81d7eeda189175e026a98e252ebaed7","bytes":20977,"sha256":"f49a7df90292f3133de5df96d3c8f2ed76d73ac4f21855615e13f1646030d309"},"old_path":"redo-code-review/SKILL.md","path":"redo-code-review/SKILL.md","status":"M"},{"base":{"blob_oid":"14f40a34519ab17267dfd0d25402d07b45288f8b","bytes":5260,"sha256":"e418e9487b614d226087412eb92f990d43ab934b8bc50a032fab84eb8c3461eb"},"head":{"blob_oid":"c624dcb0f8347c940d02aae05561ff8caf265c8b","bytes":5919,"sha256":"720f977241539e571aff98892b7d7e8e0d9c327eea61affd6fb34f5875de6785"},"old_path":"references/convention-fit.md","path":"references/convention-fit.md","status":"M"},{"base":{"blob_oid":"6765027c28dc56fc1b34935ae70d89a000b28af2","bytes":11076,"sha256":"2c960ac1cf51f36c0bb1a19a0c5fb0fc41688167e1de611928c87d785e3b7554"},"head":{"blob_oid":"d27910a25279675e26824efd02e02862ae7303e4","bytes":11113,"sha256":"1c8ed4acfd44d332b7f5b64774f4b48fbea59fe17636ffd908fd6cb3366aa44a"},"old_path":"references/quality-feedback-loop.md","path":"references/quality-feedback-loop.md","status":"M"},{"base":{"blob_oid":"6c96f1b0c66287b3c138857eccc80230d2508dac","bytes":21315,"sha256":"fa7d77080620962b735a7f99175f2ffafbf6fd2af8dc426d8ae5946159e8f953"},"head":{"blob_oid":"86c26ae3b17db5bb4c82d5bf00e25369224e8674","bytes":22588,"sha256":"b251cfa1cd77c026f9bd92b90c44f5049aa495ff61059ca82a4b2a4dc1eb5811"},"old_path":"references/review-areas.md","path":"references/review-areas.md","status":"M"},{"base":{"blob_oid":"f35fa9b2d9569308fae9f4f43750b5a707d7d5b3","bytes":14907,"sha256":"eb35fc977ff64d04a5e2f7855e24b5af5ab7633c1a89a7be2f9a251f133c196a"},"head":{"blob_oid":"31cd86723651509f84c1fdfb2226477f6c195914","bytes":14959,"sha256":"f78e0fe59ecafc36884d0fc31a74f4f7c76daa5946a6715891f8807b6a9042ee"},"old_path":"tests-review/SKILL.md","path":"tests-review/SKILL.md","status":"M"},{"base":{"blob_oid":"42d1498567f2e8b7c2c2847c89b3f4e130fc92f3","bytes":125278,"sha256":"a90a402f6c6da1852a02ec8fae41311cfd908c6c1921643b94e679fc03e1f8a4"},"head":{"blob_oid":"44f00225fb96c3033c05eab9956ef716c34d9b6e","bytes":125838,"sha256":"00f32efd4c4c1722ab8b0e45d8ff3dc1f589bd97af71066366a4dae3ce1d6ec2"},"old_path":"tests/fixtures/skill-behaviour/context-budget.json","path":"tests/fixtures/skill-behaviour/context-budget.json","status":"M"},{"base":{"blob_oid":"04bcabc75b6c9960a0b97c854f023c6026056f5e","bytes":17391,"sha256":"2b5a7ac9378cb3fc526707af62728b1d83bbe15fabefd652af6464fa1a9a02a5"},"head":{"blob_oid":"663d518396b0a1f1be319540cc310868f1bc03ff","bytes":17391,"sha256":"91aea3db5158e88604c456fcec752a3cbdf5eff06b19e13856de2754ea79efe2"},"old_path":"tests/test_artifact_roots.py","path":"tests/test_artifact_roots.py","status":"M"},{"base":{"blob_oid":"676e2f2879fa1076f47418a8c1bc0ab79f74c7d3","bytes":412827,"sha256":"d5db6ef49a232b119d66f711918de4f40f14afdf2ad6ad91bc82ab44dc50a915"},"head":{"blob_oid":"1544de95668dc56da84145d63064b157837dbfad","bytes":413686,"sha256":"d0ec2d456b6162e0a68bf27bda89379447e902a953ec9f99b92f95a7f2d926c5"},"old_path":"tests/test_falsifiable_card_contract.py","path":"tests/test_falsifiable_card_contract.py","status":"M"},{"base":{"blob_oid":"e5e9051e95eaa9acf239e376117fc688114213ee","bytes":5682,"sha256":"ff94fe1b1b3f5926746d253aaf809592c061ee5cd15c17ea384aab8b1a3b5a9d"},"head":{"blob_oid":"0c125a433cd425124e36822951685f153800aec4","bytes":5613,"sha256":"9331523d59fbf99447040165507c7c3218fc4ae37ab4877e8a7d2374d8e06130"},"old_path":"tests/test_quality_feedback_loop_contract.py","path":"tests/test_quality_feedback_loop_contract.py","status":"M"},{"base":{"blob_oid":"d4f1022a82c762caf46bcdc087edc77b8bf7b26b","bytes":499669,"sha256":"38d92582df59bc9c809c9dd1d50803030a3812cac450edd8d7ffeb0b9f4eed51"},"head":{"blob_oid":"34aae4c1f7901c32ebc9bf2931254094f53f0f40","bytes":499670,"sha256":"c8e2dfd239855e21834909a329a63c07df8815165fcf3d6aa60b8d682e60ddfa"},"old_path":"tests/test_skill_behaviour.py","path":"tests/test_skill_behaviour.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"663d518396b0a1f1be319540cc310868f1bc03ff","bytes":17391,"sha256":"91aea3db5158e88604c456fcec752a3cbdf5eff06b19e13856de2754ea79efe2"},"metrics":{"code_lines":435,"comment_lines":3,"comment_to_code":"3/435","longest_comment_block":{"end":96,"lines":3,"start":94},"parser":"python-tokenize"},"path":"tests/test_artifact_roots.py","status":"M"},{"head":{"blob_oid":"1544de95668dc56da84145d63064b157837dbfad","bytes":413686,"sha256":"d0ec2d456b6162e0a68bf27bda89379447e902a953ec9f99b92f95a7f2d926c5"},"metrics":{"code_lines":8742,"comment_lines":336,"comment_to_code":"336/8742","longest_comment_block":{"end":5867,"lines":19,"start":5849},"parser":"python-tokenize"},"path":"tests/test_falsifiable_card_contract.py","status":"M"},{"head":{"blob_oid":"0c125a433cd425124e36822951685f153800aec4","bytes":5613,"sha256":"9331523d59fbf99447040165507c7c3218fc4ae37ab4877e8a7d2374d8e06130"},"metrics":{"code_lines":110,"comment_lines":1,"comment_to_code":"1/110","longest_comment_block":{"end":123,"lines":1,"start":123},"parser":"python-tokenize"},"path":"tests/test_quality_feedback_loop_contract.py","status":"M"},{"head":{"blob_oid":"34aae4c1f7901c32ebc9bf2931254094f53f0f40","bytes":499670,"sha256":"c8e2dfd239855e21834909a329a63c07df8815165fcf3d6aa60b8d682e60ddfa"},"metrics":{"code_lines":9989,"comment_lines":314,"comment_to_code":"314/9989","longest_comment_block":{"end":4076,"lines":13,"start":4064},"parser":"python-tokenize"},"path":"tests/test_skill_behaviour.py","status":"M"}],"head":"c5aeee05be24c35264acbef77eed69a908cacc39","repository_distribution":{"longest_comment_block":{"count":291,"max":107,"median":"2/1","p90":10},"ratio":{"count":291,"max":"127/188","median":"3/289","p90":"78/1285"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

Probe results: 7 of 7 matched. Card outcomes: IMPL-1, IMPL-2 and IMPL-3 `verified`, IMPL-4 `partial`. Open refs of this chain: `OP-09` until IMPL-4 is repaired, and the new low `IV-01`. Product effects, read by me: `OP-01`, `OP-02` and `OP-06` are at their targets. `OP-04` has no directory left in any sweep, although its command prints one search pattern for one run. `OP-09` is at target for the ids it counts.

The repair is one paragraph in one file. IV-01 is below the floor and needs no round of its own. It spans two files, so it does not fit the inline bound as one commit.

- ⚠️ **Selective repair required** — exact repair set `IMPL-4` remains on `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md`. Run `/start-impl docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md IMPL-4 docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-verify-report-20261224-0119.md`.

## Suggested CLAUDE.md Updates

None.

## Suggested Memory Updates

None. Cycle memory belongs to the coordinator.

## Handoff
- Source: `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-impl-report-20261224-0058.md`, `none`
- Scope: `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-1`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-2`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-3`, `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md#IMPL-4`, `IV-01`
- State: `partial`
- Evidence: `c5aeee05be24c35264acbef77eed69a908cacc39` — `python3 tools/concurrent_test_run.py` passed 7700 tests and all 11 quality stages passed at `4babfa1c85cc082d65f0165c0270da9c564979e9`, reused; IMPL-4's rule leaves out five kinds of toolkit id that two consumer repositories carry in code.
- Next: `/start-impl docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md IMPL-4 docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-verify-report-20261224-0119.md`
