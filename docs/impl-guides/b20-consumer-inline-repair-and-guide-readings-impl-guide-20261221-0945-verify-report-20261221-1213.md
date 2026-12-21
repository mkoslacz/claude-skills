# Implementation Verification Report

**Delivery round:** 2 of 5
**Source:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`, `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1200.md`, `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1122.md`

## Verification moment
- **Date:** 2026-12-21 12:13:53 CET
- **Branch:** claude/b20-consumer-inline-repair-and-guide-readings-20261221 (the verifier's dedicated checkout is detached at that branch tip)
- **Commit:** `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f` — docs: report the bounded B-20 repair round
- **Impl guide:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`
- **Implementation report:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1200.md`
- **Goal doc:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-goal.md`
- **First guide:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261221-0945.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1122.md`
- **Attempted cards:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1`
- **Source reports:** `docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.13.2
- **Reasoning tier applied:** Independent verification standard/promoted, final authority, `claude-opus-5-5` at `high`. The repair card was implemented at standard/default by `claude-sonnet-5-5` at `high`, per the implementation report.
- **Protected admission:** `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f`; `no_history_run_id=a1e8acbeaa04bf52b`; `execution_owner=verifier:65273c26fd1dbcf1`; `verdict_owner=verdict:65273c26fd1dbcf1`
- **Round evidence collection:** `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-b20 --guide docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md --wave 1 --admitted-head 51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r2-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-1 --verification docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1122.md` exited 0 at `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f` (launch step `02-collect`). With the wave collection `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r2-w1/collect.json` it fed `round_evidence.py admitted-state --cards IMPL-1`, which exited 0 and derived three complete, clean writers: `ad561e74fb9a62c6c` (IMPL-1), `orchestrator:integration-w1-dae6577fe64e` and `orchestrator:integration-final-51ef79cd82b2`.
- **Routing receipt:** Source set OP-01 (dirty card IMPL-1) and the carried IV-01, open. Route `independent verification`, authority `final`, capability protected-dispatch-request-v2, rung standard/promoted. Expected and started HEAD `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f`. Workspace: the dedicated clean read-only checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r2-w1/verify-target`, with drafts, gate clone, reading clone and probe clone under the verifier scratch directory. Execution owner `verifier:65273c26fd1dbcf1`, verdict owner `verdict:65273c26fd1dbcf1`. Payload byte count and SHA-256 matched before reading; protocol digest `eea202ff…a6c33f9` matched. All three originals were read whole through `context_packet.py read-source` (`decision: full-read`), and the previous head was read from the checkout. No fallback or escalation.
- **Cost vector:** One protected launch, zero child agents. Token use and spend unavailable. One full-suite run (508.2 s runner time), one quality-gate run, one managed probe batch of 4 singletons and 7 command actions in 16.3 s, two source readings, one IV reading and 25 independent edge-case gate runs in temporary repositories. prompt/context bytes: 36886 B, with 103856 B of original files and 58056 B of the previous head read separately.
- **Managed-probe capacity evidence:** max_live_owners=2, max_managed_bytes=1000000000, min_free_bytes=100000000. Estimate 123949056 B allocated (115006410 B logical) by git ls-tree blob sizes rounded to 4096 B plus directory and Git overhead. Observed managed logical/allocated bytes 0/0 before, 115146038/123215872 at allocation, 0/0 after closeout. Live owners 0 → 1 → 0. No refusal. Result `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r2-w1/launch-verify/verifier/probes.json` SHA-256 `0703c30d0dbe9bb0e0923d96907474233e600dca0966fa5b5cad9f1ca56798ef`; the batch exited 1 only because `PROBE-02`'s measured red set held one more name than predicted.
- **Managed-probe owner closeout:** `{"clean":true,"lease_absent":true,"owner":"verifier:65273c26fd1dbcf1","path":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/f17d76e409f239e3aeec6b6d07c56c2cbfb3dcecef9589c6728e7279b464043e/verifier-1508e7a605bebd7c5e178e15f24d4199","path_absent":true,"proof_error":null,"registration_absent":true,"resource_path":null,"resource_path_absent":true}`
- **Source-integrity evidence:** The probe source was a fresh clone of `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f` at `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r2-w1/launch-verify/verifier/probe-repo` holding only the untracked spec file. After closeout, HEAD, porcelain status with untracked files, the index listing, all tracked bytes, `.git/config`, every ref, the Git administration listing (outside objects and logs) and the worktree list were each identical to a control clone of the same commit carrying the same spec. A whole-state digest taken before the batch differed afterwards only because it hashed `ls -la` modification times inside `.git`. The verify-target checkout stayed clean at `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f` throughout.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r2-w1/launch-verify/verifier/probe-repo --assert-clean --json` exited 0 and returned `{"allocated_byte_method":"st_blocks*512 when the filesystem exposes st_blocks","allocated_bytes":0,"common_directories":[],"duplicate_owners":[],"filesystem_caveat":"allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and hardlinks can make them differ from physical reclaim","logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"managed_root":"/private/var/folders/gz/7726f5_n3jg6r2nsx8svkcm40000gn/T/codex-managed-probe-worktrees-v1/f17d76e409f239e3aeec6b6d07c56c2cbfb3dcecef9589c6728e7279b464043e","private_object_stores":[],"registry_path_divergence":[],"repository":"sha256:f17d76e409f239e3aeec6b6d07c56c2cbfb3dcecef9589c6728e7279b464043e","rows":[],"schema_version":1,"source_common_dir":"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r2-w1/launch-verify/verifier/probe-repo/.git","timestamp":"2026-12-21T11:07:15.309296+00:00","unique_common_directory_count":0,"violations":[]}`

## Protected independent admission

```json
{"admission_started_at":"2026-12-21T10:58:42.340Z","admitted_writer_rows":[{"final_head":"7b0b3186c176322f0c0222fad3d70c76ac56fb52","joined_at":"2026-12-21T10:37:17.002797+00:00","owner":"ad561e74fb9a62c6c","terminal_receipt":{"actual_changed_paths":["tests/test_gate_depth.py","tests/test_lifecycle_gate_dispatch.py","tools/lifecycle_gate_dispatch.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"48fa0cea2b0dc4151d34043b8d6df9bfeb7332d5","final_head":"7b0b3186c176322f0c0222fad3d70c76ac56fb52","owner":"ad561e74fb9a62c6c","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f","joined_at":"2026-12-21T10:57:47.919166+00:00","owner":"orchestrator:integration-final-51ef79cd82b2","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20261221-0945-stages-20261221-1005.md","docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1200.md"],"cards":[],"collector_status":"normal","expected_base":"dae6577fe64e96b731d4d0e2375ed8cd768a2787","final_head":"51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f","owner":"orchestrator:integration-final-51ef79cd82b2","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"dae6577fe64e96b731d4d0e2375ed8cd768a2787","joined_at":"2026-12-21T10:37:17.457823+00:00","owner":"orchestrator:integration-w1-dae6577fe64e","terminal_receipt":{"actual_changed_paths":["tests/test_gate_depth.py","tests/test_lifecycle_gate_dispatch.py","tools/lifecycle_gate_dispatch.py"],"cards":[],"collector_status":"normal","expected_base":"48fa0cea2b0dc4151d34043b8d6df9bfeb7332d5","final_head":"dae6577fe64e96b731d4d0e2375ed8cd768a2787","owner":"orchestrator:integration-w1-dae6577fe64e","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["ad561e74fb9a62c6c","orchestrator:integration-final-51ef79cd82b2","orchestrator:integration-w1-dae6577fe64e"],"execution_owner":"verifier:65273c26fd1dbcf1","expected_base":"51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f","issued_at":"2026-12-21T10:58:42.340Z","no_history_run_id":"a1e8acbeaa04bf52b","verdict_owner":"verdict:65273c26fd1dbcf1"},"dispatch_payload_binding":{"envelope_sha256":"55803d06b7252c2b61dcf14d9cd54ff14b894a22388a3c3df7492a3f7eb30f36","expected_base":"51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f","instruction_sha256":"bf1f29456ec7f728e6426bc363fb0cde240d07788a4c8c9ffa157862659e8847","native_message":"opaque","payload_bytes":36886,"payload_encoding":"plaintext-utf8","payload_sha256":"d39ef9f13cb51e01bf7cd2f59ff4b7dc3a71a9c543f3412cf5cfea6f6007f6e6","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":35671,"path":"docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md","sha256":"28778d9b08cc417d6b2e3c2f9c912b3a3aed84c5571fbdff1f1c9256c7c950dc"},{"bytes":49113,"path":"docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1200.md","sha256":"6e9cc42130426dc46b6da3be94cd259986fa437d38432c9f7242908d1048f871"},{"bytes":19072,"path":"docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md","sha256":"c4463217e80942dc4acf6e316b7348251add206e16df40b68ada16314868f7ad"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 7624/7624 in 508.2 s across 196 modules, empty `Failing records:`, `LANE modules=11 differential=0 held=0 stale=0 flaky=0`; `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f` fresh run in a clone. Reuse of the implementation report's run record was refused by `round_evidence.py gate-reuse` (the round's stage-table file under `docs/cycle-state/` changed after the measured commit and the committed boundary does not declare it unread). |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r2-w1/close-round/quality-gates.sh` (SHA-256 `d91adbc40d3fc57710a1febf7ab56ffca2e85efdc850af17f25c7c0be5e1e56a`, the published `CLAUDE.md` block lines 2–12) exit 0; stages 11/11; `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f` fresh run in the same clone. Reuse refused for the same reason. |
| holistic audit | PASS | Independent six-part walk completed at `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f` in `## Holistic audit`; it emitted no new finding. |

Both whole-tree gates ran in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r2-w1/launch-verify/verifier/gate-clone`, a plain clone of the verified commit, with `VIRTUAL_ENV` and `PYTHONPATH` unset and the skills runtime first on `PATH` (Python 3.14.11). Full log 18529 B, SHA-256 `74905cea91ffd70c04f09d8697171002f4b8631bfc82b7e46b78528a0d067f75`; quality log 8376 B, SHA-256 `7c570b43451b08d9d8dc7388c5e3dfea32134a4b3c9049a100dc19685be169b4`, ending `QUALITY GATES OK`. The five published floors read 94% (91), 88% (83), 88% (83), 88% (85) and 98% (95). `finding_guard.py check` (2,163 findings, 80 open, 0 changed since the base), `skill_payload_budget.py` (largest skill `impl-guide` 47,490 B; orchestration code 4,393,043 B against 4,420,000 B), Ruff format and lint, mypy and ShellCheck all exited 0. `tools/lifecycle_gate_dispatch.py` measures 83% as a file total.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 2 |
| ✅ Implemented | 1 (50%), IMPL-2 cumulatively from the previous head |
| ⚠️ Partial | 1 (50%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points (re-measured card) | 6 |
| DoD points met | 5 (83%) |
| Tests required | 2 named scenarios plus the previous head's `test/` repair requirement |
| Tests existing | 2 new tests in `tests/test_lifecycle_gate_dispatch.py`, both IV-01 controls rewritten |
| Tests passing | all, inside the fresh whole-tree run |
| Falsifiability samples recorded | 1 of 1 walked card |
| Branch coverage (changed files) | branch-enabled file total: `tools/lifecycle_gate_dispatch.py` 83% |
| Mutation score (changed files) | N/A — no configured mutation tool; 4 of 4 sampled mutations reddened their test |
| New findings (holistic audit) | 0 |

## Completion score: 50%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | partial | At `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f` the OP-01 reading printed `True True False True True True`, and the previous head's `test/test_x.py` counterexample now returns 0 with or without `test/__init__.py` and 1 when broken. The new direct route runs `unittest discover` over the file's whole directory, so it loads more than the staged file. A passing staged `scripts/test_widget.py` returns 1 when a sub-package holds a failing `test_widget.py` or an `__init__.py` that cannot import. A root-level `test_root.py` returns 1 when any package in the repository cannot import. A failing staged `pkg/test_b.py` returns 0 when `pkg/__init__.py` defines a `load_tests` that loads only `pkg.test_a`. 4 of 4 sampled mutations reddened their test. |
| `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-2` | not checked | Not re-measured: no file in its declared scope changed between `4a42ea391463c239afbfa6c1499bcfceb72cd441` (the commit the previous head names) and `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f`. It stays verified through `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1122.md`. |

## Verification chain

- Report under test: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1200.md`
- Previous verification-chain head: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1122.md`
- New head: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1213.md`
- Attempted set: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1`
- Re-measured set: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-2`

---

## Probe results

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r2-w1/launch-verify/verifier/probe-repo --ref 51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f --owner verifier:65273c26fd1dbcf1 --spec .b20-verify/impl1.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | `tools/gate_depth.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgXCIuXCIgaW4gZGlyZWN0b3J5Lm5hbWVbOjBdXG4iLCJvbGQiOiIgICAgICAgIFwiLlwiIGluIGRpcmVjdG9yeS5uYW1lXG4iLCJ0YXJnZXQiOiJ0b29scy9nYXRlX2RlcHRoLnB5In0` | `batch-1 --spec .b20-verify/impl1.json` | match | `test_a_copy_under_a_skipped_directory_changes_no_reading` |
| `PROBE-02` | `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | `tools/lifecycle_gate_dispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgYXJndiA9IFtfUFlUSE9OLCBcIi1tXCIsIFwidW5pdHRlc3RcIiwgbW9kdWxlXVxuIiwib2xkIjoiICAgICAgICBhcmd2ID0gW19QWVRIT04sIFwiLW1cIiwgXCJ1bml0dGVzdFwiLCBcImRpc2NvdmVyXCIsIFwiLXNcIiwgc3RyKHBhdGgucGFyZW50KV1cbiAgICAgICAgYXJndiArPSBbXCItdFwiLCBzdHIodG9wKSwgXCItcFwiLCBnbG9iLmVzY2FwZShwYXRoLm5hbWUpXVxuIiwidGFyZ2V0IjoidG9vbHMvbGlmZWN5Y2xlX2dhdGVfZGlzcGF0Y2gucHkifQ` | `batch-1 --spec .b20-verify/impl1.json` | mismatch | `test_a_directory_named_like_an_importable_package_still_runs_its_tests`, `test_widget` |
| `PROBE-03` | `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | `tools/lifecycle_gate_dispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICByZXR1cm4gMCAqIGludChfdG9fc3RkZXJyKGFyZ3YsIGN3ZD1yb290LCBlbnY9cnVuX2Vudmlyb25tZW50KS5yZXR1cm5jb2RlKVxuIiwib2xkIjoiICAgIHJldHVybiBpbnQoX3RvX3N0ZGVycihhcmd2LCBjd2Q9cm9vdCwgZW52PXJ1bl9lbnZpcm9ubWVudCkucmV0dXJuY29kZSlcbiIsInRhcmdldCI6InRvb2xzL2xpZmVjeWNsZV9nYXRlX2Rpc3BhdGNoLnB5In0` | `batch-1 --spec .b20-verify/impl1.json` | match | `test_a_directory_named_like_an_importable_package_still_runs_its_tests` |
| `PROBE-04` | `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | `tools/lifecycle_gate_dispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgYXJndiArPSBbXCItdFwiLCBzdHIocm9vdCksIFwiLXBcIiwgZ2xvYi5lc2NhcGUocGF0aC5uYW1lKV1cbiIsIm9sZCI6IiAgICAgICAgYXJndiArPSBbXCItdFwiLCBzdHIodG9wKSwgXCItcFwiLCBnbG9iLmVzY2FwZShwYXRoLm5hbWUpXVxuIiwidGFyZ2V0IjoidG9vbHMvbGlmZWN5Y2xlX2dhdGVfZGlzcGF0Y2gucHkifQ` | `batch-1 --spec .b20-verify/impl1.json` | match | `test_runner_modules_keep_the_runner_and_other_files_run_directly` |

The spec ran as singletons (`evidence-plan-omitted`): 4 probes planned and started, 4 baselines measured, 4 mutations, 7 command actions, 4 restorations verified, one reset, no failure, nothing skipped. Each probe's inner command is the one test method named in its predicted set, run as `python3 -m unittest tests.<module>.<Class>.<method>`. `PROBE-02` is a `mismatch` only because its measured red set also holds `test_widget`, the failing record that the child `-m unittest test.test_widget` run prints into the same stream when the mutation restores the old dotted route. The sampled test reddened as predicted.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` | 13 | 4 — S=ceil(sqrt(13))=4. Ordered identities are the new or changed assertions of `48fa0cea..51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f`: `tests/test_gate_depth.py:419` then `tests/test_lifecycle_gate_dispatch.py:4605,4607,4729,4730,4736,4737,4753,4757,4874,4890,4913,4956`. Sampled index floor(i·13/4), i=0..3: gate_depth 419, dispatch 4729, 4737 and 4874. | `PROBE-01`..`PROBE-04` in `## Probe results`, one product mutation per sampled assertion: `PROBE-01` stops skipping dot-named directories, `PROBE-02` restores the dotted `-m unittest` route, `PROBE-03` reports every direct run as 0 (the negative control at 4736–4737), `PROBE-04` roots discovery at the repository. | `PROBE-01`, `03` and `04` each reddened exactly their sampled test. `PROBE-02` reddened its sampled test plus the child record `test_widget`. | byte-identical, 4 of 4 verified |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|

No row: OP-01's card is not verified in this report, and OP-02's card was not re-measured. The OP-01 reading printed `True True False True True True` at `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f`; the counterexamples under `## Per-card verification` show the inherited requirement is still not met.

---

## Per-card verification

### IMPL-1 — Discover and run Python tests outside `tests/` for the targeted gate ⚠️

**Status:** Partial. The repair fixes the previous head's counterexample, but the new execution route has one root-cause defect. `_run_test_file` (`tools/lifecycle_gate_dispatch.py:1991-2033`) no longer loads the staged file's module. It runs `-m unittest discover -s <file dir> -t <top> -p <file name>`, and discovery recurses into every package below the start directory. It also honours a start-directory package's `load_tests`. So the status no longer depends only on the staged file's tests.

**DoD checklist:**
- [x] reading — printed `True True False True True True` at `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f`, exit 0. The passing run returned 0 and the broken assertion returned 1.
- [x] judgment, target value — met by the reading above.
- [ ] judgment, supported shapes — Discovery, identifiers and reach are unchanged: `tools/gate_depth.py` is byte-identical to the previous head's verified commit. Execution passed for these shapes: a `TestCase` module with or without `__main__` (`test/` without and with `__init__.py`, `scripts/`, `*_test.py`, a hyphenated directory, a package chain with a relative import, a namespace directory under a package); a failing module (1); a module with no test method (5); a main-only script (0). **Not met** — what to do item 3 says each non-runner identifier runs as its own file, and the inherited OP-01 requirement says a reached test file's own result decides the status. Measured counterexamples, each in a fresh temporary repository with the inline gate:
  - `scripts/test_widget.py` passing, plus `scripts/pkg/__init__.py` and a failing `scripts/pkg/test_widget.py`, returns 1 with `Ran 2 tests`. A passing nested copy returns 0 with `Ran 2 tests`.
  - `scripts/test_widget.py` passing, plus `scripts/pkg/__init__.py` holding `import not_installed_dependency`, returns 1 (`ImportError: Failed to import test module: pkg`).
  - Root-level `test_root.py` passing, a layout the source report names, plus an unrelated `other/__init__.py` that cannot import, returns 1. Discovery from the root imports every package in the repository. The same file with an importable `other/` returns 0, and a broken package beside `scripts/` rather than below it does not affect `scripts/test_widget.py`.
  - `pkg/test_b.py` failing, with `pkg/__init__.py` defining `load_tests` that returns `loader.loadTestsFromName("pkg.test_a")` (passing), returns **0**: a false pass. The documented `load_tests` idiom that forwards `pattern` returns 1 as it should.
- [x] judgment, out-of-scope shapes — a module with neither a `TestCase` nor a `__main__` block returns 1 with one stderr line naming it. A relative import in a namespace directory now fails to import, as the writer recorded. That matches pytest's default rootdir-less import and the card's out-of-scope relative-import shape.
- [x] judgment, this repository — `test_reach` is unchanged since the previous head measured it equal to `9162f53f` in both halves. `test_this_repository_still_routes_its_tests_through_the_runner_alone` passes in the fresh run.
- [x] judgment, module pass — all nine named modules are inside the fresh whole-tree run, exit 0; `tools/*` coverage 88% (floor 83%).

**Tests:** `test_a_directory_named_like_an_importable_package_still_runs_its_tests` pins the previous head's counterexample with and without `__init__.py`, with a broken control. `test_a_test_inside_a_package_chain_is_imported_from_the_chain_top` pins the discovery root. The two IV-01 controls now import `from lib import only` and redden when dot-directory skipping is removed (`PROBE-01`). No test pins that only the staged file runs, so none of the four counterexamples above is caught.

**Edge cases:** All five guide edge cases measured as stated: the orphan refusal text is unchanged; a `.venv` copy is not discovered and its product file stays refused; a `TestCase` with no main block fails non-zero when broken, and one with no methods returns 5; a non-runner-only set never starts the runner; `import widget` reaches only `scripts/widget.py`.

**Architecture:** One function changed, with no flag or state. The defect is the route's breadth, not its placement.

**Convention fit:** ✅ `_to_stderr`, `_PYTHON` and the existing environment handling are reused; no new dependency.

**Notes:** Repair requirement for the same guide: a reached non-runner `TestCase` file runs alone. Its status reflects only its own tests: no sibling or nested module runs, no sub-package `__init__` is imported, and no package `load_tests` replaces it. It must still run with or without `test/__init__.py` (the previous head's case). Fail-closed statuses and the unchanged refusal text stay. One route that meets this is loading exactly that module by its dotted name relative to the first non-package ancestor, with that ancestor first on the import path.

---

## Holistic audit

### Consistency across cards — ✅

Only IMPL-1's three files changed since the previous head's verified commit, and none lies in IMPL-2's declared scope. As a regression check, the OP-02 reading still printed `[('IMPL-1', 'echo ok')] [] True True` at `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f`.

### Regressions — ✅

The fresh run read 7624 tests, two above the previous head's 7,622, with an empty failing-record block and no lane difference. IMPL-2 is not downgraded. IMPL-1 was `partial` before and stays `partial`, so no IV is owed. The guide declares no acceptance sweep.

### Missed aspects — ✅

The repair set was exactly IMPL-1. The writer also repaired the below-floor IV-01. Its reading now prints `1` against a target of at least 1, and its sweep finds 0 instances (target 0). It stays carried because its bound card IMPL-1 is not freshly verified. The guide, Goal and implementation report agree on Goal doc, First guide, Parent cycle, floor `medium` and profile `default`. Git orders the previous head `d07cef22`, reservation `48fa0cea`, writer integration `dae6577f` and report `51ef79cd`.

### Implementation cleanliness — ✅

No debug output, commented-out code or TODO in the diff. No integration repair was declared, and the docstring describes the new route accurately.

### Quality metrics — ✅

The five published floors read 94% (91), 88% (83), 88% (83), 88% (85) and 98% (95). `finding_guard.py check` (2,163 findings, 80 open, 0 changed since the base), `skill_payload_budget.py` (largest skill `impl-guide` 47,490 B; orchestration code 4,393,043 B against 4,420,000 B), Ruff format and lint, mypy and ShellCheck all exited 0. `tools/lifecycle_gate_dispatch.py` measures 83% as a file total. No mutation tool is configured; the falsifiability samples stand in.

### Security & performance of new code — ✅

The route executes only repository code under the gate's own interpreter, as before. Discovery from a root-level test file walks every package directory of the repository and imports each `__init__`. That is the breadth defect recorded on the card; it adds no network, credential or unbounded loop.

---

## Findings (sorted by severity)

No new target IV: the defect above is IMPL-1's dirty-card repair evidence on the same guide.

## Carried target IVs

| Finding | Card |
|---|---|
| `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1122.md#IV-01` | `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1` |

## Expected effects

None: this report emits no new finding.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep the pre-existing empty-recall-table explanation; this round does not touch it.","judgment":"legitimate-why","lines":8,"path":"tests/test_gate_depth.py","start":34},{"decision":"Keep the pre-existing residue pin rationale; this round does not touch it.","judgment":"legitimate-why","lines":31,"path":"tests/test_lifecycle_gate_dispatch.py","start":3604},{"decision":"Keep the pre-existing three-run gate rationale; this round does not touch it.","judgment":"legitimate-why","lines":28,"path":"tools/lifecycle_gate_dispatch.py","start":241}],"judgments":[{"decision":"needs-change","evidence":"The repair replaced loading one module with unittest discovery over the file's directory and did not consider what else discovery loads: a same-named test in a sub-package runs too, every sub-package __init__ below the start directory is imported, and a start-directory package's load_tests replaces the staged file's tests.","rule":"Think Before Coding","subject":"tools/lifecycle_gate_dispatch.py::_run_test_file"},{"decision":"pass","evidence":"The change is one ancestor walk and one argv, with no new helper, flag or state; the three outcomes (TestCase module, main-only script, fail closed) keep their shape.","rule":"Simplicity First","subject":"tools/lifecycle_gate_dispatch.py::_run_test_file"},{"decision":"pass","evidence":"Between 48fa0cea and dae6577f only _run_test_file, its docstring and the glob import changed in tools/lifecycle_gate_dispatch.py; the test edits are the two IV-01 controls, the argv assertions naming the old shape and two new tests.","rule":"Surgical Changes","subject":"tools/lifecycle_gate_dispatch.py::_run_test_file"},{"decision":"needs-change","evidence":"The test/ counterexample now returns 0 and its broken control 1, and all four sampled mutations reddened their test, but no test pins that only the staged file runs: a nested same-named failing test, a broken sub-package __init__ and a pattern-ignoring package load_tests all change the status of a staged file whose own test result did not change.","rule":"Goal-Driven Execution","subject":"tests/test_lifecycle_gate_dispatch.py::ConsumerTargetedGateTests"}],"measurement":{"base":"48fa0cea2b0dc4151d34043b8d6df9bfeb7332d5","changed_paths":[{"base":{"blob_oid":"729e09b28666e5f0e17c38695355d7661c46fc55","bytes":1230,"sha256":"ac8e85c1ab12613a93b8f769e4626a5faec20ece455f79a674e584902028ff0f"},"head":{"blob_oid":"0cceb1758384a949f03b54977a40e98fa3769a38","bytes":1520,"sha256":"24771a9d4e984f0581a13e252d4c04a9abb12bd2578ea1e3ae4b806f233ef52e"},"old_path":"docs/cycle-state/review-cycle-delivery-20261221-0945-stages-20261221-1005.md","path":"docs/cycle-state/review-cycle-delivery-20261221-0945-stages-20261221-1005.md","status":"M"},{"base":null,"head":{"blob_oid":"899c23a6f853e7a768fa8c241fba473ba2b07ed9","bytes":49113,"sha256":"6e9cc42130426dc46b6da3be94cd259986fa437d38432c9f7242908d1048f871"},"old_path":null,"path":"docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1200.md","status":"A"},{"base":{"blob_oid":"e97d1d0964ce458871044e441c03c28e6d19ed01","bytes":28433,"sha256":"bc8f29b0978b7a416fb5fdd19aa6d8f094e0f8a557eb724c1f6820e23ef30958"},"head":{"blob_oid":"f22fb687a283a73a964eae0d7ad16ed1dfe9599e","bytes":28618,"sha256":"54b67ca46159c5365a2304047f3d38f4f1c21b9d26f26a8127c5065f97f43438"},"old_path":"tests/test_gate_depth.py","path":"tests/test_gate_depth.py","status":"M"},{"base":{"blob_oid":"a7dd3d88294740784074b89f122f46987599c1f6","bytes":220062,"sha256":"e68028293f098a8adf1c0a06426ea553471899863ded82e775f3c3833af88ff3"},"head":{"blob_oid":"9519ba44bcb3bdf879123c8485bca8b43cc88054","bytes":223156,"sha256":"b91dad119d8b99074f7e5da1a5d4d6a1ecd9bd6ee29c3d5bbd68cfcd14a7c51d"},"old_path":"tests/test_lifecycle_gate_dispatch.py","path":"tests/test_lifecycle_gate_dispatch.py","status":"M"},{"base":{"blob_oid":"d126f07ee245e06fc74eb8707939279c6c8319b1","bytes":95949,"sha256":"e17e0b3aa0002f7dfba93518414e4af5f8346199d5b7de93c79c223e7e776ceb"},"head":{"blob_oid":"d3a14045cd76bc55f5f731d369020c11f795e2c6","bytes":96420,"sha256":"2fa5ccd991db81f79697c77416286344dc678c191e7ed958f72c96d473c6270b"},"old_path":"tools/lifecycle_gate_dispatch.py","path":"tools/lifecycle_gate_dispatch.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"f22fb687a283a73a964eae0d7ad16ed1dfe9599e","bytes":28618,"sha256":"54b67ca46159c5365a2304047f3d38f4f1c21b9d26f26a8127c5065f97f43438"},"metrics":{"code_lines":577,"comment_lines":23,"comment_to_code":"23/577","longest_comment_block":{"end":41,"lines":8,"start":34},"parser":"python-tokenize"},"path":"tests/test_gate_depth.py","status":"M"},{"head":{"blob_oid":"9519ba44bcb3bdf879123c8485bca8b43cc88054","bytes":223156,"sha256":"b91dad119d8b99074f7e5da1a5d4d6a1ecd9bd6ee29c3d5bbd68cfcd14a7c51d"},"metrics":{"code_lines":4597,"comment_lines":271,"comment_to_code":"271/4597","longest_comment_block":{"end":3634,"lines":31,"start":3604},"parser":"python-tokenize"},"path":"tests/test_lifecycle_gate_dispatch.py","status":"M"},{"head":{"blob_oid":"d3a14045cd76bc55f5f731d369020c11f795e2c6","bytes":96420,"sha256":"2fa5ccd991db81f79697c77416286344dc678c191e7ed958f72c96d473c6270b"},"metrics":{"code_lines":2142,"comment_lines":138,"comment_to_code":"138/2142","longest_comment_block":{"end":268,"lines":28,"start":241},"parser":"python-tokenize"},"path":"tools/lifecycle_gate_dispatch.py","status":"M"}],"head":"51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f","repository_distribution":{"longest_comment_block":{"count":290,"max":107,"median":"2/1","p90":11},"ratio":{"count":290,"max":"127/188","median":"2323/224842","p90":"78/1285"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

Probe results: 3 of 4 matched and `PROBE-02` reddened its sampled test with one extra child record; no green control. Card outcomes: IMPL-1 `partial`, IMPL-2 cumulatively `verified` (`not checked` here). Formally open: OP-01 (its card is dirty) and the carried IV-01 (its reading meets its target, but its bound card is not freshly verified). Product effects: the OP-01 reading prints its target, but four measured counterexamples show the requirement is not met for every in-contract layout. One of them is a false pass.

Publication note: this draft passes `round_close.py preflight --staged-gate` when the readers run from a toolkit checkout at the verified commit (`/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b20-r2-w1/launch-verify/verifier/gate-clone`, exit 0). Run from the resolved toolkit `/Users/botmateusz/workspaces/claude/claude-skills`, whose checkout HEAD is the `main` tip rather than this branch, the same two staged readers of `tests/test_report_content_contract_2.py` that the previous head named refuse the report's `Commit` against that toolkit HEAD, as they did for the previous head.

⚠️ **Selective repair required** — exact repair set `IMPL-1` remains on `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`. Run `/start-impl docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md IMPL-1 docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1213.md`.

## Suggested CLAUDE.md Updates

None. The repair is code-local.

## Suggested Memory Updates

None. Cycle memory belongs to the coordinator.

## Handoff
- Source: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`, `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1200.md`, `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1122.md`
- Scope: `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-1`, `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md#IMPL-2`, `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1122.md#IV-01`
- State: `partial`
- Evidence: `51ef79cd82b20ff70f6fcc3f242a1a83fa44e37f` — `python3 tools/concurrent_test_run.py` passed 7624 tests and all 11 quality stages passed; the OP-01 reading printed its target; a staged passing test beside a broken sub-package returns 1 and a failing test under a pattern-ignoring package `load_tests` returns 0.
- Next: `/start-impl docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md IMPL-1 docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-verify-report-20261221-1213.md`
