# Implementation Verification Report

**Delivery round:** 3 of 5
**Source:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`, `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1300.md`, `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1213.md`

## Verification moment
- **Date:** 2026-12-21 13:14:00 CET
- **Branch:** claude/b20-consumer-inline-repair-and-guide-readings-20261221 (the verifier's dedicated checkout is detached at that branch tip)
- **Commit:** `08a9b6c5134c9487d962057b111c4bfdc7c790f2` — docs: report the bounded B-20 repair round
- **Impl guide:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`
- **Implementation report:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1300.md`
- **Goal doc:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-goal.md`
- **First guide:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261221-0945.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1213.md`
- **Attempted cards:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1`
- **Source reports:** `docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.13.2
- **Reasoning tier applied:** Independent verification at standard/promoted, final authority, `claude-opus-5-5` at `high`. The repair card was implemented at standard/default by `claude-sonnet-5-5` at `high`, per the implementation report.
- **Protected admission:** `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=08a9b6c5134c9487d962057b111c4bfdc7c790f2`; `no_history_run_id=ae29f31453dab4982`; `execution_owner=verifier:06a30147e04ce47b`; `verdict_owner=verdict:06a30147e04ce47b`
- **Round evidence collection:** `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-b20 --guide docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md --wave 1 --admitted-head 08a9b6c5134c9487d962057b111c4bfdc7c790f2 --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r3-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-1 --verification docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1213.md` exited 0 at `08a9b6c5134c9487d962057b111c4bfdc7c790f2` (launch step `02-collect`). With the wave collection `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r3-w1/collect.json` it fed `round_evidence.py admitted-state --cards IMPL-1`, which exited 0 and derived three complete, clean writers: `a57de2e28eb4668f3` (IMPL-1), `orchestrator:integration-w1-f17429b224ef` and `orchestrator:integration-final-08a9b6c5134c`.
- **Routing receipt:** Source set OP-01 (dirty card IMPL-1) and the carried IV-01, both open. Route `independent verification`, authority `final`, capability protected-dispatch-request-v2, rung standard/promoted. Expected and started HEAD `08a9b6c5134c9487d962057b111c4bfdc7c790f2`. Workspace: the dedicated clean read-only checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r3-w1/verify-target`, with drafts, a gate clone, a reading clone, a probe clone and a control clone under the verifier scratch directory. Execution owner `verifier:06a30147e04ce47b`, verdict owner `verdict:06a30147e04ce47b`. Payload byte count and SHA-256 matched before reading; protocol digest `eea202ff…a6c33f9` matched. All three originals were read whole through `context_packet.py read-source` (`decision: full-read`), and the previous head and the round-1 report were read from the checkout. No fallback or escalation.
- **Cost vector:** One protected launch, zero child agents. Token use and spend unavailable. One full-suite run (517.1 s runner time), one quality-gate run, one managed probe batch of 4 singletons and 8 command actions in 15.6 s, three source readings (OP-01, OP-02 and IV-01 with its sweep), and 44 independent edge-case checks in temporary repositories. prompt/context bytes: 36886 B, with 104152 B of original files and 38905 B of the previous head read separately.
- **Managed-probe capacity evidence:** max_live_owners=2, max_managed_bytes=1000000000, min_free_bytes=100000000. Estimate 124055552 B allocated (115107064 B logical) by git ls-tree blob sizes rounded to 4096 B plus directory and Git overhead. Observed managed logical/allocated bytes 0/0 before, 115246788/123322368 at allocation, 0/0 after closeout. Live owners 0 → 1 → 0. No refusal. Result `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r3-w1/launch-verify/verifier/probes.json` SHA-256 `42c12efd25df018fb4eaa701f62d4a41026e89e85ad50574a59ef3adf603b834`; the batch exited 1 only because `PROBE-02`'s measured red set held three more names than predicted.
- **Managed-probe owner closeout:** `{"clean":true,"lease_absent":true,"owner":"verifier:06a30147e04ce47b","path":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/5732147fc8295c3f29d2756c45743d01bde7e426847c02ed8051281e5c0c181f/verifier-bdd55aac27c0928449b4af9b349b5fbf","path_absent":true,"proof_error":null,"registration_absent":true,"resource_path":null,"resource_path_absent":true}`
- **Source-integrity evidence:** The probe source was a fresh clone of `08a9b6c5134c9487d962057b111c4bfdc7c790f2` at `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r3-w1/launch-verify/verifier/probe-repo` holding only the untracked spec file. Before and after the batch, HEAD, porcelain status with untracked files, the index listing, all tracked bytes, `.git/config`, every ref, the Git administration listing (outside objects and logs) and the worktree list were byte-identical. After closeout the same components were identical to a control clone of the same commit carrying the same spec. The verify-target checkout stayed clean at `08a9b6c5134c9487d962057b111c4bfdc7c790f2` throughout.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r3-w1/launch-verify/verifier/probe-repo --assert-clean --json` exited 0 and returned `{"allocated_byte_method":"st_blocks*512 when the filesystem exposes st_blocks","allocated_bytes":0,"common_directories":[],"duplicate_owners":[],"filesystem_caveat":"allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and hardlinks can make them differ from physical reclaim","logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"managed_root":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/5732147fc8295c3f29d2756c45743d01bde7e426847c02ed8051281e5c0c181f","private_object_stores":[],"registry_path_divergence":[],"repository":"sha256:5732147fc8295c3f29d2756c45743d01bde7e426847c02ed8051281e5c0c181f","rows":[],"schema_version":1,"source_common_dir":"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r3-w1/launch-verify/verifier/probe-repo/.git","timestamp":"2026-12-21T12:06:09.385176+00:00","unique_common_directory_count":0,"violations":[]}`

## Protected independent admission

```json
{"admission_started_at":"2026-12-21T11:58:20.144Z","admitted_writer_rows":[{"final_head":"f17429b224ef972a324fa5cc535baff6296ce78d","joined_at":"2026-12-21T11:28:16.476455+00:00","owner":"a57de2e28eb4668f3","terminal_receipt":{"actual_changed_paths":["tests/test_lifecycle_gate_dispatch.py","tools/lifecycle_gate_dispatch.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"236ba18d068a57c8ae872b333d7bf552c8804aac","final_head":"f17429b224ef972a324fa5cc535baff6296ce78d","owner":"a57de2e28eb4668f3","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"08a9b6c5134c9487d962057b111c4bfdc7c790f2","joined_at":"2026-12-21T11:57:27.340495+00:00","owner":"orchestrator:integration-final-08a9b6c5134c","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20261221-0945-stages-20261221-1005.md","docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1300.md"],"cards":[],"collector_status":"normal","expected_base":"f17429b224ef972a324fa5cc535baff6296ce78d","final_head":"08a9b6c5134c9487d962057b111c4bfdc7c790f2","owner":"orchestrator:integration-final-08a9b6c5134c","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"f17429b224ef972a324fa5cc535baff6296ce78d","joined_at":"2026-12-21T11:28:16.963961+00:00","owner":"orchestrator:integration-w1-f17429b224ef","terminal_receipt":{"actual_changed_paths":["tests/test_lifecycle_gate_dispatch.py","tools/lifecycle_gate_dispatch.py"],"cards":[],"collector_status":"normal","expected_base":"236ba18d068a57c8ae872b333d7bf552c8804aac","final_head":"f17429b224ef972a324fa5cc535baff6296ce78d","owner":"orchestrator:integration-w1-f17429b224ef","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["a57de2e28eb4668f3","orchestrator:integration-final-08a9b6c5134c","orchestrator:integration-w1-f17429b224ef"],"execution_owner":"verifier:06a30147e04ce47b","expected_base":"08a9b6c5134c9487d962057b111c4bfdc7c790f2","issued_at":"2026-12-21T11:58:20.144Z","no_history_run_id":"ae29f31453dab4982","verdict_owner":"verdict:06a30147e04ce47b"},"dispatch_payload_binding":{"envelope_sha256":"c7b1f15e5f6293685a4fdb8e19abd645508d98ee510c89efa6b0fb465f488d78","expected_base":"08a9b6c5134c9487d962057b111c4bfdc7c790f2","instruction_sha256":"c00be894537d5169c132f65823af61a8fc3a885c84182c4c5a617d9b46da8ce3","native_message":"opaque","payload_bytes":36886,"payload_encoding":"plaintext-utf8","payload_sha256":"d204398bd1299129be16751b6bc46a57b282f781ae130a875ddd82e36c6bb916","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":35671,"path":"docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md","sha256":"28778d9b08cc417d6b2e3c2f9c912b3a3aed84c5571fbdff1f1c9256c7c950dc"},{"bytes":49409,"path":"docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1300.md","sha256":"5c357888783c277ec99a71f868e2e987184aaff142ebff6f98aa821bc922b0d9"},{"bytes":19072,"path":"docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md","sha256":"c4463217e80942dc4acf6e316b7348251add206e16df40b68ada16314868f7ad"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 7626/7626 in 517.1 s across 196 modules, empty `Failing records:`, `LANE modules=11 differential=0 held=0 stale=0 flaky=0`; `08a9b6c5134c9487d962057b111c4bfdc7c790f2` fresh run in a clone. Reuse of the implementation report's run record was refused by `round_evidence.py gate-reuse` (the round's stage-table file under `docs/cycle-state/` changed after the measured commit and the committed boundary does not declare it unread). |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r3-w1/close-round/quality-gates.sh` (SHA-256 `d91adbc40d3fc57710a1febf7ab56ffca2e85efdc850af17f25c7c0be5e1e56a`, the published `CLAUDE.md` block lines 2–12) exit 0; stages 11/11; `08a9b6c5134c9487d962057b111c4bfdc7c790f2` fresh run in the same clone. Reuse refused for the same reason. |
| holistic audit | PASS | Independent six-part walk completed at `08a9b6c5134c9487d962057b111c4bfdc7c790f2` in `## Holistic audit`; it emitted no new finding. |

Both whole-tree gates ran in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r3-w1/launch-verify/verifier/gate-clone`, a plain clone of the verified commit, with `VIRTUAL_ENV` and `PYTHONPATH` unset and the skills runtime first on `PATH` (Python 3.14.11). Full log 18529 B, SHA-256 `3817bcc2fd6951c1e3b7d67cd8e7dd6fb28690508444438a965ea56c4a7d8220`; quality log 8376 B, SHA-256 `613d3d76622f7af15b95e4436b16d2eb9baef05e10f0048a7c445fdf88584d17`, ending `QUALITY GATES OK`. The five published floors read 94% (91), 88% (83), 88% (83), 88% (85) and 98% (95). `finding_guard.py check` (2,163 findings, 80 open, 0 changed since the base), `skill_payload_budget.py` (largest skill `impl-guide` 47,490 B; orchestration code 4,393,284 B against 4,420,000 B), Ruff format and lint, mypy and ShellCheck all exited 0. As file totals, `tools/lifecycle_gate_dispatch.py` measures 83% and `tools/gate_depth.py` 97%.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 2 |
| ✅ Implemented | 2 (100%): IMPL-1 here, IMPL-2 cumulatively from `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1122.md` |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points (re-measured card) | 6 |
| DoD points met | 6 (100%) |
| Tests required | 2 named scenarios plus the previous head's repair requirement (four counterexamples) |
| Tests existing | 2 new tests in `tests/test_lifecycle_gate_dispatch.py` covering the four counterexamples, each with a broken control |
| Tests passing | all, inside the fresh whole-tree run |
| Falsifiability samples recorded | 1 of 1 walked card |
| Branch coverage (changed files) | file totals: `tools/lifecycle_gate_dispatch.py` 83%, `tools/gate_depth.py` 97% |
| Mutation score (changed files) | N/A — no configured mutation tool; 4 of 4 sampled mutations reddened their test |
| New findings (holistic audit) | 0 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | verified | At `08a9b6c5134c9487d962057b111c4bfdc7c790f2` the OP-01 reading printed `True True False True True True`. The direct route now runs `python -P -m unittest <name>`, with the name taken from the file's first non-package ancestor. Each of the previous head's four counterexamples now returns 0 with `Ran 1 test` and 1 when the staged file's own assertion is broken; the round-1 `test/` case passes with and without `test/__init__.py`. 44 of 44 independent edge-case checks matched the card. 4 of 4 sampled mutations reddened their test. The IV-01 reading prints `1` and its sweep finds 0 instances. |
| `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-2` | not checked | Not re-measured: no file in its declared scope changed between `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f` (the commit the previous head names) and `08a9b6c5134c9487d962057b111c4bfdc7c790f2`. It stays verified through `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1122.md`. |

## Verification chain

- Report under test: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1300.md`
- Previous verification-chain head: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1213.md`
- New head: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1314.md`
- Attempted set: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1`
- Re-measured set: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1`, `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-2`

---

## Probe results

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r3-w1/launch-verify/verifier/probe-repo --ref 08a9b6c5134c9487d962057b111c4bfdc7c790f2 --owner verifier:06a30147e04ce47b --spec .b20-verify/impl1.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | `tools/lifecycle_gate_dispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgbmFtZSA9IHBhdGguc3RlbVxuIiwib2xkIjoiICAgICAgICBuYW1lID0gXCIuXCIuam9pbihwYXRoLnJlbGF0aXZlX3RvKHRvcCkud2l0aF9zdWZmaXgoXCJcIikucGFydHMpXG4iLCJ0YXJnZXQiOiJ0b29scy9saWZlY3ljbGVfZ2F0ZV9kaXNwYXRjaC5weSJ9` | `batch-1 --spec .b20-verify/impl1.json` | match | `test_a_test_inside_a_package_chain_is_imported_from_the_chain_top` |
| `PROBE-02` | `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | `tools/lifecycle_gate_dispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgYXJndiA9IFtfUFlUSE9OLCBcIi1tXCIsIFwidW5pdHRlc3RcIiwgXCJkaXNjb3ZlclwiLCBcIi1zXCIsIHN0cihwYXRoLnBhcmVudCksIFwiLXRcIiwgc3RyKHRvcCksIFwiLXBcIiwgcGF0aC5uYW1lXVxuIiwib2xkIjoiICAgICAgICBuYW1lID0gXCIuXCIuam9pbihwYXRoLnJlbGF0aXZlX3RvKHRvcCkud2l0aF9zdWZmaXgoXCJcIikucGFydHMpXG4gICAgICAgIGFyZ3YgPSBbX1BZVEhPTiwgXCItUFwiLCBcIi1tXCIsIFwidW5pdHRlc3RcIiwgbmFtZV1cbiIsInRhcmdldCI6InRvb2xzL2xpZmVjeWNsZV9nYXRlX2Rpc3BhdGNoLnB5In0` | `batch-1 --spec .b20-verify/impl1.json` | mismatch | `other`, `pkg`, `test_a_staged_test_file_runs_alone_and_its_own_result_decides`, `test_v` |
| `PROBE-03` | `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | `tools/lifecycle_gate_dispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgbmFtZSA9IFwiLlwiLmpvaW4ocGF0aC5yZWxhdGl2ZV90byh0b3ApLnBhcmVudC5wYXJ0cykgb3IgcGF0aC5zdGVtXG4iLCJvbGQiOiIgICAgICAgIG5hbWUgPSBcIi5cIi5qb2luKHBhdGgucmVsYXRpdmVfdG8odG9wKS53aXRoX3N1ZmZpeChcIlwiKS5wYXJ0cylcbiIsInRhcmdldCI6InRvb2xzL2xpZmVjeWNsZV9nYXRlX2Rpc3BhdGNoLnB5In0` | `batch-1 --spec .b20-verify/impl1.json` | match | `test_a_package_load_tests_hook_does_not_replace_the_staged_file` |
| `PROBE-04` | `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | `tools/lifecycle_gate_dispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBweXRob25fcGF0aCA9IGxpc3QobWFwKHN0ciwgKHRvcCwgcGF0aC5wYXJlbnQsIHJvb3QpKSlcbiIsIm9sZCI6IiAgICBweXRob25fcGF0aCA9IGxpc3QoZGljdC5mcm9ta2V5cyhtYXAoc3RyLCAodG9wLCBwYXRoLnBhcmVudCwgcm9vdCkpKSlcbiIsInRhcmdldCI6InRvb2xzL2xpZmVjeWNsZV9nYXRlX2Rpc3BhdGNoLnB5In0` | `batch-1 --spec .b20-verify/impl1.json` | match | `test_runner_modules_keep_the_runner_and_other_files_run_directly` |

The spec ran as singletons (`evidence-plan-omitted`): 4 probes planned and started, 4 baselines measured, 4 mutations, 8 command actions, 4 restorations verified, one reset, no failure, nothing skipped. Each probe's inner command is the one test method named in its predicted set, run as `python3 -m unittest tests.test_lifecycle_gate_dispatch.ConsumerTargetedGateTests.<method>`. `PROBE-02` is a `mismatch` only because its measured red set also holds `other`, `pkg` and `test_v`. Those are the failing records that the restored discovery route's child runs print into the same stream: the import failures of the broken `other` and `pkg` packages, and the nested failing `test_v`. The sampled test reddened as predicted.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | 11 | 4 — S=ceil(sqrt(11))=4. Ordered identities are the new or changed assertion statements of `236ba18d..f17429b2` in `tests/test_lifecycle_gate_dispatch.py`: 4745, 4783, 4784, 4786, 4806, 4807, 4810, 4924, 4945, 4971, 5012. Sampled index floor(i·11/4), i=0..3: 4745, 4784, 4807 and 4945. | `PROBE-01`..`PROBE-04` in `## Probe results`, one product mutation per sampled assertion: `PROBE-01` names the module by its stem, `PROBE-02` restores the discovery route, `PROBE-03` loads the package instead of the module, `PROBE-04` stops de-duplicating the import path. | `PROBE-01`, `03` and `04` each reddened exactly their sampled test. `PROBE-02` reddened its sampled test plus three child records (`other`, `pkg`, `test_v`). | byte-identical, 4 of 4 verified |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md#OP-01` | `python3 -c "import pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tools import gate_depth as G,lifecycle_gate_dispatch as D;d=P.Path(tempfile.mkdtemp()).resolve();[S.run(['git',*a],cwd=d,check=True) for a in (['init','-q'],['config','user.email','t@e'],['config','user.name','t'])];(d/'scripts').mkdir();(d/'scripts/widget.py').write_text('def val():\n    return 1\n');(d/'scripts/test_widget.py').write_text('import unittest,widget\nclass T(unittest.TestCase):\n    def test_v(self): self.assertEqual(widget.val(),1)\nif __name__==\"__main__\": unittest.main()\n');(d/'scripts/orphan.py').write_text('X=1\n');S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);rt=bool(G.test_reach(d,('scripts/test_widget.py',))['default']);rc=bool(G.test_reach(d,('scripts/widget.py',))['default']);ro=bool(G.test_reach(d,('scripts/orphan.py',))['default']);ns={'D':D,'d':d,'S':S,'nl':chr(10)};exec('def run_gate(p,txt):\n (d/p).write_text(txt)\n S.run([\"git\",\"add\",p],cwd=d,check=True)\n try:\n  r=D.targeted_gate(d,D.derive_staged_gate_plan(d),inline=True)\n except D.DispatchRefused as e:\n  r=str(e).split(\":\")[0]\n S.run([\"git\",\"reset\",\"-q\",\"--hard\",\"HEAD\"],cwd=d,check=True)\n return r\nbase=(d/\"scripts/test_widget.py\").read_text()\nok=run_gate(\"scripts/test_widget.py\",base+\"# ok\"+nl)==0\nrf=run_gate(\"scripts/test_widget.py\",base.replace(\"1)\",\"2)\"))\nfail=isinstance(rf,int) and rf!=0\norph=run_gate(\"scripts/orphan.py\",\"X=2\"+nl)==\"TARGETED_GATE_SELECTS_NOTHING\"\n',ns);print(rt,rc,ro,ns['ok'],ns['fail'],ns['orph'])"` — from the toolkit root | `True True False True True True` | `08a9b6c5134c9487d962057b111c4bfdc7c790f2` |

The OP-02 reading also printed its target, `[('IMPL-1', 'echo ok')] [] True True`, at `08a9b6c5134c9487d962057b111c4bfdc7c790f2`. It has no row because its card was not re-measured in this report.

---

## Per-card verification

### IMPL-1 — Discover and run Python tests outside `tests/` for the targeted gate ✅

**Status:** Implemented. The repair removes the one root cause the previous head recorded. `_run_test_file` (`tools/lifecycle_gate_dispatch.py:1990-2032`) no longer runs `unittest discover` over the staged file's directory. It loads exactly that module by its dotted name relative to its first non-package ancestor (never above the root). That ancestor comes first on `PYTHONPATH`, and `-P` keeps the working directory off `sys.path`. Only the staged file's own tests run, so its own result decides the status.

**DoD checklist:**
- [x] reading — printed `True True False True True True` at `08a9b6c5134c9487d962057b111c4bfdc7c790f2`, exit 0, run verbatim from a clone root.
- [x] judgment, target value — met by the reading above: self-reach, sibling-import reach, the orphan reaching nothing, 0 for the passing run, 1 for the broken assertion, and the unchanged refusal.
- [x] judgment, supported shapes — Re-measured in fresh temporary repositories with the inline gate. Discovery and identifiers: `tests/test_top.py` → `tests.test_top`, `tests/unit/test_x.py` → `tests.unit.test_x`, `scripts/a_test.py` → `scripts.a_test`, `x/y/test_z.py` → `x.y.test_z`. Reach: `import X.Y`, `from X import Y`, `from X.Y import Z`, `import X.Y.Z`, the sibling `import widget` (reaching `scripts/widget.py` and not `other/widget.py`), and a root-relative `spec_from_file_location` path string. Execution: a `TestCase` module with and without `__main__`; `*_test.py`; a hyphenated directory; a package chain with `from . import` and a two-level chain with `from .. import`; a namespace directory under a package; a main-only script passing (0) and failing (1). Each passing case has a broken control returning non-zero. The previous head's four counterexamples now pass: (1) `scripts/test_widget.py` beside a failing nested `scripts/pkg/test_widget.py` returns 0, `Ran 1 test`; (2) beside `scripts/pkg/__init__.py` that cannot import it returns 0; (3) a root-level `test_root.py` beside an unimportable `other/` returns 0; (4) a failing `pkg/test_b.py` under a pattern-ignoring package `load_tests` returns 1. Each broken control returns 1, and the passing `pkg/test_b.py` returns 0. Further isolation checks: an unimportable sibling module in the same package, and same-named test files at the root and in `scripts/` that fail, each leave the staged file's status at its own result.
- [x] judgment, out-of-scope shapes — a pytest-only module with neither a `TestCase` nor a `__main__` block returns 1 and starts no process. A `TestCase` with no test methods returns 5. A same-directory bare-filename loader path reaches nothing, as the card declares.
- [x] judgment, this repository — `test_reach` equals `git show 9162f53f:tools/gate_depth.py` loaded from a file for `tools/gate_depth.py` (101/7), `references/finding_guard.py` (125/9), `tests/test_gate_depth.py` (2/0) and `README.md` (0/0), in both halves. `test_this_repository_still_routes_its_tests_through_the_runner_alone` passes in the fresh run.
- [x] judgment, module pass — all nine named modules are inside the fresh whole-tree run, exit 0; `tools/*` coverage 88% (floor 83%), and the published local block passed.

**Tests:** `test_a_staged_test_file_runs_alone_and_its_own_result_decides` pins counterexamples 1–3, each a passing case with `Ran 1 test` plus a broken control. `test_a_package_load_tests_hook_does_not_replace_the_staged_file` pins counterexample 4 and its passing control. The round-1 `test/` case stays pinned by `test_a_directory_named_like_an_importable_package_still_runs_its_tests`, and both IV-01 controls import `from lib import only`. The argv and `PYTHONPATH` assertions were updated to the module form, not weakened. The fresh run counts 7,626 tests, two more than the previous head's 7,624.

**Edge cases:** All five guide edge cases measured as stated. The orphan refusal text is byte-for-byte unchanged. A test under `.venv/`, a `pyvenv.cfg` directory, `node_modules/`, `__pycache__/`, `build/`, `dist/` or `pkg.egg-info/` is never discovered, and the product file it alone imports stays refused. A failing `TestCase` without a main block returns non-zero, and one with no methods returns 5. A set reaching only `tests/unit/test_x.py` runs it directly and never starts `concurrent_test_run.py`. `import widget` reaches only `scripts/widget.py`.

**Architecture:** One function changed, with no flag, registry or state. The direct route and the runner route stay split by runner membership, as the card requires.

**Convention fit:** ✅ `_to_stderr`, `_PYTHON` and the existing environment handling are reused. No dependency was added. The removed `glob` import was orphaned by the change.

**Notes:** `-P` needs Python 3.11 or later; `_PYTHON` is the toolkit's own interpreter, and `pyproject.toml` requires 3.12.

---

## Holistic audit

### Consistency across cards — ✅

Only IMPL-1's two files changed since the previous head's verified commit, and neither lies in IMPL-2's declared scope. As a regression check, the OP-02 reading still printed `[('IMPL-1', 'echo ok')] [] True True` at `08a9b6c5134c9487d962057b111c4bfdc7c790f2`.

### Regressions — ✅

The fresh run read 7,626 tests, with an empty failing-record block and no lane difference. No card that an earlier report marked `verified` is downgraded. The guide declares no acceptance sweep.

### Missed aspects — ✅

The repair set was exactly IMPL-1. The below-floor IV-01 holds: its reading prints `1` against a target of at least 1, and its sweep finds 0 instances against a target of 0. Its one bound card is freshly verified here, so it closes in `## Resolved prior IVs`. The guide, Goal doc, parent plan and implementation report agree on Goal doc, First guide, Parent cycle, floor `medium` and profile `default`. Git orders the previous head `6b8f33d1`, reservation `236ba18d`, writer integration `f17429b2` and report `08a9b6c5`, each descending from the one before.

### Implementation cleanliness — ✅

No debug output, commented-out code or TODO in the diff. No integration repair was declared, and the docstring describes the new route accurately. No other file describes the old per-file discovery route.

### Quality metrics — ✅

The five published floors read 94% (91), 88% (83), 88% (83), 88% (85) and 98% (95). `finding_guard.py check`, `skill_payload_budget.py`, Ruff format and lint, mypy and ShellCheck all exited 0. No mutation tool is configured; the falsifiability samples stand in.

### Security & performance of new code — ✅

The route still executes only repository code under the gate's own interpreter. It now imports one module and its own package chain, instead of every package below the start directory. It adds no network access, credentials or unbounded loop.

---

## Findings (sorted by severity)

No new target IV.

## Resolved prior IVs

| Finding | Cards | Evidence |
|---|---|---|
| `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1122.md#IV-01` | `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | At `08a9b6c5134c9487d962057b111c4bfdc7c790f2` the IV-01 reading printed `1` (target at least 1) and its sweep `grep -rn '".venv/test_only.py": "import only' tests` found 0 instances (exit 1, target 0). IMPL-1 is freshly `verified` in this report. |

## Expected effects

None: this report emits no new finding.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep the pre-existing residue pin rationale; this round does not touch it.","judgment":"legitimate-why","lines":31,"path":"tests/test_lifecycle_gate_dispatch.py","start":3604},{"decision":"Keep the pre-existing three-run gate rationale; this round does not touch it.","judgment":"legitimate-why","lines":28,"path":"tools/lifecycle_gate_dispatch.py","start":240}],"judgments":[{"decision":"pass","evidence":"The repair targets the one cause behind the four round-2 counterexamples: unittest discovery loads more than the staged file. Loading the module by its own dotted name from its first non-package ancestor fixes all four, and it keeps the test/ case of round 1 with and without test/__init__.py. Measured in fresh temporary repositories: each staged passing file returns 0 with Ran 1 test, and each broken control returns 1.","rule":"Think Before Coding","subject":"tools/lifecycle_gate_dispatch.py::_run_test_file"},{"decision":"pass","evidence":"One argv line replaces the two discover lines. The existing ancestor walk moves above the branch, and the import path is de-duplicated with dict.fromkeys. No helper, flag or state is added. The three outcomes keep their shape: a TestCase module, a main-block script, and a fail-closed refusal.","rule":"Simplicity First","subject":"tools/lifecycle_gate_dispatch.py::_run_test_file"},{"decision":"pass","evidence":"Between 236ba18d and f17429b2 only _run_test_file, its docstring and the now unused glob import changed in tools/lifecycle_gate_dispatch.py. tools/gate_depth.py and tests/test_gate_depth.py are byte-identical. The test edits are the renamed argv helper, the assertions that named the old argv, and two new tests.","rule":"Surgical Changes","subject":"tools/lifecycle_gate_dispatch.py::_run_test_file"},{"decision":"pass","evidence":"Each round-2 counterexample now has a pinned passing case and a broken control. The verifier's four sampled mutations each reddened their sampled test: name by stem, restored discovery, loading the package instead of the module, and an undeduplicated import path. The OP-01 reading printed True True False True True True at 08a9b6c5.","rule":"Goal-Driven Execution","subject":"tests/test_lifecycle_gate_dispatch.py::ConsumerTargetedGateTests"}],"measurement":{"base":"236ba18d068a57c8ae872b333d7bf552c8804aac","changed_paths":[{"base":{"blob_oid":"43c8a9c33e34416ac7c04249d996b8e9952eef47","bytes":1809,"sha256":"9c435f46ca3c6c9962358f26a8c9e7c1913c530ef858b3efb33dece65ec43ae4"},"head":{"blob_oid":"41b4c48e289028c951d64250b392a61c700c8135","bytes":2099,"sha256":"0178addb377f177d8912a73e9a193eda9fbf0e38f3aeeeafbf04ab401c9efd31"},"old_path":"docs/cycle-state/review-cycle-delivery-20261221-0945-stages-20261221-1005.md","path":"docs/cycle-state/review-cycle-delivery-20261221-0945-stages-20261221-1005.md","status":"M"},{"base":null,"head":{"blob_oid":"9755d8e1676e2dd9a3c68b4db5620639fa094ddc","bytes":49409,"sha256":"5c357888783c277ec99a71f868e2e987184aaff142ebff6f98aa821bc922b0d9"},"old_path":null,"path":"docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1300.md","status":"A"},{"base":{"blob_oid":"9519ba44bcb3bdf879123c8485bca8b43cc88054","bytes":223156,"sha256":"b91dad119d8b99074f7e5da1a5d4d6a1ecd9bd6ee29c3d5bbd68cfcd14a7c51d"},"head":{"blob_oid":"d77bd69b0e1d83cb2beb64f8b86460dcdcceb710","bytes":226122,"sha256":"96f6ae8b2626c8cee1186b82aae599a718faf77aaf5d884ef5002d623819cea3"},"old_path":"tests/test_lifecycle_gate_dispatch.py","path":"tests/test_lifecycle_gate_dispatch.py","status":"M"},{"base":{"blob_oid":"d3a14045cd76bc55f5f731d369020c11f795e2c6","bytes":96420,"sha256":"2fa5ccd991db81f79697c77416286344dc678c191e7ed958f72c96d473c6270b"},"head":{"blob_oid":"fc56ea39369a7b7947f08122a342ba69b5c77c2b","bytes":96661,"sha256":"471d4d8f9a958949f680c1fbda074382301e8f8eb1dbbba99b50062e67cf7206"},"old_path":"tools/lifecycle_gate_dispatch.py","path":"tools/lifecycle_gate_dispatch.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"d77bd69b0e1d83cb2beb64f8b86460dcdcceb710","bytes":226122,"sha256":"96f6ae8b2626c8cee1186b82aae599a718faf77aaf5d884ef5002d623819cea3"},"metrics":{"code_lines":4650,"comment_lines":275,"comment_to_code":"275/4650","longest_comment_block":{"end":3634,"lines":31,"start":3604},"parser":"python-tokenize"},"path":"tests/test_lifecycle_gate_dispatch.py","status":"M"},{"head":{"blob_oid":"fc56ea39369a7b7947f08122a342ba69b5c77c2b","bytes":96661,"sha256":"471d4d8f9a958949f680c1fbda074382301e8f8eb1dbbba99b50062e67cf7206"},"metrics":{"code_lines":2144,"comment_lines":138,"comment_to_code":"138/2144","longest_comment_block":{"end":267,"lines":28,"start":240},"parser":"python-tokenize"},"path":"tools/lifecycle_gate_dispatch.py","status":"M"}],"head":"08a9b6c5134c9487d962057b111c4bfdc7c790f2","repository_distribution":{"longest_comment_block":{"count":290,"max":107,"median":"2/1","p90":11},"ratio":{"count":290,"max":"127/188","median":"2323/224842","p90":"78/1285"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

Probe results: 3 of 4 matched, and `PROBE-02` reddened its sampled test plus three child records; no green control. Card outcomes: IMPL-1 `verified` here, IMPL-2 cumulatively `verified` (`not checked` here). Formally open: none of this guide's target IVs; IV-01 is resolved here. OP-01 and OP-02 await the closing outcome. Product effects: the OP-01 reading prints its target, and every in-contract counterexample from the earlier heads now holds. The OP-02 reading also prints its target.

Publication note: this draft passes `round_close.py preflight --staged-gate` when the readers run from a toolkit checkout at the verified commit (`/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r3-w1/launch-verify/verifier/gate-clone`, exit 0). Run from the resolved toolkit `/Users/botmateusz/workspaces/claude/claude-skills`, whose checkout HEAD is the `main` tip rather than this branch, two staged readers of `tests/test_report_content_contract_2.py` refuse the report's `Commit` against that toolkit HEAD. The two previous heads met the same refusal.

✅ **Implementation complete** — cumulative closure covers both target cards, no target IV is open, and all global checks are green.

## Suggested CLAUDE.md Updates

None in this report. The implementation report already proposes the direct-run note for the next release wrap-up.

## Suggested Memory Updates

None. Cycle memory belongs to the coordinator.

## Handoff
- Source: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`, `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1300.md`, `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1213.md`
- Scope: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1`, `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-2`
- State: `verified`
- Evidence: `08a9b6c5134c9487d962057b111c4bfdc7c790f2` — `python3 tools/concurrent_test_run.py` passed 7626 tests and all 11 quality stages passed; the OP-01 reading printed its target; each of the four round-2 counterexamples returns 0 and its broken control 1.
- Next: `none`
