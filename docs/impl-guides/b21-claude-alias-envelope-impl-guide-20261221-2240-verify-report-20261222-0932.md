# Implementation Verification Report

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md`, `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-impl-report-20261221-2321.md`, `none`

## Verification moment
- **Date:** 2026-12-22 09:32:30 CET
- **Branch:** claude/b21-claude-alias-envelope-20261221 (the verifier's dedicated checkout is detached at that branch tip)
- **Commit:** `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b` — docs: report the B-21 alias/envelope implementation round [IMPL-1]
- **Impl guide:** `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md`
- **Implementation report:** `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-impl-report-20261221-2321.md`
- **Goal doc:** `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-goal.md`
- **First guide:** `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261221-2224.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `none`
- **Attempted cards:** `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1`
- **Source reports:** `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.13.3
- **Reasoning tier applied:** Independent verification at standard/promoted, final authority, `claude-opus-5-6` at `high`. The card was implemented at standard/default by `claude-sonnet-5-6` at `high`, per the implementation report.
- **Protected admission:** `resolved_model=claude-opus-5-6`; `resolved_effort=high`; `expected_base=16a46a1102f0267f581fe208c7c9c18eaa7f3b4b`; `no_history_run_id=a53296f7a122ab734`; `execution_owner=verifier:b879396b3f6245e6`; `verdict_owner=verdict:b879396b3f6245e6`
- **Round evidence collection:** `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpsl8_pvyx/b21-claude-alias-envelope/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpsl8_pvyx/b21-claude-alias-envelope --guide docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md --wave 1 --admitted-head 16a46a1102f0267f581fe208c7c9c18eaa7f3b4b --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/capture-integration-final.json --integration-only --cards IMPL-1` exited 0 at `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b` (launch step `02-collect`). With the wave collection `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/collect.json` it fed `round_evidence.py admitted-state --cards IMPL-1`, which this verifier ran against its own native record. That exited 0 and derived three complete, clean writers: `a7d009b59bb6ea59b` (IMPL-1), `orchestrator:integration-w1-fdc042088d5d` and `orchestrator:integration-final-16a46a1102f0`.
- **Routing receipt:** Source set OP-01, OP-02 and `docs/audits/pragmatic-review-report-v175.md#CR-01`, all open and carded as IMPL-1. Route `independent verification`, authority `final`, capability protected-dispatch-request-v2, rung standard/promoted. Expected and started HEAD `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b`. Workspace: the dedicated clean read-only checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/verify-target-2`, with drafts, logs and disposable clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/verifier`. Execution owner `verifier:b879396b3f6245e6`, verdict owner `verdict:b879396b3f6245e6`. Payload byte count and SHA-256 matched before reading, and the protocol digest `eea202ff…a6c33f9` matched. Order of events: the native launch was issued at 08:16:38Z; I opened the originals with ordinary file reads just before I rendered the admission record from that launch, and the producer then admitted it with no refusal. `context_packet.py read-source` later returned `decision: full-read` for all three originals, byte-identical to the files read. An earlier verifier launch at this HEAD (`/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify`) published no report; I saw its file listing and its mechanical `state.json`, and opened none of its logs, readings or drafts. No fallback or escalation.
- **Cost vector:** One protected launch, zero child agents. Token use and spend unavailable. One full-suite run (496.1 s runner time), one quality-gate run, five managed probe batches with 10 singletons and 20 command actions in 133.3 s, three source readings at two commits, and one 87-test run on a scratch merge with `main`. prompt/context bytes: 36906 B, with 105482 B of original files read separately.
- **Managed-probe capacity evidence:** max_live_owners=2, max_managed_bytes=1000000000, min_free_bytes=100000000. Estimate for batch-1 124391424 B allocated (115402461 B logical) by git ls-tree blob sizes rounded to 4096 B plus directory and Git overhead. Observed managed logical/allocated bytes 0/0 before and 115542698/123654144 at allocation; 0/0 in the final audit. Live owners 0 → 1 → 0, one batch at a time. No refusal; every batch exited 0. Results `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/verifier/probes-1.json` to `probes-5.json`, SHA-256 batch-1 `2c3d1066514f8c15c2ca4eff2d2ea053f22f60ee617f2918e2ba95121b6b886c`, batch-2 `a3e6010a8df12d026d3a43367855d4b55923f9b964750708ebb0c1810fa533c4`, batch-3 `7936987b34514ac06a3229354a05f596b24d67307335873194c33d75b7b62d9b`, batch-4 `aa569960e091072fbd357fea1679b7606affd2f7f917afe95af0cb6fc9fd35d6`, batch-5 `537eb5a8011fff19e4a3def0aaec26763de9ca01440d07bd9698fb6b2549163d`.
- **Managed-probe owner closeout:** batch-1 `{"clean":true,"lease_absent":true,"owner":"verifier:b879396b3f6245e6","path":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/c834a33efb4050a6b489e1f17e9ff17c9ae1d8cacc29220e088147a936c2f3ef/verifier-6fc4d450624d1354cb9b418bf4b4480a","path_absent":true,"proof_error":null,"registration_absent":true,"resource_path":null,"resource_path_absent":true}`; batches 2 to 5 closed with the same owner and the same `clean`, `lease_absent`, `path_absent` and `registration_absent` values, all `true`.
- **Source-integrity evidence:** The probe source was a fresh clone of `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b` at `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/verifier/probe-repo`, holding only untracked verifier files: the specs, the sweep command and one overlay test. Before and after the five batches, HEAD, porcelain status with untracked files, the index listing, all tracked bytes, all untracked bytes, `.git/config`, every ref, the Git administration listing (outside objects and logs) and the worktree list were identical (`integrity.before` equals `integrity.after`). The verify-target checkout stayed clean at `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b`.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpsl8_pvyx/b21-claude-alias-envelope/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/verifier/probe-repo --assert-clean --json` exited 0 and returned `{"allocated_byte_method":"st_blocks*512 when the filesystem exposes st_blocks","allocated_bytes":0,"common_directories":[],"duplicate_owners":[],"filesystem_caveat":"allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and hardlinks can make them differ from physical reclaim","logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"managed_root":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/c834a33efb4050a6b489e1f17e9ff17c9ae1d8cacc29220e088147a936c2f3ef","private_object_stores":[],"registry_path_divergence":[],"repository":"sha256:c834a33efb4050a6b489e1f17e9ff17c9ae1d8cacc29220e088147a936c2f3ef","rows":[],"schema_version":1,"source_common_dir":"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/verifier/probe-repo/.git","timestamp":"2026-12-22T08:25:06.000282+00:00","unique_common_directory_count":0,"violations":[]}`

## Protected independent admission

```json
{"admission_started_at":"2026-12-22T08:16:38.590Z","admitted_writer_rows":[{"final_head":"49a3572ca2960e16e97d15a8befd91a37699c0e3","joined_at":"2026-12-21T22:03:32.210537+00:00","owner":"a7d009b59bb6ea59b","terminal_receipt":{"actual_changed_paths":["tests/test_wave_driver.py","tests/test_wave_driver_2.py","tools/wave_driver.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"68c76a2fc40b9b4fe8e8072d893650c484650fcb","final_head":"49a3572ca2960e16e97d15a8befd91a37699c0e3","owner":"a7d009b59bb6ea59b","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"16a46a1102f0267f581fe208c7c9c18eaa7f3b4b","joined_at":"2026-12-22T08:15:36.760391+00:00","owner":"orchestrator:integration-final-16a46a1102f0","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-direct-change-20261221-2224-stages-20261221-2248.md","docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-impl-report-20261221-2321.md"],"cards":[],"collector_status":"normal","expected_base":"fdc042088d5d51f00097b166fe2a8cd1583a941d","final_head":"16a46a1102f0267f581fe208c7c9c18eaa7f3b4b","owner":"orchestrator:integration-final-16a46a1102f0","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"fdc042088d5d51f00097b166fe2a8cd1583a941d","joined_at":"2026-12-21T22:03:32.860519+00:00","owner":"orchestrator:integration-w1-fdc042088d5d","terminal_receipt":{"actual_changed_paths":["tests/test_wave_driver.py","tests/test_wave_driver_2.py","tools/wave_driver.py"],"cards":[],"collector_status":"normal","expected_base":"68c76a2fc40b9b4fe8e8072d893650c484650fcb","final_head":"fdc042088d5d51f00097b166fe2a8cd1583a941d","owner":"orchestrator:integration-w1-fdc042088d5d","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-6","admitted_writer_owners":["a7d009b59bb6ea59b","orchestrator:integration-final-16a46a1102f0","orchestrator:integration-w1-fdc042088d5d"],"execution_owner":"verifier:b879396b3f6245e6","expected_base":"16a46a1102f0267f581fe208c7c9c18eaa7f3b4b","issued_at":"2026-12-22T08:16:38.590Z","no_history_run_id":"a53296f7a122ab734","verdict_owner":"verdict:b879396b3f6245e6"},"dispatch_payload_binding":{"envelope_sha256":"777082a63118a45b2d10ae7df7ffeff2dabeeabe318dfb46a77ad690a16c18c3","expected_base":"16a46a1102f0267f581fe208c7c9c18eaa7f3b4b","instruction_sha256":"879cdd5bfe920472a4ea94365b1116378660a080a79b1dcc4b079abd24257051","native_message":"opaque","payload_bytes":36906,"payload_encoding":"plaintext-utf8","payload_sha256":"c8d837b64f969494a2f168c360aa6a7791fc322c3bda6c4b7e47739b07d2956b","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":29049,"path":"docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md","sha256":"88294763d13fe3bb335bd426881c5d6b170dc6fbb8b488afcb470ced8d1f9836"},{"bytes":50529,"path":"docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-impl-report-20261221-2321.md","sha256":"ef76637ec1ba2cf6653a35f314efecd6fd964ec7778b066d23049b157d259abd"},{"bytes":25904,"path":"docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md","sha256":"7633012c9be011a7ab1e243d3d56654a2b1de5441e683a7ba4cd5cfed8a32d2f"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpsl8_pvyx/b21-claude-alias-envelope"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-6"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 7628/7628 in 496.1 s across 196 modules, empty `Failing records:`, `LANE modules=11 differential=0 held=0 stale=0 flaky=0`; `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b` fresh run in a clone. Reuse of the implementation report's run record was refused by `round_evidence.py gate-reuse` (the stage table under `docs/cycle-state/` changed after the measured commit and the committed boundary does not declare it unread). |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/close-round/quality-gates.sh` (SHA-256 `d91adbc40d3fc57710a1febf7ab56ffca2e85efdc850af17f25c7c0be5e1e56a`, the published `CLAUDE.md` block after its first command; run from a byte-identical copy) exit 0; stages 11/11; `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b` fresh run in the same clone. Reuse refused for the same reason. |
| holistic audit | PASS | Independent six-part walk completed at `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b` in `## Holistic audit`; it emitted no new finding. |

Both whole-tree gates ran in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/verifier/gate-clone`, a plain clone of the verified commit, under the launch's recorded `PATH` and `LANG`, with `VIRTUAL_ENV` and `PYTHONPATH` unset (Python 3.14.11). Full log 18529 B, SHA-256 `61dc511b9a2fad42e530dee216adcd0f22b88503006b57a406a0f47f31eb6109`; quality log 8376 B, SHA-256 `1046b9ff3885786c3cd8ebd322d489471e5786c0b9cd3808c6ebf0703b4c8975`, ending `QUALITY GATES OK`. The five published floors read 94% (91), 88% (83), 88% (83), 88% (85) and 98% (95). `finding_guard.py check` (2,166 findings, 81 open, 0 changed since the base), `skill_payload_budget.py` (largest skill `impl-guide` 47,490 B; orchestration code 4,393,235 B against 4,420,000 B), Ruff format and lint, mypy and ShellCheck all exited 0.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 10 |
| DoD points met | 10 (100%) |
| Tests required | 2 named scenarios (unit, integration) |
| Tests existing | 2 (100%) |
| Tests passing | all, inside the fresh whole-tree run |
| Falsifiability samples recorded | 1 of 1 walked card |
| Branch coverage (changed files) | file total: `tools/wave_driver.py` 89% |
| Mutation score (changed files) | N/A — no configured mutation tool; 10 of 10 verifier mutations reddened their predicted test |
| New findings (holistic audit) | 0 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | verified | At `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b` the OP-01 and OP-02 readings printed their targets and the CR-01 sweep printed no instance; at `e10360fbd743e071d0f170f0202be84156071bbe` the same three commands printed the defect (alias `opus` in both launches, 4 instances). The real `_require_judgment_floor` admits both launches' dispatched pairs and still refuses `claude-opus-5-5` against the outcome context. 10 of 10 managed mutations reddened their predicted test, and a planted class sibling moved the sweep from 0 to 1. This verification was itself launched through the new code: dispatched, resolved and native model are all `claude-opus-5-6` at `high`. |

## Verification chain

- Report under test: `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-impl-report-20261221-2321.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-verify-report-20261222-0932.md`
- Attempted set: `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1`
- Re-measured set: `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1`

---

## Probe results

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpsl8_pvyx/b21-claude-alias-envelope/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/verifier/probe-repo --ref 16a46a1102f0267f581fe208c7c9c18eaa7f3b4b --owner verifier:b879396b3f6245e6 --spec .b21-verify/batch-1.json --overlay tests/test_b21_class_control.py --overlay .b21-verify/cmd3.sh --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-2`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpsl8_pvyx/b21-claude-alias-envelope/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/verifier/probe-repo --ref 16a46a1102f0267f581fe208c7c9c18eaa7f3b4b --owner verifier:b879396b3f6245e6 --spec .b21-verify/batch-2.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-3`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpsl8_pvyx/b21-claude-alias-envelope/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/verifier/probe-repo --ref 16a46a1102f0267f581fe208c7c9c18eaa7f3b4b --owner verifier:b879396b3f6245e6 --spec .b21-verify/batch-3.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-4`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpsl8_pvyx/b21-claude-alias-envelope/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/verifier/probe-repo --ref 16a46a1102f0267f581fe208c7c9c18eaa7f3b4b --owner verifier:b879396b3f6245e6 --spec .b21-verify/batch-4.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

Probe batch `batch-5`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpsl8_pvyx/b21-claude-alias-envelope/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/verifier/probe-repo --ref 16a46a1102f0267f581fe208c7c9c18eaa7f3b4b --owner verifier:b879396b3f6245e6 --spec .b21-verify/batch-5.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICAgICAgXCJtb2RlbFwiOiBpbnB1dHMubW9kZWwsXG4gICAgICAgICAgICAgICAgICAgIFwicGhhc2VcIjogXCJWZXJpZnlcIixcbiAgICAgICAgICAgICAgICAgICAgXCJwcm9tcHRcIjogbWVzc2FnZSxcbiIsIm9sZCI6IiAgICAgICAgICAgICAgICAgICAgXCJtb2RlbFwiOiBjYW5vbmljYWwsXG4gICAgICAgICAgICAgICAgICAgIFwicGhhc2VcIjogXCJWZXJpZnlcIixcbiAgICAgICAgICAgICAgICAgICAgXCJwcm9tcHRcIjogbWVzc2FnZSxcbiIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `batch-1 --spec .b21-verify/batch-1.json` | match | `test_both_claude_launches_dispatch_the_pair_their_envelope_admits` |
| `PROBE-02` | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBjbGF1ZGVfbW9kZWwocmVzb2x2ZWRfbW9kZWwpIGlzIE5vbmUgb3Igbm90IHN0cihtb2RlbCkuc3RhcnRzd2l0aChyZXNvbHZlZF9tb2RlbC5yc3BsaXQoXCItXCIsIDEpWzBdKTpcbiIsIm9sZCI6IiAgICBpZiBjbGF1ZGVfbW9kZWwocmVzb2x2ZWRfbW9kZWwpIGlzIE5vbmUgb3IgbW9kZWwgIT0gcmVzb2x2ZWRfbW9kZWw6XG4iLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-1 --spec .b21-verify/batch-1.json` | match | `test_a_dispatch_call_with_an_agent_key_an_inherited_effort_or_a_family_alias_is_refused` |
| `PROBE-03` | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICAgICAgXCJtb2RlbFwiOiBpbnB1dHMubW9kZWwsXG4gICAgICAgICAgICAgICAgICAgIFwiZWZmb3J0XCI6IGlucHV0cy5lZmZvcnQsXG4gICAgICAgICAgICAgICAgICAgIFwibGFiZWxcIjogZlwib3V0Y29tZS1yZXZpZXciLCJvbGQiOiIgICAgICAgICAgICAgICAgICAgIFwibW9kZWxcIjogY2Fub25pY2FsLFxuICAgICAgICAgICAgICAgICAgICBcImVmZm9ydFwiOiBpbnB1dHMuZWZmb3J0LFxuICAgICAgICAgICAgICAgICAgICBcImxhYmVsXCI6IGZcIm91dGNvbWUtcmV2aWV3IiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-1 --spec .b21-verify/batch-1.json` | match | `test_shared_builder_assembles_both_protected_launches` |
| `PROBE-04` | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICAgICAgXCJtb2RlbFwiOiBpbnB1dHMubW9kZWwsXG4gICAgICAgICAgICAgICAgICAgIFwicGhhc2VcIjogXCJWZXJpZnlcIixcbiAgICAgICAgICAgICAgICAgICAgXCJwcm9tcHRcIjogc3RyKHByb21wdCksXG4iLCJvbGQiOiIgICAgICAgICAgICAgICAgICAgIFwibW9kZWxcIjogY2Fub25pY2FsLFxuICAgICAgICAgICAgICAgICAgICBcInBoYXNlXCI6IFwiVmVyaWZ5XCIsXG4gICAgICAgICAgICAgICAgICAgIFwicHJvbXB0XCI6IHN0cihwcm9tcHQpLFxuIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-1 --spec .b21-verify/batch-1.json` | match | `test_launch_verify_writes_every_launch_input_and_the_dispatch_call` |
| `PROBE-05` | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBjbGF1ZGVfbW9kZWwocmVzb2x2ZWRfbW9kZWwpIGlzIE5vbmUgb3IgbW9kZWwgIT0gY2xhdWRlX21vZGVsKHJlc29sdmVkX21vZGVsKS5mYW1pbHk6XG4iLCJvbGQiOiIgICAgaWYgY2xhdWRlX21vZGVsKHJlc29sdmVkX21vZGVsKSBpcyBOb25lIG9yIG1vZGVsICE9IHJlc29sdmVkX21vZGVsOlxuIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-1 --spec .b21-verify/batch-1.json` | match | `test_formal_verify_is_not_sent_to_the_budgeted_hunt_route` |
| `PROBE-06` | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImRlZiBfcGxhbnRlZF9zaWJsaW5nKGlucHV0czogQW55KSAtPiBkaWN0W3N0ciwgQW55XTpcbiAgICByZXR1cm4ge1wicGhhc2VcIjogXCJWZXJpZnlcIiwgXCJtb2RlbFwiOiBpbnB1dHMubW9kZWx9XG5cblxuZGVmIHB1Ymxpc2hfYm91bmRfZGlzcGF0Y2goXG4iLCJvbGQiOiJkZWYgcHVibGlzaF9ib3VuZF9kaXNwYXRjaChcbiIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `batch-1 --spec .b21-verify/batch-1.json` | match | `test_b21_class_sweep_prints_no_instance` |
| `PROBE-07` | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICAgICAgXCJtb2RlbFwiOiBpbnB1dHMubW9kZWwsXG4gICAgICAgICAgICAgICAgICAgIFwicGhhc2VcIjogXCJPdXRjb21lXCIsXG4iLCJvbGQiOiIgICAgICAgICAgICAgICAgICAgIFwibW9kZWxcIjogcmVzb2x2ZWRbXCJtb2RlbFwiXSxcbiAgICAgICAgICAgICAgICAgICAgXCJwaGFzZVwiOiBcIk91dGNvbWVcIixcbiIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `batch-2 --spec .b21-verify/batch-2.json` | match | `test_both_claude_launches_dispatch_the_pair_their_envelope_admits` |
| `PROBE-08` | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBjbGF1ZGVfbW9kZWwocmVzb2x2ZWRfbW9kZWwpIGlzIE5vbmUgb3IgbW9kZWwgIT0gY2xhdWRlX21vZGVsKHJlc29sdmVkX21vZGVsKS5mYW1pbHk6XG4iLCJvbGQiOiIgICAgaWYgY2xhdWRlX21vZGVsKHJlc29sdmVkX21vZGVsKSBpcyBOb25lIG9yIG1vZGVsICE9IHJlc29sdmVkX21vZGVsOlxuIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | `batch-3 --spec .b21-verify/batch-3.json` | match | `test_both_claude_launches_dispatch_the_pair_their_envelope_admits` |
| `PROBE-09` | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBib3VuZCA9IHsqKmNhbGwsIFwiYXJndW1lbnRzXCI6IGFyZ3VtZW50cywgXCJkaXNwYXRjaF9wYXlsb2FkX2JpbmRpbmdcIjogYmluZGluZ31cbiAgICB2YWxpZGF0ZV92ZXJpZnlfY2FsbChib3VuZCwgcmVzb2x2ZWRfbW9kZWwsIGVmZm9ydHMpXG4gICAgYm91bmRbXCJhcmd1bWVudHNcIl0gPSB7Kiphcmd1bWVudHMsIFwibW9kZWxcIjogXCJvcHVzXCJ9XG4gICAgcGF0aHNbXCJkaXNwYXRjaC1jYWxsc1wiXS53cml0ZV90ZXh0KFxuIiwib2xkIjoiICAgIGJvdW5kID0geyoqY2FsbCwgXCJhcmd1bWVudHNcIjogYXJndW1lbnRzLCBcImRpc3BhdGNoX3BheWxvYWRfYmluZGluZ1wiOiBiaW5kaW5nfVxuICAgIHZhbGlkYXRlX3ZlcmlmeV9jYWxsKGJvdW5kLCByZXNvbHZlZF9tb2RlbCwgZWZmb3J0cylcbiAgICBwYXRoc1tcImRpc3BhdGNoLWNhbGxzXCJdLndyaXRlX3RleHQoXG4iLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `batch-4 --spec .b21-verify/batch-4.json` | match | `test_both_claude_launches_dispatch_the_pair_their_envelope_admits` |
| `PROBE-10` | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | `tools/protected_runtime_record.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBGYWxzZSBhbmQgYW55KG5hbWVkKTpcbiIsIm9sZCI6IiAgICBpZiBhbnkobmFtZWQpIGFuZCBuYW1lZCAhPSAobW9kZWwsIGVmZm9ydCk6XG4iLCJ0YXJnZXQiOiJ0b29scy9wcm90ZWN0ZWRfcnVudGltZV9yZWNvcmQucHkifQ` | `batch-5 --spec .b21-verify/batch-5.json` | match | `test_both_claude_launches_dispatch_the_pair_their_envelope_admits` |

Every spec ran as singletons (`evidence-plan-omitted`): 10 probes, 10 measured baselines, 10 mutations, 10 verified restorations, nothing skipped. Each inner command is the one predicted test method run through `python3 -m unittest`. Five batches were needed because `PROBE-01`, `07`, `08`, `09` and `10` predict the same test. `PROBE-06` plants the class sibling, and its test is the verifier's own overlay file, which runs the CR-01 sweep verbatim; it is not a repository test. The managed runner keeps no failure text, so I replayed the same payloads in a disposable clone (`/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b21-r1-w1/launch-verify-2/verifier/cls`, clean afterwards) to read the reasons: `PROBE-01`, `03`, `04`, `07` and `08` fail because the launch itself is refused, `02` because an older release is no longer refused, `05` because the bundle builder refuses the canonical model, `09` on `('claude-opus-5-6', 'xhigh') != ('opus', 'xhigh')`, and `10` on `ProtectedAdmissionError not raised`.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | 13 | 6 — S=ceil(sqrt(13))=4, six recorded. Ordered identities are the new or changed checks of `68c76a2f..fdc04208`: `tests/test_wave_driver.py` 9078 (bundle call with the canonical model); `tests/test_wave_driver_2.py` 4525, 4789, 4792, 4794, 4803, 7490, 7509, 7518, 7528, 7531, 7532, 7536. Sampled, each seen failing at its own line or subcase: 9078, 4794, 7509, 7518, 7528, 7536. | `PROBE-05` (9078) and `PROBE-08` (7509) put the validator back on the family alias; `PROBE-02` (4794) admits any release of the family; `PROBE-07` (7518) puts the outcome's published dict back on the alias; `PROBE-09` (7528) writes the alias behind the validator; `PROBE-10` (7536) disables the admission pair check. Payloads in `## Probe results`. | `PROBE-05`: `test_formal_verify_is_not_sent_to_the_budgeted_hunt_route`. `PROBE-02`: `test_a_dispatch_call_with_an_agent_key_an_inherited_effort_or_a_family_alias_is_refused`. `PROBE-07`, `08`, `09`, `10`: `test_both_claude_launches_dispatch_the_pair_their_envelope_admits`. | byte-identical, 10 of 10 verified |

## Class negative controls

| Finding | Card | Planted sibling | Value now | Value with sibling |
|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v175.md#CR-01` | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1` | `tools/wave_driver.py:9810` | 0 instances | 1 instance: `tools/wave_driver.py:9810` |

The sibling is a top-level function returning `{"phase": "Verify", "model": inputs.model}`. It was planted in a managed probe worktree (`PROBE-06`), where the verbatim sweep reddened; the printed line comes from the same payload in the disposable clone. No `CLASS_HISTORY_SEEDS` row exists for this class, as the guide decided: the class has no census module.

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md#OP-01` | `python3 -c "import json,sys;sys.path.insert(0,'.');from tests.claude_model_fixture import write_cache;from tests import test_wave_driver_2 as t;c=t.LaunchOutcomeTests(methodName='run');c.setUp();write_cache(c.claude_catalogue,extra={'claude-opus-5-6':['low','medium','high','xhigh','max']});r=c.launch_outcome();g=lambda n,d:json.loads((c.out/n).read_text()) if (c.out/n).exists() else d;e=g('launch-context.json',{}).get('protected_dispatch',{}).get('envelope',{});a=g('dispatch-calls.json',[{}])[0].get('arguments',{});c.doCleanups();print({'exit':r[0],'envelope':[e.get('model'),e.get('effort')],'agent()':[a.get('model'),a.get('effort')]})"` — from the repository root | `{'exit': 0, 'envelope': ['claude-opus-5-6', 'high'], 'agent()': ['claude-opus-5-6', 'high']}` | `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b` |
| `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md#OP-02` | `python3 -c "import json,sys;sys.path.insert(0,'.');from tests.claude_model_fixture import write_cache;from tests import test_wave_driver_2 as t;c=t.LaunchVerifyTests(methodName='run');c.setUp();write_cache(c.claude_catalogue,extra={'claude-opus-5-6':['low','medium','high','xhigh','max']});r=c.launch_verify();g=lambda n,d:json.loads((c.out/n).read_text()) if (c.out/n).exists() else d;e=g('launch-context.json',{}).get('protected_dispatch',{}).get('envelope',{});a=g('dispatch-calls.json',[{}])[0].get('arguments',{});c.doCleanups();print({'exit':r[0],'resolved':[e.get('resolved_model'),e.get('resolved_effort')],'agent()':[a.get('model'),a.get('effort')]})"` — from the repository root | `{'exit': 0, 'resolved': ['claude-opus-5-6', 'xhigh'], 'agent()': ['claude-opus-5-6', 'xhigh']}` | `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b` |
| `docs/audits/pragmatic-review-report-v175.md#CR-01` | `python3 -c "import ast,pathlib as P;[print(s) for s in sorted(f'{p}:{n.lineno}' for p in sorted(map(str,P.Path('tools').glob('*.py'))) for n in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.Dict) and {'phase','model'}<={k.value for k in n.keys if isinstance(k,ast.Constant)} and ast.unparse(n.values[[getattr(k,'value',None) for k in n.keys].index('model')]) in {'inputs.model','args.model'})]"` — from the toolkit root. proxy: a dict literal in `tools/*.py` with constant keys `phase` and `model` whose `model` value's source text is `inputs.model` or `args.model`; negative control: `launch_outcome`'s Codex `protected_pair` envelope dict (`"model": inputs.model`, no `phase` key) and a planted `tools/y.py` returning `{"model": inputs.model, "effort": "high"}` → not printed, while a planted `tools/x.py` returning `{"phase": "Verify", "model": inputs.model}` → printed `tools/x.py:2` (R-5) | 0 instances (no stdout, exit 0) | `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b` |

---

## Per-card verification

### IMPL-1 — Claude protected launches dispatch the canonical pair their envelope binds ✅

**Status:** Implemented as planned. Both launches now hand Workflow `agent()` the canonical model their launch resolved, and the shared validator requires that equality.

**DoD checklist:**
- [x] reading OP-01 — printed `{'exit': 0, 'envelope': ['claude-opus-5-6', 'high'], 'agent()': ['claude-opus-5-6', 'high']}`, exit 0, run verbatim from a clone root.
- [x] reading OP-02 — printed `{'exit': 0, 'resolved': ['claude-opus-5-6', 'xhigh'], 'agent()': ['claude-opus-5-6', 'xhigh']}`, exit 0.
- [x] reading CR-01 sweep — no stdout, exit 0.
- [x] judgment, targets — all three readings equal their targets. At `e10360fbd743e071d0f170f0202be84156071bbe` they print `'agent()': ['opus', 'high']`, `'agent()': ['opus', 'xhigh']` and the 4 recorded lines, so they discriminate.
- [x] judgment, validator — `tools/wave_driver.py:9658`. Against resolved `claude-opus-5-6` it admits only `claude-opus-5-6`. It refuses `opus`, `claude-opus-5-5`, `claude-opus-5-10`, `claude-sonnet-5-5`, a capitalised ID, an empty string and `None`. It still refuses a resolved model that does not parse, an unenumerated or empty effort, and an `agent` key. The production diff is 6 added and 7 removed lines: this branch's condition and refusal text, and the four dicts at lines 10804, 10905, 11739 and 12038.
- [x] judgment, new test — `test_both_claude_launches_dispatch_the_pair_their_envelope_admits` passes. It fails when either published dict goes back to `inputs.model` (`PROBE-01`, `PROBE-07`) and when the branch goes back to the family (`PROBE-08`).
- [x] judgment, unchanged contract — `--model claude-opus-5-5` and `--model claude-opus-5-6` exit 2 naming the family alias in both launches, with no dispatch call written. The diff of `tools/protected_runtime_record.py`, `tools/claude_models.py` and `tools/launch_preconditions.py` against `e10360fbd743e071d0f170f0202be84156071bbe` is empty. The envelope key sets of both launches equal those measured at `e10360fbd743e071d0f170f0202be84156071bbe`.
- [x] judgment, no typed release — the three replaced alias pins now read the launch's own envelope or inventory, or one shared local. The new test compares the pair with the envelope and, as step 6 requires, also with the release it adds to the catalogue itself. The calibration branch named by the card has since been released on `main` as 16.13.4 (`79aa94a4`), so I merged that into a scratch clone: 87 tests of the touched classes and `tests.test_launch_outcome_routes` passed there, and the three readings printed their targets.
- [x] judgment, class sweep row — the implementation report carries the CR-01 sweep verbatim with `0 instances`; no `CLASS_HISTORY_SEEDS` row was added.
- [x] judgment, module pass — all nine named modules are inside the fresh whole-tree run, each `ok`; `tools/*` coverage is 88% (floor 83%).

**Tests:**
- Unit: ✅ the renamed validator test covers the canonical ID, the alias, an older release, another family, both effort cases and the `agent` key. The Codex branch is unchanged and its route tests pass.
- Integration: ✅ the new test runs both fixture launches and the real `_require_judgment_floor` on each launch's own context.
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ `claude-opus-5-6` in the catalogue — the outcome launch dispatches `claude-opus-5-6`/`high`, which its own context admits; `claude-opus-5-5`/`high` is refused there with "native verifier pair differs from its launch envelope pair".
- ✅ Default catalogue — both launches dispatch `claude-opus-5-5`, equal to their `resolved_model`. With a further `claude-opus-5-10` both dispatch that release, so no literal decides the result.
- ✅ Validator called directly — as listed above.
- ✅ Codex and Antigravity dispatches — their branches are byte-identical, and `tests.test_agy_routes` and `tests.test_launch_outcome_routes` pass unedited.
- ✅ Rendered script — the `.workflow.js` of each launch names the same model as `dispatch-calls.json`, `args.json`, the inventory and the envelope.

**Architecture:** ✅ The change stays in the launch builders and their shared validator. It adds no resolver, alias table, state or envelope field.

**Convention fit:** ✅ No new product symbol. The new test reuses `write_cache`, both launch fixtures and `_require_judgment_floor`.

**Notes:** The first real launch on the new path is this one. Its `dispatch-calls.json` names `claude-opus-5-6`/`high`, its envelope resolved the same pair, and every assistant row of its native record up to the check names `claude-opus-5-6` at `high`.

---

## Holistic audit

### Consistency across cards — ✅

One card, so no cross-card conflict. The Claude branch now applies the equality the Codex branch already used. The other `agent()` builders (`report_kit`, the `prepare` writers, `workflow_codex`, `terminal_owner`) already pass resolved models. The only remaining `inputs.model` dict value in `tools/` is `launch_outcome`'s Codex pair envelope, which is not an `agent()` call.

### Regressions — ✅

The fresh run read 7,628 tests against the recorded 7,626, with an empty failing-record block and no lane difference. The two extra are the card's new test and the one added by `bd2f1527` before the planning base. The guide declares no acceptance sweep. One older reading changes as the source predicted (C-02): `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-01` now prints `roles=['outcome', 'verify'];verify=False;outcome=False`, because it pins the alias. That is a property of that reading, not a regression.

### Missed aspects — ✅

OP-01, OP-02 and CR-01 are all addressed. The guide, Goal doc, parent plan and implementation report agree on the Goal tuple. Git orders the guide `104bcda6`, reservation `68c76a2f`, writer integration `fdc04208` and report `16a46a11`, each descending from the one before. New admission of a verifier still compares against the judgment floor rather than the dispatched pair, since that envelope names no `model`/`effort`. The source excludes adding those fields, and OP-02 asks for the dispatched pair, which is met.

### Implementation cleanliness — ✅

No debug output, commented-out code or TODO. `version.txt` and `CHANGELOG.md` are unchanged, and the verified commit is on its own branch only: not on `main` and on no remote branch. No reference, skill or `CLAUDE.md` text still says that the dispatch carries the alias.

### Quality metrics — ✅

The five published floors read 94% (91), 88% (83), 88% (83), 88% (85) and 98% (95). `tools/wave_driver.py` measures 89% as a file total. No mutation tool is configured; the falsifiability samples stand in.

### Security & performance of new code — ✅

No new input, process, network access or loop. The change narrows what the dispatch validator admits, and the new-admission pair check is untouched.

---

## Findings (sorted by severity)

No new target IV.

## Expected effects

None: this report emits no new finding.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep: a pre-existing fixture rationale this round does not touch.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver.py","start":117},{"decision":"Keep: a pre-existing gap-test rationale this round does not touch.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver_2.py","start":5826},{"decision":"Keep: a pre-existing publication rationale this round does not touch.","judgment":"legitimate-why","lines":8,"path":"tools/wave_driver.py","start":212}],"judgments":[{"decision":"pass","evidence":"The publish step reads resolved[\"model\"], which the preflight step sets from the same canonical value it writes into the envelope. Measured on both fixtures with three catalogues: agent() arguments, args.json, the workflow script, the inventory and the envelope all name one model.","rule":"Think Before Coding","subject":"tools/wave_driver.py::launch_outcome"},{"decision":"pass","evidence":"One equality replaces the family lookup, the same equality the Codex branch already uses. No resolver, alias table, state or envelope field is added; the envelope key sets of both launches equal those at e10360fb.","rule":"Simplicity First","subject":"tools/wave_driver.py::validate_verify_call"},{"decision":"pass","evidence":"6 added and 7 removed lines: four model values and the Claude-branch condition with its refusal text. protected_runtime_record.py, claude_models.py and launch_preconditions.py are byte-identical to e10360fb.","rule":"Surgical Changes","subject":"tools/wave_driver.py"},{"decision":"pass","evidence":"The verifier's managed probes reddened this test for each published dict put back on the alias, for the validator put back on the family, for an alias written behind the validator, and for a disabled admission pair check.","rule":"Goal-Driven Execution","subject":"tests/test_wave_driver_2.py::LaunchOutcomeTests.test_both_claude_launches_dispatch_the_pair_their_envelope_admits"}],"measurement":{"base":"68c76a2fc40b9b4fe8e8072d893650c484650fcb","changed_paths":[{"base":{"blob_oid":"c76c896288ce6bea4870402758d9056eaf812b52","bytes":621,"sha256":"2d61f73d6f9f16c902504cc00d2a241977c79bb668a62e6ed73b5ca174557034"},"head":{"blob_oid":"c379a224b5f07f9f223a0fdcd971bac973faa530","bytes":891,"sha256":"8267ff5fe9f03ba84016d1c57eee6fab9341d8a872ec999d4e61e8476144d7c2"},"old_path":"docs/cycle-state/review-cycle-direct-change-20261221-2224-stages-20261221-2248.md","path":"docs/cycle-state/review-cycle-direct-change-20261221-2224-stages-20261221-2248.md","status":"M"},{"base":null,"head":{"blob_oid":"32c0db83319f6c8af962a250a3503c2a5c2d810f","bytes":50529,"sha256":"ef76637ec1ba2cf6653a35f314efecd6fd964ec7778b066d23049b157d259abd"},"old_path":null,"path":"docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-impl-report-20261221-2321.md","status":"A"},{"base":{"blob_oid":"30d7515bd82ad36d131c968ce3e4aeea58eabff0","bytes":377543,"sha256":"f1cc48f16278c408f47987d9c37dcc76ef8fa48ce705f8ace3da6932b7945d94"},"head":{"blob_oid":"2c3170747c84e730b65eb3eed947a69a56178313","bytes":377591,"sha256":"765e79eaa4df382a5dd740eaed4be57cd0aff2dba430b8960a6c2f505c63c0b1"},"old_path":"tests/test_wave_driver.py","path":"tests/test_wave_driver.py","status":"M"},{"base":{"blob_oid":"1aa79a89a1b1e97dd13f24790d0f1a65bb4c7776","bytes":424179,"sha256":"cd68a8d229c2c2ec0f3c783ae5b3ca8a6c3137cf99d965c1f613d4091a4cce80"},"head":{"blob_oid":"b98abdafc0810d1e83d5ac29e573ceb92a5c3842","bytes":426831,"sha256":"728f6c39759ebf6286ff2d745004e6b0a68b625db94c01c9906b7ca8284430d2"},"old_path":"tests/test_wave_driver_2.py","path":"tests/test_wave_driver_2.py","status":"M"},{"base":{"blob_oid":"4e2acab8e0e1c79bde0108fd9eff0cf1511bb7fc","bytes":505488,"sha256":"62a06affd6bfd80a89a65b1335a39aa948ae2a5b4cbd0c34ae43954a1efe79b3"},"head":{"blob_oid":"6aea924b46a2c8a8e76e7b8b3c9d2417763f770c","bytes":505439,"sha256":"88040a655addd7d8c4bbfe94a39edc553acda550ec70c31f286ca88f60d53956"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"2c3170747c84e730b65eb3eed947a69a56178313","bytes":377591,"sha256":"765e79eaa4df382a5dd740eaed4be57cd0aff2dba430b8960a6c2f505c63c0b1"},"metrics":{"code_lines":8550,"comment_lines":96,"comment_to_code":"96/8550","longest_comment_block":{"end":120,"lines":4,"start":117},"parser":"python-tokenize"},"path":"tests/test_wave_driver.py","status":"M"},{"head":{"blob_oid":"b98abdafc0810d1e83d5ac29e573ceb92a5c3842","bytes":426831,"sha256":"728f6c39759ebf6286ff2d745004e6b0a68b625db94c01c9906b7ca8284430d2"},"metrics":{"code_lines":9896,"comment_lines":84,"comment_to_code":"84/9896","longest_comment_block":{"end":5829,"lines":4,"start":5826},"parser":"python-tokenize"},"path":"tests/test_wave_driver_2.py","status":"M"},{"head":{"blob_oid":"6aea924b46a2c8a8e76e7b8b3c9d2417763f770c","bytes":505439,"sha256":"88040a655addd7d8c4bbfe94a39edc553acda550ec70c31f286ca88f60d53956"},"metrics":{"code_lines":11836,"comment_lines":211,"comment_to_code":"211/11836","longest_comment_block":{"end":219,"lines":8,"start":212},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"}],"head":"16a46a1102f0267f581fe208c7c9c18eaa7f3b4b","repository_distribution":{"longest_comment_block":{"count":290,"max":107,"median":"2/1","p90":11},"ratio":{"count":290,"max":"127/188","median":"2323/224842","p90":"78/1285"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

Probe results: 10 of 10 matched, no green control. Card outcomes: IMPL-1 `verified`. Formally open target IVs: none. OP-01 and OP-02 await the closing outcome; both readings print their targets, and so does the CR-01 sweep.

For the integration step, outside this verdict: `main` has moved to 16.13.4 (`79aa94a4`), and merging it with this commit conflicts in one hunk of `tests/test_wave_driver.py`, at the bundle's `arguments` and `resolved_model` lines. Keeping this branch's two lines there is what the 87-test scratch run used.

✅ **Implementation complete** — cumulative closure covers the one target card, no target IV is open, and all global checks are green.

## Suggested CLAUDE.md Updates

None. No sentence there describes the old dispatch argument.

## Suggested Memory Updates

None. Cycle memory belongs to the coordinator.

## Handoff
- Source: `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md`, `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-impl-report-20261221-2321.md`, `none`
- Scope: `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md#IMPL-1`
- State: `verified`
- Evidence: `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b` — `python3 tools/concurrent_test_run.py` passed 7628 tests and all 11 quality stages passed; the OP-01, OP-02 and CR-01 readings printed their targets.
- Next: `none`
