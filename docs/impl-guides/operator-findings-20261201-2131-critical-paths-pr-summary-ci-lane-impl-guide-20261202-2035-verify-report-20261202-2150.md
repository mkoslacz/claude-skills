# Implementation Verification Report

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md`, `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035-impl-report-20261202-2135.md`, `none`

## Verification moment
- **Date:** 2026-12-02 21:50:00
- **Branch:** `claude/delivery-overhead-cuts-20261013` (verified in the dedicated clean checkout `verify-target-op05`, detached at the same commit)
- **Commit:** `d25034d7cfb304147207becd293e1a5501e70a3a` — docs: report the 16.12.66 OP-05 placeholder token record implementation attempt 1 (IMPL-1; round 1)
- **Impl guide:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035-impl-report-20261202-2135.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261202-2035.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1`
- **Source reports:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.12.65
- **Reasoning tier applied:** verifier: task class independent verification, authority final, reasoning tier high (required high), start profile promoted, `claude-opus-5-5` at `high` (the launch's resolved model and effort, read back from this run's own native record `agent-a537638096a9a0ec2.jsonl`); final implementing rung from the implementation report: IMPL-1 tier high, profile default, native Claude `claude-opus-5-5` at high, so the verifier's rung equals the implementing rung
- **Protected admission:** direct-protected-admission-v2 record produced by protected_runtime_record.py from this run's own native record, the launch's dispatch calls and launch context, and the state `round_evidence.py admitted-state` derived from the two launch collections; re-read `valid` with `--validate --root` against the target; `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=d25034d7cfb304147207becd293e1a5501e70a3a`; `no_history_run_id=a537638096a9a0ec2`; `execution_owner=verifier:338d7b9f6fb85df23c37d39ba14c4fc8`; `verdict_owner=verdict:338d7b9f6fb85df23c37d39ba14c4fc8`; issued_at equals admission_started_at 2026-12-02T20:37:31.705Z; 3 admitted writer rows (1 card writer, 2 orchestrator integration writers), each complete and clean, joined before admission
- **Round evidence collection:** `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts --guide docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md --wave 1 --admitted-head d25034d7cfb304147207becd293e1a5501e70a3a --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-op05-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-1`, exit 0 (launch step `collect`), against admitted HEAD `d25034d7cfb304147207becd293e1a5501e70a3a`; merged with the wave-1 collection `collect.json` by `admitted-state` (exit 0)
- **Routing receipt:** source/open set: `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05` (the root's only open ref, held on this guide's IMPL-1); route independent verification, authority final, capability protected-dispatch-request-v2 with original reads on demand (the guide, the implementation report and the source report each read whole through `context_packet.py read-source`, plus the OP-05 selector); rung high/promoted on `claude-opus-5-5` at `high`; expected base and started HEAD `d25034d7cfb304147207becd293e1a5501e70a3a`; workspace: the dedicated clean checkout `verify-target-op05`, read-only, with every measurement in a verifier-owned `git clone --shared` clone under `verifier_scratch` and one managed probe worktree; execution owner `verifier:338d7b9f6fb85df23c37d39ba14c4fc8`, verdict owner `verdict:338d7b9f6fb85df23c37d39ba14c4fc8`; fallback none; escalation none
- **Cost vector:** tokens: unavailable (runtime-only; the harness exposes no per-run token total to this verifier); spend: unavailable; wall clock 2026-12-02T20:37:31Z (admission) to about 20:50Z (draft); coordination: one protected verifier, no sub-agent, one `run-probes` invocation under one `verifier:` owner, targeted test runs on the verifier clone; local counts: 4 original reads through `context_packet.py read-source` (50,560 B, 70,435 B, 101,633 B and 28,432 B of reader output); prompt/context bytes: 37471 B. No runtime cost receipt is embedded: token and spend totals were not measured for this run
- **Managed-probe capacity evidence:** limits max_live_owners 1, max_managed_bytes 1000000000, min_free_bytes 100000000; conservative estimate 100745216 B allocated (93088728 B logical) by `git ls-tree` blob sizes rounded to the 4096 B allocation unit plus directory and `.git` overhead, no filter, CRLF, ident or encoding expansion paths; observed managed allocated bytes 0 before and 100126720 after admission, free bytes 314871549952 before and 314769399808 after; live owners [] before and only the run's own owner after; no refusal
- **Managed-probe owner closeout:** owner `verifier:338d7b9f6fb85df23c37d39ba14c4fc8`; `owner_closeout` reads `{"clean": true, "lease_absent": true, "path_absent": true, "registration_absent": true}`, `resource_path_absent` true and `proof_error` null; 5 restorations verified byte for byte
- **Source-integrity evidence:** target checkout `verify-target-op05` before the probe and after it: HEAD `d25034d7cfb304147207becd293e1a5501e70a3a`, `git status --porcelain` 0 lines, HEAD tree and index tree both `eecc147f5e05cc4ffe66c2d2bb33985d33f6374b`, 3308 tracked paths with 93085753 tracked bytes, 0 untracked files, 10 local config entries, 377 refs, one worktree and no `.git/worktrees` entry; each value equal before and after
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-op05 --assert-clean --json` exit 0 (managed_path_count 0, managed_registered_count 0, logical_bytes 0, allocated_bytes 0, rows [], duplicate_owners [], private_object_stores [], registry_path_divergence [])

## Protected independent admission

```json
{"admission_started_at":"2026-12-02T20:37:31.705Z","admitted_writer_rows":[{"final_head":"98a96b14687e7fb85aa4b1a8603cda9f4148e01b","joined_at":"2026-12-02T20:07:17.737163+00:00","owner":"a4bd24915a8636378","terminal_receipt":{"actual_changed_paths":["references/change-summary.md","tests/test_pr_export.py","tools/pr_export.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"a1fd28effef0cd0255266a8fc3450c27eb7d05c4","final_head":"98a96b14687e7fb85aa4b1a8603cda9f4148e01b","owner":"a4bd24915a8636378","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"d25034d7cfb304147207becd293e1a5501e70a3a","joined_at":"2026-12-02T20:36:42.866988+00:00","owner":"orchestrator:integration-final-d25034d7cfb3","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035-impl-report-20261202-2135.md"],"cards":[],"collector_status":"normal","expected_base":"7fb549338e7c9d9091e97f30f15d96ed525ad41e","final_head":"d25034d7cfb304147207becd293e1a5501e70a3a","owner":"orchestrator:integration-final-d25034d7cfb3","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"7fb549338e7c9d9091e97f30f15d96ed525ad41e","joined_at":"2026-12-02T20:07:18.302239+00:00","owner":"orchestrator:integration-w1-7fb549338e7c","terminal_receipt":{"actual_changed_paths":["references/change-summary.md","tests/test_pr_export.py","tools/pr_export.py"],"cards":[],"collector_status":"normal","expected_base":"a1fd28effef0cd0255266a8fc3450c27eb7d05c4","final_head":"7fb549338e7c9d9091e97f30f15d96ed525ad41e","owner":"orchestrator:integration-w1-7fb549338e7c","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["a4bd24915a8636378","orchestrator:integration-final-d25034d7cfb3","orchestrator:integration-w1-7fb549338e7c"],"execution_owner":"verifier:338d7b9f6fb85df23c37d39ba14c4fc8","expected_base":"d25034d7cfb304147207becd293e1a5501e70a3a","issued_at":"2026-12-02T20:37:31.705Z","no_history_run_id":"a537638096a9a0ec2","verdict_owner":"verdict:338d7b9f6fb85df23c37d39ba14c4fc8"},"dispatch_payload_binding":{"envelope_sha256":"b03fc26e7f55f1d314f1a5c0be4d7147eebd03aa9b011f468093fdd2b4932fc5","expected_base":"d25034d7cfb304147207becd293e1a5501e70a3a","instruction_sha256":"7311b787036bfcc48735d44f2939ba2a69eba5d597ce6a2cc0d30a19b5141ad9","native_message":"opaque","payload_bytes":37471,"payload_encoding":"plaintext-utf8","payload_sha256":"16048da49a90cbe38897514ed2ed886bfe1c590775f1394477f685f78e2ea893","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":50040,"path":"docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md","sha256":"b3fcc60b872fa125b44eb8878bd12811a87fc57f78cdbd113b85fb419ff7c549"},{"bytes":69863,"path":"docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035-impl-report-20261202-2135.md","sha256":"8fca7be181421d8ffa2c1419c1f4d2b17c5ce71525a2a804903bafe1ba98bb85"},{"bytes":101170,"path":"docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md","sha256":"f4b880616bdf75072de69dcb5ed64c4a50b2a7ed56ff1fe2f5655712c1b20d29"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 6484/6484; reused from `7fb549338e7c9d9091e97f30f15d96ed525ad41e` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-op05-w1/launch-verify/gate-environment.json` SHA-256 `da1fd60dfbf5431bb27b0c6a84442130de24e429e2b98889c97f71faa3faea47` per gate-reuse (round_evidence.py gate-reuse with the implementation report, gate full regression, the recorded command and the launch environment exited 0: mismatches [], changed gate inputs [], changed receipted path the implementation report only; log SHA-256 3e34ea1be06921fa2f7ebb60fd583066ff8bf09b509cfa49b1540c32c459d3d5 re-hashed, `Ran 6484 tests in 766.3s across 163 modules (0 failed)`, empty failing-records block, `LANE modules=11 differential=0 held=0 stale=0 flaky=0`) |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-op05-w1/close-round/quality-gates.sh` exit 0; stages 11/11; reused from `7fb549338e7c9d9091e97f30f15d96ed525ad41e` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-op05-w1/launch-verify/gate-environment.json` SHA-256 `da1fd60dfbf5431bb27b0c6a84442130de24e429e2b98889c97f71faa3faea47` per gate-reuse (the quality-gates reuse check reported mismatches []; log SHA-256 d3c19f0c2677a16ddcc340e24cce48ca33a2651a4867d6c8ab096705a02afbc2 re-hashed, gates 01 to 11 each `EXIT=0`, `QUALITY GATES OK`) |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `d25034d7cfb304147207becd293e1a5501e70a3a` |

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 19 |
| DoD points met | 19 (100%) |
| Tests required | 4 test scenarios (3 unit, 1 integration) |
| Tests existing | 4 (100%), carried by 9 new or rewritten test methods plus 3 extended ones in `tests/test_pr_export.py` |
| Tests passing | 6484 / 6484 in the reused whole-tree run; 43/43 `tests.test_pr_export`, 35/35 reader classes and 54/54 corpus-sweep classes on the verifier clone |
| Falsifiability samples recorded | 1 of 1 walked cards |
| Branch coverage (changed files) | tools/pr_export.py 74% (reused quality-gate run); tools/* total 88% against its floor 83 |
| Mutation score (changed files) | N/A (no mutation tool configured); 5 managed mutation probes, 5 match |
| New findings (holistic audit) | 0 |

## Completion score: 100%

(1 × 1.0 + 0 × 0.5) / (1 − 0) × 100 = 100

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1` | verified | `d25034d7cfb304147207becd293e1a5501e70a3a` (code at `7fb549338e7c9d9091e97f30f15d96ed525ad41e`): `OP-05`'s reading prints nothing (exit 0) and prints its three lines at `72beb502`; `SUMMARY_PLACEHOLDER` is gone and `summary_refusals` refuses a token only by case-folded containment of a recorded or fallback token; `plan/shapes.py --record` reads 34 refused shapes, 0 admitted and 8 passing values; without a record exactly the nine `<id>` cases and real value 2 are refused; `tests.test_pr_export` 43 OK; five managed mutation probes each match their predicted red set |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035-impl-report-20261202-2135.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035-verify-report-20261202-2150.md`
- Attempted set: `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1`
- Re-measured set: `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1`

---

## Probe results

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-op05 --ref d25034d7cfb304147207becd293e1a5501e70a3a --owner verifier:338d7b9f6fb85df23c37d39ba14c4fc8 --spec .verify-probe-specs/op05-verify-20261202-2140.json --generated-specs /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-op05-w1/launch-verify/verifier/generated-specs.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --timeout 900 --json`

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VPROBE-01` | `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1` | `tools/pr_export.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIHRva2VuIGluIHZhbHVlIiwib2xkIjoiaWYgdG9rZW4uY2FzZWZvbGQoKSBpbiB2YWx1ZS5jYXNlZm9sZCgpIiwidGFyZ2V0IjoidG9vbHMvcHJfZXhwb3J0LnB5In0` | `batch-1 --spec .verify-probe-specs/op05-verify-20261202-2140.json` | match | `test_a_recorded_fill_marker_is_the_fill_rules_single_refusal`, `test_a_replaced_token_passes_and_a_left_token_is_refused_in_any_case`, `test_without_a_record_only_id_and_the_default_slot_texts_are_refused` |
| `VPROBE-02` | `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1` | `tools/pr_export.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InN1bW1hcnkiLCJvbGQiOiJ7a2V5OiB2YWx1ZSBmb3Iga2V5LCB2YWx1ZSBpbiBzdW1tYXJ5Lml0ZW1zKCkgaWYga2V5ICE9IFwicGxhY2Vob2xkZXJzXCJ9IiwidGFyZ2V0IjoidG9vbHMvcHJfZXhwb3J0LnB5In0` | `batch-1 --spec .verify-probe-specs/op05-verify-20261202-2140.json` | match | `test_a_filled_summary_keeping_the_skeleton_record_passes`, `test_a_recorded_fill_marker_is_the_fill_rules_single_refusal`, `test_real_values_pass_under_the_skeletons_own_record`, `test_subcommands_build_validate_and_write_a_real_body` |
| `VPROBE-03` | `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1` | `tools/pr_export.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Ilwic3RhZ2luZ1wiOiBTVU1NQVJZX1NUQUdJTkdfREVGQVVMVCwiLCJvbGQiOiJcInN0YWdpbmdcIjogd3JpdHRlbihTVU1NQVJZX1NUQUdJTkdfREVGQVVMVCksIiwidGFyZ2V0IjoidG9vbHMvcHJfZXhwb3J0LnB5In0` | `batch-1 --spec .verify-probe-specs/op05-verify-20261202-2140.json` | match | `test_skeleton_carries_card_inputs_nonclickable_entry_points_and_no_schema`, `test_skeleton_records_each_written_token_once_and_writes_no_angle_token`, `test_subcommands_build_validate_and_write_a_real_body` |
| `VPROBE-04` | `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1` | `tools/pr_export.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlzaW5zdGFuY2UodG9rZW4sIHN0cikgYW5kIHRva2VuIGZvciB0b2tlbiBpbiByZWNvcmRlZCIsIm9sZCI6ImlzaW5zdGFuY2UodG9rZW4sIHN0cikgYW5kIHRva2VuLnN0cmlwKCkgZm9yIHRva2VuIGluIHJlY29yZGVkIiwidGFyZ2V0IjoidG9vbHMvcHJfZXhwb3J0LnB5In0` | `batch-1 --spec .verify-probe-specs/op05-verify-20261202-2140.json` | match | `test_an_optional_cell_is_checked_and_a_malformed_record_is_refused` |
| `VPROBE-05` | `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1` | `tools/pr_export.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBTVU1NQVJZX1ZBVUxUX0RFRkFVTFQsXG4pIiwib2xkIjoiICAgIFNVTU1BUllfVkFVTFRfREVGQVVMVCxcbiAgICBcIjxpZD5cIixcbikiLCJ0YXJnZXQiOiJ0b29scy9wcl9leHBvcnQucHkifQ` | `batch-1 --spec .verify-probe-specs/op05-verify-20261202-2140.json` | match | `test_without_a_record_only_id_and_the_default_slot_texts_are_refused` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1` | 19 | 5 — S = ceil(sqrt(19)) = 5; A orders the new or changed `assertEqual` calls of `7fb549338e7c9d9091e97f30f15d96ed525ad41e` in tests/test_pr_export.py by line (1091, 1109, 1123, 1143, 1251, 1266, 1281, 1291, 1296, 1331, 1340, 1354, 1361, 1366, 1375, 1583, 1657, 1660, 1661), sampled at lines 1109 (`test_skeleton_records_each_written_token_once_and_writes_no_angle_token`), 1281 (`test_without_a_record_only_id_and_the_default_slot_texts_are_refused`), 1331 (`test_a_replaced_token_passes_and_a_left_token_is_refused_in_any_case`), 1354 (`test_an_optional_cell_is_checked_and_a_malformed_record_is_refused`) and 1375 (`test_a_filled_summary_keeping_the_skeleton_record_passes`); singleton probes VPROBE-03, -05, -01, -04 and -02, no evidence plan, G 5, C 1, F 0, 1 baseline measured (43 tests) and 4 inherited, 6 command actions | tools/pr_export.py: VPROBE-01 `token.casefold() in value.casefold()` → `token in value`; VPROBE-02 the FILL rule's record-free copy → `summary`; VPROBE-03 `"staging": written(SUMMARY_STAGING_DEFAULT),` → `"staging": SUMMARY_STAGING_DEFAULT,`; VPROBE-04 `token.strip()` → `token`; VPROBE-05 `"<id>"` removed from SUMMARY_UNRECORDED_PLACEHOLDERS | VPROBE-01: `test_a_recorded_fill_marker_is_the_fill_rules_single_refusal`, `test_a_replaced_token_passes_and_a_left_token_is_refused_in_any_case`, `test_without_a_record_only_id_and_the_default_slot_texts_are_refused`; VPROBE-02: `test_a_filled_summary_keeping_the_skeleton_record_passes`, `test_a_recorded_fill_marker_is_the_fill_rules_single_refusal`, `test_real_values_pass_under_the_skeletons_own_record`, `test_subcommands_build_validate_and_write_a_real_body`; VPROBE-03: `test_skeleton_carries_card_inputs_nonclickable_entry_points_and_no_schema`, `test_skeleton_records_each_written_token_once_and_writes_no_angle_token`, `test_subcommands_build_validate_and_write_a_real_body`; VPROBE-04: `test_an_optional_cell_is_checked_and_a_malformed_record_is_refused`; VPROBE-05: `test_without_a_record_only_id_and_the_default_slot_texts_are_refused`; each observed set equals its predicted set | byte-identical (5 of 5 restorations verified by the runner) |

## Class negative controls

| Finding | Card | Planted sibling | Value now | Value with sibling |
|---|---|---|---|---|
| `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05` | `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1` | `pr-export/SKILL.md:16` | 0 instances | 1 instances: `pr-export/SKILL.md` |

The sweep is the source row's `Read how` command, run verbatim through `/bin/sh -c` from the root of a verifier-owned `git clone --shared` clone at `d25034d7cfb304147207becd293e1a5501e70a3a`. The planted sibling is the source's own negative control: pr-export's line spelling `summary refusals` instead of naming `summary_refusals`. A second control deleted the `"<id>"` entry from SUMMARY_UNRECORDED_PLACEHOLDERS and the reading printed `tools/pr_export.py`, so its `tools/pr_export.py` key reads this card's fallback. The clone was restored with `git checkout --` after each control and read clean afterwards.

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05` | `python3 -c "import sys;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return f(*a)\n except Exception:\n  return None');P=__import__('tools.pr_export',fromlist=['x']);SR=getattr(P,'summary_refusals',None);RS=getattr(P,'render_summary',None);SK=getattr(P,'summary_skeleton',None);J='## For the Jira task';D=chr(8212);Z=lambda a,w='/export?from={date}',**k:dict(role='accountant',where=w,action=a,expected='the file downloads',**k);S=dict(touches=['invoice (risk high) from IMPL-1'],qa_depth={'class':'C','why':'adds a required parameter','usage':'active','usage_source':'operator query answered 2026-12-01','depth':'full'},required=[Z('export without the parameter')],optional=[Z('export with every parameter')]);O=C(RS,S) if RS else None;GD='### IMPL-1: Refuse an export without its parameter\n\n**Critical business path:** invoice; class: C '+D+' adds a parameter; risk: high; callers: app/export.py:88 (form); narrowing: no\n';DF='--- a/app/export.py\n+++ b/app/export.py\n@@ -1,1 +1,2 @@\n def export(request):\n+    require(request, valuta)\n';X=C(SK,[GD],DF) if SK else None;ok=lambda r:r==[];bad=lambda r:isinstance(r,list) and len(r)>0;K=Path('pr-export/SKILL.md').read_text(encoding='utf-8');[print(p) for p,c in (('pr-export/SKILL.md','summary_refusals' not in K or '--body-file' not in K),('references/change-summary.md',not Path('references/change-summary.md').is_file()),('tools/pr_export.py',not (SR and ok(C(SR,S)) and isinstance(O,str) and O.count(J)==1 and 'Developer prep:' in O and 'export without the parameter' in O.split(J)[1] and 'export with every parameter' not in O.split(J)[1] and bad(C(SR,dict(S,required=[Z('export one reservation','/reservation?id=<id>')]))) and bad(C(SR,dict(S,required=[Z('send a crafted payload',kind='attack')]))) and bad(C(SR,dict(S,qa_depth=dict(S['qa_depth'],depth='smoke')))) and bad(C(SR,dict(S,required=[Z('call the partner endpoint','{{STAGING: a confirmed reservation id}}')]))) and isinstance(X,dict) and 'invoice' in str(X.get('touches')) and 'app/export.py' in X.get('class_inputs',{}) and bad(C(SR,X))))) if c]"` — from the toolkit root. The functions are called on five synthetic summaries and on the skeleton rendered from one synthetic card and one synthetic diff. Proxy: substring tests of `pr-export/SKILL.md`, and a count, an ordinal split and substring tests of the rendered body and skeleton, stand in for "the skill names its reader and passes a body file", "the Jira section carries the Required rows only" and "the skeleton carries the card and the diff"; negative control: a stand-in `pr-export/SKILL.md` passing `--body` → still prints `pr-export/SKILL.md`; a stand-in `render_summary` copying Optional rows into the Jira section, a `summary_refusals` admitting an `attack` row, or a `summary_skeleton` collecting no class inputs → prints `tools/pr_export.py` (E-14); unreached: {`references/change-summary.md`}. Positive control: the probe stand-ins → no output (E-14) | 0 instances (no output, exit 0) | `d25034d7cfb304147207becd293e1a5501e70a3a` |

---

## Per-card verification

### IMPL-1 — the placeholder refusal by the skeleton's own token record ✅

**Status:** `summary_skeleton` records every token it writes in `placeholders`, `summary_refusals` refuses only a recorded token (or, with no record, answer A's closed fallback) left in any of the seven cells of a Required or Optional row in any letter case, and the angle-bracket pattern is gone; every Definition of Done bullet was re-measured on the verifier clone or read from the admitted whole-tree run.

**DoD checklist:**
- [x] `OP-05`'s reading prints nothing at the result — verifier clone at `d25034d7` exit 0 with no output; at `72beb502` it prints `pr-export/SKILL.md`, `references/change-summary.md`, `tools/pr_export.py`
- [x] `SUMMARY_PLACEHOLDER` absent and the decision is membership only — `grep -c SUMMARY_PLACEHOLDER tools/pr_export.py` prints 0; `tools/pr_export.py:505-518` is `token.casefold() in value.casefold()` over `dict.fromkeys(tokens)`, no regular expression
- [x] 34 placeholder cases, one refusal each naming row, cell and token under their record — `test_each_recorded_placeholder_left_in_a_cell_is_refused_once` (`PLACEHOLDER_CASES`, cases 2, 23 and 25 restored) passes; `plan/shapes.py --record` independently reads 34 refused, 0 admitted
- [x] 8 real values yield `[]` under the skeleton's own record — `test_real_values_pass_under_the_skeletons_own_record`; `plan/shapes.py --record` reads 8 passing, 0 refused
- [x] Without a record exactly the nine `<id>` cases and real value 2 are refused, the default slot texts too — `test_without_a_record_only_id_and_the_default_slot_texts_are_refused`; `plan/shapes.py` reads 9 refused, 25 admitted, 7 passing and the XML `<id>` body refused; verifier probe: the vault default in upper case is refused
- [x] Replaced versus left in place, duplicates and two tokens — verifier probes: `/reservation?id=42` → `[]`, `/reservation?id=<ID>` → one `<id>` refusal, `<id>` twice in one cell → one refusal, `<id>` and `<code>` in one cell → two
- [x] Optional cell and malformed record — verifier probes: `<id>` in Optional[0].role and Optional[0].expected each refused; `'x'`, `['']`, `[' ']`, `[1]` and a dict each yield exactly `['placeholders must be a list of non-empty strings']`
- [x] `summary_skeleton` returns the exact ordered record and writes no `<…>` token — `test_skeleton_carries_card_inputs_nonclickable_entry_points_and_no_schema` and the subcommand test assert the exact list; verifier probe over the three-entry skeleton: 13 tokens, none containing `<`
- [x] Filled summary keeping the record yields `[]`; real subprocess exits 2 then 0 with body equal to `render_summary` and no record text — `test_a_filled_summary_keeping_the_skeleton_record_passes`, `test_subcommands_build_validate_and_write_a_real_body`; VPROBE-02 reddens both when the FILL rule reads the record
- [x] Every other refusal keeps its test and message — the class, usage, depth, Required-count, row-kind and slot `SELECT` (with `FOR UPDATE`) tests are byte-unchanged and pass; the required-cell branch is byte-unchanged (it had no test at the base either; see Missed aspects)
- [x] `references/change-summary.md` states the record, case folding, the real-value rule and the no-record check; no `SKILL.md` names it — `references/change-summary.md:59-66` (lines 59 to 66); `git grep -l references/change-summary.md -- '*/SKILL.md'` prints nothing
- [x] Reader classes pass — 35 tests OK over `CriticalPathToolInclusionPinTests`, `tests.test_finding_prefix_census`, `LifecycleSinkCensusTests`, `ArtifactRootWriterContractTests` and `tests.test_artifact_layout`; `unplaced_modules(Path('.'))` returns `[]`
- [x] Corpus sweeps pass — 54 tests OK over the seven named `tests.test_lightweight_contract` classes
- [x] New tests compare exact values with `assertEqual`; no text-presence assertion on the reference was added — 19 new or changed assertions, all `assertEqual`
- [x] ruff format, ruff check and mypy exit 0 — verifier clone: `2 files already formatted`, `All checks passed!`; mypy gate 10 `EXIT=0` in the reused quality run
- [x] Context one-liner prints `[]` for both files and `pr-export/SKILL.md` is byte-unchanged from `bb56dc18` — verifier clone: `[]` and `[]`; `git diff --quiet bb56dc18 HEAD -- pr-export/SKILL.md` exits 0
- [x] Existing tests pass — reused whole-tree run 6484/6484, 0 failed
- [x] New tests cover the change — five managed mutations of the new code each redden their predicted tests
- [x] Local gate block passes — reused quality gates 11/11 `EXIT=0`

**Tests:**
- Unit: ✅ 3/3 scenarios exist and pass (34-case record matrix, 8 real values with and without record, skeleton record equality and FILL-rule exclusion)
- Integration: ✅ 1/1 — `summary` and `summary --filled` as real subprocesses without the repository root on `PYTHONPATH`, exits 2 and 0
- E2E: N/A (not required by card)

**Edge cases:**
- ✅ A summary carrying a record is checked against its record only — real value 2 passes under the three-entry skeleton's record
- ✅ Case-changed recorded token — `/reservation?id=<ID>` refused under `['<id>']`
- ✅ Recorded `{{FILL: …}}` left in a cell — exactly the FILL rule's one refusal; a lower-case copy is refused once by the token rule
- ✅ Deleted record falls back to the closed constant — measured: a summary without the key refuses `<id>` and each default slot text; an emptied `[]` record checks no token (the guide's Edge cases name this as untestable)
- ✅ `cat <input> to the log` style session values pass when unrecorded — `plan/shapes.py` without a record admits the 25 non-`<id>` shapes
- ✅ Skeleton over no cards and one changed file records its fallback row's FILL markers — verifier probe: 9 tokens, ending with `{{FILL: entry point for app/x.py}}`, `{{FILL: action}}`, `{{FILL: expected result}}`

**Architecture:** ✅ Changes are confined to `tools/pr_export.py`, `tests/test_pr_export.py` and `references/change-summary.md`, the card's Scope; no module, option, store or second reader is added.

**Notes:** The writer's Deviations 1 to 4 were re-measured and hold as stated. A lower-cased skeleton FILL marker left in a free-text `qa_depth` field (`why`, `usage_source`) is not a row cell, so neither rule reads it and it renders (verifier probe); the card's criterion scopes the recorded-token rule to row cells and keeps the case-sensitive FILL rule byte-unchanged, and the exact-case marker is refused there, so this is outside the inherited requirement rather than a limitation of it.

---

## Holistic audit

### Consistency across cards — ✅
One card. Its fallback constant, the reference paragraph and the tests state the same closed list (the two default slot texts and `<id>`); the skeleton writes its slot texts and row FILL markers through the same module constants the record holds, so the cells and the record cannot drift. No duplicate of an existing repository mechanism was introduced.

### Regressions — ✅
The reused whole-tree run at `7fb549338e7c9d9091e97f30f15d96ed525ad41e` ran 6484 tests across 163 modules with 0 failed (baseline 6477 at `ac83fe0d`; +7 from this card's tests), and `d25034d7cfb304147207becd293e1a5501e70a3a` changes only the receipted implementation report on top of it. The quality block reads 11/11 gates `EXIT=0`. No test was deleted without its planted values surviving: every value of the two replaced tests is a case of `PLACEHOLDER_CASES` or `REAL_VALUES`. No earlier verified card exists on this guide, so no downgrade is possible. The guide records `**Acceptance sweep:** none`.

### Missed aspects — ⚠️
Nothing of `OP-05` in this guide's scope is unaddressed. Two observations owed elsewhere, neither a defect of this card: (1) answer A is the coordinator default G-439 named in the parent plan's stop-condition row and in the constant's comment, but no `docs/audits/operator-decisions-*` register row records it (`git grep -l G-439` at the verified commit lists only the parent plan, the implementation report and `tools/pr_export.py`); the register is owed by the coordinator, as the implementation report's Warnings 9 says. (2) The required-cell refusal (`Required[i].role is required` and its siblings) has no test at the planning base or now; this card left that branch byte-unchanged and its DoD keeps only existing tests.

### Implementation cleanliness — ✅
No debug output, commented-out code or TODO was added. The two added comment blocks (tests line 212, tools lines 80 to 82) each explain something the code cannot say. The reference keeps `<resolved-toolkit>/` on both commands it names.

### Quality metrics — ✅
Coverage from the reused quality run: tools/pr_export.py 74% (548 statements, 256 branches), tools/* total 88% against the floor 83, every published floor met. No mutation tool is configured; the five managed mutation probes of the new code each reddened exactly their predicted tests.

### Security & performance of new code — ✅
The token check is a bounded case-folded containment over the record's tokens and seven cells per row, with no regular expression and no backtracking. The write-keyword and attack-row refusals that keep unsafe rows out of a staging or production checklist are byte-unchanged. A malformed record is refused by name rather than ignored.

---

## Findings (sorted by severity)

No new target `IV-nn` finding. No earlier target IV is open for this guide, so there is no `## Carried target IVs` row.

## Expected effects

None: this report emits no finding.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep: it names the five positions of the anonymous case tuples that no other line spells out.","judgment":"legitimate-why","lines":1,"path":"tests/test_pr_export.py","start":212},{"decision":"Keep: it states which decision owns the fallback list and why an angle token sits in it, which the constant name cannot carry.","judgment":"legitimate-why","lines":3,"path":"tools/pr_export.py","start":80}],"judgments":[{"decision":"pass","evidence":"The card's one open question (what a summary without a placeholders record is checked against) is settled by the guide's answer A, coded as one named constant with a comment naming the decision, and the verifier measured its cost directly: without a record exactly the nine <id> cases and the XML <id> real value are refused. The writer's own judgment calls (skip a recorded FILL token only when the cell holds the literal {{FILL:, a blank entry is malformed, writing order) are stated as deviations, and the verifier re-measured each: a lowercased recorded FILL marker is refused once, [' '] is refused by name, and the skeleton output is otherwise byte-equal.","rule":"Think Before Coding","subject":"tools/pr_export.py SUMMARY_UNRECORDED_PLACEHOLDERS and the FILL-prefix skip inside summary_refusals"},{"decision":"pass","evidence":"The deleted SUMMARY_PLACEHOLDER regular expression is replaced by one case-folded containment test over the list the skeleton wrote; summary_skeleton gains one local recorder that both writes and records each token, so the cells and the record cannot drift. No module, option, cache or second reader is added, and the Required/Optional field tuples collapse into one SUMMARY_ROW_CELLS loop.","rule":"Simplicity First","subject":"tools/pr_export.py summary_refusals token loop and the written() recorder in summary_skeleton"},{"decision":"pass","evidence":"git diff --name-only a1fd28ef 7fb54933 prints exactly the card's three Scope files; pr-export/SKILL.md is byte-unchanged since bb56dc18. Inside tools/pr_export.py only the record parse, the placeholder loop and the FILL rule's input change; the class, usage, depth, Required-count, required-cell, row-kind and slot SELECT branches are untouched and their unchanged tests pass (43 OK in tests.test_pr_export at d25034d7).","rule":"Surgical Changes","subject":"references/change-summary.md, tests/test_pr_export.py and tools/pr_export.py, the round's three changed paths"},{"decision":"pass","evidence":"The verifier's five managed singleton probes (case folding removed, the FILL rule reading the record, the staging default left unrecorded, blank-token acceptance, <id> removed from the fallback) each reddened exactly its predicted test set with byte-identical restoration, so the sampled new assertions can fail; plan/shapes.py --record reads 34 refused shapes and 8 passing values at the verified tree.","rule":"Goal-Driven Execution","subject":"tests/test_pr_export.py PLACEHOLDER_CASES, REAL_VALUES and the nine new or rewritten SummaryRefusalTests and SummarySkeletonTests"}],"measurement":{"base":"a1fd28effef0cd0255266a8fc3450c27eb7d05c4","changed_paths":[{"base":null,"head":{"blob_oid":"2ff00b7ff5a9c65a7fe0dbe5c323eb8f9c8231c4","bytes":69863,"sha256":"8fca7be181421d8ffa2c1419c1f4d2b17c5ce71525a2a804903bafe1ba98bb85"},"old_path":null,"path":"docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035-impl-report-20261202-2135.md","status":"A"},{"base":{"blob_oid":"7904945aae967e9ec72e7d28eee1f177aa9fd449","bytes":3984,"sha256":"1e4a498d2c91505e52395125c800c7169f74fd2ee158de4dda7e8c3ce9884efb"},"head":{"blob_oid":"fff5458f9bbfc2d055a4cd757af8360d77cfbc5d","bytes":4757,"sha256":"56cb088eb35d7d4fe0b25ee26830a42a74081d63de383732631fd2d79adb0a51"},"old_path":"references/change-summary.md","path":"references/change-summary.md","status":"M"},{"base":{"blob_oid":"4f5277578ffe0afbe830e3e16acc21532e68da2e","bytes":54100,"sha256":"431b732c9179a9fa068f1262da42136cf2150dc49ad745c5a03a1020ce15c875"},"head":{"blob_oid":"ae1abfd642b7da6ee009c3bb0d105a047a3c1398","bytes":65402,"sha256":"a895f5aca4b8387beb0b4fe6a5a830528dc6252d84e624b69d58363abf4a127c"},"old_path":"tests/test_pr_export.py","path":"tests/test_pr_export.py","status":"M"},{"base":{"blob_oid":"366b2bc2f925117717de2c3048ce10b36c57835e","bytes":35134,"sha256":"5da596295bea5ab90877d47d883a8290961fabc2fd11a3a90d0ad83dd3db21ec"},"head":{"blob_oid":"9857e7c0247b91655e23949ed492d7825259f823","bytes":36830,"sha256":"4a268e98727c6e8eba3274954d11a9de7905a7ce034e512266a19252c85d8a86"},"old_path":"tools/pr_export.py","path":"tools/pr_export.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"ae1abfd642b7da6ee009c3bb0d105a047a3c1398","bytes":65402,"sha256":"a895f5aca4b8387beb0b4fe6a5a830528dc6252d84e624b69d58363abf4a127c"},"metrics":{"code_lines":1574,"comment_lines":3,"comment_to_code":"3/1574","longest_comment_block":{"end":212,"lines":1,"start":212},"parser":"python-tokenize"},"path":"tests/test_pr_export.py","status":"M"},{"head":{"blob_oid":"9857e7c0247b91655e23949ed492d7825259f823","bytes":36830,"sha256":"4a268e98727c6e8eba3274954d11a9de7905a7ce034e512266a19252c85d8a86"},"metrics":{"code_lines":947,"comment_lines":9,"comment_to_code":"9/947","longest_comment_block":{"end":82,"lines":3,"start":80},"parser":"python-tokenize"},"path":"tools/pr_export.py","status":"M"}],"head":"d25034d7cfb304147207becd293e1a5501e70a3a","repository_distribution":{"longest_comment_block":{"count":245,"max":142,"median":"2/1","p90":12},"ratio":{"count":245,"max":"170/161","median":"5/451","p90":"195/2864"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

Probe results: 5 of 5 managed probes match. Card outcomes: IMPL-1 is `verified`. No OP, IV or EFF ref is newly emitted. Independently confirmed effects: `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05`'s reading is at target (0 instances) at `d25034d7cfb304147207becd293e1a5501e70a3a` and discriminates with both negative controls (Effect readings).

- ✅ **Implementation complete** — cumulative closure covers the guide's one target card, no target IV is open, and all global checks are green. The closing outcome and the G-439 decision register remain the coordinator's, as the guide's Execution plan states.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md`, `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035-impl-report-20261202-2135.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md#IMPL-1`
- State: `verified`
- Evidence: `d25034d7cfb304147207becd293e1a5501e70a3a` and `python3 tools/concurrent_test_run.py` (reused from `7fb549338e7c9d9091e97f30f15d96ed525ad41e`, 6484/6484) with 5 managed mutation probes under `verifier:338d7b9f6fb85df23c37d39ba14c4fc8`
- Next: `none`
